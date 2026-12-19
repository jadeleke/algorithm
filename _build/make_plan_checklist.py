import sys
from docx.enum.section import WD_ORIENT
from docx.shared import Cm
from docgen import new_document, para, bullet, table, NAVY

ROOT = sys.argv[1]
J = "justify"

# =====================================================================
# EXECUTION PLAN (incl. topic suitability assessment)
# =====================================================================
doc = new_document(body_size=10, margins_cm=2.0, header_text="CICS 723 Project Execution Plan v1.0")
p = para(doc, "**CICS 723 Term Project: Execution Plan and Topic Suitability Assessment**", size=14, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "Merge Sort vs Quick Sort (deterministic and randomised) in Python  |  Version 1.0, 5 December 2026  |  Governing document: *CICS 723 Term Paper, Python Project and Presentation Guide*", size=9, align="center", after=8)

doc.add_heading("1. Topic suitability assessment", level=1)
para(doc, "**Verdict: suitable, provided it is framed as a theory-versus-evidence study rather than a “which is faster” contest.**", align=J)
para(doc, "The topic maps directly onto the guide’s Week 1 direction (“compare sorting methods across input families; relate operation counts and asymptotic growth to measured runtime; assess a benchmark’s validity”) and the guide explicitly accepts “a careful replication, comparative evaluation, or motivated extension” in place of a new algorithm (p. 1).", align=J)
table(doc, ["Criterion (guide / rubric)", "Assessment", "Rating"], [
    ["Focused, answerable question (rubric 15%)", "Three named algorithms, five named distributions, four named metrics; answerable by proof plus controlled experiment.", "Strong"],
    ["Correctness and theory (rubric 25%)", "CLRS supplies loop invariants (MERGE, PARTITION), recurrences, master theorem and the indicator-variable expected-comparison analysis. Exact, testable comparison-count predictions are available.", "Strong"],
    ["Python implementation (rubric 20%)", "Small, self-contained algorithms; `sorted()` is a natural oracle; recursion-depth handling is a genuine engineering issue to document.", "Strong"],
    ["Experimental design (rubric 20%)", "Comparisons are machine-independent and can be checked exactly against theory; time and memory need careful protocol on a laptop.", "Good (needs strict protocol)"],
    ["Originality / contribution", "Classical and heavily studied. Novelty must come from rigour, reproducibility, exact theory–measurement alignment, the duplicate-key effect under Lomuto partitioning, and analysis of CPython constant factors.", "Moderate (managed by framing)"],
    ["Feasibility in nine weeks", "Quadratic cases limit sizes, but a pilot study and time caps make this manageable on the available machine (Ryzen 7 4800H, Windows 11).", "Strong"],
], widths_cm=[4.5, 10.3, 2.2], size=8.5)
para(doc, "**Refinements adopted (recorded in the decision log):**", after=2)
bullet(doc, "“Conventional Quick Sort” is defined precisely as CLRS QUICKSORT with Lomuto PARTITION and the last element as pivot; “randomised Quick Sort” is CLRS RANDOMIZED-QUICKSORT. No hybrid optimisations, so that measurements can be checked against textbook analysis.")
bullet(doc, "Key-comparison count is the primary machine-independent metric; time and memory are interpreted only within the stated environment.")
bullet(doc, "Hypotheses and evidence thresholds are fixed in the proposal before any data are collected.")
bullet(doc, "Python’s `sorted()` is used only as a correctness oracle and an external reference, not as a competing algorithm.")
bullet(doc, "Recursion is handled by smaller-side recursion (CLRS Problem 7-4), not by raising the recursion limit.")

