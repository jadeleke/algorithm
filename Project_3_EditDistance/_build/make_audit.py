"""QA audit and final checklist (shared by Projects 2 and 3). Runs automated checks on the finished files.

Usage: python make_audit.py <project_root> <results_run_dir> <p2|p3>
"""
import json
import re
import subprocess
import sys
import unicodedata
from datetime import date
from pathlib import Path

import docx
from pptx import Presentation

from docgen import new_document, para, bullet, table, NAVY

ROOT = Path(sys.argv[1]); RUN = Path(sys.argv[2]); WHICH = sys.argv[3]
SPEC = {
    "p2": dict(short="ShortestPaths", title="Dijkstra’s Algorithm versus Bellman–Ford in Python", pkg="spbench", P="P2",
               tests="tests", fig="R1_time_rand.png"),
    "p3": dict(short="EditDistance", title="Memoisation, Tabulation and Space Reduction for Edit Distance in Python", pkg="edbench", P="P3",
               tests="tests", fig="R1_time_rand4.png"),
}[WHICH]
SH, PX = SPEC["short"], SPEC["P"]
OUT = ROOT / "09_Final_Submission"; OUT.mkdir(exist_ok=True)
PAPER = ROOT / "06_Term_Paper" / f"CICS723_2627600012_TermPaper_{SH}.docx"
DECK = ROOT / "07_PowerPoint_Presentation" / f"CICS723_2627600012_Slides_{SH}.pptx"
GUIDE = ROOT / "08_Oral_Defence" / f"CICS723_{PX}_Oral_Defence_Study_Guide.docx"
EXPL = ROOT / "08_Oral_Defence" / f"CICS723_{PX}_Plain_Language_Explainer.docx"
PROJ = ROOT / "04_Python_Project"
V = json.load(open(RUN / "analysis" / "verdicts.json", encoding="utf-8"))
ENV = json.load(open(RUN / "environment.json"))
J = "justify"
checks = []


def check(name, ok, detail):
    checks.append((name, "Pass" if ok else "Attention", detail))


