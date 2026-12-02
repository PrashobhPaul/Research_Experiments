"""Count Eidolon's records per source at each point in its history.

Needs a local clone of the (private) Eidolon repository, PrashobhPaul/Eidolon_PrashobhsKnowledge,
with enough history to reach the commits below.

    python src/eidolon_source_history.py --eidolon /path/to/Eidolon_PrashobhsKnowledge

Every state is loaded with the SAME pipeline code (commit a7711c5), so the counts differ only
because the knowledge sources differ. The "status" is what the weekly collection wrote in
knowledge_sources/manifest.json at that commit.
"""
import argparse, collections, json, shutil, subprocess, sys, tempfile
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--eidolon", required=True, help="path to a clone of the Eidolon repository")
ap.add_argument("--code", default="a7711c5", help="commit whose pipeline code loads every state")
ap.add_argument("--out", default="results/2026-12-02_eidolon-source-history.json")
ap.add_argument("commits", nargs="*", default=["dff1a90", "60944f7", "b63dfba", "f0d2aed",
                                               "bde878d", "98e1cd5", "9d3b270", "15ee8ab"])
a = ap.parse_args()
repo = Path(a.eidolon).resolve()

code_dir = Path(tempfile.mkdtemp())
subprocess.run(f"git -C {repo} archive {a.code} pipeline | tar -x -C {code_dir}", shell=True, check=True)
sys.path.insert(0, str(code_dir))
from pipeline.connectors.base import registry_from  # noqa: E402

out = []
for c in a.commits:
    d = Path(tempfile.mkdtemp())
    for sub in ["knowledge_sources", "docs_source"]:
        subprocess.run(f"git -C {repo} archive {c} {sub} | tar -x -C {d}", shell=True, check=True)
    when = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%aI|%an|%s", c],
                          capture_output=True, text=True, check=True).stdout.strip()
    counts = collections.Counter()
    for con in registry_from({"documents": d / "docs_source", "knowledge_sources": d / "knowledge_sources"}):
        counts[con.source_type] += sum(1 for _ in con.fetch())
    man = json.loads((d / "knowledge_sources/manifest.json").read_text())["sources"]
    out.append({"commit": c, "when": when, "records": dict(counts),
                "status": {k: v.get("status") for k, v in man.items()},
                "synced": {k: v.get("last_synced") for k, v in man.items()},
                "first_note": {k: (v.get("notes") or [""])[0] for k, v in man.items()}})
    shutil.rmtree(d)
    print(c, when.split("|")[0], dict(counts), file=sys.stderr)
shutil.rmtree(code_dir)
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
json.dump(out, open(a.out, "w"), indent=1)
