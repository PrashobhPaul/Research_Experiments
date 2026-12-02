"""Analyse scored reviews and produce demo data (data/part1.json).

All figures on the demo page come from this script; nothing is typed by hand.
"""
import gzip, json, re, math, os, random, statistics, collections
import vaderSentiment

random.seed(7)
raw_rows = [json.loads(l) for l in open("data/scored.jsonl")]
# The dataset repeats some reviews (same reviewer, same words, same stars),
# usually once per product variant. Keep the earliest copy only.
seen, rows = set(), []
for r in sorted(raw_rows, key=lambda r: (r["ts"], r["asin"])):
    k = (r["user_id"], r["text"], r["rating"])
    if k not in seen:
        seen.add(k); rows.append(r)
dup_removed = len(raw_rows) - len(rows)
cnt = collections.Counter(r["user_id"] for r in rows)
rows = [r for r in rows if cnt[r["user_id"]] >= 3]
N = len(rows)
GAP = 2.0  # default: stars and text differ by 2 or more

for r in rows:
    r["gap"] = round(r["rating"] - r["text_stars"], 3)
    r["disc"] = abs(r["gap"]) >= GAP

# ---------------------------------------------------------------- headline
disc = [r for r in rows if r["disc"]]
up = [r for r in disc if r["gap"] > 0]     # stars higher than the words
down = [r for r in disc if r["gap"] < 0]   # stars lower than the words

# confusion: given stars x text-implied stars (rounded)
conf = [[0] * 5 for _ in range(5)]
for r in rows:
    t = min(5, max(1, int(round(r["text_stars"]))))
    conf[int(r["rating"]) - 1][t - 1] += 1

# ---------------------------------------------------------------- users
by_user = collections.defaultdict(list)
for r in rows:
    by_user[r["user_id"]].append(r)
user_share = {u: sum(x["disc"] for x in v) / len(v) for u, v in by_user.items()}
share_hist = collections.Counter()
for s in user_share.values():
    share_hist["0" if s == 0 else "under half" if s < 0.5 else "half or more"] += 1
disc_users = [u for u, s in user_share.items() if s >= 0.5]

# ---------------------------------------------------------------- emotions
EMO = ["anger", "disgust", "fear", "joy", "neutral", "sadness", "surprise"]
def mean_emo(rs):
    return {e: round(statistics.mean(x["emo"][e] for x in rs), 4) for e in EMO} if rs else {}
emo_by_star = {s: mean_emo([r for r in rows if r["rating"] == s]) for s in [1, 2, 3, 4, 5]}
emo_5_consistent = mean_emo([r for r in rows if r["rating"] == 5 and not r["disc"]])
emo_5_discrepant = mean_emo([r for r in rows if r["rating"] == 5 and r["disc"]])
dominant = collections.Counter(max(EMO, key=lambda e: r["emo"][e]) for r in rows)

# ---------------------------------------------------------------- negation
lex = {}
p = os.path.join(os.path.dirname(vaderSentiment.__file__), "vader_lexicon.txt")
for line in open(p, encoding="utf-8"):
    w, v = line.split("\t")[:2]
    lex[w] = float(v)
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
vader = SentimentIntensityAnalyzer()
NEG = re.compile(r"\b(not|no|never|nothing|hardly|cannot|isn't|wasn't|don't|doesn't|didn't|won't|can't|aren't|couldn't|wouldn't)\b|n't\b", re.I)

def word_list_score(t):  # plain word list, no rules: add up word scores
    return sum(lex.get(w, 0.0) for w in re.findall(r"[a-z']+", t.lower()))

def sign(x, mid=0.0):
    return 1 if x > mid else -1 if x < mid else 0

neg_stats = {}
for name, subset in [("with_negation", [r for r in rows if NEG.search(r["text"])]),
                     ("without_negation", [r for r in rows if not NEG.search(r["text"])])]:
    polar = [r for r in subset if r["rating"] != 3]
    truth = [1 if r["rating"] > 3 else -1 for r in polar]
    wl = [sign(word_list_score(r["text"])) for r in polar]
    vd = [sign(vader.polarity_scores(r["text"])["compound"], 0.0) for r in polar]
    md = [sign(r["text_stars"], 3.0) for r in polar]
    agree = lambda pred: round(sum(p == t for p, t in zip(pred, truth)) / len(truth), 4)
    neg_stats[name] = {"reviews": len(polar), "word_list": agree(wl),
                       "vader_rules": agree(vd), "model": agree(md)}

# examples where the plain word list and the model disagree on a negated review
neg_examples = []
for r in rows:
    if r["rating"] == 3 or not NEG.search(r["text"]) or len(r["text"]) > 220:
        continue
    truth = 1 if r["rating"] > 3 else -1
    wl, md = sign(word_list_score(r["text"])), sign(r["text_stars"], 3.0)
    if md == truth and wl == -truth:
        if any(e["text"] == r["text"] for e in neg_examples):
            continue
        neg_examples.append({"text": r["text"], "rating": r["rating"],
                             "word_list": round(word_list_score(r["text"]), 1),
                             "text_stars": r["text_stars"]})
random.shuffle(neg_examples)

