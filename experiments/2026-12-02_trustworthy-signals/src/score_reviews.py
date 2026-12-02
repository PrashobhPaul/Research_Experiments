"""Score real Amazon reviews for rating/review discrepancy.

Data: Amazon Reviews 2023 (McAuley Lab), category Magazine_Subscriptions,
all reviews by users who wrote 3 or more reviews.

Models (public, unchanged):
  - nlptown/bert-base-multilingual-uncased-sentiment: reads the review text and
    gives a probability for 1..5 stars. We use the expected value as the
    "rating the text implies".
  - j-hartmann/emotion-english-distilroberta-base: probabilities for
    anger, disgust, fear, joy, neutral, sadness, surprise.
"""
import gzip, json, sys, time, collections
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

SRC = "data/Magazine_Subscriptions.jsonl.gz"
OUT = "data/scored.jsonl"
torch.set_num_threads(2)

rows, users = [], collections.Counter()
for line in gzip.open(SRC, "rt"):
    r = json.loads(line)
    users[r["user_id"]] += 1
    rows.append(r)
keep = {u for u, k in users.items() if k >= 3}
rows = [r for r in rows if r["user_id"] in keep]
print("reviews", len(rows), "users", len(keep), flush=True)


def text_of(r):
    t = (r.get("title") or "").strip()
    b = (r.get("text") or "").strip()
    return (t + ". " + b).strip(". ") if t else b


def run(model_name, texts, bs=32, maxlen=256):
    tok = AutoTokenizer.from_pretrained(model_name)
    mdl = AutoModelForSequenceClassification.from_pretrained(model_name).eval()
    labels = [mdl.config.id2label[i] for i in range(mdl.config.num_labels)]
    out, t0 = [], time.time()
    order = sorted(range(len(texts)), key=lambda i: len(texts[i]))  # batch similar lengths
    res = [None] * len(texts)
    with torch.inference_mode():
        for s in range(0, len(order), bs):
            idx = order[s:s + bs]
            enc = tok([texts[i] or "." for i in idx], truncation=True, max_length=maxlen,
                      padding=True, return_tensors="pt")
            p = torch.softmax(mdl(**enc).logits, -1).tolist()
            for i, pi in zip(idx, p):
                res[i] = pi
            if (s // bs) % 20 == 0:
                print(model_name.split("/")[-1], s + len(idx), "/", len(texts),
                      f"{time.time()-t0:.0f}s", flush=True)
    return labels, res


texts = [text_of(r) for r in rows]
star_labels, star_p = run("nlptown/bert-base-multilingual-uncased-sentiment", texts)
emo_labels, emo_p = run("j-hartmann/emotion-english-distilroberta-base", texts)

with open(OUT, "w") as f:
    for r, t, sp, ep in zip(rows, texts, star_p, emo_p):
        f.write(json.dumps({
            "user_id": r["user_id"], "asin": r["parent_asin"], "ts": r["timestamp"],
            "rating": r["rating"], "verified": r["verified_purchase"],
            "helpful": r["helpful_vote"], "text": t,
            "star_p": [round(x, 4) for x in sp],
            "text_stars": round(sum((k + 1) * x for k, x in enumerate(sp)), 3),
            "emo": {l: round(x, 4) for l, x in zip(emo_labels, ep)},
        }) + "\n")
print("labels", star_labels, emo_labels)
print("wrote", OUT, flush=True)
