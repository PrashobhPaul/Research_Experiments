# Eidolon: losing one knowledge source

**Date:** 2026-12-01 · **Status:** done · **System:** Eidolon, my question-answering system over my own public material ([eidolon.prashobhpaul.com](https://eidolon.prashobhpaul.com)); code in the private repository PrashobhPaul/Eidolon_PrashobhsKnowledge

Losing one source cut recall at 5 from 1.000 to 0.833 and MRR from 0.963 to 0.655. Restoring only that source brought both back. The collection still reported the source as "ok", and the quality gate still passed.

## What happened

On 30 November 2026 at 11:38 UTC, the weekly collection got "404 Not Found" for two pages of my website, so it collected no website records. It still wrote `status: ok` for the website source (commit 98e1cd5). By 1 December both pages returned 200 again, so the outage was temporary.

## Builds

The same pipeline code was used in every build; only the knowledge sources differ. All builds were scored on 18 test questions.

| Build | Sources | Website records | Chunks / documents | Recall at 5 | MRR | Cross-source entities |
|---|---|---|---|---|---|---|
| A | as published (commit bde878d) | 110 | 962 / 501 | 1.000 | 0.963 | 79 |
| B | after the 30 Nov collection (commit 98e1cd5) | 0 | 793 / 480 | 0.833 | 0.655 | 37 |
| C | B, with only the website sources restored from bde878d | 110 | 890 / 483 | 1.000 | 0.963 | 80 |
| D | B, with the website collected again live on 1 Dec | 110 | 890 / 483 | 1.000 | 0.963 | 80 |

- Build A matches the published evaluation report exactly: 962 chunks, 501 documents, recall at 5 of 1.0, MRR 0.963. An archived copy is at PrashobhPaul/eidolon-site, commit 3943cdc, `data/eval_report.json`.
- Builds C and D restore the scores, so the drop in B is caused by the website source alone.
- Build B still passes the quality gate, whose minimums are recall at 5 of 0.70 and MRR of 0.55.
- Four questions fell below full recall in B: "Koode", "What services does Prashobh offer?" (recall at 10 of 0), "Koode app description and source code", and "Qualizeal AI Architect role and responsibilities".
- The 110 website records are 71 FAQ answers, 32 page paragraphs and 7 projects, as the pipeline loads them.

## Reproduce

In the Eidolon repository:

```
python -m pipeline.build_index
python -m eval.evaluate --gate
```

- Build A: run `git checkout bde878d -- knowledge_sources docs_source` first.
- Build C: run `git checkout bde878d -- knowledge_sources/website` first.
- Build D: run `python -m knowledge_factory.sync --only website` first.

## Limits

One person's material and 18 test questions, already at the ceiling in build A. This is an illustration, not a research result.

## Research link

The collection checked its answers but did not judge that a source had become unreliable. That is the source-level counterpart of a discrepant user [4]. Part 2 of the topic note studies it, and the record-count check in [`../2026-12-02_trustworthy-signals/`](../2026-12-02_trustworthy-signals/) is a first look.
