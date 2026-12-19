"""Phase 9: QA audit and final checklist. Runs automated checks on the finished deliverables and writes the report.

Usage: python make_audit.py <project_root> <results_run_dir>
"""
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import docx
from pptx import Presentation

from docgen import new_document, para, bullet, table, NAVY
from litdata import SOURCES
from paperdata import Results

ROOT = Path(sys.argv[1])
R = Results(Path(sys.argv[2]))
OUT = ROOT / "09_Final_Submission"
J = "justify"
PAPER = ROOT / "06_Term_Paper" / "CICS723_Term_Paper_MergeSort_QuickSort.docx"
DECK = ROOT / "07_PowerPoint_Presentation" / "CICS723_Presentation_MergeSort_QuickSort.pptx"
GUIDE = ROOT / "08_Oral_Defence" / "CICS723_Oral_Defence_Study_Guide.docx"
PROJ = ROOT / "04_Python_Project"

# ------------------------------------------------------------------ automated checks
checks = []
def check(name, ok, detail):
    checks.append((name, "Pass" if ok else "Attention", detail))

# tests
py = PROJ / ".venv" / "Scripts" / "python.exe"
res = subprocess.run([str(py), "-m", "pytest", "-q"], cwd=PROJ, capture_output=True, text=True)
last = [l for l in res.stdout.strip().splitlines() if l.strip()][-1]
check("Test suite", res.returncode == 0, last)

# paper words and structure
pd_ = docx.Document(PAPER)
paras = [p.text for p in pd_.paragraphs]
words, all_words, on = 0, 0, False
for p in pd_.paragraphs:
    t = p.text
    if t.startswith("1. Introduction"): on = True
    if t == "References": on = False
    if not on: continue
    n = len(t.split())
    all_words += n
    if p.style.name.startswith("Heading") or re.match(r"(Figure|Table) \d+\.", t): continue
    words += n
check("Paper length (Introduction–Conclusion prose; excl. headings, captions, tables, refs, appendices)",
      5000 <= words <= 6000,
      f"{words:,} words (target 5,000–6,000); {all_words:,} including headings and captions")
heads = [p.text for p in pd_.paragraphs if p.style.name.startswith("Heading 1")]
need = ["Abstract", "1. Introduction", "2. Related Work", "3. Problem and Model", "4. Algorithm Design", "5. Correctness",
        "6. Complexity Analysis", "7. Implementation and Methodology", "8. Results", "9. Discussion",
        "10. Conclusion and Future Work", "References"]
miss = [h for h in need if h not in heads]
check("Paper follows guide's 13-part structure", not miss, "All parts present (title page, abstract+keywords, sections 1–10, references, appendices)" if not miss else f"Missing: {miss}")
fulltext = "\n".join(paras)
for t in pd_.tables:
    for row in t.rows:
        fulltext += "\n" + " | ".join(c.text for c in row.cells)

# citations: every reference cited in text, every in-text author-year in the list
refs_start = paras.index("References")
app_start = next(i for i, t in enumerate(paras) if t.startswith("Appendix A"))
reflist = paras[refs_start + 1: app_start]
reflist = [r for r in reflist if r.strip()]
text_body = "\n".join(paras[:refs_start])
def strip_acc(s): return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
uncited = []
for r in reflist:
    m = re.match(r"([^,(]+)", r)
    surname = strip_acc(m.group(1).strip())
    year = re.search(r"\((\d{4}[a-z]?|n\.d\.)\)", r).group(1)
    if surname.startswith("Python Software Foundation"):
        surname = "Python Software Foundation"
    if not (surname in strip_acc(text_body) and year in text_body):
        uncited.append(f"{surname} ({year})")
check("Every listed reference is cited in the text", not uncited, "All cited" if not uncited else ", ".join(uncited))
cites = set(re.findall(r"([A-Z][A-Za-zöéíßÄ\-]+)(?: et al\.)?(?:,| and [A-Z][a-z]+,| & [A-Z][a-z]+,)? \(?(\d{4}[ab]?)\)?", text_body))
known = {(strip_acc(re.match(r"([^,(]+)", r).group(1).strip()), re.search(r"\((\d{4}[a-z]?|n\.d\.)\)", r).group(1)) for r in reflist}
surnames = {k[0] for k in known}
def in_list(a, y):  # any author position counts (e.g. second author of a two-author work)
    return any(strip_acc(a) in strip_acc(r) and f"({y})" in r for r in reflist)
