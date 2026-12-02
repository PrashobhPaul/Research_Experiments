# Experiments

One folder per experiment, named `YYYY-MM-DD_short-name` by the date it was started, newest first. Each has its own README covering the question, data, method, results, limits and how to reproduce it.

| Date | Folder | Finding | Status |
|---|---|---|---|
| 2026-12-02 | [`2026-12-02_trustworthy-signals`](2026-12-02_trustworthy-signals/) | 147 of 6,897 Amazon reviews (2.1%) give stars their words do not support; a record-count check catches the failed Eidolon source that its collection reported as "ok" | First look |
| 2026-12-01 | [`2026-12-01_eidolon-source-loss`](2026-12-01_eidolon-source-loss/) | Losing one source cut MRR from 0.963 to 0.655, and the system's own quality gate still passed | Done |