doc.add_heading("2. Phase plan", level=1)
para(doc, "Indicative timing assumes a nine-week course with the deadline still to be announced. Each phase ends with a review pause; Phase 2 starts only after the student authorises it and confirms lecturer approval of the proposal.", align=J)
table(doc, ["Phase", "Main tasks", "Outputs (folder)", "Quality gate (done when…)", "Week"], [
    ["1 Proposal", "Read guide and CLRS; assess topic; set up folders; plan; write proposal; tracker; checklist", "Proposal .docx/.pdf (01); plan, tracker, checklist (root)", "All 8 page-3 items present; 2–3 pages; references verified; student review and lecturer approval", "1"],
    ["2 Literature", "Search primary sources (Hoare, Sedgewick, Knuth, Bentley & McIlroy, McIlroy, Musser, experimental-methodology works); verify every DOI; map CLRS sections", "Literature matrix .xlsx; literature review .docx; verified reference list (02)", "Every reference independently verified; matrix states claim, method, relevance and gap", "2"],
    ["3 Theory", "Pseudocode; loop-invariant proofs; recurrences; expected-comparison derivation; space and stability; worked examples; diagrams", "Theoretical analysis .docx/.pdf; figures (03)", "Each proof has initialisation/maintenance/termination or induction; formulas checked numerically", "3"],
    ["4 Python", "Modular package: algorithms, instrumented counters, generators, timing, memory, plotting; pytest; README; requirements; seeds", "Project folder with tests passing (04)", "pytest green; outputs match `sorted()` on all edge cases; recursion handled; code provenance stated", "4"],
    ["5 Experiments", "Pilot; final runs; CSV; medians/IQR/bootstrap CIs; log–log fits; charts; environment record", "Raw and summary CSV, figures, reproducibility record (05)", "No fabricated or discarded data; caps reported; figures regenerate from scripts", "5"],
    ["6 Term paper", "5,000–6,000 words in the guide’s 13-part structure; British English; APA 7", "Paper .docx/.pdf (06)", "Every claim traced to proof, citation or measurement; word count met", "6–7"],
    ["7 Slides", "12–15 slides for 15 minutes with speaker notes, diagrams and labelled plots", "PowerPoint .pptx (07)", "Follows guide’s 14-item sequence; no full-code slides; rehearsed timing", "8"],
    ["8 Defence", "Study guide; ≥30 likely questions with model answers; proof walk-throughs", "Defence guide .docx/.pdf (08)", "Student can explain every proof, design decision and result unaided", "8"],
    ["9 QA and submission", "Audit against guide and rubric; consistency checks; final checklist; ZIP named CICS723_StudentID_ShortTopic.zip", "Final package (09)", "All guide submission items present and mutually consistent", "9"],
], widths_cm=[1.9, 4.6, 3.5, 5.0, 1.0], size=8)

doc.add_heading("3. Quality control against the rubric", level=1)
table(doc, ["Rubric component (weight)", "How the project secures it", "Evidence location"], [
    ["Problem, literature and contribution (15%)", "Precise RQ; pre-registered claims; primary sources (Hoare, Sedgewick, McIlroy); contribution framed as replication and validity analysis", "Proposal §§1–4; Phase 2 matrix; paper §§3–4"],
    ["Correctness and theory (25%)", "Loop invariants, induction proofs, recurrences, expected-comparison derivation, explicit model assumptions", "Phase 3 document; paper §§5–8"],
    ["Python implementation and tests (20%)", "Modular code, oracle tests, edge cases, recursion handling, provenance comments", "04_Python_Project; paper §9; appendix"],
    ["Experimental design and analysis (20%)", "Five distributions, size ladder, ≥20 trials, separate instrumentation runs, medians/IQR/CIs, threats to validity", "05_Experimental_Results; paper §§9–11"],
    ["Paper and presentation (15%)", "Guide’s structure, British English, APA 7, labelled figures, 12–15 slides with notes", "06 and 07"],
    ["Reproducibility and integrity (5%)", "Seeds, environment record, raw CSV, README, Git history, honest reporting of caps and failures", "04, 05, 09"],
], widths_cm=[4.4, 8.4, 4.2], size=8.5)

doc.add_heading("4. Working practices", level=1)
bullet(doc, "**Integrity:** no reference, DOI, datum or result is invented; anything unverified is flagged in the tracker rather than used.")
bullet(doc, "**Separation of evidence types:** theorems (cited), derivations (own), measurements (data) and interpretations are labelled distinctly throughout.")
bullet(doc, "**Version control:** the project folder will be placed under Git at the start of Phase 4; each phase ends with a commit.")
bullet(doc, "**AI-use transparency:** the student should confirm GCTU’s current AI-use policy and include any required disclosure statement in the final submission.")
bullet(doc, "**Python version:** the machine’s default `python` is 3.9.13, below the guide’s 3.11+ requirement; Phase 4 will use CPython 3.15.1 (installed, available via `py -3.15`) in a virtual environment.")
doc.save(f"{ROOT}\\CICS723_Project_Execution_Plan.docx")

# =====================================================================
# REQUIREMENTS CHECKLIST
# =====================================================================
doc = new_document(body_size=9.5, margins_cm=1.8, header_text="CICS 723 Assignment Requirements Checklist")
p = para(doc, "**CICS 723 Assignment Requirements Checklist**", size=14, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "Derived line by line from the *CICS 723 Term Paper, Python Project and Presentation Guide* (7 pages). Status as at 5 December 2026. ✔ = done (pending review), ◐ = in progress / partially addressed, ☐ = not started.", size=9, align="center", after=6)

W = [1.3, 8.6, 5.2, 2.3]
H = ["Guide ref.", "Requirement", "Where it will be met", "Status"]

def section(title, rows):
    doc.add_heading(title, level=2)
    table(doc, H, rows, widths_cm=W, size=8.5)