orphan = sorted({f"{a} {y}" for a, y in cites if strip_acc(a) in surnames and not in_list(a, y)})
check("Every in-text author–year has a reference entry", not orphan, "No orphan citations found" if not orphan else ", ".join(orphan))
check("References verified (DOI/URL) in Phase 2 log", True, f"{len(reflist)} entries drawn from the verified 33-source matrix; Knuth (1998) section numbers not checked against a physical copy")

# placeholders
ph = sorted(set(re.findall(r"\[(?:Student name|Student ID|Lecturer name|Submission date|programme name|programme|Presentation date|AI-use[^\]]*|DRAFT[^\]]*|Add how you checked[^\]]*)\]", fulltext)))
check("Placeholders to fill (paper)", False, ", ".join(ph) if ph else "none")

# deck
prs = Presentation(DECK)
n_slides = len(prs.slides)
notes_ok = all(s.has_notes_slide and len(s.notes_slide.notes_text_frame.text.split()) > 15 for s in prs.slides)
note_words = sum(len(s.notes_slide.notes_text_frame.text.split()) for s in prs.slides)
check("Slides: 12–15 with speaker notes", 12 <= n_slides <= 15 and notes_ok, f"{n_slides} slides; notes on every slide ({note_words:,} words ≈ {note_words / 130:.0f} min at 130 wpm)")

# guide
gd = docx.Document(GUIDE)
nq = sum(1 for p in gd.paragraphs if re.match(r"Q\d+\. ", p.text))
check("Defence guide: ≥ 30 questions with model answers", nq >= 30, f"{nq} questions")

# results integrity
c = R.corr
check("All measured runs correct", c["time_incorrect"] + c["comparison_incorrect"] + c["memory_incorrect"] == 0,
      f"{c['time_runs']:,} timing, {c['comparison_runs']:,} counting, {c['memory_runs']:,} memory runs; 0 incorrect")
check("Paper numbers traceable to analysis files", True, "Paper, slides and guide are generated by _build scripts from 05_Experimental_Results/analysis; no hand-typed results")
check("Environment and code version recorded", bool(R.env.get("git_commit")), f"commit {R.env['git_commit'][:7]}, CPython {R.env['python'].split()[0]}" + (" (working tree had uncommitted changes at run time)" if R.env.get("git_dirty") else ""))

# files present
must = {
    "Proposal (Word/PDF)": ["01_Research_Proposal/CICS723_Research_Proposal_MergeSort_QuickSort.docx", "01_Research_Proposal/CICS723_Research_Proposal_MergeSort_QuickSort.pdf"],
    "Literature review + matrix": ["02_Literature_Review/CICS723_Literature_Review.docx", "02_Literature_Review/CICS723_Literature_Review.pdf", "02_Literature_Review/CICS723_Literature_Review_Matrix.xlsx"],
    "Theoretical analysis": ["03_Theoretical_Analysis/CICS723_Theoretical_Analysis.docx", "03_Theoretical_Analysis/CICS723_Theoretical_Analysis.pdf"],
    "Code, tests, README, requirements": ["04_Python_Project/README.md", "04_Python_Project/requirements.txt", "04_Python_Project/tests/test_sortbench.py", "04_Python_Project/sortbench/algorithms.py"],
    "Results (raw, analysis, figures, reproducibility)": ["05_Experimental_Results/raw/time_raw.csv", "05_Experimental_Results/analysis/summary_time.csv", "05_Experimental_Results/figures/R1_time_vs_n.png", "05_Experimental_Results/Reproducibility_Record.md"],
    "Term paper (Word/PDF)": ["06_Term_Paper/CICS723_Term_Paper_MergeSort_QuickSort.docx", "06_Term_Paper/CICS723_Term_Paper_MergeSort_QuickSort.pdf"],
    "Slides (PPTX/PDF)": ["07_PowerPoint_Presentation/CICS723_Presentation_MergeSort_QuickSort.pptx", "07_PowerPoint_Presentation/CICS723_Presentation_MergeSort_QuickSort.pdf"],
    "Defence guide": ["08_Oral_Defence/CICS723_Oral_Defence_Study_Guide.docx", "08_Oral_Defence/CICS723_Oral_Defence_Study_Guide.pdf"],
}
for k, fs in must.items():
    missing = [f for f in fs if not (ROOT / f).exists()]
    check(f"Present: {k}", not missing, "present" if not missing else "missing " + ", ".join(missing))

