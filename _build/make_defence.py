"""Build the oral-defence study guide (Phase 8). Numbers come from paperdata.Results.

Usage: python make_defence.py <results_run_dir> <output_dir>
"""
import math
import sys
from pathlib import Path

from docgen import new_document, para, bullet, table, NAVY
from paperdata import Results, ALG_SHORT, DIST_SHORT

R = Results(Path(sys.argv[1]))
OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
d, e, cfg, NMAX = R.d, R.env, R.cfg, R.nmax
c1q, c1r = d["C1"]["quick_sort"], d["C1"]["randomized_quick_sort"]
J = "justify"
doc = new_document(body_size=10.5, margins_cm=2.2, header_text="CICS 723 Oral Defence Study Guide")
P = lambda t: para(doc, t, align=J, after=5)
H = lambda t, l=1: doc.add_heading(t, level=l)
B = lambda t: bullet(doc, t)
pct = lambda x: f"{100 * x:.1f}%"
sl = lambda t: f"{t[0]:.2f} (95% CI {t[1]:.2f}–{t[2]:.2f})"
qs_depth = int(R.depth[R.depth.algorithm != "merge_sort"].max_recursion_depth.max())
ms_depth = int(R.depth[R.depth.algorithm == "merge_sort"].max_recursion_depth.max())

