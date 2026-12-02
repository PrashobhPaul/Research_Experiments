# Trustworthy signals: working model

**Date:** 2026-12-02 · **Status:** first look, shown to my supervisor · **Demo:** [eidolon.prashobhpaul.com/research/trustworthy-signals](https://eidolon.prashobhpaul.com/research/trustworthy-signals/) (hosted, unlisted); the same page is [`demo/2026-12-02_trustworthy-signals-demo.html`](demo/2026-12-02_trustworthy-signals-demo.html)

In 147 of 6,897 real Amazon reviews (2.1%), the stars disagree with the words by two stars or more. A simple check on record counts would have caught the failed source in my Eidolon system, which its own collection reported as "ok". Neither result is a method; both are a first look at the data for the two parts of the topic note ([`docs/2026-12-01_phd-topic-note.pdf`](../../docs/2026-12-01_phd-topic-note.pdf)).

## Part 1: stars against words

**Data.** Amazon Reviews 2023 [11], category Magazine Subscriptions: 71,497 reviews. I kept every review by a reviewer with three or more, then removed 866 repeated copies (same reviewer, same words, same stars). That leaves 6,897 reviews by 1,745 reviewers, from October 2001 to February 2023.

**Method.**
- *Stars the words imply:* the expected value of a public 1-to-5-star model [12], applied to the title and text (at most 256 tokens).
- *Emotions:* a public seven-emotion model [13].
- *Flag:* a review is flagged when its stars and the stars its words imply differ by 2 or more. This cut-off is my choice, not the method of [4].

**Results** (all from [`results/2026-12-02_summary.json`](results/2026-12-02_summary.json)):

| Measure | Value |
|---|---|
| Reviews flagged (gap of 2 or more) | 147 of 6,897 (2.1%) |
| Stars higher than the words / lower | 129 / 18 |
| Reviewers with half or more of their reviews flagged | 15 of 1,745 |
| Reviews flagged at a gap of 1.5 | 315 |
| Joy in five-star reviews: words agree (4,513) / disagree (108) | 63% / 17% |
| Sadness in the same groups | 3% / 19% |
| Surprise in the same groups | 9% / 17% |

**Negation.** Agreement with the direction of the stars (1–2 stars negative, 4–5 positive; 3 stars left out):

| Method | With negation (2,006) | Without (4,303) |
|---|---|---|
| Plain VADER word list, no rules [14] | 78.8% | 92.0% |
| VADER with its negation rules [14] | 80.8% | 91.9% |
| Star model [12] | 90.9% | 98.0% |

**Small experiment.** For each of the 1,745 reviewers, I predicted the latest rating from earlier data. The predictor was overall mean + reviewer bias + magazine bias, with shrinkage λ = 10 fixed in advance; magazine biases come from the other 68,280 reviews.

| Earlier ratings used | RMSE | Change, 95% paired bootstrap interval |
|---|---|---|
| As given | 1.1015 | baseline |
| Flagged ones replaced by the words' stars | 1.1037 | −0.0005 to +0.0048 |
| Flagged ones left out | 1.1027 | −0.0003 to +0.0028 |

Neither simple fix gives a measurable gain. Trusting the words over the stars is not enough by itself.

**Reading the flags.** The flags are of different kinds; the demo shows one example of each:
- a real mismatch ("Very disappointed. Mostly advertisements", five stars);
- a review about delivery or billing rather than the magazine, in both directions;
- a model mistake ("Can't beat this deal" read as 1.4 stars).

## Part 2: a failed source in Eidolon

Records per source, at each point in Eidolon's history, loaded with the same pipeline code (commit a7711c5). Data: [`results/2026-12-02_eidolon-source-history.json`](results/2026-12-02_eidolon-source-history.json).

| State | Commit | Website | GitHub | YouTube | LinkedIn | Documents | Curated answers | Profile |
|---|---|---|---|---|---|---|---|---|
| 24 Nov, first build | dff1a90 | 110 | 32 | 100 | – | 53 | – | 39 |
| 26 Nov, weekly collection | f0d2aed | 110 | 288 | 112 | 2 | 142 | 62 | 41 |
| 30 Nov, as published (build A) | bde878d | 110 | 288 | 114 | 2 | 205 | 299 | 41 |
| 30 Nov, weekly collection (build B) | 98e1cd5 | **0** | **208** | 122 | 2 | 205 | 299 | 41 |
| 30 Nov, website restored by hand | 9d3b270 | 110 | 208 | 122 | 2 | 205 | 299 | 41 |

- The collection wrote status "ok" for every source it collected, including the website with 0 records.
- On the demo page, the check marks a source *unreliable* when it falls to 0, and asks for a *check* when it falls by at least a chosen share (default 20%).
- The GitHub drop is explained by the collection's own notes: 24 public repositories were mined on 26 Nov and 20 on 30 Nov.
- The effect of the website loss on answer quality is in [`../2026-12-01_eidolon-source-loss/`](../2026-12-01_eidolon-source-loss/).

## Limits

- One magazine category and one sentiment model, with no hand-checked labels, so the flags are candidates.
- The star model [12] was trained on product reviews, possibly including Amazon's, which may favour it in the negation comparison.
- Part 2 is one small system about one person.
- Both parts are illustrations for discussion, not research results.
- On the demo page, e-mail addresses and phone numbers in review text are removed. 31 flagged reviews with political content or crude language are counted but not listed.

## Reproduce

Run from this folder. Python 3.13, CPU only; scoring takes about 10 minutes on two cores.

```
pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
curl -o data/Magazine_Subscriptions.jsonl.gz https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/review_categories/Magazine_Subscriptions.jsonl.gz
python src/score_reviews.py        # data/scored.jsonl: both models on every review
python src/analyse.py              # data/part1.json: every figure above
python src/build_demo.py 2026-12-02  # demo page and results/2026-12-02_summary.json
```

`src/eidolon_source_history.py` rebuilds the Part 2 table. It needs a clone of the private Eidolon repository, so its output is committed in `results/`.

**Provenance.**

| Item | Value |
|---|---|
| Data file SHA-256 | `c77a5c092039158c3f19f77f44e49c3a94fa28591eb159f4348c3d8af53bdf53` |
| Star model [12] revision | `8f6f4e3a8f70be4b65d3a4a8762b6d781cda240d` |
| Emotion model [13] revision | `0e1cd914e3d46199ed785853e12b57304e04178b` |
| Libraries | torch 2.15.0 (CPU), transformers 5.25.0, vaderSentiment 3.3.2 |

## Files

| Path | What it is |
|---|---|
| `src/score_reviews.py` | Runs both models on every review by reviewers with three or more reviews |
| `src/analyse.py` | Removes repeated copies and computes every figure, the negation test and the experiment |
| `src/build_demo.py` | Builds the demo page and the results summary |
| `src/eidolon_source_history.py` | Counts Eidolon's records per source at each commit |
| `demo/template.html` | The demo page before the data is inlined |
| `results/` | Committed outputs quoted above |
| `data/` | Downloaded and intermediate data, not committed |

References [4], [11]–[14] are in [`papers/references.bib`](../../papers/references.bib).