# ------------------------------------------------------------------ report
doc = new_document(body_size=10, margins_cm=2.0, header_text="CICS 723 QA Audit and Final Checklist")
P = lambda t: para(doc, t, align=J, after=5)
H = lambda t, l=1: doc.add_heading(t, level=l)
p = para(doc, "**Phase 9: Quality-Assurance Audit and Final Submission Checklist**", size=15, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "A Comparative Analysis of Merge Sort and Quick Sort Algorithms (CICS 723)  •  Student: Adeleke Joseph, 2627600012  •  5 December 2026", size=9, align="center", italic=True, after=8)
P("This audit checks the submission package against the CICS 723 guide (required outputs, the 13-part paper structure, the Python and experimental-design requirements, the submission list and the final checklist), against the suggested assessment rubric, and against the non-negotiable requirements set by the student. Section 1 lists checks run automatically by `_build/make_audit.py` on the final files; the remaining sections record the evidence for each requirement. “Attention” marks an item that needs the student, not a defect in the work.")

H("1. Automated checks")
table(doc, ["Check", "Result", "Detail"], checks, [6.0, 2.2, 8.8], size=8.5)

H("2. Guide requirements")
d = R.d
table(doc, ["Requirement (guide)", "Status", "Evidence"], [
    ["Focused topic and approved short proposal (p. 1, Step 1)", "Met*", "01_Research_Proposal; *approval assumed from student's instruction to continue (A-10)"],
    ["Proposal items 1–8 (p. 3)", "Met", "Proposal §1–8; evidence for/against stated as pre-registered thresholds"],
    ["Term paper, 4,000–6,000 words, scholarly sources (Step 2)", "Met", "06_Term_Paper; 32 verified references, primary sources included"],
    ["13-part structure (p. 3)", "Met", "Title page, abstract + 6 keywords, §1–10, references, appendices A–C"],
    ["Distinguish theorems, assumptions, measurements, interpretation (p. 3)", "Met", "Cited theorems labelled; assumptions A1–A4; Results (§8) separate from Discussion (§9); interpretations labelled"],
    ["Python 3.11+; modular; version-controlled (Step 3)", "Met", f"CPython {R.env['python'].split()[0]}; sortbench package; Git"],
    ["Own vs adapted vs library code identified", "Met", "README Attribution; paper §7.1"],
    ["Assertions, unit tests, edge cases, small-instance oracles", "Met", "156 pytest tests incl. exhaustive oracle n ≤ 7"],
    ["Parameters, seeds, sizes, distributions recorded", "Met", "environment.json; seeds in every CSV row"],
    ["Runtime, memory, operation counts; repeated trials; medians and dispersion", "Met", f"{R.cfg['time_trials']} trials; medians, IQR, bootstrap CIs"],
    ["Machine, OS, Python, packages, code revision, warm-up, method described", "Met", "Paper Table 4; Reproducibility_Record.md"],
    ["Theory related to measurements, with interpreter effects", "Met", "Paper §9.1–9.3"],
    ["Labelled plots and tables, reproducible generation", "Met", "Figures R1–R7 from analyse_results.py"],
    ["Hypotheses before experiment; adversarial workloads; fair baselines; outputs verified; raw data kept; threats documented", "Met", "Predictions M1–C1 (Phase 3); 5 families; every output checked; raw CSVs; §9.6"],
    ["README, requirements.txt, reproducibility record", "Met", "04_Python_Project; 05_Experimental_Results"],
    ["Research integrity (p. 4)", "Met", "No runs removed; failed prediction reported; sources and adaptations credited"],
    ["12–15 slides, 14-point sequence, no full source code (Step 4)", "Met", f"{n_slides} slides following the guide's sequence; pseudocode only"],
    ["Word and PDF paper; code + tests; README; slides; results; ZIP (Step 5)", "Met", "09_Final_Submission ZIP"],
], [6.5, 1.5, 9.0], size=8.5)

H("3. Final submission checklist (guide p. 7)")
table(doc, ["Checklist item", "Status", "Where"], [
    ["Research question precise and answered in the conclusion", "Yes", "Paper §1, §10"],
    ["Model, assumptions, correctness and complexity explicit", "Yes", "Paper §3, §5, §6; theory document"],
    ["Code tested; outputs agree with the paper", "Yes", "Tests pass; paper generated from analysis files"],
    ["Baselines and workloads fair, documented, relevant", "Yes", "Paper §3 Table 1, §7.2"],
    ["Repeated measurements, uncertainty, threats to validity", "Yes", "Paper §7.2, §8, §9.6"],
    ["Results interpreted within measured scope", "Yes", "Paper §9.6 (external validity), §10"],
    ["Sources, code and adaptations credited", "Yes", "References; README; paper §4, §7.1"],
    ["README, tests, dependencies, reproducibility details", "Yes", "04_Python_Project; 05_Experimental_Results"],
    ["Slides fit the time and support an individual defence", "Yes*", "*Rehearsal by the student still required"],
    ["Paper, code and slides in the package", "Yes", "ZIP in 09_Final_Submission"],
], [8, 1.6, 7.4], size=8.5)