p = para(doc, "Ghana Communication Technology University  |  CICS 723: Advanced Data Structures and Algorithms (PhD)", size=9, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
p = para(doc, "**Oral Defence Study Guide**", size=16, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "A Comparative Analysis of Merge Sort and Quick Sort Algorithms: Theoretical Complexity and Empirical Performance Evaluation Using Python", size=10.5, align="center", italic=True, after=2)
para(doc, "Student: Adeleke Joseph   |   Student ID: 2627600012", size=9, align="center", after=8)

P("**How to use this guide.** Read the two-minute summary aloud until you can give it without notes. Then work through the questions: cover the model answer, answer aloud, and compare. The answers are written to be *explained*, not memorised; each one names where the supporting evidence is (paper section, theory document, or file). Every number below is taken from the analysis files of the final experiment. If a lecturer asks about something not covered, the safe structure is: state what the theory says, state what was measured, and state honestly what the study does not show.")

H("1. Two-minute summary")
P(f"I compared Merge Sort, Quick Sort with a last-element pivot, and randomised Quick Sort, all transcribed from Cormen et al. (2009), in two ways: formally and experimentally in Python. Formally, I proved each algorithm correct with loop invariants and induction, and derived exact comparison counts: Merge Sort between (*n*/2) lg *n* and *n* lg *n* − *n* + 1, deterministic Quick Sort exactly *n*(*n* − 1)/2 on ordered input, and randomised Quick Sort 2(*n* + 1)*H*_{{n}} − 4*n* in expectation for distinct keys. From these I registered eight predictions before running the experiment. I then measured time, peak memory and exact comparison counts on five input families from 256 to {NMAX:,} keys, with {cfg['time_trials']} seeded inputs per configuration and separate passes for each measurement. All runs sorted correctly, and every exact prediction matched on every run. Randomised Quick Sort's mean count stayed within {pct(max(1 - d['R1_ratio_lo'], d['R1_ratio_hi'] - 1))} of theory whatever the input order. Both Quick Sorts had lower median times than Merge Sort on random input at every size, {c1q['speed_nmax']:.2f}× for the deterministic variant at the largest, even though they make more comparisons (for the randomised variant my strict criterion of non-overlapping IQRs failed at {len(c1r['overlap_ns'])} sizes), because in CPython Merge Sort's slicing, copying and function calls cost more than comparisons. Merge Sort used about 8 bytes per element of extra memory; Quick Sort about 1 KB. Ordered input made deterministic Quick Sort quadratic, and ten distinct keys made both Quick Sorts quadratic, because Lomuto partitioning puts equal keys on one side. One prediction failed: nearly sorted input did not make deterministic Quick Sort quadratic, and I report that as a failure with a labelled, testable explanation.")

H("2. Key numbers to know")
nmin_ = min(v for v in d["Q1n_c_over_n"]); nmax_ = max(v for v in d["Q1n_c_over_n"])
table(doc, ["Quantity", "Value", "Source"], [
    ["Sizes; trials", f"n = 2^8 … 2^{max(cfg['exponents'])} ({R.nmin}–{NMAX:,}); {cfg['time_trials']} time, {cfg['cmp_trials']} count, {cfg['mem_trials']} memory", "environment.json"],
    ["Runs checked correct", f"{R.corr['time_runs']:,} timing + {R.corr['comparison_runs']:,} counting + {R.corr['memory_runs']:,} memory; 0 incorrect", "correctness_summary.json"],
    ["Exact predictions", f"{d['Q1_exact_match']}/{d['Q1_exact_runs']} matched; {R.exact['mergesort_runs_in_pow2_bounds']}/{R.exact['mergesort_runs_total']} Merge Sort runs in bounds", "exact_checks.json"],
    ["Randomised QS / theory", f"{d['R1_ratio_lo']:.3f}–{d['R1_ratio_hi']:.3f} (n ≥ 4,096, distinct keys)", "summary_comparisons.csv"],
    ["MS / QS time, random, n max", f"{c1q['speed_nmax']:.2f}× (det.), {c1r['speed_nmax']:.2f}× (rand.)", "claim_C1_random_input.csv"],
    ["Time per comparison, n max", f"MS {d['ns_per_cmp']['merge_sort']:.0f} ns; QS {d['ns_per_cmp']['quick_sort']:.0f} ns; RQS {d['ns_per_cmp']['randomized_quick_sort']:.0f} ns", "derived"],
    ["Slopes (time)", f"QS sorted {d['Q1_sorted_slope'][0]:.2f}; QS duplicates {d['D1_slopes']['quick_sort'][0]:.2f}; RQS random {d['R1_slopes']['random'][0]:.2f}", "growth_exponents.csv"],
    ["Nearly sorted, det. QS", f"comparison slope {d['Q1n_cmp_slope'][0]:.2f}; {nmin_:.0f}n–{nmax_:.0f}n comparisons", "summary_comparisons.csv"],
    ["Duplicates", f"min C/n² = {d['D1_min_c_n2']:.3f}; lower-bound violations {d['D1_lb_viol']}/{d['D1_lb_runs']}", "exact_checks.json"],
    ["Memory", f"MS {d['M2_bpe_lo']:.2f} B/element; QS ≤ {d['Q3_max_peak']:,.0f} B; ratio {d['Q3_ratio']:,.0f}× at n max", "summary_memory.csv"],
    ["Recursion depth (n = 4,096)", f"MS {ms_depth}; QS ≤ {qs_depth}; bound ⌊lg n⌋ + 1 = 13", "recursion_depth.csv"],
    ["sorted() vs my Merge Sort", f"{d['py_ratio_nmax']:.1f}× faster (random, n max)", "summary_time.csv"],
], [4.2, 8.3, 4.1], size=8.5)

QA = []
def q(cat, question, answer):
    QA.append((cat, question, answer))

# ---- A. Problem, scope and contribution
q("A", "What exactly is your research question, and why is it worth asking?",
  "How input size and distribution affect time, peak memory, comparisons and correctness of Merge Sort, deterministic Quick Sort and randomised Quick Sort in Python, and how far the results agree with theory. It is worth asking because the textbook ranking (Quick Sort is the practical choice) is a claim about compiled code; in CPython every comparison and list access goes through the interpreter, so whether the asymptotic distinctions and the ranking survive is an empirical question. (Paper §1.)")
q("A", "What is your contribution? Isn't this just a textbook exercise?",
  "It is a careful comparative replication, which the course guide explicitly allows. The contribution is methodological: every measured quantity is tied to a specific theorem or derivation; predictions and decision rules were fixed before the full run; exact comparison counting lets me test closed forms by equality rather than by trend; and the one prediction that failed is reported, with a testable explanation. The full pipeline is reproducible from seeds.")
q("A", "Why these three algorithms and not Timsort, introsort or dual-pivot Quick Sort?",
  "Because they are the textbook algorithms whose theory is exact and well established, so the experiment can test the theory cleanly. Production sorts add engineering (run detection, hybrid fallbacks, insertion sort cut-offs) that would confound the comparison. Python's sorted() (Timsort) is used only as an oracle and reference line. Extending the study to engineered variants is listed as future work.")
q("A", "Why did you choose those five input distributions?",
  "Each exposes a specific theoretical case: random permutations are the average case; sorted and reverse-sorted are the worst case for a last-element pivot and the best case for Merge Sort's comparisons; nearly sorted input is common in practice and tests sensitivity to small disorder; duplicate-heavy input tests the distinct-keys assumption behind the expected-case theorem. The course guide asks for typical, boundary and adversarial workloads.")

# ---- B. Algorithms and correctness
q("B", "State the loop invariant for MERGE and show it is maintained.",
  "At the start of each iteration, A[p..k−1] contains the k−p smallest keys of L ∪ R in sorted order, and L[i], R[j] are the smallest keys not yet copied. Maintenance: if L[i] ≤ R[j], L[i] is no larger than any remaining key in L (L is sorted) or in R (it is ≤ R[j], which is the smallest left in R), so copying it to A[k] extends the sorted prefix with the next-smallest key; incrementing i and k restores the invariant. The other case is symmetric.")
q("B", "State the PARTITION invariant. What happens at termination?",
  "For every index k: if p ≤ k ≤ i then A[k] ≤ x; if i+1 ≤ k ≤ j−1 then A[k] > x; and A[r] = x. At termination j = r, so every element is in one of the two regions; swapping A[i+1] with A[r] puts the pivot at q = i+1 with all ≤ keys on the left and all > keys on the right, so the pivot is in its final sorted position.")
q("B", "How do you prove Quick Sort correct from the PARTITION lemma?",
  "Strong induction on subarray length. Subarrays of length ≤ 1 are sorted. Otherwise PARTITION places the pivot in its final position with smaller-or-equal keys left and larger keys right; both sides are strictly shorter, so by the induction hypothesis they get sorted, and the concatenation is sorted. In my loop form, the recursive call handles the smaller side and the loop treats the larger side as a new, shorter instance.")
q("B", "Is randomised Quick Sort always correct, or only with high probability?",
  "Always. The PARTITION lemma holds for any pivot, so correctness holds for every sequence of random choices — it is a Las Vegas algorithm. Randomisation affects only the running time, whose bound holds in expectation.")
q("B", "Which of your algorithms are stable, and how do you know?",
  "Merge Sort is stable because MERGE takes from L when keys are equal, so equal keys never overtake each other; the test suite checks this on 500 records with repeated keys. Neither Quick Sort is stable: PARTITION's long-range swaps can reverse equal keys, and the tests include a concrete counter-example.")
q("B", "You changed the CLRS Quick Sort. Why, and does it invalidate the theory?",
  "I recurse on the smaller side and loop on the larger (CLRS Problem 7-4). It performs exactly the same PARTITION calls on the same subarrays in a different order, so output and comparison counts are unchanged and the theory applies unchanged. It bounds the stack depth by ⌊lg n⌋ + 1; otherwise sorted input of more than about 1,000 keys would exceed CPython's recursion limit, and raising the limit risks crashing the interpreter.")
q("B", "Why did you remove the sentinels from MERGE?",
  "Sentinel comparisons involve an artificial ∞ key, so they would inflate the comparison count. Without sentinels, every counted comparison is between two genuine keys, and the exact bounds (n/2) lg n and n lg n − n + 1 apply directly.")

# ---- C. Complexity
q("C", "Derive Merge Sort's worst-case comparison count for n = 2^k.",
  "A merge of m elements makes at most m − 1 comparisons. So C(n) = 2C(n/2) + n − 1 with C(1) = 0. At recursion level i there are 2^i merges each costing n/2^i − 1, so the total is Σ_{i=0}^{k−1}(n − 2^i) = kn − (2^k − 1) = n lg n − n + 1. For n = 8 that is 17, which my worked example reaches.")
q("C", "Why does sorted input give exactly n(n−1)/2 comparisons for last-element Quick Sort?",
  "On sorted input the last element is the maximum, so PARTITION makes m − 1 comparisons and produces parts of sizes m − 1 and 0. Summing m − 1 for m = n down to 2 gives n(n−1)/2. Reverse input behaves the same way after the first partition. My experiment matched this exactly on every run.")
q("C", "Sketch the proof that randomised Quick Sort expects 2(n+1)H_n − 4n comparisons.",
  "Label keys by rank z_1 < … < z_n. Two keys are compared at most once, and only if one of them is a pivot while both are in the same subarray. z_i and z_j are compared exactly when the first pivot chosen from {z_i, …, z_j} is z_i or z_j, which has probability 2/(j−i+1). By linearity of expectation, E[C] = Σ_{i<j} 2/(j−i+1), which evaluates to 2(n+1)H_n − 4n ≈ 1.386 n lg n. (CLRS §7.4.2; Sedgewick, 1977a.)")
q("C", "Your expected-case theorem assumes distinct keys. What happens with duplicates?",
  "With Lomuto partitioning, every key equal to the pivot goes left. A group of c equal keys therefore costs at least c(c−1)/2 comparisons whatever pivots are chosen. With 10 equally likely values that is about n²/20 = 0.05n². " + f"I observed a minimum C/n² of {d['D1_min_c_n2']:.3f}, no run below its exact lower bound, and time slopes near 2 for both variants. Randomisation does not help; three-way partitioning would.")
q("C", "What is the space complexity of each algorithm, precisely?",
  "Merge Sort: Θ(n) auxiliary — at most one merge buffer of up to n references is live — plus a stack of depth ⌈lg n⌉ + 1. Quick Sort: O(1) auxiliary list cells plus a stack of depth at most ⌊lg n⌋ + 1 thanks to smaller-side recursion. " + f"Measured: Merge Sort {d['M2_bpe_lo']:.2f} bytes per element; Quick Sort at most {d['Q3_max_peak']:,.0f} bytes; depths {ms_depth} and ≤ {qs_depth} at n = 4,096.")
q("C", "Merge Sort makes fewer comparisons than Quick Sort. Doesn't that make it faster?",
  f"Only in the comparison model. In CPython, Merge Sort spent about {d['ns_per_cmp']['merge_sort']:.0f} ns per comparison against {d['ns_per_cmp']['quick_sort']:.0f} ns for Quick Sort, because slicing L and R allocates lists and copies references, every element is written back, and there is a Python call per subarray. Those costs are not comparisons, so the model does not see them.")
q("C", "What does Ω(n lg n) for comparison sorting mean for your results?",
  "The decision-tree lower bound (CLRS Theorem 8.1) says no comparison sort can beat Ω(n lg n) comparisons in the worst case. Merge Sort meets it in the worst case; randomised Quick Sort meets it in expectation. Python's sorted() is faster in time but still a comparison sort — its advantage is constant factors (C code) and adaptivity to runs.")

# ---- D. Implementation and testing
q("D", "How do you count comparisons exactly, and how do you know nothing is missed?",
  "Each key is wrapped in CountedKey, whose __le__ increments a shared counter. Every other comparison operator raises TypeError, so if any algorithm used <, > or ==, the tests would fail. The sorting code is identical in counting and timing runs. The exact match with n(n−1)/2 and the Merge Sort recurrences on every applicable run is further evidence that the counter sees every comparison.")
q("D", "How did you test correctness?",
  "156 pytest tests: edge cases (empty, one, two, all-equal, negative keys); an exhaustive oracle against sorted() for every permutation up to length 7 and every sequence over 3 values up to length 6; 300-input fuzzing per algorithm; stability and non-stability checks; a 20,000-key worst case that would overflow the stack without smaller-side recursion; exact equality with every closed form; and reproducibility of workloads from seeds. In addition every experimental run was checked against sorted().")
q("D", "Is any of the code copied?",
  "No sorting code was copied. The algorithms are my transcription of the CLRS pseudocode, which is cited, with the two documented changes. Standard-library modules are used for random numbers, timing and memory tracing; NumPy, pandas and Matplotlib only for analysis and plots. [Adjust this answer to match your AI-use disclosure.]")
q("D", "How do you guarantee reproducibility?",
  "Every input is generated from a recorded seed (data_seed = base·10^6 + family·10^4 + k·100 + trial), and randomised pivots use their own recorded seed. The environment record stores Python, OS, CPU, package versions and the Git commit. Raw CSVs, the runner and the analysis script are submitted, and the README gives the exact commands.")

# ---- E. Experimental design
q("E", "Why measure time, memory and comparisons in separate runs?",
  "Instrumentation changes what it measures. tracemalloc slows Python allocation substantially, and the counting wrapper adds a method call per comparison. Timing those runs would measure the instruments, not the algorithms. So timing runs are uninstrumented, and counts and memory come from separate runs on regenerated identical inputs.")
q("E", "Why medians and IQRs rather than means and standard deviations?",
  "Timing distributions are right-skewed: interrupts and scheduling only ever add time. The median and IQR are robust to those outliers. For comparison counts I report means, because the theory predicts a mean and counts have no measurement noise. I also give bootstrap confidence intervals.")
q("E", "What is the cap, and doesn't it bias the results?",
  f"After each size the runner predicts the next median from the latest growth ratio (assuming at least doubling); if it exceeds {cfg['cap_seconds']:.0f} s the configuration stops and the reason is logged. Only configurations predicted to be quadratic were capped. It limits how far those curves extend — at most six sizes — but it hides nothing: the stopping point and reason are reported in the paper and in caps.csv.")
q("E", "How do you handle noise on a laptop?",
  f"Fresh input copy per call, garbage collector disabled during the call, a warm-up per configuration, shuffled algorithm order per trial (so drift affects all algorithms alike), and medians over {cfg['time_trials']} inputs. The median relative IQR for n ≥ 4,096 was {pct(d['rel_iqr_median'])}. I cannot remove OS noise entirely and say so as a threat to validity.")
q("E", "How did you decide whether a prediction was supported?",
  "The criteria were fixed in Phase 3, before the full run: exact equality for exact counts; log–log slopes near 1 (n lg n) or 2 (n²); ±3% of 2(n+1)H_n − 4n for randomised Quick Sort means at n ≥ 2^12; a bootstrap interval for the deterministic-versus-randomised difference; and non-overlapping IQRs at every size for the claim that Quick Sort is faster. The analysis script computes each verdict from raw data.")
q("E", "Why does a log–log slope of about 1.1, not 1.0, indicate n lg n?",
  "If T(n) = c·n lg n, then log T = log c + log n + log lg n. Over n = 2^10 to 2^18, lg n grows from 10 to 18, which adds log(18/10)/log(2^8) ≈ 0.11 to the fitted slope. So Θ(n lg n) appears as a slope of about 1.1, and Θ(n²) as about 2.")

# ---- F. Results and interpretation
q("F", "Did your results confirm that Quick Sort is faster than Merge Sort?",
  f"On random permutations, for deterministic Quick Sort yes, by my pre-registered criterion: lower median at all {c1q['sizes']} sizes and non-overlapping IQRs at all of them; at n = {NMAX:,} Merge Sort took {c1q['speed_nmax']:.2f}× as long. For randomised Quick Sort the median was also lower at every size, but the IQRs overlapped at {len(c1r['overlap_ns'])} sizes ({', '.join(f'{n:,}' for n in c1r['overlap_ns'])}), so strictly the criterion was not met. A paired per-input ratio, which I added in the analysis but had not pre-registered, had a 95% CI above 1 at {c1r['paired_ci_above1']} of {c1r['sizes']} sizes. I report the strict verdict and the paired result separately. I would not generalise this beyond CPython on this machine with integer keys, and on ordered or duplicate-heavy input the ranking reverses.")
q("F", "What surprised you?",
  f"Deterministic Quick Sort on nearly sorted input. I predicted near-quadratic growth, but the comparison slope was {sl(d['Q1n_cmp_slope'])}, with {nmin_:.0f}n–{nmax_:.0f}n comparisons and very high variance across inputs. My Phase 3 reasoning was too coarse. I report it as a failed prediction.")
q("F", "How do you explain the nearly sorted result? Is your explanation proven?",
  "It is a plausible interpretation, not a proof. With ⌈0.01n⌉ transpositions, about 2% of positions are displaced. While the last element of a subarray is undisplaced it is the maximum, so PARTITION peels off one element at cost m; such runs end at the next displaced key, on average about 50 positions away, and a displaced pivot splits roughly like a random one. That gives about (gap) × n per level, and since the number of swaps grows with n the gap is constant, so growth looks like n lg n with a large constant. It predicts that a fixed number of swaps would be quadratic — that is my proposed follow-up experiment.")
q("F", "Do your measurements prove the complexity results?",
  "No. Benchmarks cannot prove asymptotic statements: they cover finitely many sizes on one machine. The proofs are in the theory document and paper §5–6. The exact count matches show that my implementations are faithful to the analysed algorithms, and the slopes are consistent with the predicted classes over the measured range. That is evidence, not proof.")
q("F", "Why is randomised Quick Sort slightly slower than deterministic Quick Sort on random input?",
  "On random input they make statistically indistinguishable numbers of comparisons, so the difference is overhead: each partition calls random.randint, which is a pure-Python method and is expensive relative to a comparison. That is an interpretation consistent with the counts; I did not profile it separately.")
q("F", "Why is Merge Sort faster on duplicate-heavy input than on random input?",
  "With only ten distinct values there are long runs of equal keys, so many merges exhaust one side early and make fewer comparisons " + f"({d['D1_ms_dup_vs_rand'][0]:.3f} versus {d['D1_ms_dup_vs_rand'][1]:.3f} n lg n at n = {NMAX:,}); fewer comparisons and more predictable branches mean less work.")
q("F", "What do the memory results show, and what are their limits?",
  f"Merge Sort's peak traced allocation was {d['M2_bpe_lo']:.2f} bytes per element — one list of 8-byte references — for every distribution, exactly as predicted. Quick Sort stayed under about {d['Q3_max_peak']:,.0f} bytes. The limit: tracemalloc traces only Python heap allocations, so it measures auxiliary allocation, not resident memory, and the C stack is invisible; that is why I report recursion depth separately.")
q("F", "Why is Python's sorted() so much faster?",
  f"It is Timsort implemented in C: no bytecode dispatch per comparison, specialised comparisons for homogeneous int lists, and run detection that makes sorted and reverse input nearly linear. At n = {NMAX:,} on random input it was {d['py_ratio_nmax']:.1f}× faster than my Merge Sort. That is why it is a reference line, not a competitor: it shows the interpreter overhead, not an algorithmic advantage.")

# ---- G. Limitations, validity and integrity
q("G", "What are the main threats to validity?",
  "External: one machine, one interpreter (CPython 3.15), integer keys only — constants and possibly the ranking would differ in C, PyPy or with expensive comparisons. Internal: laptop timing noise, mitigated but not removed. Construct: comparisons, time and traced memory measure different things, so I report all three and never use one as a proxy for another. Statistical: many sizes are tested, so an occasional interval excluding the prediction is expected by chance; decision rules were fixed in advance.")
q("G", "Did you deviate from your protocol?",
  f"Yes, once: memory was measured on {cfg['mem_trials']} inputs instead of 20, because tracing is slow and the pilot showed almost no variation in peak memory between inputs. It is recorded in the tracker and the paper. The cap for the full run was also set to the pilot's value before the full run started, to keep six sizes for slope estimation.")
q("G", "Did you remove any outliers or failed runs?",
  "No. Every run is in the raw CSVs, and no run failed the correctness check. Capped configurations are reported as capped, not dropped.")
q("G", "How did you use AI tools, and how do you know the work is yours to defend?",
  "[DRAFT: align with your final disclosure and GCTU policy.] The AI assistant Claude (Anthropic) helped draft the code, tests, analysis scripts and documents. I can defend it because every reference was checked against its DOI, every number traces to the raw CSVs through the analysis script, and the tests and experiments ran on my machine. [Add what you checked yourself. A defensible structure: what the tool was used for (for example drafting code or text), what you verified yourself (proofs re-derived, tests run, numbers traced to raw data), and that you can explain every derivation and design decision without the tool.]")

# ---- H. What-if and extension questions
q("H", "What would change if you implemented this in C or Java?",
  "The exact comparison counts would not change — they are properties of the algorithms. The asymptotic classes would not change. Constant factors would change dramatically: interpreter overhead would vanish, and cache and branch effects (LaMarca & Ladner, 1999; Kaligosi & Sanders, 2006) would dominate. Merge Sort's copying penalty would shrink, so the gap could narrow or change.")
q("H", "How would you make Quick Sort robust to duplicates and adversarial input?",
  "Three-way partitioning (Bentley & McIlroy, 1993) handles duplicates by grouping keys equal to the pivot and not recursing on them. For worst-case guarantees, introsort (Musser, 1997) switches to Heapsort when recursion depth exceeds about 2 lg n, giving O(n lg n) worst case. Median-of-three (Singleton, 1969) reduces but does not remove adversarial worst cases (McIlroy, 1999).")
q("H", "What happens with strings or objects with expensive comparisons?",
  "Then comparisons dominate the cost, and the comparison model predicts time better. Merge Sort's lower comparison count (about n lg n versus 1.39 n lg n) could then make it faster than Quick Sort. That is a testable hypothesis I would expect to hold, but I did not measure it.")
q("H", "If you had one more week, what would you do?",
  "Test the explanation of the failed prediction: run last-element Quick Sort on sorted input with k random transpositions for k fixed and k proportional to n, and derive the expected count as a function of n and k. Second, add three-way partitioning and rerun the duplicate-heavy family.")
q("H", "Could you have used timeit instead of perf_counter_ns?",
  "timeit repeats a statement many times on the same data, which suits small snippets but here would re-sort an already sorted list after the first run unless I copy inside the timed statement. I needed one call on a fresh copy, with GC control and per-trial seeds recorded, so a direct perf_counter_ns measurement around a single call was simpler and more transparent. The principle — repeated independent trials, median reported — is the same.")

assert len(QA) >= 30, len(QA)
cats = {"A": "Problem, scope and contribution", "B": "Algorithms and correctness", "C": "Complexity analysis",
        "D": "Implementation and testing", "E": "Experimental design", "F": "Results and interpretation",
        "G": "Limitations, validity and integrity", "H": "Extensions and what-if questions"}
H(f"3. Questions and model answers ({len(QA)})")
k = 0
for c in cats:
    H(f"3.{list(cats).index(c) + 1} {cats[c]}", 2)
    for cat, qq, aa in QA:
        if cat != c:
            continue
        k += 1
        para(doc, f"**Q{k}. {qq}**", align=J, after=2, keep=True)
        para(doc, aa, align=J, after=7, indent_cm=0.5)

H("4. Handling difficult moments")
B("**You don't know:** say so, then reason aloud from the model: “I didn't measure that. From the theory I would expect …, and I could test it by …”.")
B("**A challenge to a result:** point to the evidence and its scope: the file, the number of runs, and the condition under which it was observed.")
B("**A suggestion that a benchmark proves a bound:** agree that it does not, and separate proof (Sections 5–6) from evidence (Section 8).")
B("**A question about the failed prediction:** treat it as a strength of the method: it was pre-registered, tested and reported.")
B("**Before the defence:** fill in the remaining placeholders (programme, date) and finalise the draft AI-use statement, and be ready to run the test suite live (python -m pytest -q).")

name = "CICS723_Oral_Defence_Study_Guide.docx"
doc.save(OUT / name)
print("saved", OUT / name, "questions:", len(QA))