# ---------------------------------------------------------------- small experiment
# Predict each reviewer's latest rating from the past (baseline predictor,
# global mean + user bias + item bias, lambda fixed at 10, no tuning).
LAM = 10.0
all_mag_raw = [json.loads(l) for l in gzip.open("data/Magazine_Subscriptions.jsonl.gz", "rt")]
seen2, all_mag = set(), []
for r in sorted(all_mag_raw, key=lambda r: (r["timestamp"], r["parent_asin"])):
    k = (r["user_id"], (r.get("title") or "").strip(), (r.get("text") or "").strip(), r["rating"])
    if k not in seen2:
        seen2.add(k); all_mag.append(r)
test_keys = set()
for u, v in by_user.items():
    last = max(v, key=lambda x: (x["ts"], x["asin"]))
    test_keys.add((u, last["asin"], last["ts"]))
train_all = [r for r in all_mag if (r["user_id"], r["parent_asin"], r["timestamp"]) not in test_keys]
mu = statistics.mean(r["rating"] for r in train_all)
item_sum, item_n = collections.defaultdict(float), collections.Counter()
for r in train_all:
    item_sum[r["parent_asin"]] += r["rating"] - mu; item_n[r["parent_asin"]] += 1
b_i = {i: item_sum[i] / (LAM + item_n[i]) for i in item_n}

def predict(mode):
    errs, errs_clean = [], []
    for u, v in by_user.items():
        v = sorted(v, key=lambda x: (x["ts"], x["asin"]))
        test, past = v[-1], v[:-1]
        s, n = 0.0, 0
        for x in past:
            if mode == "drop" and x["disc"]:
                continue
            val = x["text_stars"] if (mode == "replace" and x["disc"]) else x["rating"]
            s += val - mu - b_i.get(x["asin"], 0.0); n += 1
        bu = s / (LAM + n)
        pred = min(5.0, max(1.0, mu + bu + b_i.get(test["asin"], 0.0)))
        e = (pred - test["rating"]) ** 2
        errs.append(e); SQERR.setdefault(mode, []).append(e)
        if not test["disc"]:
            errs_clean.append(e)
    return {"rmse_all": round(math.sqrt(statistics.mean(errs)), 4), "n_all": len(errs),
            "rmse_consistent_targets": round(math.sqrt(statistics.mean(errs_clean)), 4),
            "n_consistent_targets": len(errs_clean)}

SQERR = {}
experiment = {"lambda": LAM, "global_mean": round(mu, 4), "train_reviews": len(train_all),
              "as_given": predict("given"), "replace": predict("replace"), "drop": predict("drop")}

def boot(a, b, B=2000):
    """95% interval for RMSE(b) - RMSE(a), resampling reviewers (paired)."""
    n, diffs = len(a), []
    for _ in range(B):
        idx = [random.randrange(n) for _ in range(n)]
        diffs.append(math.sqrt(sum(b[i] for i in idx) / n) - math.sqrt(sum(a[i] for i in idx) / n))
    diffs.sort()
    return [round(diffs[int(0.025 * B)], 4), round(diffs[int(0.975 * B)], 4)]
experiment["ci_replace_minus_given"] = boot(SQERR["given"], SQERR["replace"])
experiment["ci_drop_minus_given"] = boot(SQERR["given"], SQERR["drop"])

# ---------------------------------------------------------------- explorer data
alias = {u: f"Reviewer {i+1}" for i, u in enumerate(sorted(by_user, key=lambda u: (-len(by_user[u]), u)))}
def card(r):
    t = r["text"]
    return {"who": alias[r["user_id"]], "date": r["ts"], "rating": r["rating"],
            "text_stars": r["text_stars"], "gap": r["gap"], "verified": r["verified"],
            "emo": {e: round(r["emo"][e], 3) for e in EMO},
            "text": t if len(t) <= 400 else t[:400].rsplit(" ", 1)[0] + " …"}

explorer = [card(r) for r in sorted(rows, key=lambda r: -abs(r["gap"]))]
# all reviews are kept so thresholds can be changed on the page
top_users = sorted(by_user, key=lambda u: (-len(by_user[u]), u))[:40]
timelines = {alias[u]: [{"date": x["ts"], "rating": x["rating"], "text_stars": x["text_stars"]}
                         for x in sorted(by_user[u], key=lambda x: x["ts"])] for u in top_users}

out = {
    "dataset": {"name": "Amazon Reviews 2023, Magazine Subscriptions",
                "category_reviews": len(all_mag), "reviews": N, "users": len(by_user),
                "rule": "users with 3 or more reviews", "duplicates_removed": dup_removed,
                "first": min(r["ts"] for r in rows), "last": max(r["ts"] for r in rows)},
    "gap": GAP,
    "headline": {"discrepant": len(disc), "stars_above_words": len(up), "stars_below_words": len(down),
                 "discrepant_users": len(disc_users), "user_share_hist": dict(share_hist)},
    "confusion": conf,
    "emotion": {"by_star": emo_by_star, "five_star_consistent": emo_5_consistent,
                "five_star_discrepant": emo_5_discrepant, "dominant": dict(dominant)},
    "negation": {"stats": neg_stats, "examples": neg_examples[:6]},
    "experiment": experiment,
    "reviews": explorer,
    "timelines": timelines,
}
json.dump(out, open("data/part1.json", "w"))
print(json.dumps({k: out[k] for k in ["dataset", "headline", "negation"]}, indent=1)[:3000])
print(json.dumps(out["experiment"], indent=1))
print("confusion", conf)
print("emo 5 consistent", emo_5_consistent, "\nemo 5 discrepant", emo_5_discrepant)
