"""Phase 9: build the submission ZIP. Excludes the virtual environment, caches, the duplicate results folder
inside the code project (copied to 05_Experimental_Results), the course guide and the CLRS textbook PDF.

Usage: python make_zip.py <project_root>
"""
import sys
import zipfile
from pathlib import Path

ROOT = Path(sys.argv[1])
NAME = "CICS723_2627600012_MergeQuickSort.zip"
OUT = ROOT / "09_Final_Submission" / NAME
SKIP_DIRS = {".venv", "__pycache__", ".pytest_cache"}
SKIP_ROOT_FILES = {"CICS723_Term_Paper_Python_Project_and_Presentation_Guide.pdf", "Cormen Introduction to Algorithms.pdf"}
include = [f"0{i}_" for i in range(1, 10)] + ["_build"]

files = []
for p in sorted(ROOT.rglob("*")):
    if not p.is_file():
        continue
    rel = p.relative_to(ROOT)
    parts = rel.parts
    if any(part in SKIP_DIRS for part in parts):
        continue
    if len(parts) == 1:
        if p.name in SKIP_ROOT_FILES or p.suffix.lower() not in {".docx", ".pdf", ".xlsx"} or p.name.startswith("~$"):
            continue
    elif not any(parts[0].startswith(x) for x in include):
        continue
    if parts[0] == "04_Python_Project" and len(parts) > 1 and parts[1] == "results":
        continue
    if p.name.startswith("~$") or p.suffix == ".zip" or p.suffix == ".pyc":
        continue
    files.append((p, rel))

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p, rel in files:
        z.write(p, Path("CICS723_2627600012_MergeQuickSort") / rel)
print(f"{OUT.name}: {len(files)} files, {OUT.stat().st_size / 1e6:.1f} MB")
with zipfile.ZipFile(OUT) as z:
    bad = z.testzip()
    print("zip test:", "OK" if bad is None else f"corrupt member {bad}")
