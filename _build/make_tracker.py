import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from litdata import SOURCES

OUT = sys.argv[1]
NAVY = "1F3864"; ZEBRA = "EEF2F8"
thin = Side(style="thin", color="C9D1E0")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
wb = Workbook()


def sheet(title, header, rows, widths, status_col=None, statuses=None, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = title
    ws.append(header)
    for r in rows:
        ws.append(list(r))
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(vertical="center", wrap_text=True); c.border = BORDER
    for i, row in enumerate(ws.iter_rows(min_row=2), start=0):
        for c in row:
            c.alignment = Alignment(vertical="top", wrap_text=True); c.border = BORDER
            if i % 2 == 1:
                c.fill = PatternFill("solid", fgColor=ZEBRA)
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    if status_col and statuses:
        dv = DataValidation(type="list", formula1='"' + ",".join(statuses) + '"', allow_blank=True)
        ws.add_data_validation(dv); dv.add(f"{status_col}2:{status_col}500")
    return ws


D = "2026-12-05"
ST = ["Done", "In progress", "Not started", "Blocked", "Awaiting student", "Awaiting lecturer"]

# ---------------- Overview ----------------
ws = sheet("Overview", ["Field", "Value"], [
    ["Project", "A Comparative Analysis of Merge Sort and Quick Sort Algorithms: Theoretical Complexity and Empirical Performance Evaluation Using Python"],
    ["Course", "CICS 723 Advanced Data Structures and Algorithms (PhD), GCTU"],
    ["Governing document", "CICS723_Term_Paper_Python_Project_and_Presentation_Guide.pdf (7 pages)"],
    ["Core text", "Cormen, Leiserson, Rivest & Stein (2009), Introduction to Algorithms, 3rd ed. (PDF page = printed page + 21)"],
    ["Current phase", "Phases 1–9 complete as drafts (5 Dec 2026). Student instructed Claude to continue through all phases without pausing. Name and ID filled in; awaiting student review, programme/lecturer/date placeholders and check of the draft AI-use statement."],
    ["Student name / ID", "Adeleke Joseph / 2627600012"],
    ["Submission deadline", "[to be announced]"],
    ["Last updated", D],
], [26, 110], first=True)

# ---------------- Tasks ----------------
tasks = [
    ["P1-01", 1, "Read assignment guide (all 7 pages) and extract requirements", "Done", D, "Requirements captured in checklist"],
    ["P1-02", 1, "Locate and read relevant CLRS sections (§2.1–2.3, Ch 3, §4.5, §5.3, Ch 7, §8.1)", "Done", D, "Page map recorded in References sheet"],
    ["P1-03", 1, "Assess topic suitability", "Done", D, "Execution plan §1: suitable with framing conditions"],
    ["P1-04", 1, "Create nine-folder project structure", "Done", D, "01_… to 09_… created"],
    ["P1-05", 1, "Write execution plan", "Done", D, "CICS723_Project_Execution_Plan.docx/.pdf"],
    ["P1-06", 1, "Verify initial bibliography (Crossref DOIs, URL checks)", "Done", D, "10 entries; Knuth details to be confirmed against a copy in Phase 2"],
    ["P1-07", 1, "Numerically sanity-check theoretical formulas quoted in proposal", "Done", D, "2(n+1)H_n−4n identity, merge-sort best case, Lomuto n(n−1)/2 confirmed by script"],
    ["P1-08", 1, "Draft research proposal (Word + PDF, 3 pages)", "Done", D, "01_Research_Proposal"],
    ["P1-09", 1, "Build project tracker and requirements checklist", "Done", D, "This workbook + checklist .docx/.pdf"],
    ["P1-10", 1, "Insert student name and ID in proposal (lecturer name field removed at student's request)", "Done", D, "Filled 5 Dec 2026"],
    ["P1-11", 1, "Student review of proposal", "Awaiting student", "", ""],
    ["P1-12", 1, "Obtain lecturer approval of proposal", "Done", D, "Student authorised Phase 2 on 5 Dec 2026 after the approval request; file written approval if available"],
    ["P2-01", 2, "Systematic search for primary and peer-reviewed sources", "Done", D, "Crossref + Semantic Scholar; CLRS chapter notes as seed"],
    ["P2-02", 2, "Verify every reference (authors, year, venue, pages, DOI, editors)", "Done", D, "33 sources; Crossref/DataCite/Open Library; log in 02_Literature_Review"],
    ["P2-03", 2, "Literature review matrix (.xlsx) and scholarly review (.docx/.pdf)", "Done", D, "About 3,500-word review incl. CLRS section map"],
    ["P2-04", 2, "Confirm Knuth (1998) section numbers against a physical copy", "Awaiting student", "", "Only residual verification caveat"],
    ["P2-05", 2, "Student review of literature review", "Awaiting student", "", ""],
    ["P3-01", 3, "Pseudocode, loop-invariant proofs, recurrences, expected-comparison derivation, worked examples, diagrams", "Done", D, "03_Theoretical_Analysis (8 pages, 4 figures generated by project code); predictions M1–C1 registered"],
    ["P4-01", 4, "Create venv on Python 3.15.1; Git init; package skeleton", "Done", D, "Git commits use placeholder identity 'CICS723 Student' (DEC-21)"],
    ["P4-02", 4, "Implement algorithms, counters, generators, timing, memory, plotting; pytest; README; requirements.txt", "Done", D, "156 tests pass; analyse_results.py produces summaries and figures"],
    ["P5-01", 5, "Pilot study (sizes, caps, repetitions)", "Done", D, "3 trials; all runs correct; cap rule validated; results kept in 04_Python_Project/results/pilot"],
    ["P5-02", 5, "Full experiments; CSV; statistics; figures; environment record", "Done", D, "20 trials (time, comparisons), 5 (memory); 05_Experimental_Results"],
    ["P6-01", 6, "Term paper 5,000–6,000 words (Word + PDF)", "Done", D, "06_Term_Paper; numbers generated from analysis files"],
    ["P6-02", 6, "Insert programme, lecturer and date; check DRAFT AI-use statement (name and ID filled 5 Dec 2026)", "Awaiting student", "", "Bracketed placeholders"],
    ["P7-01", 7, "12–15 slide PowerPoint with speaker notes", "Done", D, "15 slides, notes on every slide; PDF copy"],
    ["P7-02", 7, "Rehearse to 15 minutes", "Awaiting student", "", "Notes carry timing cues"],
    ["P8-01", 8, "Oral defence study guide with ≥30 Q&A", "Done", D, "08_Oral_Defence"],    ["P9-01", 9, "Final QA audit, checklist and ZIP package", "Done", D, "09_Final_Submission"],
    ["P9-02", 9, "ZIP renamed with student ID 2627600012; confirm submission format with lecturer", "Awaiting student", "", "CICS723_2627600012_MergeQuickSort.zip"],
]
sheet("Tasks", ["ID", "Phase", "Task", "Status", "Completed", "Notes"], tasks, [8, 7, 70, 17, 12, 55], "D", ST)

# ---------------- Decisions ----------------
dec = [
    ["DEC-01", D, "Frame as reproducible comparative evaluation and partial replication, not a new algorithm", "Guide p. 1 permits replication/comparison; student brief requires it", "Student brief; guide"],
    ["DEC-02", D, "Deterministic Quick Sort = CLRS QUICKSORT with Lomuto PARTITION, last-element pivot", "Makes measurements checkable against textbook analysis (exact n(n−1)/2 on sorted input)", "Claude (proposed); student to confirm"],
    ["DEC-03", D, "Randomised Quick Sort = CLRS RANDOMIZED-QUICKSORT (uniform random pivot, Lomuto)", "Textbook-faithful; isolates effect of randomisation", "Claude (proposed)"],
    ["DEC-04", D, "Merge Sort = CLRS top-down MERGE-SORT with non-sentinel MERGE", "Sentinels (∞) would add uncounted/artificial comparisons; non-sentinel version counts only key comparisons", "Claude (proposed)"],
    ["DEC-05", D, "Handle recursion via smaller-side recursion + loop (CLRS Problem 7-4); never raise recursion limit", "Prevents RecursionError on sorted input without altering comparisons; O(lg n) stack", "Claude (proposed)"],
    ["DEC-06", D, "Primary machine-independent metric: exact key-comparison count", "Allows exact theory–measurement check independent of hardware", "Claude (proposed)"],
    ["DEC-07", D, "Time, memory and comparison counts measured in separate runs", "Avoids instrumentation contaminating timing (student brief requirement)", "Student brief"],
    ["DEC-08", D, "Python sorted() used only as oracle and external reference", "C-implemented Timsort is not a like-for-like competitor", "Student brief + Claude"],
    ["DEC-09", D, "Five distributions: random permutation, sorted, reverse, nearly sorted (⌈0.01n⌉ swaps), duplicate-heavy (keys 0–9)", "Required by brief; parameters chosen to expose best/worst/duplicate behaviour", "Claude (parameters proposed)"],
    ["DEC-10", D, "Size ladder 2^8–2^16 (extend to 2^18 for n lg n cases if pilot allows); per-run time cap for quadratic cases", "Feasible on laptop; caps reported, not hidden", "Claude (proposed); pilot to finalise"],
    ["DEC-11", D, "≥20 independent trials per configuration; report median, IQR, bootstrap 95% CI", "Guide p. 4: repeated trials, medians and dispersion", "Claude (proposed)"],
    ["DEC-12", D, "Evidence thresholds pre-registered: ±3% comparison ratio for n ≥ 2^12; log–log slopes ≈1.0–1.2 vs ≈2.0; C1 needs non-overlapping IQRs", "Guide p. 3: state what counts as evidence for/against", "Claude (proposed); student/lecturer may adjust"],
    ["DEC-13", D, "Three-way partitioning NOT in core scope; optional labelled extension only with lecturer approval", "Keeps project manageable; duplicate degradation is itself a finding", "Claude (proposed)"],
    ["DEC-14", D, "Use CPython 3.15.1 in a virtual environment", "Default python 3.9.13 does not meet guide's 3.11+ requirement", "Claude (proposed)"],
    ["DEC-15", D, "APA 7th, formal British English", "Student brief", "Student brief"],
    ["DEC-17", D, "Inclusion: peer-reviewed papers, canonical monographs/textbooks, official documentation (implementation facts only); exclude popular/unrefereed sources", "Rubric: primary sources; integrity", "Claude"],
    ["DEC-18", D, "Retain power-of-two size ladder", "Flajolet & Golin (1994): Merge Sort counts fluctuate periodically for non-powers of two; powers of two allow exact closed-form checks", "Claude (literature-based)"],
    ["DEC-19", D, "Median-of-three, three-way partitioning, introsort, multi-pivot and adversarial inputs excluded and reported as limitations/future work", "Keeps textbook predictions exact; omissions justified by literature", "Claude"],
    ["DEC-20", D, "Full-run cap kept at 4.0 s (pilot value) instead of the provisional 2.0 s", "Keeps six sizes (2^8–2^13) for quadratic slope estimation; fixed before the full run", "Claude (pilot-based)"],
    ["DEC-21", D, "Git commits authored as placeholder 'CICS723 Student <student@localhost>'", "No git identity configured; student's personal details not used without consent", "Claude"],
    ["DEC-22", D, "Memory measured on 5 inputs per configuration instead of 20 (protocol deviation)", "tracemalloc is slow; pilot showed near-zero variation in peak memory", "Claude (pilot-based); reported in paper §9.6"],
    ["DEC-23", D, "Paper, slides and defence guide generated from analysis files by scripts in _build (no hand-typed results)", "Prevents transcription errors; supports integrity requirement", "Claude"],
    ["DEC-24", D, "Phases 3–9 executed without intermediate review pauses", "Student instruction: 'continue with all the phases without asking me'", "Student"],
    ["DEC-16", D, "Project-management files kept in the project root (not one of the nine folders)", "Nine folders reserved for phase deliverables as specified by student", "Claude"],
]
sheet("Decisions", ["ID", "Date", "Decision", "Rationale", "Source / owner"], dec, [8, 11, 60, 60, 28])

# ---------------- Assumptions ----------------
asm = [
    ["A-01", "Keys are Python integers held in main memory", "Scope/model", "Proposal §8", "Open"],
    ["A-02", "Mersenne Twister (random module) adequate for workload generation and pivot choice", "Method", "Proposal §8", "Open"],
    ["A-03", "No hybrid optimisations (median-of-3, insertion cut-off, introsort, 3-way partition) in core algorithms", "Scope", "DEC-02/13", "Open"],
    ["A-04", "A single machine (Ryzen 7 4800H, Windows 11 Home) is adequate for a within-environment comparison", "Generalisability", "Proposal §7–8", "Open"],
    ["A-05", "Course topic fits Week 1 (Analysis and experiments) with a Week 7 element", "Course alignment", "Guide p. 2", "Open: lecturer to confirm"],
    ["A-06", "The proposal page limit (2–3 pages) includes the initial bibliography", "Format", "Student brief", "Open"],
    ["A-07", "Deadline and assessment weighting follow the guide's suggested rubric until the lecturer announces otherwise", "Planning", "Guide p. 5–6", "Open"],
    ["A-08", "GCTU permits AI-assisted work with disclosure; student to confirm policy", "Integrity", "Student brief", "Open: student to confirm"],
    ["A-09", "Merge Sort comparison bounds stated for n = 2^k; general-n behaviour to be derived/measured in Phase 3", "Theory", "Proposal §5", "Closed: general-n recurrences derived and tested (Phase 3)"],
    ["A-10", "Lecturer approval of the proposal is taken as given because the student authorised continuation", "Process", "Student instruction", "Open: student to confirm"],
    ["A-11", "Title page fields (name, ID, programme, lecturer, date) left as bracketed placeholders", "Format", "Paper, slides, guide", "Open: student to fill"],
]
sheet("Assumptions", ["ID", "Assumption", "Type", "Where stated", "Status"], asm, [8, 80, 18, 18, 26])

# ---------------- References ----------------
sheet("References", ["Short cite", "Title", "Type", "DOI / identifier", "Verification (5 Dec 2026)", "Role in project"],
      [(s[0], s[1].replace("*", ""), s[2], s[10], s[11] + " (5 Dec 2026)", s[7]) for s in SOURCES] + [
          ("CLRS page map", "§2.1 p.16–; §2.3 pp. 29–37 (MERGE invariant, recurrence); Ch 3 p. 43–; §4.5 pp. 93–96 (master method); §5.3 p. 122–; Ch 7 pp. 170–190 (PARTITION p. 171, §7.3 p. 179, §7.4.2 pp. 181–184, Problems 7-1 to 7-4 pp. 185–188, notes p. 190); §8.1 pp. 191–194 (Theorem 8.1)", "Section map", "PDF page = printed + 21", "Checked in supplied PDF", "Navigation for Phases 2–3"),
      ], [24, 50, 18, 40, 45, 40])

# ---------------- Deliverables ----------------
dl = [
    ["Research proposal (Word)", 1, r"01_Research_Proposal\CICS723_Research_Proposal_MergeSort_QuickSort.docx", "Done (draft v1.0)"],
    ["Research proposal (PDF)", 1, r"01_Research_Proposal\CICS723_Research_Proposal_MergeSort_QuickSort.pdf", "Done (draft v1.0)"],
    ["Execution plan + topic assessment (Word/PDF)", 1, r"CICS723_Project_Execution_Plan.docx / .pdf", "Done"],
    ["Requirements checklist (Word/PDF)", 1, r"CICS723_Assignment_Requirements_Checklist.docx / .pdf", "Done"],
    ["Project tracker", 1, r"CICS723_Project_Tracker.xlsx", "Done (living document)"],
    ["Literature review (Word + PDF)", 2, r"02_Literature_Review\CICS723_Literature_Review.docx / .pdf", "Done (draft v1.0)"],
    ["Literature review matrix", 2, r"02_Literature_Review\CICS723_Literature_Review_Matrix.xlsx", "Done"],
    ["Reference verification log", 2, r"02_Literature_Review\Reference_Verification_Log.csv", "Done"],
    ["Theoretical analysis", 3, r"03_Theoretical_Analysis\\", "Done"],
    ["Python project (code, tests, README, requirements)", 4, r"04_Python_Project\\", "Done (draft v1.0)"],
    ["Raw/summary CSV, figures, reproducibility record", 5, r"05_Experimental_Results\\", "Done (draft v1.0)"],
    ["Term paper (Word + PDF)", 6, r"06_Term_Paper\\", "Done (draft v1.0)"],
    ["PowerPoint slides", 7, r"07_PowerPoint_Presentation\\", "Done (draft v1.0)"],
    ["Oral defence guide", 8, r"08_Oral_Defence\\", "Done (draft v1.0)"],
    ["Final ZIP CICS723_StudentID_ShortTopic.zip", 9, r"09_Final_Submission\\", "Done (draft v1.0)"],
]
sheet("Deliverables", ["Deliverable", "Phase", "Location (relative to project root)", "Status"], dl, [45, 7, 75, 22])

# ---------------- Risks ----------------
rk = [
    ["R-01", "RecursionError for deterministic Quick Sort on sorted input", "High", "Smaller-side recursion (CLRS Problem 7-4)", "Closed: 20,000-key test passes"],
    ["R-02", "Quadratic configurations infeasible at large n", "High", "Pilot-based caps; report capped cells", "Closed: caps.csv reported"],
    ["R-03", "Timing noise on laptop", "Medium", "Repetitions, medians/IQR, GC off, randomised order, mains power", "Open"],
    ["R-04", "Instrumentation overhead", "Medium", "Separate timing/memory/counting runs", "Closed"],
    ["R-05", "tracemalloc misinterpreted", "Medium", "Interpret as Python heap peak; compare to theory", "Open"],
    ["R-06", "Limited novelty of classical topic", "Medium", "Frame as replication + theory–evidence alignment + validity analysis", "Open"],
    ["R-07", "Unverifiable or fabricated references", "High", "Crossref/URL verification of every entry; flag anything unverified", "Closed except Knuth section numbers"],
    ["R-08", "Lecturer requests changes to scope", "Medium", "Proposal v1.0 is editable; decisions log supports quick revision", "Open"],
]
sheet("Risks", ["ID", "Risk", "Severity", "Mitigation", "Status"], rk, [8, 55, 11, 65, 12])

# ---------------- Environment ----------------
env = [
    ["Machine", "Laptop (hostname not recorded for privacy)"],
    ["CPU", "AMD Ryzen 7 4800H with Radeon Graphics"],
    ["RAM (visible to OS)", "≈39.4 GB"],
    ["OS", "Microsoft Windows 11 Home"],
    ["Python available", "3.15.1 (py -3.15), 3.10.11, 3.9.13 (default `python`)"],
    ["Python for project", "CPython 3.15.1 in 04_Python_Project\\.venv (numpy, pandas, matplotlib, pytest, python-docx, openpyxl, python-pptx, pymupdf)"],
    ["Git", "2.49.0.windows.1"],
    ["Microsoft Word", "16.0 (used for PDF export)"],
    ["Recorded", D],
]
sheet("Environment", ["Item", "Value"], env, [26, 80])

wb.save(OUT)
print("saved", OUT)
