"""Build the demo page from the analysis output.

Inputs (made by the earlier steps):
  data/part1.json                    from analyse.py
  results/eidolon_source_history.json from eidolon_source_history.py
  demo/template.html
Output:
  demo/<date>_trustworthy-signals-demo.html   one self-contained page, data inlined

What this step changes in the review text, and why:
  - e-mail addresses and phone numbers are replaced by "[email removed]" / "[number removed]";
  - flagged reviews with political content or crude language are counted in every
    figure but not listed on the page (the page states how many).
"""
import json, re, sys
from pathlib import Path

DATE = sys.argv[1] if len(sys.argv) > 1 else "2026-12-02"
d = json.load(open("data/part1.json"))
hist = json.load(open(f"results/{DATE}_eidolon-source-history.json"))
rv = d["reviews"]
EMO = ["anger", "disgust", "fear", "joy", "neutral", "sadness", "surprise"]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\+?\d[\d\s().-]{7,}\d")
SENS = re.compile(r"\b(politic\w*|liberal\w*|conservative\w*|democrat\w*|republican\w*|trump|obama|biden|"
                  r"prison|jail|crap\w*|shit\w*|fuck\w*|damn\w*|hell|sex\w*|racis\w*|radicals?|riot\w*|occupy)\b", re.I)


def clean(t):
    return PHONE.sub("[number removed]", EMAIL.sub("[email removed]", t))


ids = {}
points = [[r["rating"], round(r["text_stars"], 3), ids.setdefault(r["who"], len(ids))] for r in rv]

held, cards = 0, []
for r in rv:
    if abs(r["gap"]) < 1.0:          # the page's threshold slider starts at 1.0
        continue
    if SENS.search(r["text"]):
        held += 1
        continue
    x = clean(r["text"])
    cards.append({"w": r["who"], "d": r["date"], "s": r["rating"], "t": round(r["text_stars"], 3),
                  "v": r["verified"], "e": [round(r["emo"][k], 2) for k in EMO],
                  "x": x[:320] + (" …" if len(x) > 320 else "")})

# Four reviews chosen by hand to show the different kinds of flag (see README).
picks = [("mismatch", "Very disappointed. Mostly advertisements"),
         ("other", "Amazon Does Not Deliver. Love this magazine"),
         ("other_low", "Good Magazine. Auto-renewal stinks"),
         ("model", "Can't beat this deal.")]
discuss = []
for kind, pre in picks:
    r = next(r for r in rv if r["text"].startswith(pre))
    discuss.append({"k": kind, "s": r["rating"], "t": round(r["text_stars"], 2), "x": clean(r["text"]),
                    "d": r["date"], "v": r["verified"]})

keep = {"dff1a90": "24 Nov · first build", "f0d2aed": "26 Nov · weekly collection",
        "bde878d": "30 Nov · as published (build A)", "98e1cd5": "30 Nov · weekly collection (build B)",
        "9d3b270": "30 Nov · website restored by hand"}
sources = [{"c": h["commit"], "label": keep[h["commit"]], "when": h["when"].split("|")[0],
            "records": h["records"], "status": h["status"]} for h in hist if h["commit"] in keep]

neg = dict(d["negation"])
neg["examples"] = [dict(e, text=clean(e["text"])) for e in d["negation"]["examples"] if not SENS.search(e["text"])][:4]

page = {"dataset": d["dataset"], "headline": d["headline"], "confusion": d["confusion"],
        "emotion": d["emotion"], "negation": neg, "experiment": d["experiment"],
        "points": points, "cards": cards, "held_back": held, "discuss": discuss,
        "timelines": d["timelines"], "sources": sources}

data = json.dumps(page, separators=(",", ":"), ensure_ascii=False)
data = data.replace("</", "<\\/").replace("�", "\\ufffd")   # safe inside <script>; keep one broken char as in the source
html = Path("demo/template.html").read_text().replace("__DATA__", data)
out = Path(f"demo/{DATE}_trustworthy-signals-demo.html")
out.write_text(html)

summary = {"dataset": d["dataset"], "flag_gap": d["gap"], "headline": d["headline"],
           "emotion_five_star": {"words_agree": d["emotion"]["five_star_consistent"],
                                 "words_disagree": d["emotion"]["five_star_discrepant"]},
           "negation": d["negation"]["stats"], "experiment": d["experiment"],
           "listed_cards": len(cards), "held_back": held}
Path(f"results/{DATE}_summary.json").write_text(json.dumps(summary, indent=1))
print("wrote", out, f"({out.stat().st_size // 1024} KB);", len(cards), "cards,", held, "held back")