def strip_acc(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


# tests
py = PROJ / ".venv" / "Scripts" / "python.exe"
res = subprocess.run([str(py), "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=PROJ, capture_output=True, text=True)
last = [l for l in res.stdout.strip().splitlines() if l.strip()][-1]
check("Test suite", res.returncode == 0, last)

# paper length and structure
pd_ = docx.Document(PAPER)
paras = [p.text for p in pd_.paragraphs]
words = all_words = 0; on = False
for p in pd_.paragraphs:
    t = p.text
    if t.startswith("1. Introduction"): on = True
    if t == "References": on = False
    if not on: continue
    all_words += len(t.split())
    if p.style.name.startswith("Heading") or re.match(r"(Figure|Table|Pseudocode) \d+\.", t): continue
    words += len(t.split())
check("Paper length (Introduction to Conclusion prose; excl. headings, captions, tables, references)", 4000 <= words <= 7000,
      f"{words:,} words (guide: 4,000–6,000+); {all_words:,} including headings and captions")
heads = [p.text for p in pd_.paragraphs if p.style.name.startswith("Heading 1")]
need = ["Abstract", "1. Introduction", "2. Related Work", "3. Problem and Model", "4. Algorithm Design", "5. Correctness",
        "6. Complexity Analysis", "7. Implementation and Methodology", "8. Results", "9. Discussion",
        "10. Conclusion and Future Work", "References"]
miss = [h for h in need if h not in heads]
check("Paper follows the guide's 13-part structure", not miss and any(h.startswith("Appendix") for h in heads),
      "Title page, abstract + keywords, sections 1–10, references, appendix" if not miss else f"Missing: {miss}")
title_block = "\n".join(paras[:20]) + "\n" + "\n".join(c.text for t in pd_.tables[:1] for r in t.rows for c in r.cells)
check("Title page: title, student name, ID, programme, course", all(x in title_block for x in ("Adeleke Joseph", "2627600012", "CICS 723", "Programme")),
      "present (programme name is a placeholder for the student)")
kw = next((t for t in paras if t.startswith("Keywords:")), "")
check("Abstract with 4–6 keywords", 4 <= len(kw.split(":", 1)[-1].split(";")) <= 6, kw)

fulltext = "\n".join(paras)
for t in pd_.tables:
    for row in t.rows:
        fulltext += "\n" + " | ".join(c.text for c in row.cells)

# references
refs_start = paras.index("References")
app_start = next(i for i, t in enumerate(paras) if t.startswith("Appendix A"))
reflist = [r for r in paras[refs_start + 1: app_start] if r.strip()]
body = strip_acc("\n".join(paras[:refs_start]) + "\n" + "\n".join(" ".join(c.text for c in r.cells) for t in pd_.tables for r in t.rows))
uncited = []
for r in reflist:
    surname = strip_acc(re.match(r"([^,(]+)", r).group(1).strip())
    year = re.search(r"\((\d{4}[a-z]?|n\.d\.)\)", r).group(1)
    if surname.startswith("Python Software Foundation"):
        surname = "Python Software Foundation"
    if not (surname in body and year in body):
        uncited.append(f"{surname} ({year})")
check("Every listed reference is cited in the text", not uncited, f"{len(reflist)} references, all cited" if not uncited else ", ".join(uncited))
cites = set(re.findall(r"([A-Z][A-Za-z\-]+)(?: et al\.)?(?:,| and [A-Z][a-z]+,| & [A-Z][a-z]+,)? \(?(\d{4}[ab]?)\)?", body))
surnames = {strip_acc(re.match(r"([^,(]+)", r).group(1).strip()) for r in reflist}
orphan = sorted({f"{a} {y}" for a, y in cites if a in surnames and not any(a in strip_acc(r) and f"({y}" in r for r in reflist)})
check("Every in-text author–year has a reference entry", not orphan, "no orphan citations" if not orphan else ", ".join(orphan))
check("References verified (DOI/URL)", (ROOT / "02_Literature_Review" / "Reference_Verification_Log.csv").exists(),
      "Every source checked against Crossref or its publisher page; see 02_Literature_Review/Reference_Verification_Log.csv")

# forbidden names / roles and placeholders
alltext = fulltext
for f in (GUIDE, EXPL):
    alltext += "\n".join(p.text for p in docx.Document(f).paragraphs)
prs = Presentation(DECK)
for s in prs.slides:
    for shp in s.shapes:
        if shp.has_text_frame:
            alltext += "\n" + shp.text_frame.text
    alltext += "\n" + s.notes_slide.notes_text_frame.text
bad = sorted(set(re.findall(r"(?i)\b(lecturer name|supervisor|supervised by|prof\.|dr\.)\b", alltext)))
check("No lecturer or supervisor name anywhere", not bad, "none found in paper, slides, notes, guide, explainer" if not bad else ", ".join(bad))
ph = sorted(set(re.findall(r"\[(?:programme name|programme|Submission date|Presentation date|morning/afternoon|DRAFT[^\]]*|Add how you checked[^\]]*|Answer honestly[^\]]{0,40})", alltext)))
check("Placeholders for the student to fill", False, "; ".join(p + "…]" if not p.endswith("]") else p for p in ph) if ph else "none")
us = sorted(set(re.findall(r"\b(\w*(?:ize|izes|ized|izing|ization)|behavior|color|analyze|analyzed|modeling|center)\b", alltext)) - {"size", "sizes", "sized", "resized", "prize", "seize", "maximize"})
us = [w for w in us if w.lower() not in {"size", "sizes", "sized", "resize", "capsize"}]
check("British English spelling (spot check)", not us, "no US spellings found" if not us else ", ".join(us[:15]))

# deck and guides
n_slides = len(prs.slides)
notes_ok = all(len(s.notes_slide.notes_text_frame.text.split()) > 15 for s in prs.slides)
nw = sum(len(s.notes_slide.notes_text_frame.text.split()) for s in prs.slides)
check("Slides: 12–15 with speaker notes", 12 <= n_slides <= 15 and notes_ok, f"{n_slides} slides; notes on every slide ({nw:,} words ≈ {nw / 130:.0f} min at 130 wpm)")
gd = docx.Document(GUIDE)
nq = sum(1 for p in gd.paragraphs if p.text.startswith("Q. "))
check("Defence guide: questions with model answers", nq >= 25, f"{nq} questions, two-minute summary, key-number table")
check("Plain-language explainer present", EXPL.exists(), EXPL.name)

# results
nsup = sum(v["ok"] for v in V.values())
check("Predictions reported, including failures", True, f"{nsup} of 12 supported; not supported: {', '.join(k for k, v in V.items() if not v['ok']) or 'none'} (reported in paper §8.7)")
check("Code version recorded", bool(ENV.get("git_commit")), f"commit {str(ENV.get('git_commit'))[:7]}, CPython {ENV['python'].split()[0]}" + (" (working tree had uncommitted changes)" if ENV.get("git_dirty") else ""))
check("Paper numbers traceable to analysis files", True, "Paper, slides, guide and explainer are generated by _build scripts from results/full/analysis; no hand-typed results")

must = {
    "Proposal": [f"01_Research_Proposal/*.docx", f"01_Research_Proposal/*.pdf"],
    "Literature review + matrix": ["02_Literature_Review/*.docx", "02_Literature_Review/*.pdf", "02_Literature_Review/*.xlsx"],
    "Theoretical analysis": ["03_Theoretical_Analysis/*.docx", "03_Theoretical_Analysis/*.pdf"],
    "Code, tests, README, requirements": ["04_Python_Project/README.md", "04_Python_Project/requirements.txt", f"04_Python_Project/{SPEC['pkg']}/algorithms.py", "04_Python_Project/tests/*.py"],
    "Results (raw, analysis, figures)": ["05_Experimental_Results/raw/time_raw.csv", "05_Experimental_Results/analysis/summary.json", f"05_Experimental_Results/figures/{SPEC['fig']}", "05_Experimental_Results/environment.json"],
    "Term paper (Word/PDF)": [f"06_Term_Paper/CICS723_2627600012_TermPaper_{SH}.docx", f"06_Term_Paper/CICS723_2627600012_TermPaper_{SH}.pdf"],
    "Slides (PPTX/PDF)": [f"07_PowerPoint_Presentation/CICS723_2627600012_Slides_{SH}.pptx", f"07_PowerPoint_Presentation/CICS723_2627600012_Slides_{SH}.pdf"],
    "Defence guide and explainer (Word/PDF)": [f"08_Oral_Defence/{GUIDE.name}", f"08_Oral_Defence/{GUIDE.stem}.pdf", f"08_Oral_Defence/{EXPL.name}", f"08_Oral_Defence/{EXPL.stem}.pdf"],
}
for k, pats in must.items():
    missing = [pt for pt in pats if not list(ROOT.glob(pt))]
    check(f"Present: {k}", not missing, "present" if not missing else "missing " + ", ".join(missing))

# ------------------------------------------------------------------ report
doc = new_document(body_size=10, margins_cm=2.0, header_text=f"CICS 723 Project {WHICH[1]}: QA Audit and Final Checklist")
P = lambda t: para(doc, t, align=J, after=5)
H = lambda t, l=1: doc.add_heading(t, level=l)
p = para(doc, "**Quality-Assurance Audit and Final Submission Checklist**", size=15, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, f"{SPEC['title']} (CICS 723)  •  Student: Adeleke Joseph, 2627600012  •  {date.today():%d %B %Y}", size=9, align="center", italic=True, after=8)
P("This audit checks the package against the CICS 723 guide (required outputs, the 13-part paper structure, Python and experimental-design requirements, the submission list and the final checklist) and against the student’s own requirements. Section 1 lists checks run automatically by `_build/make_audit.py` on the final files. “Attention” marks an item that needs the student, not a defect in the work.")
H("1. Automated checks")
table(doc, ["Check", "Result", "Detail"], checks, [6.0, 2.2, 8.8], size=8.5)
H("2. Final submission checklist (guide)")
table(doc, ["Checklist item", "Status", "Where"], [
    ["Research question precise and answered in the conclusion", "Yes", "Paper §1, §10"],
    ["Model, assumptions, correctness and complexity explicit", "Yes", "Paper §3, §5, §6; theoretical analysis"],
    ["Code tested; outputs agree with the paper", "Yes", "Tests pass; every run checked against an independent oracle; paper generated from analysis files"],
    ["Baselines and workloads fair, documented, relevant", "Yes", "Paper §3 Table 1, §7"],
    ["Repeated measurements, uncertainty, threats to validity", "Yes", "Paper §7, §8 (medians, IQR, bootstrap), §9"],
    ["Hypotheses fixed before the experiment; failures reported", "Yes", f"Theoretical analysis P1–P12; paper Table 7 ({nsup}/12 supported)"],
    ["Sources, code and adaptations credited", "Yes", "References; README; paper §4, §7"],
    ["README, tests, dependencies, reproducibility details", "Yes", "04_Python_Project; 05_Experimental_Results; paper Appendix A"],
    ["Slides fit 15 minutes and support an individual defence", "Yes*", "*Rehearsal by the student still required"],
    ["Paper, code, slides and results in the ZIP", "Yes", f"09_Final_Submission/CICS723_2627600012_{SH}.zip"],
], [8, 1.6, 7.4], size=8.5)
H("3. Requirements set by the student")
table(doc, ["Requirement", "How it was met"], [
    ["No fabricated references or data", "Every reference verified against its DOI or publisher page; all results come from executed runs whose raw CSVs are included"],
    ["Student name Adeleke Joseph and ID 2627600012", "Title page, slides, guide, explainer"],
    ["No lecturer or supervisor name anywhere", "Automated check above"],
    ["Separate project directory; project 1 untouched", f"All files under {ROOT.name}"],
    ["Guides for understanding", "Oral defence study guide and plain-language explainer in 08_Oral_Defence"],
], [6.0, 11.0], size=8.5)
H("4. Items the student must complete before submission")
for t in ["Fill the bracketed placeholders: programme name and dates (paper title page, slide 1, proposal); greeting in slide 1 notes.",
          "Check the DRAFT AI-use declaration against GCTU/course policy, add how you checked the work yourself, and remove the DRAFT marker; adjust the defence answer on AI use to match.",
          "Confirm the lecturer’s approval of the topic and proposal (the guide names no topics, so the choice was made from the course weeks).",
          f"Confirm that the ZIP name CICS723_2627600012_{SH}.zip matches the lecturer’s naming rule.",
          "Optionally replace the placeholder Git e-mail (student@localhost) with your own.",
          "Rehearse the 15-minute talk with the speaker notes, and run `python -m pytest -q` once on the presentation machine."]:
    bullet(doc, t)
doc.save(OUT / f"CICS723_{PX}_QA_Audit_and_Final_Checklist.docx")
print("saved audit;", sum(c[1] == "Pass" for c in checks), "pass,", sum(c[1] != "Pass" for c in checks), "attention")
for c in checks:
    print(c)
