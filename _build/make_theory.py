import sys
from pathlib import Path
from docgen import new_document, para, bullet, table, code_block, figure, hanging, NAVY

OUT = Path(sys.argv[1])            # 03_Theoretical_Analysis folder
FIG = OUT / "figures"
J = "justify"
doc = new_document(body_size=10.5, margins_cm=2.2, header_text="CICS 723 Theoretical Analysis (v1.0)")
P = lambda t: para(doc, t, align=J, after=5)
H = lambda t, l=1: doc.add_heading(t, level=l)
B = lambda t: bullet(doc, t)
EQ = lambda t: para(doc, t, align="center", after=5)

p = para(doc, "Ghana Communication Technology University  |  CICS 723: Advanced Data Structures and Algorithms (PhD)", size=9, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
p = para(doc, "**Theoretical Analysis of Merge Sort, Quick Sort and Randomised Quick Sort**", size=15, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "Phase 3: pseudocode, correctness proofs, recurrences, complexity, stability and worked examples", size=10, align="center", italic=True, after=2)
para(doc, "Student: Adeleke Joseph   |   Student ID: 2627600012   |   Version 1.0, 5 December 2026", size=9, align="center", after=8)

para(doc, "**Status of statements.** This document separates three kinds of claim. *Theorem (cited)* marks an established result, with its source. *Derivation* marks a result worked out here from first principles, and every closed form so marked has also been checked by exhaustive or numerical computation in the project’s test suite (`tests/test_sortbench.py`). *Prediction* marks a consequence that the experiments of Phase 5 will test. No measurement is used as proof.", align=J)

H("1. Model and notation")
P("The input is a list *A*[1..*n*] (0-based in the Python code) of keys from a totally ordered set; repeated keys are allowed. Analysis uses the comparison model (Cormen et al., 2009, §8.1): the algorithms learn about order only through the test *a* ≤ *b*. The cost measures are *C*(*n*), the number of key comparisons, and *T*(*n*), running time in the RAM model, where each primitive step costs a constant (Cormen et al., 2009, §2.2). lg denotes log_{2}, ln the natural logarithm and *H*_{n} = 1 + 1/2 + … + 1/*n* the *n*th harmonic number, with *H*_{n} = ln *n* + γ + O(1/*n*) and γ ≈ 0.5772. A sort is **stable** if equal keys keep their input order (Cormen et al., 2009, p. 196) and **in place** if it uses only a constant number of elements outside the input array at any time (p. 17).")
P("The implementations compare keys with `<=` only. This single design rule makes the comparison count exact: wrapping each key in a counting object routes every key comparison through one method, and the identical sorting code is used for both timing and counting.")

H("2. Merge Sort")
H("2.1 Pseudocode", 2)
code_block(doc, [
    "MERGE-SORT(A, p, r)",
    "1  if p < r",
    "2      q = ⌊(p + r)/2⌋",
    "3      MERGE-SORT(A, p, q)",
    "4      MERGE-SORT(A, q + 1, r)",
    "5      MERGE(A, p, q, r)",
    "",
    "MERGE(A, p, q, r)                 // no sentinels (cf. CLRS Exercise 2.3-2)",
    "1  L = copy of A[p..q];  R = copy of A[q+1..r];  n1 = |L|;  n2 = |R|",
    "2  i = 1;  j = 1;  k = p",
    "3  while i ≤ n1 and j ≤ n2",
    "4      if L[i] ≤ R[j]             // the only key comparison",
    "5          A[k] = L[i];  i = i + 1",
    "6      else A[k] = R[j];  j = j + 1",
    "7      k = k + 1",
    "8  copy L[i..n1], then R[j..n2], into A[k..r]   // no comparisons",
], title="Algorithm 1. Merge Sort (after Cormen et al., 2009, §2.3)")
P("CLRS place a sentinel ∞ at the end of *L* and *R*, which simplifies the loop but adds comparisons against an artificial key. The sentinel-free version used here compares two genuine keys every time, so *C*(*n*) counts real key comparisons only.")

H("2.2 Correctness", 2)
para(doc, "**Lemma 1 (MERGE; invariant adapted from Cormen et al., 2009, p. 32).** If *A*[*p*..*q*] and *A*[*q*+1..*r*] are sorted, MERGE leaves *A*[*p*..*r*] sorted and containing the same multiset of keys.", align=J)
P("*Invariant.* At the start of each iteration of the while loop (line 3), *A*[*p*..*k*−1] contains the *k* − *p* smallest keys of *L* ∪ *R* in sorted order, and *L*[*i*] and *R*[*j*] are the smallest keys of their arrays not yet copied back.")
B("**Initialisation.** *k* = *p*, so *A*[*p*..*k*−1] is empty; *i* = *j* = 1 index the smallest elements of the sorted arrays *L* and *R*.")
B("**Maintenance.** Suppose *L*[*i*] ≤ *R*[*j*]. Then *L*[*i*] is the smallest uncopied key overall, since it is no larger than every later element of *L* (sortedness) and no larger than *R*[*j*] and hence every later element of *R*. Copying it to *A*[*k*] extends the sorted prefix by the next-smallest key; incrementing *i* and *k* restores the invariant. The case *L*[*i*] > *R*[*j*] is symmetric.")
B("**Termination.** The loop stops when one array is exhausted. The prefix *A*[*p*..*k*−1] then holds the smallest *k* − *p* keys in order, and the remaining keys of the other array are already sorted and no smaller than any key in the prefix, so line 8 completes a sorted permutation.")
para(doc, "**Theorem 1.** MERGE-SORT(*A*, 1, *n*) sorts *A*.", align=J)
P("*Proof (strong induction on m = r − p + 1).* For *m* ≤ 1 the subarray is trivially sorted and line 1 does nothing. For *m* ≥ 2, *p* ≤ *q* < *r*, so both recursive calls are on strictly smaller subarrays and, by the induction hypothesis, sort them. Lemma 1 then shows that MERGE produces a sorted permutation of *A*[*p*..*r*]. ∎")
para(doc, "**Stability.** Equal keys in *L* precede equal keys in *R* in the input, and line 4 takes from *L* when *L*[*i*] = *R*[*j*]. By induction, Merge Sort is stable. (The test suite checks this on 500 records with repeated keys.)", align=J)

H("2.3 Running time and comparisons", 2)
P("Lines 1–2 of MERGE-SORT cost Θ(1), and MERGE on *m* elements costs Θ(*m*). Hence")
EQ("*T*(*n*) = *T*(⌈*n*/2⌉) + *T*(⌊*n*/2⌋) + Θ(*n*),   *T*(1) = Θ(1).")
P("**Theorem 2 (cited; Cormen et al., 2009, §2.3.2, §4.5).** *T*(*n*) = Θ(*n* lg *n*) in every case. With *a* = 2, *b* = 2 and *f*(*n*) = Θ(*n*) = Θ(*n*^{log_b a}), case 2 of the master theorem applies. Equivalently, the recursion tree has lg *n* + 1 levels, each costing Θ(*n*) (Figure 3, left).")
para(doc, "**Derivation (exact comparison bounds for powers of two).** A merge of *n*_{1} + *n*_{2} = *m* elements makes at least min(*n*_{1}, *n*_{2}) and at most *m* − 1 comparisons: each comparison copies one element, and the loop ends as soon as one side is empty. With equal halves this gives", align=J)
EQ("*C*_{worst}(*n*) = 2*C*_{worst}(*n*/2) + *n* − 1,   *C*_{best}(*n*) = 2*C*_{best}(*n*/2) + *n*/2,   *C*(1) = 0.")
P("Unrolling the worst-case recurrence over its *k* = lg *n* levels, level *i* holds 2^{i} merges each costing *n*/2^{i} − 1:")
EQ("*C*_{worst}(*n*) = Σ_{i=0}^{k−1} 2^{i}(*n*/2^{i} − 1) = *kn* − (2^{k} − 1) = *n* lg *n* − *n* + 1.")
P("The best case similarly gives *C*_{best}(*n*) = (*n*/2) lg *n*. Already-sorted input attains the best case, because every element of *L* is copied before any element of *R*, so each merge makes exactly |*L*| comparisons. For reverse-sorted input each merge makes exactly |*R*| comparisons, which is again (*n*/2) lg *n* when *n* is a power of two. For general *n* on sorted input, *C*(*n*) = *C*(⌈*n*/2⌉) + *C*(⌊*n*/2⌋) + ⌈*n*/2⌉. All of these forms are verified exactly by the tests for every *n* < 70 and for *n* ∈ {1000, 1023, 1025}.")
para(doc, "**Prediction M1.** For every distribution and every *n* = 2^{k}, Merge Sort’s comparison count lies in [(*n*/2) lg *n*, *n* lg *n* − *n* + 1]. It equals the lower end exactly for sorted and reverse-sorted input. For random permutations it lies close to the upper end: Flajolet and Golin (1994) show that the average is *n* lg *n* minus a linear term whose coefficient fluctuates periodically with lg *n*. Merge Sort’s running time should therefore depend only weakly on distribution.", align=J)

H("2.4 Space", 2)
P("MERGE allocates *L* and *R* holding *m* elements in total. They become garbage when MERGE returns, so at any moment only one merge buffer of at most *n* elements is live, plus a recursion stack of depth ⌈lg *n*⌉ + 1. Auxiliary space is Θ(*n*). In CPython a list of *m* references occupies about 8*m* bytes plus a fixed header on a 64-bit build, and the integer objects themselves are shared rather than copied.")
para(doc, "**Prediction M2.** The peak traced allocation during Merge Sort grows linearly, at roughly 8 bytes per element (about 8*n* bytes for the top-level merge), independently of the input distribution.", align=J)
figure(doc, FIG / "fig1_mergesort_example.png", "*Figure 1.* Worked example: Merge Sort on ⟨38, 27, 43, 3, 9, 82, 10, 15⟩. Comparison counts per merge are produced by the project code. The total of 17 equals the worst case *n* lg *n* − *n* + 1 for *n* = 8, because no merge ends early.", 15.5)
P("**Worked example.** In Figure 1 each 1 + 1 merge needs one comparison. The merge of ⟨27, 38⟩ with ⟨3, 43⟩ needs three (3 < 27, 27 < 43, 38 < 43, after which 43 is copied free). The final merge interleaves the halves completely and needs 7 = 8 − 1. The total, 4 × 1 + 2 × 3 + 7 = 17, attains the worst-case bound exactly, whereas sorting ⟨1, …, 8⟩ would need only (8/2) × 3 = 12.")

H("3. Deterministic Quick Sort (Lomuto partition)")
H("3.1 Pseudocode", 2)
code_block(doc, [
    "PARTITION(A, p, r)                     // CLRS §7.1, pivot x = A[r]",
    "1  x = A[r];  i = p − 1",
    "2  for j = p to r − 1",
    "3      if A[j] ≤ x                     // the only key comparison",
    "4          i = i + 1;  exchange A[i] with A[j]",
    "5  exchange A[i+1] with A[r]",
    "6  return i + 1",
    "",
    "QUICKSORT(A, p, r)                     // smaller-side recursion (CLRS Problem 7-4c)",
    "1  while p < r",
    "2      q = PARTITION(A, p, r)",
    "3      if q − p < r − q                // left part is the smaller one",
    "4          QUICKSORT(A, p, q − 1);  p = q + 1",
    "5      else",
    "6          QUICKSORT(A, q + 1, r);  r = q − 1",
], title="Algorithm 2. Quick Sort with Lomuto PARTITION")
P("CLRS’s QUICKSORT makes two recursive calls. Algorithm 2 replaces the call on the larger part with a loop. It performs exactly the same PARTITION calls on exactly the same subarrays, only in a different order, so the output and every comparison are unchanged. The benefit is the stack bound proved in §3.5.")

H("3.2 Correctness", 2)
para(doc, "**Lemma 2 (PARTITION; invariant from Cormen et al., 2009, p. 171).** At the start of each iteration of the for loop, for any index *k*: if *p* ≤ *k* ≤ *i* then *A*[*k*] ≤ *x*; if *i* + 1 ≤ *k* ≤ *j* − 1 then *A*[*k*] > *x*; and *A*[*r*] = *x*.", align=J)
B("**Initialisation.** *i* = *p* − 1 and *j* = *p*, so both ranges are empty; line 1 sets *x* = *A*[*r*].")
B("**Maintenance.** If *A*[*j*] > *x*, only *j* advances, extending the ‘> *x*’ range by one. If *A*[*j*] ≤ *x*, *i* advances and *A*[*i*] (the first element of the ‘> *x*’ range, or *A*[*j*] itself) is exchanged with *A*[*j*]. The ‘≤ *x*’ range thus gains *A*[*j*]’s key and the ‘> *x*’ range shifts right by one with its contents intact. *A*[*r*] is never touched.")
B("**Termination.** At *j* = *r* every element of *A*[*p*..*r*−1] lies in one of the two ranges. Line 5 moves the pivot between them, so on return *A*[*p*..*q*−1] ≤ *A*[*q*] = *x* < *A*[*q*+1..*r*], where *q* = *i* + 1. The loop performs exactly *r* − *p* key comparisons.")
para(doc, "**Theorem 3.** Algorithm 2 sorts *A*[*p*..*r*].", align=J)
P("*Proof (strong induction on m = r − p + 1, with a loop invariant for the while loop).* Let *p*_{0}, *r*_{0} be the initial bounds. **Invariant:** every key in *A*[*p*_{0}..*p*−1] and *A*[*r*+1..*r*_{0}] is in its final sorted position, every key in *A*[*p*..*r*] is ≥ every key to its left and ≤ every key to its right within *A*[*p*_{0}..*r*_{0}], and *A*[*p*..*r*] is a permutation of the keys that belong there. It holds trivially at the start. In an iteration, Lemma 2 places the pivot at *q* with smaller-or-equal keys to its left and larger keys to its right, so the pivot is in its final position. The recursive call sorts the smaller part, which has fewer than *m* elements, by the induction hypothesis, so those keys are now final too. Updating *p* or *r* to the bounds of the other part restores the invariant. Each iteration strictly decreases *r* − *p*, so the loop terminates with *p* ≥ *r*, at which point *A*[*p*..*r*] has at most one element, and the invariant implies that *A*[*p*_{0}..*r*_{0}] is sorted. ∎")
para(doc, "**Stability.** Quick Sort is not stable: long-range exchanges can reorder equal keys. On ⟨1_{a}, 1_{b}, 0⟩ the result is ⟨0, 1_{b}, 1_{a}⟩. The test suite contains this witness.", align=J)
figure(doc, FIG / "fig2_partition_trace.png", "*Figure 2.* Worked example of Lomuto PARTITION, generated by executing the algorithm. Green cells are the ‘≤ *x*’ region *A*[*p*..*i*], yellow cells the ‘> *x*’ region *A*[*i*+1..*j*], and red marks the pivot. Seven comparisons for eight elements; the pivot 5 ends at position *q* = 4.", 13.5)

H("3.3 Worst case: exactly n(n − 1)/2 comparisons on ordered input", 2)
P("A PARTITION call on *m* elements makes *m* − 1 comparisons and leaves parts of sizes *q* − *p* and *r* − *q*, which sum to *m* − 1. The comparison count therefore satisfies")
EQ("*C*(*m*) = *C*(*s*) + *C*(*m* − 1 − *s*) + (*m* − 1),   *C*(0) = *C*(1) = 0,")
P("where *s* is the size of the left part. Since *s*^{2} + (*m* − 1 − *s*)^{2} is maximised at *s* ∈ {0, *m* − 1} (Cormen et al., 2009, Exercise 7.4-3), the worst case arises when every split is maximally unbalanced, and then")
EQ("*C*(*n*) = Σ_{m=2}^{n} (*m* − 1) = *n*(*n* − 1)/2 = Θ(*n*^{2}).")
para(doc, "**Derivation (which inputs attain it).** *Sorted input*: the pivot *A*[*r*] is the maximum, every *A*[*j*] ≤ *x*, so *q* = *r* and the left part, still sorted, has *m* − 1 elements. *Reverse-sorted input*: the pivot is the minimum, so *q* = *p*. The right part then consists of the remaining keys in decreasing order, except that the old *A*[*p*] (the maximum) has been moved to the end, so the next pivot is the maximum and again one side is empty. By induction every call is maximally unbalanced. *All-equal input*: every test *A*[*j*] ≤ *x* succeeds, so *q* = *r* at every step. In all three cases *C*(*n*) = *n*(*n* − 1)/2 exactly; the tests confirm this for *n* up to 1000.", align=J)
para(doc, "**Prediction Q1.** Deterministic Quick Sort makes exactly *n*(*n* − 1)/2 comparisons on sorted and reverse-sorted inputs at every size, and its time grows with log–log slope close to 2. On nearly sorted input, where only ⌈0.01*n*⌉ transpositions are applied, most pivots remain near-maximal. Growth is therefore expected to be close to quadratic, although no exact count is claimed.", align=J)
figure(doc, FIG / "fig3_recursion_trees.png", "*Figure 3.* Recursion trees. Left: balanced splits give lg *n* levels of cost *cn*. Right: the maximally unbalanced splits produced by a last-element pivot on sorted input give *n* − 1 levels and *n*(*n* − 1)/2 comparisons.", 15.5)

H("3.4 Best and average case", 2)
P("**Theorem 4 (cited; Cormen et al., 2009, §7.2, Exercise 7.4-2).** If every split is balanced, *T*(*n*) = 2*T*(*n*/2) + Θ(*n*) = Θ(*n* lg *n*). Any split of constant proportion, for example 9 to 1, still gives Θ(*n* lg *n*): the recursion tree has depth log_{10/9} *n* = Θ(lg *n*) and each level costs at most *cn*. Averaged over all *n*! orderings of distinct keys, deterministic Quick Sort performs the same expected number of comparisons as the randomised version (§4.2; Sedgewick, 1977a). In a uniformly random permutation the last element is a uniformly random pivot. The subarrays passed to recursive calls are again uniformly random orderings of their keys: Lomuto partitioning keeps the ‘≤ *x*’ keys in their original relative order and rearranges the ‘> *x*’ keys by a fixed rotation that depends only on the outcome pattern of the comparisons.")
para(doc, "**Prediction Q2.** On the random-permutation workload, deterministic and randomised Quick Sort have statistically indistinguishable comparison-count distributions, both centred on 2(*n* + 1)*H*_{n} − 4*n*.", align=J)

H("3.5 Recursion depth and space", 2)
P("Algorithm 2 recurses only on the smaller part, which has at most ⌊(*m* − 1)/2⌋ elements. If *D*(*m*) is the maximum depth, then *D*(*m*) ≤ 1 + *D*(⌊(*m* − 1)/2⌋), so *D*(*n*) ≤ ⌊lg *n*⌋ + 1 for every input, including the worst cases. Without this transformation the depth on sorted input would be *n* − 1, which exceeds CPython’s default recursion limit of 1000 once *n* > 1000. The test suite sorts 20,000 ordered keys without error. Quick Sort is otherwise in place: PARTITION uses O(1) extra variables and exchanges list references without allocating new lists.")
para(doc, "**Prediction Q3.** The peak traced allocation of both Quick Sort variants is a small constant, many orders of magnitude below Merge Sort’s ≈ 8*n* bytes, because neither allocates a list. The recursion stack is not counted by `tracemalloc`, since CPython 3.11+ keeps frames on an internal stack rather than in individually traced objects; it is bounded separately by ⌊lg *n*⌋ + 1 frames.", align=J)

H("4. Randomised Quick Sort")
H("4.1 Pseudocode and correctness", 2)
code_block(doc, [
    "RANDOMIZED-PARTITION(A, p, r)          // CLRS §7.3",
    "1  i = RANDOM(p, r)                    // uniform on {p, …, r}",
    "2  exchange A[r] with A[i]",
    "3  return PARTITION(A, p, r)",
    "",
    "RANDOMIZED-QUICKSORT = Algorithm 2 with PARTITION replaced by RANDOMIZED-PARTITION",
], title="Algorithm 3. Randomised Quick Sort")
P("Lemma 2 holds for any pivot value, so the proof of Theorem 3 holds whatever pivot is chosen. Randomisation affects only the running time, never correctness: RANDOMIZED-QUICKSORT is a Las Vegas algorithm.")

H("4.2 Expected number of comparisons", 2)
para(doc, "**Theorem 5 (cited; Cormen et al., 2009, §7.4.2, eq. 7.4).** Let the keys be distinct and let *z*_{1} < *z*_{2} < … < *z*_{n} be them in sorted order. Then *z*_{i} and *z*_{j} (*i* < *j*) are compared at most once, and they are compared if and only if the first pivot chosen from {*z*_{i}, …, *z*_{j}} is *z*_{i} or *z*_{j}. Each of the *j* − *i* + 1 keys is equally likely to be chosen first, so Pr{*z*_{i} compared with *z*_{j}} = 2/(*j* − *i* + 1) and, by linearity of expectation,", align=J)
EQ("E[*X*] = Σ_{i=1}^{n−1} Σ_{j=i+1}^{n} 2/(*j* − *i* + 1) = O(*n* lg *n*).")
para(doc, "**Derivation (closed form).** Group the pairs by their gap *d* = *j* − *i*; there are *n* − *d* pairs with gap *d*. Substituting *k* = *d* + 1:", align=J)
EQ("E[*X*] = Σ_{k=2}^{n} 2(*n* − *k* + 1)/*k* = 2(*n* + 1)(*H*_{n} − 1) − 2(*n* − 1) = 2(*n* + 1)*H*_{n} − 4*n*.")
P("Using *H*_{n} = ln *n* + γ + O(1/*n*) gives E[*X*] = 2*n* ln *n* + (2γ − 4)*n* + O(ln *n*) ≈ 1.386 *n* lg *n* − 2.846 *n*. The leading constant 2 ln 2 ≈ 1.386 is about 39% above the information-theoretic lower bound of lg(*n*!) ≈ *n* lg *n* − 1.443*n* comparisons (Cormen et al., 2009, Theorem 8.1). The closed form agrees with the exact rational double sum for every *n* tested, and a 400-run simulation at *n* = 200 matches it within 3% (test suite).")
table(doc, ["n", "2(n+1)H_n − 4n", "1.386 n lg n", "n lg n − n + 1 (Merge Sort worst)", "n(n − 1)/2"], [
    ["8", "16.9", "33.3", "17", "28"],
    ["256", "2,123.9", "2,839.1", "1,793", "32,640"],
    ["4,096", "56,502.5", "68,139.1", "45,057", "8,386,560"],
    ["65,536", "1,267,172.1", "1,453,635.0", "983,041", "2,147,450,880"],
], widths_cm=[2.0, 3.4, 3.0, 4.3, 3.6], size=8.5)
para(doc, "*Table 1.* Predicted comparison counts. All values were computed by `sortbench.theory`. The third column (2 ln 2 · *n* lg *n*) overstates the exact expectation by 15–100% at these sizes, because the −2.846*n* term is large relative to *n* lg *n*. The experiments are therefore compared with the exact expression, never the asymptotic one. Note also that randomised Quick Sort’s expected count exceeds Merge Sort’s worst case at every size shown.", size=9, italic=True)
para(doc, "**Prediction R1.** For random, sorted, reverse-sorted and nearly sorted inputs, which all have distinct keys, the mean comparison count of randomised Quick Sort is within ±3% of 2(*n* + 1)*H*_{n} − 4*n* for *n* ≥ 2^{12}, whatever the input order (claim C2). Its time grows with slope close to 1.", align=J)
P("**Concentration.** The comparison count has standard deviation Θ(*n*) (Rösler, 1991), which is small relative to its Θ(*n* lg *n*) mean, and large upward deviations are very unlikely (McDiarmid & Hayward, 1996). Trial-to-trial variation in counts should therefore be a few per cent of the mean, shrinking as *n* grows.")

H("4.3 Repeated keys defeat randomisation under Lomuto partitioning", 2)
para(doc, "**Derivation (lower bound).** Let value *v* occur *c*_{v} times. Copies of *v* are never separated by a pivot of a different value, because they all compare the same way with it. When a pivot of value *v* is chosen from a subarray holding the *c* remaining copies, it is compared with the other *c* − 1 copies, all of which pass ≤ and land together on the left. Each such step removes exactly one copy, namely the pivot, so the copies of *v* alone force at least Σ_{c=1}^{c_v}(*c* − 1) = *c*_{v}(*c*_{v} − 1)/2 comparisons. Summing over values,", align=J)
EQ("*C*(*n*) ≥ Σ_{v} *c*_{v}(*c*_{v} − 1)/2 ≈ *n*^{2}/(2*D*)   when *D* values occur about *n*/*D* times each,")
P("for both the deterministic and the randomised algorithm, whatever pivots are chosen. With *D* = 10 the bound is about 0.05 *n*^{2}. All-equal input (*D* = 1) gives the exact maximum *n*(*n* − 1)/2. This formalises Cormen et al. (2009, Problem 7-2) and the earlier analysis of Sedgewick (1977b). Figure 4 illustrates the mechanism.")
para(doc, "**Prediction D1.** On the duplicate-heavy workload (ten values), both Quick Sort variants make at least ≈ 0.05 *n*^{2} comparisons, and their time grows with log–log slope close to 2. Merge Sort is unaffected, and it in fact makes slightly fewer comparisons than on random input, because runs of equal keys let some merges end early.", align=J)
figure(doc, FIG / "fig4_duplicates_lomuto.png", "*Figure 4.* Why repeated keys hurt Lomuto partitioning (output of the project code). Every key equal to the pivot goes to the left part, so an all-equal array splits *m* − 1 : 0 at every step.", 15)

H("5. Lower bound and summary of trade-offs")
P("**Theorem 6 (cited; Cormen et al., 2009, Theorem 8.1).** Any comparison sort makes Ω(*n* lg *n*) comparisons in the worst case, since a decision tree with *n*! leaves has height at least lg(*n*!) = Θ(*n* lg *n*). Merge Sort is therefore asymptotically optimal in the worst case. Quick Sort is optimal only in expectation, and only for distinct keys under Lomuto partitioning.")
table(doc, ["Property", "Merge Sort", "Quick Sort (last-element pivot)", "Randomised Quick Sort"], [
    ["Worst-case time", "Θ(n lg n)", "Θ(n²): sorted, reverse, all-equal", "Θ(n²), but improbable for distinct keys"],
    ["Expected / average time", "Θ(n lg n)", "Θ(n lg n) averaged over random permutations", "Θ(n lg n) for every input with distinct keys"],
    ["Comparisons (distinct keys)", "(n/2)lg n … n lg n − n + 1 (n = 2^k)", "n(n−1)/2 on ordered input; 2(n+1)H_n − 4n average", "2(n+1)H_n − 4n expected"],
    ["Many repeated keys (D values)", "≤ n lg n − n + 1", "≥ ≈ n²/(2D)", "≥ ≈ n²/(2D)"],
    ["Auxiliary memory", "Θ(n) list buffer (≈ 8n bytes)", "O(1) lists; stack ≤ ⌊lg n⌋ + 1", "O(1) lists; stack ≤ ⌊lg n⌋ + 1"],
    ["Stable", "Yes", "No", "No"],
    ["Recursion depth", "⌈lg n⌉ + 1", "≤ ⌊lg n⌋ + 1 (smaller-side recursion)", "≤ ⌊lg n⌋ + 1"],
    ["Sensitivity to input order", "Low (comparisons vary within a factor < 2)", "Extreme", "None in expectation (distinct keys)"],
], widths_cm=[3.6, 3.8, 4.4, 4.3], size=8.5)
para(doc, "*Table 2.* Theoretical trade-offs that the experiments will test.", size=9, italic=True)

H("6. Pre-registered predictions to be tested in Phase 5")
table(doc, ["ID", "Prediction", "Test"], [
    ["M1", "Merge Sort comparisons within [(n/2)lg n, n lg n − n + 1]; exactly (n/2)lg n on sorted/reverse", "Exact equality / range check on every run"],
    ["M2", "Merge Sort peak traced memory ≈ 8n bytes, independent of distribution", "Ratio peak/n across sizes and distributions"],
    ["Q1", "Deterministic Quick Sort: exactly n(n−1)/2 comparisons on sorted and reverse input; time slope ≈ 2", "Exact equality; log–log regression"],
    ["Q2", "Deterministic and randomised Quick Sort statistically indistinguishable on random permutations", "Compare medians/IQRs of comparison ratios"],
    ["Q3", "Quick Sort peak traced memory O(1), far below Merge Sort", "Peak bytes vs n"],
    ["R1", "Randomised Quick Sort mean comparisons within ±3% of 2(n+1)H_n − 4n for n ≥ 2^12 on all distinct-key inputs", "Mean ratio and bootstrap CI"],
    ["D1", "Both Quick Sorts ≥ ≈ 0.05 n² comparisons on duplicate-heavy input; time slope ≈ 2", "Ratio C/n²; log–log slope"],
    ["C1", "Quick Sort faster than Merge Sort on random input (Cormen et al., 2009, p. 170)", "Median times with non-overlapping IQRs at every n"],
], widths_cm=[1.2, 9.6, 5.2], size=8.5)

H("References")
for ref in sorted([
    "Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2009). *Introduction to algorithms* (3rd ed.). MIT Press.",
    "Flajolet, P., & Golin, M. (1994). Mellin transforms and asymptotics: The mergesort recurrence. *Acta Informatica, 31*(7), 673–696. https://doi.org/10.1007/BF01177551",
    "Knuth, D. E. (1998). *The art of computer programming: Vol. 3. Sorting and searching* (2nd ed.). Addison-Wesley.",
    "McDiarmid, C. J. H., & Hayward, R. B. (1996). Large deviations for quicksort. *Journal of Algorithms, 21*(3), 476–507. https://doi.org/10.1006/jagm.1996.0055",
    "Sedgewick, R. (1977a). The analysis of Quicksort programs. *Acta Informatica, 7*(4), 327–355. https://doi.org/10.1007/BF00289467",
    "Rösler, U. (1991). A limit theorem for “Quicksort”. *RAIRO – Theoretical Informatics and Applications, 25*(1), 85–100. https://doi.org/10.1051/ita/1991250100851",
    "Sedgewick, R. (1977b). Quicksort with equal keys. *SIAM Journal on Computing, 6*(2), 240–267. https://doi.org/10.1137/0206018",
]):
    hanging(doc, ref, size=9.5)
doc.save(OUT / "CICS723_Theoretical_Analysis.docx")
print("saved")