section("A. Required project outputs (p. 1)", [
    ["p. 1", "Focused topic and approved short project proposal", "01_Research_Proposal", "✔"],
    ["p. 1", "Term paper with scholarly sources, algorithmic analysis and experimental or theoretical results", "06_Term_Paper (Phase 6)", "☐"],
    ["p. 1", "Python implementation with tests, reproducibility instructions and supporting outputs", "04_Python_Project, 05 (Phases 4–5)", "☐"],
    ["p. 1", "PowerPoint slides and individual oral presentation with questions", "07, 08 (Phases 7–8)", "☐"],
    ["p. 1", "Python 3.11+; JupyterLab or VS Code; Git; pytest; timeit, cProfile, tracemalloc, statistics, NumPy, pandas, Matplotlib", "Phase 4 environment (CPython 3.15.1 venv)", "◐ planned; 3.15.1 present"],
])
section("B. Step 1: Proposal contents (p. 3)", [
    ["1", "Working title and course topic", "Proposal §1", "✔"],
    ["2", "Precise problem definition: inputs, outputs, constraints, success/correctness conditions", "Proposal §2", "✔"],
    ["3", "Research question and two or three measurable objectives", "Proposal §3 (RQ + O1–O3)", "✔"],
    ["4", "Expected contribution, replication target, comparison or claim examined", "Proposal §4 (C1–C3)", "✔"],
    ["5", "Algorithms/data structures, baselines and theoretical guarantees", "Proposal §5 table", "✔"],
    ["6", "Proof or complexity analysis expected", "Proposal §6", "✔"],
    ["7", "Workloads, datasets/generators, metrics and experimental protocol", "Proposal §7", "✔"],
    ["8", "Tools, risks, assumptions, anticipated limitations, short initial bibliography", "Proposal §8 + bibliography", "✔"],
    ["p. 3", "Specific enough to show feasibility; states evidence for/against the claim; faster ≠ better", "Proposal §4 evidence paragraph; §7 caps", "✔"],
    ["p. 3", "Lecturer approval before completing the full study", "Student authorised Phase 2 (5 Dec 2026)", "✔"],
])
section("C. Step 2: Term paper (p. 3)", [
    ["p. 3", "4,000–6,000+ words excluding references and appendices (student target 5,000–6,000)", "06_Term_Paper", "☐"],
    ["p. 3", "Consistent referencing style; primary research cited", "APA 7; 33 verified sources (02)", "✔"],
    ["1", "Title page: title, student name and ID, programme and course", "Paper", "☐"],
    ["2", "Abstract and 4–6 keywords", "Paper", "☐"],
    ["3", "Introduction: context, problem, motivation, RQ, objectives, scope, contribution", "Paper (from proposal)", "☐"],
    ["4", "Related work comparing primary sources; claim/gap examined", "02 Literature Review §§3–7 → paper", "◐ review drafted"],
    ["5", "Problem and model: inputs, outputs, constraints, computational model, assumptions", "Phase 3 → paper", "☐"],
    ["6", "Algorithm design: pseudocode, invariants, operations, key choices", "Phase 3 → paper", "☐"],
    ["7", "Correctness or guarantees: proof sketch / invariant / probabilistic guarantee", "Phase 3 → paper", "☐"],
    ["8", "Complexity: worst, average, expected bounds; model assumptions", "Phase 3 → paper", "☐"],
    ["9", "Implementation and methodology: design, baselines, workloads, environment, protocol, metrics, repetitions", "Phases 4–5 → paper", "☐"],
    ["10", "Results: tables/figures for runtime, memory, operation counts", "Phase 5 → paper", "☐"],
    ["11", "Discussion: evidence vs theory; uncertainty; threats to validity; limitations", "Paper", "☐"],
    ["12", "Conclusion and future work answering the RQ", "Paper", "☐"],
    ["13", "References and appendices: citations, code details, tests, extra proofs/results", "Paper", "☐"],
    ["p. 3", "Distinguish theorems, assumptions, measurements and interpretation; enough detail to reproduce", "All documents", "◐ adopted as practice"],
])
section("D. Step 3: Python implementation and evaluation (p. 4)", [
    ["p. 4", "Python 3.11+; standard-library baselines; document external libraries", "Phase 4", "☐"],
    ["p. 4", "Modular, readable, version-controlled; separate algorithms, generation, measurement, plotting", "Phase 4 package layout", "☐"],
    ["p. 4", "Implement method and baselines; state whether code is own, adapted or library", "Phase 4 provenance headers", "☐"],
    ["p. 4", "Correctness: assertions, unit tests, edge cases, small-instance oracles", "pytest + `sorted()` oracle", "☐"],
    ["p. 4", "Expose parameters; record seeds, sizes, distributions, configuration", "Config + CSV metadata", "☐"],
    ["p. 4", "Measure runtime, memory, operation counts; repeated trials; medians and dispersion", "Phase 5", "☐"],
    ["p. 4", "Record machine, OS, Python/package versions, code revision, warm-up, repetitions, procedure", "Reproducibility record", "◐ machine recorded"],
    ["p. 4", "Relate theoretical complexity to observations, acknowledging interpreter/hardware effects", "Paper §11", "☐"],
    ["p. 4", "Plots/tables with labelled axes, units, legends; reproducible generation", "Plot scripts", "☐"],
    ["ED 1", "Define hypothesis or comparison before running experiments", "Proposal §4 (pre-registered)", "✔"],
    ["ED 2", "Typical, boundary and adversarial workload families", "Five distributions + edge-case tests", "◐ designed"],
    ["ED 3", "Fair baselines, identical inputs; verify outputs before comparing", "Same seeded input copy per algorithm; oracle check", "◐ designed"],
    ["ED 4", "Vary size and parameters; repeated trials; report variation, not best run", "Size ladder; ≥20 trials; median/IQR", "◐ designed"],
    ["ED 5", "Keep raw results and scripts; no unjustified discarding", "05 raw CSV retained", "☐"],
    ["ED 6", "Document threats to validity and limits of generalisation", "Proposal §8; paper §11", "◐"],
    ["p. 4", "Submit .py project or notebook, pytest tests, README, requirements.txt, reproducibility record", "04 + 09", "☐"],
])
section("E. Research integrity (p. 4)", [
    ["p. 4", "Cite algorithms, code, datasets and ideas; identify adaptations", "All phases", "◐ ongoing"],
    ["p. 4", "No fabrication, alteration or selective reporting; preserve output", "Phase 5 raw data policy", "◐ policy set"],
    ["p. 4", "Benchmark win ≠ proof, novelty or universal superiority; state conditions", "Proposal §4; paper", "✔ in proposal"],
])
section("F. Step 4: Presentation (p. 5)", [
    ["p. 5", "About 12–15 slides for a 15-minute talk, then questions and defence", "07 (Phase 7)", "☐"],
    ["1–14", "Title; problem and RQ; objectives; related work; model and algorithms; correctness; complexity; implementation and tests; experimental design; results; interpretation; limitations and integrity; conclusion; references", "Slide outline in Phase 7", "☐"],
    ["p. 5", "Readable diagrams, pseudocode, labelled plots; no full source-code slides", "Phase 7", "☐"],
    ["p. 5", "Be ready to explain correctness, bounds, experimental control and changed assumptions", "08 defence guide", "☐"],
])
section("G. Step 5: Submission (p. 5)", [
    ["p. 5", "Term paper in Word and PDF", "06 → 09", "☐"],
    ["p. 5", "Python source or notebook plus tests", "04 → 09", "☐"],
    ["p. 5", "README and requirements.txt", "04 → 09", "☐"],
    ["p. 5", "PowerPoint slides", "07 → 09", "☐"],
    ["p. 5", "Reproducibility record, generated results/figures, workload-generation details", "05 → 09", "☐"],
    ["p. 5", "Version-controlled repository or exported project folder, if required", "Git repo (Phase 4 onward)", "☐"],
    ["p. 5", "ZIP named CICS723_StudentID_ShortTopic.zip (e.g. CICS723_<ID>_MergeQuickSort.zip)", "09", "☐ needs student ID"],
    ["p. 5", "Deadline, schedule and weighting as announced by lecturer", "Student to confirm", "☐"],
])
section("H. Final submission checklist (p. 7)", [
    ["p. 7", "Research question precise and answered in the conclusion", "Phase 9 audit", "☐"],
    ["p. 7", "Model, assumptions, correctness reasoning and complexity claims explicit", "Phase 9 audit", "☐"],
    ["p. 7", "Code tested; experimental outputs agree with the paper", "Phase 9 audit", "☐"],
    ["p. 7", "Baselines and workloads fair, documented, relevant", "Phase 9 audit", "☐"],
    ["p. 7", "Repeated measurements, uncertainty and threats to validity reported", "Phase 9 audit", "☐"],
    ["p. 7", "Results interpreted within measured scope; no unsupported claims", "Phase 9 audit", "☐"],
    ["p. 7", "Sources, code, datasets and adaptations credited", "Phase 9 audit", "☐"],
    ["p. 7", "README, tests, dependencies, reproducibility details included", "Phase 9 audit", "☐"],
    ["p. 7", "Slides fit the time and support individual defence", "Phase 9 audit", "☐"],
    ["p. 7", "Paper, code and slides all in the package", "Phase 9 audit", "☐"],
])
doc.save(f"{ROOT}\\CICS723_Assignment_Requirements_Checklist.docx")
print("saved plan and checklist")
