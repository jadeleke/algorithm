"""Phase 1: research proposal for Project 2 (Word). Usage: python make_proposal.py <out.docx>"""
import sys

from docgen import new_document, para, bullet, hanging, table, NAVY
from litdata import BY_KEY

OUT = sys.argv[1]
S = 10
J = "justify"
doc = new_document(body_size=S, margins_cm=1.9, header_text="CICS 723 Research Proposal, Project 2 (v1.0)")

p = para(doc, "Ghana Communication Technology University  |  CICS 723: Advanced Data Structures and Algorithms (PhD)", size=9, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
p = para(doc, "**Research Proposal for Approval: Project 2**", size=13, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "Student: Adeleke Joseph   |   Student ID: 2627600012   |   Date: 10 December 2026   |   Version 1.0", size=8.5, align="center", after=6)

doc.add_heading("1. Working title and course topic", level=1)
para(doc, "**Working title:** *Dijkstra's Algorithm versus Bellman–Ford on Sparse Directed Graphs: Preconditions, Correctness and Empirical Performance under Non-negative and Negative Edge Weights in Python.*", align=J)
para(doc, "**Course topic:** Week 5, Graph algorithms (“compare shortest-path methods under their preconditions”). The research question adapts the guide's own worked example. Week 4 (priority-queue choices) enters through the comparison of three priority-queue implementations inside Dijkstra's algorithm.", align=J)

doc.add_heading("2. Problem definition", level=1)
para(doc, "The study addresses the single-source shortest-paths problem (Cormen et al., 2009, Ch. 24).", align=J, after=2)
bullet(doc, "**Input:** a directed graph *G* = (*V*, *E*) with |*V*| = *n* vertices 0..*n* − 1 and |*E*| = *m* arcs, an integer weight *w*(*u*, *v*) on each arc (possibly negative), and a source *s* = 0. There are no parallel arcs or self-loops.")
bullet(doc, "**Output:** for every vertex *v*, the shortest-path weight δ(*s*, *v*) (∞ if *v* is unreachable) and a predecessor *v*.π forming a shortest-path tree; or, if a negative-weight cycle is reachable from *s*, a report that no shortest paths exist.")
bullet(doc, "**Constraints:** sequential, in-memory CPython; algorithms written in pure Python using only the standard library (`heapq`, `collections`); adjacency lists and a fixed edge list as the graph representation.")
bullet(doc, "**Correctness condition:** every distance vector must equal the one computed by SciPy's compiled `scipy.sparse.csgraph` routines (Virtanen et al., 2020), used as an independent oracle; on tiny graphs also by exhaustive path enumeration. Predecessors must satisfy *v*.*d* = *v*.π.*d* + *w*(*v*.π, *v*). When an algorithm is used outside its precondition (Dijkstra with negative arcs), disagreement with the oracle is the *measured outcome*, not a failure of the study.")

doc.add_heading("3. Research question and measurable objectives", level=1)
para(doc, "**Research question.** How do binary-heap Dijkstra and Bellman–Ford compare on sparse directed graphs with non-negative versus selected negative edge weights, considering running time, memory, operation counts, preconditions and correctness, and how closely do the measurements follow their O((*V* + *E*) lg *V*) and O(*VE*) bounds when implemented in Python?", align=J)
bullet(doc, "**O1 Correctness and preconditions:** verify all six implementations against the oracle on 100% of experimental inputs where their preconditions hold, and quantify how often, and by how much, Dijkstra's answers are wrong when negative arcs are present (error rate as a function of the share of negative arcs).")
bullet(doc, "**O2 Measurement:** for five graph families and a geometric ladder of sizes, record median time with interquartile range (IQR), peak traced memory, and exact operation counts (arc scans, successful relaxations, heap operations, Bellman–Ford passes) over at least 20 independent graphs per configuration.")
bullet(doc, "**O3 Theory–evidence alignment:** compare log–log growth exponents and exact operation counts with the bounds and closed forms derived in the theoretical analysis, and explain divergences (interpreter cost, C-accelerated library code, graph structure).")

doc.add_heading("4. Expected contribution and claims to be examined", level=1)
para(doc, "No new algorithm is proposed. The project is a **reproducible comparative evaluation** in the spirit of Cherkassky et al. (1996), scaled to a course project in a modern interpreted language. It contributes a tested, instrumented and seeded Python artefact; a controlled negative-weight generator (vertex potentials, after Johnson, 1977) that guarantees the absence of negative cycles while varying the share of negative arcs; and evidence on which textbook claims survive in CPython. The claims below were fixed before the confirmatory run. A short pilot run was used only to size the experiment; where it already hinted at an outcome, this is stated rather than hidden.", align=J, after=2)
bullet(doc, "**C1 (preconditions).** Dijkstra is correct for non-negative weights (Theorem 24.6) and Bellman–Ford for any weights without reachable negative cycles, which it detects (Theorem 24.4). *Prediction:* 100% agreement for all six algorithms on non-negative families and for the three Bellman–Ford variants everywhere; Dijkstra wrong on a non-zero share of negative-weight instances, with the share rising as the potential range *H* grows from 0 to 100 (behaviour at larger *H* is treated as exploratory, because the pilot hinted at a reversal); 100% negative-cycle detection by Bellman–Ford.")
bullet(doc, "**C2 (growth rates).** On sparse families (*m* ≈ 4*n*), heap-based Dijkstra grows as *n* lg *n*: log–log time slope in [1.0, 1.25]. CLRS Bellman–Ford and array Dijkstra grow quadratically: slope in [1.85, 2.15].")
bullet(doc, "**C3 (practical ranking).** CLRS states that, “with a good implementation”, Dijkstra runs faster than Bellman–Ford (Cormen et al., 2009, p. 658). *Test:* heapq Dijkstra has a lower median time than each Bellman–Ford variant at every *n* ≥ 2^{10} on the random and grid families, with non-overlapping IQRs. The pilot suggested the FIFO queue variant is close on random graphs, so this outcome is genuinely open.")
bullet(doc, "**C4 (Bellman–Ford engineering).** Early termination needs at most *h* + 1 passes, where *h* is the largest number of arcs on a shortest path (path-relaxation property, CLRS Lemma 24.15). *Prediction:* passes grow slowly with *n* on random graphs but roughly as √*n* on grids (time slope in [1.3, 1.7]), and equal exactly *n* − 1 on the reverse-ordered chain, where the FIFO variant is linear.")
bullet(doc, "**C5 (priority queues).** An indexed binary heap with DECREASE-KEY (CLRS §6.5) and `heapq` with lazy deletion have the same O((*V* + *E*) lg *V*) bound. *Prediction:* the pure-Python indexed heap is slower at every size because `heapq` runs in C, while the lazy heap uses more memory because it can hold up to 1 + (number of relaxations) entries. On dense graphs (*m* ≈ *n*^{2}/4) the O(*V*^{2}) array version should win in the RAM model; whether it does in CPython is tested (exploratory; the pilot at *n* = 512 suggested it does not).")
para(doc, "**Evidence for or against.** A growth claim is supported if the 95% interval of the fitted slope lies inside the stated range; an exact-count claim only if equality holds for every run. Ranking claims require lower medians with non-overlapping IQRs at every tested size; otherwise they are reported as not supported or inconclusive. A faster time is never treated as a better or more general algorithm: Bellman–Ford solves a strictly larger problem.", align=J)

doc.add_heading("5. Algorithms, baselines and theoretical guarantees", level=1)
table(doc, ["Algorithm (source)", "Time bound", "Precondition / guarantee", "Extra space"], [
    ["**D-LAZY:** Dijkstra, `heapq` binary heap, lazy deletion (CLRS §24.3; Python docs)", "O((*V* + *E*) lg *V*)", "*w* ≥ 0; settled vertices never re-processed", "Heap ≤ 1 + #relaxations entries"],
    ["**D-DK:** Dijkstra, own indexed binary heap with DECREASE-KEY (CLRS §6.5, §24.3)", "O((*V* + *E*) lg *V*)", "*w* ≥ 0", "Heap and position index, Θ(*V*)"],
    ["**D-ARR:** Dijkstra, array priority queue (CLRS p. 662)", "O(*V*^{2} + *E*)", "*w* ≥ 0", "Θ(*V*)"],
    ["**BF-CLRS:** BELLMAN-FORD, |*V*| − 1 passes then a check (CLRS §24.1)", "Θ(*VE*)", "Any weights; detects reachable negative cycles", "Θ(*V*)"],
    ["**BF-EARLY:** Bellman–Ford with early termination", "O(*VE*); Θ(*E*) best", "As BF-CLRS", "Θ(*V*)"],
    ["**BF-FIFO:** queue-based Bellman–Ford (label-correcting; Cherkassky et al., 1996)", "O(*VE*)", "As BF-CLRS; cycle detection by path-length counter", "Θ(*V*)"],
    ["**Oracle:** SciPy `csgraph` (Dijkstra / Johnson), compiled", "Not timed", "Reference answers only", "n/a"],
], [5.6, 2.9, 5.0, 3.7], size=8.5)

doc.add_heading("6. Proofs and complexity analysis to be provided", level=1)
bullet(doc, "**Correctness:** relaxation properties (triangle inequality, upper bound, convergence, path relaxation; CLRS §24.5); Bellman–Ford correctness and negative-cycle detection (Lemma 24.2, Theorem 24.4); soundness of early termination (a pass with no change certifies the triangle inequality on every arc); soundness and completeness of the FIFO variant's path-length counter (own proof); Dijkstra's loop invariant (Theorem 24.6) and an explicit counterexample showing exactly where it breaks with a negative arc.")
bullet(doc, "**Complexity:** aggregate analysis of Dijkstra with each priority queue; Θ(*VE*) for BF-CLRS with exact count (|*V*| − 1)|*E*|; pass bound *h* + 1 for early termination; exact counts on the reverse-ordered chain; heap-size bounds; why the potential reweighting *w*′(*u*, *v*) = *w*(*u*, *v*) + *h*(*u*) − *h*(*v*) preserves all cycle weights (so no negative cycle can arise) and shortest-path trees.")
para(doc, "Established theorems will be cited; the student's own derivations will be marked as such and kept separate from measurements.", align=J)

doc.add_heading("7. Workloads, metrics and experimental protocol", level=1)
para(doc, "**Families** (seeded `random.Random`; every seed recorded; edge order for Bellman–Ford shuffled and recorded): (a) **rand**, *m* = 4*n* distinct random arcs, weights uniform in 1..100; (b) **grid**, √*n* × √*n* grid with arcs both ways between neighbours (road-like, long hop paths); (c) **dense**, *G*(*n*, *p* = 0.25) (Gilbert, 1959); (d) **neg**, `rand` reweighted with potentials *h*(*v*) ~ U{0..*H*}, *H* = 100 (about 16% negative arcs, no negative cycle by construction); (e) **chain**, a unit-weight path whose arcs are listed in reverse order (adversarial for pass-based Bellman–Ford). Two further experiments: a **sweep** of *H* ∈ {0, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000} at *n* = 1,024 (100 graphs each), and **negative-cycle** graphs (neg plus a reachable 3-cycle of weight −1).", align=J)
para(doc, "**Sizes:** *n* = 2^{8}..2^{16} (rand, neg), 2^{8}..2^{16} in steps of 4× (grid), 2^{7}..2^{11} (dense), 2^{8}..2^{13} (chain). Quadratic configurations stop when the predicted next median exceeds a pre-declared cap of 5 s; every cap is logged and reported.", align=J)
para(doc, "**Metrics:** time (`time.perf_counter_ns`, garbage collector off during the call); peak traced memory (`tracemalloc`, separate runs); exact operation counts; correctness and error statistics against the oracle. Counters are kept out of inner loops wherever the count can be derived exactly, and their residual overhead is measured in an ablation against uncounted copies.", align=J)
para(doc, "**Protocol:** fresh graph per trial; one untimed warm-up per configuration; algorithm order shuffled per trial; at least 20 trials (5 for memory); medians, IQRs and bootstrap 95% intervals; log–log regression for growth; all raw CSV files kept. Environment: the same Windows 11 laptop and CPython 3.15.1 virtual environment as Project 1, recorded automatically in `environment.json`.", align=J)

doc.add_heading("8. Tools, risks, assumptions and anticipated limitations", level=1)
para(doc, "**Tools:** Python 3.15, pytest, `time`, `tracemalloc`, `statistics`, NumPy, pandas, Matplotlib, SciPy (oracle only), Git; Microsoft Word and PowerPoint for documents.", align=J)
table(doc, ["Risk", "Mitigation"], [
    ["Quadratic Bellman–Ford and array Dijkstra are too slow at large *n*", "Pilot-based size ladder; pre-declared 5 s cap; caps reported, never silently omitted"],
    ["Operation counters slow the code they measure (the pilot found 60% overhead when Bellman–Ford counted every arc check)", "Derive counts outside inner loops (checks = passes × |*E*|); measure residual overhead by ablation"],
    ["Oracle mistakes (SciPy drops zero-weight arcs in some conversions)", "Zero weights encoded with a sentinel; second oracle (path enumeration) on tiny graphs; unit tests on CLRS Figures 24.4 and 24.6"],
    ["Comparing C-accelerated `heapq` with pure-Python code", "Stated explicitly; operation counts reported alongside times"],
    ["Timing noise", "Repeated trials, medians and IQRs, GC off, randomised order, environment record"],
], [6.2, 11.0], size=8.5)
para(doc, "**Assumptions:** integer weights; source 0; vertices unreachable from the source are part of the input; the Mersenne Twister generator is adequate for workload generation. **Limitations:** synthetic graphs only (no real road networks); one machine; `tracemalloc` sees Python-heap allocations only; Fibonacci heaps, Goldberg–Radzik and recent near-linear negative-weight algorithms are discussed but not implemented.", align=J)

doc.add_heading("Initial bibliography (APA 7th edition)", level=1)
for k in ["Bellman (1958)", "Cherkassky et al. (1996)", "Cormen et al. (2009)", "Dijkstra (1959)", "Ford (1956)",
          "Fredman & Tarjan (1987)", "Gilbert (1959)", "Johnson, D. B. (1977)", "Johnson, D. S. (2002)", "McGeoch (2012)",
          "Virtanen et al. (2020)"]:
    hanging(doc, BY_KEY[k]["apa"], size=8.5)
para(doc, "DOIs checked against Crossref and URLs checked on 10 December 2026. Full verification follows in Phase 2.", size=8, italic=True)

doc.core_properties.title = "CICS 723 Research Proposal: Dijkstra versus Bellman-Ford"
doc.core_properties.author = "Adeleke Joseph"
doc.save(OUT)
print("saved", OUT)
