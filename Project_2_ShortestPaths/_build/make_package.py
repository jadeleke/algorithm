"""Copy the final run into 05_Experimental_Results and build the submission ZIP (shared by Projects 2 and 3).

Usage: python make_package.py <project_root> <results_run_dir> <ShortTopic> [--zip-only]
"""
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(sys.argv[1]); RUN = Path(sys.argv[2]); SHORT = sys.argv[3]
RES = ROOT / "05_Experimental_Results"
if "--zip-only" not in sys.argv:
    for sub in ("raw", "analysis", "figures"):
        (RES / sub).mkdir(parents=True, exist_ok=True)
    for f in RUN.iterdir():
        if f.is_file():
            shutil.copy2(f, (RES / "raw" / f.name) if f.suffix in (".csv", ".txt") else (RES / f.name))
    for sub in ("analysis", "figures"):
        shutil.copytree(RUN / sub, RES / sub, dirs_exist_ok=True)
    env = json.load(open(RUN / "environment.json"))
    (RES / "README.md").write_text(
        "# Experimental results (final run)\n\n"
        f"Copied from `04_Python_Project/{RUN.relative_to(ROOT / '04_Python_Project').as_posix()}`.\n\n"
        "* `raw/` — one row per measured run (seed in every row), caps and the run log\n"
        "* `analysis/` — summaries, prediction checks (`summary.json`, `verdicts.json`) and derived tables\n"
        "* `figures/` — figures R1… used in the paper and slides\n"
        "* `environment.json` — machine, OS, Python, package versions, git commit and the full configuration\n\n"
        f"Run started {env.get('timestamp_utc')} UTC on {env.get('cpu')}, {env.get('platform')}, CPython {env['python'].split()[0]}; "
        f"wall clock {env.get('wall_clock_s', 0) / 60:.0f} min; code commit {str(env.get('git_commit'))[:7]}.\n\n"
        "To reproduce, see `04_Python_Project/README.md`.\n", encoding="utf-8")

NAME = f"CICS723_2627600012_{SHORT}"
OUT = ROOT / "09_Final_Submission" / f"{NAME}.zip"
SKIP_DIRS = {".venv", "__pycache__", ".pytest_cache", ".git"}
files = []
for p in sorted(ROOT.rglob("*")):
    if not p.is_file():
        continue
    rel = p.relative_to(ROOT); parts = rel.parts
    if any(x in SKIP_DIRS for x in parts) or len(parts) == 1:
        continue
    if parts[0] == "04_Python_Project" and len(parts) > 1 and (parts[1] == "results" or parts[1].startswith("results_")):
        continue
    if p.name.startswith("~$") or p.suffix in (".zip", ".pyc") or p.name == "crossref_results.json":
        continue
    files.append((p, rel))
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p, rel in files:
        z.write(p, Path(NAME) / rel)
with zipfile.ZipFile(OUT) as z:
    bad = z.testzip()
print(f"{OUT.name}: {len(files)} files, {OUT.stat().st_size / 1e6:.1f} MB; zip test", "OK" if bad is None else f"corrupt {bad}")