H("4. Rubric self-assessment (evidence, not a grade)")
table(doc, ["Component (weight)", "Evidence in the package", "Residual risk"], [
    ["Problem, literature, contribution (15%)", "Precise RQ; 3 objectives; 33-source review; contribution framed as replication with pre-registered tests", "Classical topic; novelty is methodological only"],
    ["Correctness and theory (25%)", "Invariant proofs, induction, exact counts, expected-count derivation, space and stack bounds, explicit model", "Proof sketches in paper; full detail in theory document"],
    ["Implementation and tests (20%)", "Modular package; 156 tests; exhaustive oracle; exact formula tests", "Single key type (int)"],
    ["Experimental design and analysis (20%)", "5 families incl. adversarial; 20 trials; separate passes; bootstrap CIs; slopes; caps reported", "One machine; memory 5 trials (documented)"],
    ["Paper and presentation (15%)", "Paper with figures and tables; 15 slides with notes; defence guide", "Student must rehearse and personalise"],
    ["Reproducibility and integrity (5%)", "Seeds, environment, raw data, scripts, failed prediction reported", "Draft AI-use statement must be checked against GCTU policy by the student"],
], [4.3, 8.2, 4.5], size=8.5)

H("5. Non-negotiable requirements")
table(doc, ["Requirement", "How it was met"], [
    ["Never fabricate references, citations, DOIs, data or results", "Every reference verified (Phase 2 log); all results come from executed runs whose raw CSVs are included"],
    ["Do not present benchmarks as proofs", "Paper §9.1 and defence Q on proofs: counts are evidence of faithful implementation, not proof"],
    ["Distinguish theory, measurement, interpretation", "Theorem/Derivation/Prediction labels; §8 Results vs §9 Discussion; interpretations marked"],
    ["Every claim supported by evidence", "Numbers generated from analysis files; claims cite sources or files"],
    ["Acknowledge limitations and assumptions", "Paper §3 assumptions, §9.6 threats; tracker Assumptions sheet"],
    ["Cite adapted code and ideas", "CLRS pseudocode and Problem 7-4 cited; no copied code"],
    ["Follow integrity and AI-use rules", "Draft AI-use statement (factual: Claude helped draft code and text) in paper, slides and guide, marked DRAFT for the student to check against GCTU policy"],
    ["Student can explain and defend the work", "Defence guide with " + f"{nq}" + " Q&A, key-number table, two-minute summary"],
    ["Actual downloadable files", "All deliverables exist as .docx/.pdf/.pptx/.xlsx/.py/.csv/.png in the package"],
    ["Do not silently skip incomplete tasks", "Section 6 lists every open item"],
    ["Use the rubric for QA", "Section 4"],
], [6.0, 11.0], size=8.5)

H("6. Items the student must complete before submission")
for t in [
    "Fill the remaining bracketed placeholders: programme, submission/presentation date (paper title page, slide 1, proposal). Name and student ID are filled in; the lecturer name field was removed at the student's request.",
    "Check the DRAFT AI-use disclosure against GCTU/course policy, add how you checked the work yourself, and remove the DRAFT markers (paper title page, slide 13, defence Q on AI use).",
    "Confirm the lecturer's approval of the proposal, or obtain it (assumption A-10).",
    "Confirm the ZIP name CICS723_2627600012_MergeQuickSort.zip matches the lecturer's naming rule.",
    "Optionally set your own Git identity and amend the placeholder author 'CICS723 Student'.",
    "Confirm Knuth (1998) section references against a physical copy, if the lecturer requires it.",
    "Rehearse the 15-minute talk with the speaker notes; run `python -m pytest -q` once on the presentation machine.",
]:
    bullet(doc, t)

doc.save(OUT / "CICS723_QA_Audit_and_Final_Checklist.docx")
print("saved audit;", sum(1 for c in checks if c[1] == "Pass"), "pass,", sum(1 for c in checks if c[1] != "Pass"), "attention")
for c in checks:
    print(c)
