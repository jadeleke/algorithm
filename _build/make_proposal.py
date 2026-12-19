import sys
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docgen import new_document, para, bullet, hanging, table, add_runs, NAVY
from refs import REFERENCES

OUT = sys.argv[1]
S = 10  # body size
doc = new_document(body_size=S, margins_cm=1.9, header_text="CICS 723 Research Proposal (draft v1.0)")

# ---------- Title block ----------
p = para(doc, "Ghana Communication Technology University  |  CICS 723: Advanced Data Structures and Algorithms (PhD)", size=9, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
p = para(doc, "**Research Proposal for Lecturer Approval**", size=13, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "Student: Adeleke Joseph   |   Student ID: 2627600012   |   Date: 5 December 2026   |   Version 1.0", size=8.5, align="center", after=6)

J = "justify"

# ---------- 1 ----------
doc.add_heading("1. Working title and course topic", level=1)
para(doc, "**Working title:** *A Comparative Analysis of Merge Sort and Quick Sort Algorithms: Theoretical Complexity and Empirical Performance Evaluation Using Python.*", align=J)
para(doc, "**Course topic:** Week 1, Analysis and experiments (comparing sorting methods across input families and relating operation counts and asymptotic growth to measured runtime), drawing on Week 7 (randomised methods) for the randomised-pivot variant.", align=J)

# ---------- 2 ----------
doc.add_heading("2. Problem definition", level=1)
para(doc, "The study addresses the comparison-sorting problem (Cormen et al., 2009, §2.1, §8.1).", align=J, after=2)
bullet(doc, "**Input:** a Python list *A* = ⟨*a*_{1}, …, *a*_{n}⟩ of *n* ≥ 0 integer keys from a totally ordered set; repeated keys are permitted.")
bullet(doc, "**Output:** a permutation *A*′ of *A* such that *a*′_{1} ≤ *a*′_{2} ≤ … ≤ *a*′_{n}.")
bullet(doc, "**Constraints:** order information is obtained only through pairwise key comparisons (comparison model); execution is sequential, in main memory and in CPython; both Quick Sort variants sort in place, whereas Merge Sort may use Θ(*n*) auxiliary storage; no run may depend on raising CPython’s recursion limit.")
bullet(doc, "**Correctness (success) condition:** for every generated input, the output must equal the result of Python’s built-in `sorted()`, used as an independent oracle (this also establishes the permutation property). A mismatch invalidates the measurements for that run. Stability is recorded as a property, not used as a success criterion.")

# ---------- 3 ----------
doc.add_heading("3. Research question and measurable objectives", level=1)
para(doc, "**Research question.** How do input size and input distribution affect the execution time, peak memory consumption and number of key comparisons of top-down Merge Sort, deterministic Quick Sort and randomised-pivot Quick Sort implemented in Python, and how closely do the observed measurements follow the growth rates predicted by their worst-case and expected-case analyses?", align=J)
bullet(doc, "**O1 Correctness:** implement the three algorithms and verify them against `sorted()` on 100% of experimental inputs and on a pytest suite of edge cases (empty, single-element, two-element, all-equal, negative and pre-sorted lists). Target: zero failures.")
bullet(doc, "**O2 Measurement:** for five input distributions and a geometric ladder of sizes, record median execution time with interquartile range (IQR), peak traced memory and exact comparison counts over at least 20 independent trials per configuration.")
bullet(doc, "**O3 Theory–evidence alignment:** quantify agreement between measurements and theory using (a) the ratio of observed to predicted comparison counts and (b) the empirical growth exponent from log–log regression of median time on *n*, explaining where and why they diverge.")

# ---------- 4 ----------
doc.add_heading("4. Expected contribution and claims to be examined", level=1)
para(doc, "No new algorithm is proposed. The project is a **reproducible comparative evaluation** and partial replication of classical analytical results (Cormen et al., 2009; Hoare, 1962; Knuth, 1998; Sedgewick, 1978) in a modern interpreted environment. Its contribution is (i) a tested, instrumented and seeded Python artefact; (ii) evidence on whether exact comparison-count predictions hold in implementation; and (iii) an assessment of how far CPython’s constant factors and memory allocation alter the ranking suggested by asymptotic analysis. Three claims will be examined:", align=J, after=2)
bullet(doc, "**C1.** Quick Sort is “often the best practical choice for sorting” because of small constant factors (Cormen et al., 2009, p. 170). Does this hold in CPython?")
bullet(doc, "**C2.** Randomised pivot selection makes expected performance independent of input order for distinct keys (Cormen et al., 2009, §7.3–7.4).")
bullet(doc, "**C3.** Merge Sort’s Θ(*n* lg *n*) behaviour is insensitive to input distribution, at the cost of Θ(*n*) auxiliary memory.")
para(doc, "**Evidence for or against (fixed before data collection).** A comparison-count prediction is supported if the median observed-to-predicted ratio lies within ±3% for every relevant configuration with *n* ≥ 2^{12}, and contradicted by systematic deviation beyond this. Θ(*n* lg *n*) and Θ(*n*^{2}) growth are supported by log–log time slopes close to 1.0–1.2 and 2.0 respectively. C1 is supported only if Quick Sort’s median time is lower, with non-overlapping IQRs, at every tested size; otherwise the result is reported as inconclusive or contrary. A faster measurement will not be treated as evidence of a better or more general algorithm, and timings will be interpreted only within the stated environment.", align=J)

# ---------- 5 ----------
doc.add_heading("5. Algorithms, baselines and theoretical guarantees", level=1)
table(doc,
      ["Algorithm (source)", "Time: best / expected / worst", "Key comparison result", "Auxiliary space", "Stable"],
      [
          ["**Merge Sort** (CLRS §2.3): top-down; MERGE without sentinels so every key comparison is counted",
           "Θ(*n* lg *n*) in all cases", "For *n* = 2^{k}: between (*n*/2) lg *n* and *n* lg *n* − *n* + 1", "Θ(*n*) array; Θ(lg *n*) stack", "Yes"],
          ["**Deterministic Quick Sort** (CLRS §7.1): Lomuto PARTITION, pivot = last element",
           "Θ(*n* lg *n*) best and average over random permutations; Θ(*n*^{2}) worst (sorted, reverse-sorted, all-equal)",
           "*n*(*n* − 1)/2 on sorted and reverse-sorted input", "In place; O(lg *n*) stack via smaller-side recursion (CLRS Problem 7-4)", "No"],
          ["**Randomised Quick Sort** (CLRS §7.3): pivot chosen uniformly from *A*[*p*..*r*]",
           "Expected Θ(*n* lg *n*) for any input order with distinct keys; Θ(*n*^{2}) worst case with low probability",
           "Expected 2(*n* + 1)*H*_{n} − 4*n*, asymptotically ≈ 1.39 *n* lg *n* (distinct keys)", "In place; O(lg *n*) stack", "No"],
          ["**Python** `sorted()` (Timsort, C implementation)", "Correctness oracle and external reference only; not a like-for-like competitor", "Not instrumented", "Not analysed", "Yes"],
      ],
      widths_cm=[4.6, 4.3, 3.9, 3.2, 1.2], size=8.5)
para(doc, "Context: any comparison sort needs Ω(*n* lg *n*) comparisons in the worst case (Cormen et al., 2009, Theorem 8.1). Because Lomuto partitioning places all keys equal to the pivot on one side, both Quick Sort variants are expected to degrade towards Θ(*n*^{2}) on duplicate-heavy input (Cormen et al., 2009, Problem 7-2); this is tested explicitly rather than engineered away. A three-way-partition variant would be added only as a separately labelled extension with lecturer approval.", align=J)

# ---------- 6 ----------
doc.add_heading("6. Proofs and complexity analysis to be provided", level=1)
bullet(doc, "**Correctness:** loop invariants (initialisation, maintenance, termination) for MERGE and PARTITION; induction on *n* for MERGE-SORT and QUICKSORT; argument that random pivot choice and smaller-side recursion preserve correctness.")
bullet(doc, "**Time:** recurrence *T*(*n*) = 2*T*(*n*/2) + Θ(*n*) solved by recursion tree and master theorem (case 2); exact best- and worst-case comparison recurrences for Merge Sort (*n* = 2^{k}); Quick Sort worst case *T*(*n*) = *T*(*n* − 1) + Θ(*n*) = Θ(*n*^{2}), with exactly *n*(*n* − 1)/2 comparisons on sorted input; expected comparisons of randomised Quick Sort via indicator random variables, E[*X*] = Σ_{i=1}^{n−1} Σ_{j=i+1}^{n} 2/(*j* − *i* + 1) (Cormen et al., 2009, p. 184), evaluated in closed form as 2(*n* + 1)*H*_{n} − 4*n*.")
bullet(doc, "**Space and duplicates:** auxiliary storage and recursion depth of each algorithm; why `tracemalloc` captures heap allocations but not interpreter stack frames; why Lomuto partitioning yields *n*(*n* − 1)/2 comparisons on all-equal input.")
para(doc, "Established theorems will be cited, the student’s own derivations marked as such, and empirical observations kept separate from both.", align=J)

# ---------- 7 ----------
doc.add_heading("7. Workloads, metrics and experimental protocol", level=1)
para(doc, "**Workloads** (integer keys from seeded `random.Random` instances; every seed recorded): (a) **random**, a uniformly random permutation of 0..*n* − 1 (distinct keys, matching the CLRS assumption); (b) **sorted** ascending; (c) **reverse-sorted**; (d) **nearly sorted**, a sorted list after ⌈0.01*n*⌉ random transpositions; (e) **duplicate-heavy**, *n* keys drawn uniformly from {0, …, 9}.", align=J)
para(doc, "**Sizes:** *n* ∈ {2^{8}, 2^{9}, …, 2^{16}} (256 to 65,536), extended to 2^{18} for Θ(*n* lg *n*) configurations if the pilot shows this is feasible. Quadratic configurations are bounded by a pre-declared per-run time cap set in the pilot; capped configurations are reported, never silently omitted.", align=J)
para(doc, "**Metrics:** (1) execution time via `time.perf_counter_ns()` on uninstrumented code; (2) peak traced memory via `tracemalloc`, in separate runs; (3) exact key comparisons from an instrumented copy of each algorithm, in separate runs, so that instrumentation never contaminates timing; (4) correctness against `sorted()` for every run; (5) maximum recursion depth (diagnostic).", align=J)
para(doc, "**Protocol:** hypotheses fixed before data collection; a pilot study to set sizes, caps and repetitions; for each (algorithm, distribution, *n*) configuration, at least 20 independent inputs, one untimed warm-up, a fresh copy of the input per run, garbage collection disabled during timing and algorithm order randomised; medians, IQRs and bootstrap 95% confidence intervals reported; all raw CSV files retained. **Environment:** AMD Ryzen 7 4800H laptop, Windows 11 Home, CPython 3.15.1 in a virtual environment (meeting the guide’s Python 3.11+ requirement), mains power, background applications closed; full details logged in a reproducibility record.", align=J)

# ---------- 8 ----------
doc.add_heading("8. Tools, risks, assumptions and anticipated limitations", level=1)
para(doc, "**Tools:** Python 3.15, pytest, `time`/`timeit`, `tracemalloc`, `cProfile` (diagnostics only), `statistics`, NumPy, pandas, Matplotlib and Git; Microsoft Word for documents.", align=J)
table(doc, ["Risk", "Mitigation"], [
    ["RecursionError: deterministic Quick Sort on sorted input recurses to depth ≈ *n*", "Recurse on the smaller partition and loop over the larger (CLRS Problem 7-4), bounding depth by ⌊lg *n*⌋ + 1; no reliance on `sys.setrecursionlimit`"],
    ["Quadratic configurations too slow to run", "Pilot-based size ladder and pre-declared time cap; capped configurations reported"],
    ["Timing noise (frequency scaling, background load, garbage collection)", "Repeated trials, medians and IQR, GC disabled while timing, randomised run order, environment record"],
    ["Instrumentation overhead distorts results", "Separate timing, memory and comparison-count runs"],
    ["Misinterpreting memory figures", "Treat `tracemalloc` peaks as Python-heap allocation and compare with theoretical auxiliary space, not process memory"],
], widths_cm=[6.2, 11.0], size=8.5)
para(doc, "**Assumptions:** keys are Python integers held in memory; the Mersenne Twister generator in `random` is adequate for workload generation and pivot selection (not for security); deterministic Quick Sort follows CLRS exactly, without median-of-three, insertion-sort cut-off or introsort; a single machine suffices for a within-environment comparison.", align=J)
para(doc, "**Anticipated limitations:** absolute times are dominated by interpreter overhead and do not transfer to compiled languages; inputs are synthetic; results come from one platform; `tracemalloc` omits stack frames; engineered variants (Bentley & McIlroy, 1993; Musser, 1997) and adversarial inputs (McIlroy, 1999) are discussed but not evaluated.", align=J)

# ---------- References ----------
doc.add_heading("Initial bibliography (APA 7th edition)", level=1)
for ref in REFERENCES:
    hanging(doc, ref, size=8.5)
para(doc, "DOIs checked against Crossref and URLs checked on 5 December 2026. Full verification and expansion follow in Phase 2.", size=8, italic=True)

doc.core_properties.title = "CICS 723 Research Proposal: Merge Sort and Quick Sort"
doc.core_properties.author = "Adeleke Joseph"
doc.save(OUT)
print("saved", OUT)
