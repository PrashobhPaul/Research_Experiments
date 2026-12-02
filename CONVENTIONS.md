# Conventions

The rules this repository follows, so that anything in it can be found, cited and reproduced.

## Names

| Kind | Pattern | Example |
|---|---|---|
| Document | `docs/YYYY-MM-DD_short-name.ext` | `docs/2026-12-01_phd-topic-note.pdf` |
| Experiment folder | `experiments/YYYY-MM-DD_short-name/` | `experiments/2026-12-02_trustworthy-signals/` |
| Result or demo file | `YYYY-MM-DD_short-name.ext` inside its experiment | `results/2026-12-02_summary.json` |
| Research paper | `papers/<group>/YYYY_FirstAuthor_short-title.pdf` | `papers/supervisor/2025_Aramanda_discrepant-users.pdf` |

- The date is the day the file was created, in ISO form (`YYYY-MM-DD`), so names sort by date.
- For a paper, the year is its year of publication.
- Short names are lower case, with words joined by hyphens.
- Scripts in `src/` and each folder's `README.md` keep plain names. Their date is the date of the experiment folder they live in, and plain names keep the commands in each README short.
- A revised document gets a new dated file. The older one stays, so earlier versions remain citable.

## Experiment folders

Every experiment folder has the same layout:

```
YYYY-MM-DD_short-name/
├── README.md          question, data, method, results, limits, how to reproduce
├── requirements.txt   exact library versions used
├── src/               the scripts, run from the experiment folder
├── results/           small outputs that the documents quote (committed)
├── demo/              any page or figure shown to others (committed)
└── data/              downloaded or intermediate data (never committed)
```

## Evidence

- Every number in a document comes from a file in an experiment's `results/`, never typed by hand.
- Each README records the data checksum, the model revisions and the library versions used.
- Limits are written next to the results they qualify.

## Citations

- Every paper cited anywhere is in `papers/references.bib`, with the same number used in the documents.
- The reading list, [`papers/README.md`](papers/README.md), records why each paper matters and whether its PDF is here.
