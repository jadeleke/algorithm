"""Phase 3: theoretical analysis for Project 2 (Word + figures).
Usage: python make_theory.py <03_Theoretical_Analysis folder>"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "04_Python_Project"))
from spbench.theory import negative_arc_probability  # noqa: E402

from docgen import new_document, para, bullet, table, code_block, figure, hanging, NAVY  # noqa: E402
from litdata import BY_KEY  # noqa: E402

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
FIG = OUT / "figures"; FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "Calibri", "font.size": 10})

# ---------------------------------------------------------------- figures
Hs = [0, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000]
fig, ax = plt.subplots(figsize=(6.2, 3.2), dpi=200)
ax.plot([max(h, 0.5) for h in Hs], [negative_arc_probability(h) for h in Hs], "o-", color="#1F3864")
ax.set_xscale("log"); ax.set_xlabel("Potential range H (log scale; H = 0 plotted at 0.5)")
ax.set_ylabel("P(arc is negative)"); ax.grid(alpha=0.3)
ax.axhline(0.5, ls="--", color="grey", lw=0.8); ax.text(0.6, 0.47, "limit 1/2 as H → ∞", color="grey", fontsize=8)
ax.set_title("T1. Expected share of negative arcs in the reweighted family", fontsize=10)
fig.tight_layout(); fig.savefig(FIG / "T1_negative_share.png"); plt.close(fig)

# counterexample diagram
fig, ax = plt.subplots(figsize=(5.6, 2.6), dpi=200)
pos = {0: (0, 0.5), 1: (2, 1), 2: (2, 0), 3: (4, 1)}
lab = {0: "s = 0", 1: "1", 2: "2", 3: "3"}
arcs = [(0, 1, "1"), (0, 2, "3"), (2, 1, "−3"), (1, 3, "1")]
for u, v, w in arcs:
    (x1, y1), (x2, y2) = pos[u], pos[v]
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", lw=1.4,
                color="#E76F51" if w.startswith("−") else "#1F3864", shrinkA=14, shrinkB=14))
    ax.text((x1 + x2) / 2 + 0.08, (y1 + y2) / 2 + 0.06, w, fontsize=11, color="#E76F51" if w.startswith("−") else "black")
for v, (x, y) in pos.items():
    ax.add_patch(plt.Circle((x, y), 0.2, color="#EEF2F8", ec="#1F3864", lw=1.5, zorder=3))
    ax.text(x, y, lab[v], ha="center", va="center", fontsize=9, zorder=4)
ax.text(0, -0.45, "Dijkstra settles 0, 1 (d=1), 3 (d=2), then 2 (d=3);\nrelaxing 2→1 lowers d[1] to 0 but 3 is never revisited: d[3]=2, δ=1.",
        fontsize=8.5, va="top")
ax.set_xlim(-0.5, 4.5); ax.set_ylim(-1.1, 1.4); ax.axis("off")
fig.tight_layout(); fig.savefig(FIG / "T2_counterexample.png"); plt.close(fig)

# ---------------------------------------------------------------- document
J = "justify"
doc = new_document(body_size=11, margins_cm=2.3, header_text="CICS 723 Theoretical Analysis, Project 2 (v1.0)")
p = para(doc, "Ghana Communication Technology University  |  CICS 723: Advanced Data Structures and Algorithms (PhD)", size=9, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
p = para(doc, "**Theoretical Analysis: Correctness, Complexity and Predictions for Dijkstra and Bellman–Ford**", size=15, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "Student: Adeleke Joseph   |   Student ID: 2627600012   |   Version 1.0, 10 December 2026", size=9, align="center", after=10)
H = lambda t, l=1: doc.add_heading(t, level=l)
P = lambda t: para(doc, t, align=J, after=6)
EQ = lambda t: para(doc, t, align="center", after=6)
B = lambda t: bullet(doc, t)

P("This document derives everything the experiment will test. Established results are cited to Cormen et al. (2009), abbreviated CLRS, with printed page numbers. Results marked **(own)** are the author's derivations for this project. Every numbered prediction at the end (P1–P12) is fixed before the confirmatory run and names the measurement that will test it.")

H("1. Model and assumptions")
B("**Graph.** *G* = (*V*, *E*) directed, *n* = |*V*|, *m* = |*E*|, no parallel arcs or self-loops; integer weights *w*: *E* → ℤ; source *s* = 0. Adjacency lists for Dijkstra and FIFO Bellman–Ford; a fixed arc list for pass-based Bellman–Ford, whose *order* is part of the input.")
B("**Cost model.** Word RAM: adding and comparing two labels, reading an arc and updating a label each cost O(1); ∞ + *w* = ∞. In CPython these operations are interpreted bytecode with a large constant; `heapq` operations run in C, so one heap operation costs much less than the same work in interpreted code. Time *bounds* refer to the RAM model; *measured times* are interpreted against it, not equated with it.")
B("**Shortest-path weights.** δ(*s*, *v*) = min{*w*(*p*) : *p* a path from *s* to *v*}, ∞ if none, and −∞ if a negative-weight cycle lies on some *s*–*v* walk (CLRS pp. 645–646). With no reachable negative cycle every δ(*s*, *v*) is attained by a simple path, hence by a path of at most *n* − 1 arcs.")
B("**Hop depth.** For reachable *v* let *k*(*v*) be the least number of arcs on any shortest *s*–*v* path, and *h* = max_{v} *k*(*v*) ≤ *n* − 1. *h* governs Bellman–Ford's pass count.")

H("2. Relaxation and its properties")
P("All six algorithms start from INITIALIZE-SINGLE-SOURCE (*v*.*d* = ∞, *v*.π = NIL, *s*.*d* = 0) and change labels only through RELAX(*u*, *v*, *w*): if *u*.*d* + *w*(*u*, *v*) < *v*.*d*, set *v*.*d* = *u*.*d* + *w*(*u*, *v*) and *v*.π = *u* (CLRS pp. 648–649). CLRS (p. 650, proofs in §24.5) establish, for any sequence of relaxations:")
B("**Upper-bound property:** *v*.*d* ≥ δ(*s*, *v*) always, and once equal it never changes.")
B("**Convergence property:** if *s* ⇝ *u* → *v* is a shortest path and *u*.*d* = δ(*s*, *u*) before RELAX(*u*, *v*), then afterwards *v*.*d* = δ(*s*, *v*).")
B("**Path-relaxation property:** if *p* = ⟨*v*_{0} = *s*, …, *v*_{k}⟩ is a shortest path and its arcs are relaxed in order (other relaxations may be interleaved), then *v*_{k}.*d* = δ(*s*, *v*_{k}).")
P("**Lemma 1 (own; walk witness).** At every moment, each finite label *v*.*d* equals the weight of some *s*–*v* walk. *Proof.* True after initialisation (the empty walk at *s*). A relaxation sets *v*.*d* = *u*.*d* + *w*(*u*, *v*), the weight of *u*'s witness walk extended by (*u*, *v*). ∎ The upper-bound property is the special case in which no negative cycle is reachable. Lemma 1 holds for *every* algorithm in the study, including Dijkstra used outside its precondition, which gives Corollary 6 below.")

H("3. Bellman–Ford and its variants")
code_block(doc, [
    "BELLMAN-FORD(G, w, s)                        BF-EARLY: same, but after each pass",
    "1  INITIALIZE-SINGLE-SOURCE(G, s)              if no label changed: return TRUE",
    "2  for i = 1 to |V| - 1",
    "3      for each edge (u, v) in G.E (fixed order)",
    "4          RELAX(u, v, w)",
    "5  for each edge (u, v) in G.E",
    "6      if v.d > u.d + w(u, v): return FALSE   // reachable negative cycle",
    "7  return TRUE",
], title="Pseudocode 1. CLRS BELLMAN-FORD (p. 651) and the early-termination variant")
P("**Theorem 2 (CLRS Lemma 24.2, Theorem 24.4).** If no negative cycle is reachable from *s*, then after |*V*| − 1 passes *v*.*d* = δ(*s*, *v*) for every *v*, and the algorithm returns TRUE; if one is reachable, it returns FALSE. *Sketch.* For reachable *v*, a shortest simple path has at most *n* − 1 arcs; pass *i* relaxes its *i*th arc after the (*i* − 1)th, so the path-relaxation property applies. Conversely, if the labels satisfied *v*.*d* ≤ *u*.*d* + *w*(*u*, *v*) on every arc of a reachable negative cycle *c*, summing around *c* would give 0 ≤ *w*(*c*) < 0.")
P("**Lemma 3 (own; early termination).** If a complete pass changes no label, the labels are final, no negative cycle is reachable, and returning TRUE is correct. *Proof.* A pass in which no RELAX succeeds certifies *v*.*d* ≤ *u*.*d* + *w*(*u*, *v*) for every arc. By the summation argument of Theorem 2, no reachable cycle is negative. Every label is then an upper bound attained by a walk (Lemma 1), and for any shortest path *s* = *v*_{0}, …, *v*_{k} = *v* induction along the path using the certified inequalities gives *v*.*d* ≤ δ(*s*, *v*); with the upper bound, equality. ∎")
P("**Lemma 4 (own; pass bound).** BF-EARLY performs at most min(*n* − 1, *h* + 1) passes. *Proof.* By path relaxation, after pass *i* every vertex with *k*(*v*) ≤ *i* has its final label, so after pass *h* all labels are final, pass *h* + 1 changes nothing, and Lemma 3 stops the loop. ∎ The bound can be far from tight: when the arc list happens to contain a shortest path's arcs in path order, one pass relaxes the whole path. With a uniformly shuffled arc list the expected progress per pass exceeds one arc, so *h* + 1 is an upper bound, not a prediction of the exact count.")
P("**FIFO variant.** BF-FIFO keeps a queue of vertices whose labels dropped since they were last scanned; scanning *u* relaxes all its out-arcs and enqueues each improved vertex not already queued. Each relaxation sets cnt[*v*] = cnt[*u*] + 1, and the algorithm reports a negative cycle as soon as cnt[*v*] ≥ *n*.")
P("**Lemma 5 (own; FIFO cycle detection is sound and complete).** (a) If cnt[*v*] ≥ *n* ever occurs, a negative cycle is reachable. (b) If a negative cycle is reachable, the counter eventually reaches *n*; if none is reachable, the algorithm stops with correct labels after O(*nm*) scans. *Proof.* (a) By the argument of Lemma 1, the current label of *v* is the weight of a walk *W* of exactly cnt[*v*] arcs, each prefix of which was the witness of the label of its end vertex at the time it was assigned, and these assignments happened in prefix order. If cnt[*v*] ≥ *n*, *W* repeats a vertex *x*: the shorter prefix *W*_{i} reached *x* at time *t*_{i} and the longer prefix *W*_{j} at a later time *t*_{j}. Labels only decrease, and the assignment at *t*_{j} was a strict decrease, so *w*(*W*_{j}) < *w*(*W*_{i}). The cycle between them weighs *w*(*W*_{j}) − *w*(*W*_{i}) < 0. (b) If a reachable negative cycle exists, the queue never empties: an empty queue would certify the triangle inequality on every arc, impossible by Theorem 2. Labels then decrease infinitely often, but walks with fewer than *n* arcs are finitely many, so some label must eventually come from a walk of ≥ *n* arcs. If no negative cycle is reachable, divide the run into rounds: round 0 scans *s*; round *r* + 1 scans the vertices enqueued during round *r*. Each round scans each vertex at most once, so costs O(*m*), and after round *r* every vertex with *k*(*v*) ≤ *r* is final (path relaxation), so at most *h* + 1 ≤ *n* rounds occur. ∎")

H("4. Dijkstra's algorithm")
code_block(doc, [
    "DIJKSTRA(G, w, s)                    D-LAZY (heapq)                D-ARR",
    "1  INITIALIZE-SINGLE-SOURCE(G, s)     Q = [(0, s)]                  Q = boolean 'done' array",
    "2  S = {} ; Q = G.V                   pop (d, u); skip if u in S    u = linear scan for min",
    "3  while Q != {}                      push (v.d, v) on improvement  label update is O(1)",
    "4      u = EXTRACT-MIN(Q); S = S + {u}",
    "5      for each v in G.Adj[u]",
    "6          RELAX(u, v, w)  // DECREASE-KEY if v in Q (D-DK)",
], title="Pseudocode 2. CLRS DIJKSTRA (p. 658) and the three priority-queue realisations")
P("**Theorem 6 (CLRS Theorem 24.6).** If *w*(*u*, *v*) ≥ 0 for every arc, then when *u* is added to *S*, *u*.*d* = δ(*s*, *u*). *Where non-negativity is used.* Take the first vertex *u* added with *u*.*d* ≠ δ(*s*, *u*) and a shortest path from *s* to *u*; let *y* be its first vertex outside *S* and *x* its predecessor. Then *y*.*d* = δ(*s*, *y*) by convergence, and **δ(s, y) ≤ δ(s, u) because the rest of the path from y to u has non-negative weight**. Since *u* was extracted before *y*, *u*.*d* ≤ *y*.*d*, so *u*.*d* ≤ δ(*s*, *u*), contradiction. The bold step is the only use of *w* ≥ 0.")
P("**Counterexample (own construction).** Figure T2 shows a four-vertex graph on which all three Dijkstra variants return *d*[3] = 2 while δ(*s*, 3) = 1. The negative arc 2 → 1 lowers the label of the already-settled vertex 1, but vertex 1 is never rescanned, so the improvement never reaches 3. This graph is a unit test in the code.")
figure(doc, FIG / "T2_counterexample.png", "Figure T2. Dijkstra's failure with one negative arc (red). Settled vertices are never rescanned.", 12.5)
P("**Corollary 7 (own; Dijkstra's errors are one-sided).** On any graph without a reachable negative cycle, every label returned by the three Dijkstra variants satisfies *v*.*d* ≥ δ(*s*, *v*). Wrong answers are always *overestimates*: the reported route exists but is not the shortest. *Proof.* Lemma 1 and the upper-bound property, which need no sign assumption. ∎ This is testable: every recorded error must be positive.")
P("**Corollary 8 (own).** On graphs with negative arcs, Dijkstra still settles each vertex at most once and scans each arc at most once, so its running-time bounds are unchanged; only correctness is lost. It cannot detect negative cycles, since it never revisits a settled vertex.")

H("5. Complexity and exact operation counts")
table(doc, ["Algorithm", "Time (RAM)", "Exact or bounding counts used as tests (own unless cited)", "Extra space"], [
    ["D-LAZY", "O((*n* + *m*) lg *n*)", "Arc scans = Σ_{u settled} outdeg(*u*); pushes = 1 + (relaxations of unsettled vertices) ≤ 1 + *m*; pops = pushes; stale pops = pops − settled", "Heap ≤ 1 + *m* tuples; Θ(*n*) labels"],
    ["D-DK", "O((*n* + *m*) lg *n*) (CLRS p. 662)", "Extracts = settled ≤ *n*; DECREASE-KEY ≤ *m*; arc scans as D-LAZY", "Heap + index Θ(*n*)"],
    ["D-ARR", "O(*n*^{2} + *m*) (CLRS p. 662)", "Scan steps = *n* × (iterations) ≤ *n*^{2}", "Θ(*n*)"],
    ["BF-CLRS", "Θ(*nm*) (CLRS p. 652)", "Arc checks = (*n* − 1)*m* exactly; final check ≤ *m*", "Θ(*n*)"],
    ["BF-EARLY", "O(*nm*); Ω(*m*)", "Passes ≤ min(*n* − 1, *h* + 1) (Lemma 4); checks = passes × *m*", "Θ(*n*)"],
    ["BF-FIFO", "O(*nm*) (Lemma 5)", "Rounds ≤ *h* + 1; scans ≤ (*h* + 1)*m*", "Θ(*n*) queue, counters"],
], [2.0, 3.0, 8.4, 3.2], size=8.5)
P("**Non-negative weights and reachability.** Every reachable vertex is settled exactly once and every vertex is settled only if reachable, so for all three Dijkstra variants the arc-scan count equals Σ_{u reachable} outdeg(*u*) exactly (own). This is identical across the variants and is checked in every run.")
P("**Sparse families.** With *m* = 4*n*, the heap variants are Θ(*n* lg *n*) and BF-CLRS performs exactly 4*n*(*n* − 1) checks, Θ(*n*^{2}). D-ARR is Θ(*n*^{2}) regardless of *m*. Doubling *n* should therefore multiply heap-Dijkstra time by slightly more than 2 (log–log slope ≈ 1.0–1.15 over the tested range) and BF-CLRS and D-ARR time by about 4 (slope ≈ 2).")
P("**Hop depth by family (own, heuristic where stated).** *Grid:* the far corner is 2(√*n* − 1) arcs from the source, so *h* ≥ 2(√*n* − 1) and BF-EARLY needs Θ(√*n*) passes in the worst arc order; with random order fewer may suffice, giving time between Θ(*n*) and Θ(*n*^{1.5}). *Random sparse graphs:* the hop diameter of a random digraph with average out-degree 4 grows logarithmically in *n* (a standard heuristic, not proved here), so passes should grow slowly. *Reverse chain:* *h* = *n* − 1 and each pass settles exactly one new vertex, so BF-EARLY and BF-CLRS both make (*n* − 1)^{2} checks plus *n* − 1 in the final check (the last pass still changes a label, so the check runs); BF-FIFO scans each arc once (*n* − 1 scans, *n* enqueues); D-LAZY makes *n* pushes and *n* pops.")
P("**Dense family.** *G*(*n*, 0.25) has E[*m*] = 0.25 *n*(*n* − 1). Heap Dijkstra is then O(*n*^{2} lg *n*) and D-ARR is Θ(*n*^{2}), so in the RAM model the array version wins for large *n*: CLRS (p. 662) note that the heap only helps when *m* = o(*n*^{2}/lg *n*).")

H("6. The negative-weight generator")
P("**Lemma 9 (after Johnson, 1977; own statement).** Let *w*′(*u*, *v*) = *w*(*u*, *v*) + *h*(*u*) − *h*(*v*) for any potentials *h*. Then (a) every cycle has the same weight under *w* and *w*′; (b) every *s*–*t* path's weight changes by the same constant *h*(*s*) − *h*(*t*); hence (c) shortest paths are the same paths under both weightings, and δ′(*s*, *t*) = δ(*s*, *t*) + *h*(*s*) − *h*(*t*). *Proof.* Along a walk *v*_{0}, …, *v*_{k} the potential terms telescope to *h*(*v*_{0}) − *h*(*v*_{k}), which is 0 for a cycle. ∎ Since the base weights are in 1..100, every cycle in the `neg` family has weight ≥ 2, so **no negative cycle can occur**, whatever the potentials.")
P("**Expected share of negative arcs (own).** With *w* ~ U{1, …, 100} and *h*(*u*), *h*(*v*) independent U{0, …, *H*}, an arc is negative when *w* < *h*(*v*) − *h*(*u*). Summing over the triangular distribution of *D* = *h*(*u*) − *h*(*v*) gives an exact probability, computed by `spbench.theory.negative_arc_probability` (Figure T1): 0 for *H* ≤ 1, 1.36% at *H* = 10, 16.34% at *H* = 100, 40.5% at *H* = 500, tending to 1/2 as *H* → ∞. The measured fraction in each sweep configuration must match this value within sampling error.")
figure(doc, FIG / "T1_negative_share.png", "Figure T1. Exact expected share of negative arcs as a function of the potential range H.", 13)
P("**What the potentials do to Dijkstra (own, interpretive).** Under *w*′ Dijkstra settles vertices in increasing order of *v*.*d* = (original label) − *h*(*v*) + *h*(*s*). When *H* is small relative to the base weights, few arcs are negative and errors should be rare. When *H* is large, the settling order is dominated by −*h*(*v*), not by true distance, so more labels are frozen too early. The exact shape of the error rate as a function of *H* is not derived here and is treated as an empirical question.")

H("7. Space")
P("All algorithms store Θ(*n*) labels and predecessors. D-DK adds a heap array and position index of *n* entries each. D-LAZY's heap holds Python tuples, one per push, and at most 1 + *m* at once, so its peak working memory can exceed D-DK's on graphs with many successful relaxations. BF-FIFO adds a queue (≤ *n* entries, since a queued vertex is not enqueued again), a membership array and the counter array. `tracemalloc` measures Python-level allocations made during the call (Python Software Foundation, n.d.-b); the graph itself is built before tracing begins and is not counted.")

H("8. Predictions fixed before the confirmatory run")
table(doc, ["#", "Prediction", "Test"], [
    ["P1", "All six algorithms match the oracle on every non-negative instance; the three Bellman–Ford variants match on every negative instance (Theorems 2 and 6, Lemmas 3 and 5)", "Correctness rate = 100%"],
    ["P2", "Every Dijkstra error on negative instances is an overestimate (Corollary 7)", "min(reported − true) > 0 over all wrong labels"],
    ["P3", "All three Bellman–Ford variants detect every reachable negative cycle; Dijkstra detects none", "Detection rate 100% / 0%"],
    ["P4", "Dijkstra's instance error rate is 0 at *H* ≤ 1 and rises with *H* up to *H* = 100", "Sweep, 100 graphs per *H*"],
    ["P5", "Measured negative-arc share equals the exact probability within sampling error", "Mean share vs Figure T1"],
    ["P6", "BF-CLRS checks = (*n* − 1)*m* in every run; Dijkstra arc scans = Σ_{reachable} outdeg on non-negative graphs", "Exact equality"],
    ["P7", "Reverse chain: exact counts of Section 5 for BF-CLRS, BF-EARLY, BF-FIFO and D-LAZY", "Exact equality"],
    ["P8", "BF-EARLY passes ≤ min(*n* − 1, *h* + 1) on every instance", "Bound check (h computed from the oracle tree)"],
    ["P9", "Sparse families: heap Dijkstra log–log time slope in [1.0, 1.25]; BF-CLRS and D-ARR in [1.85, 2.15]", "Slope 95% CI inside range"],
    ["P10", "Grid: BF-EARLY slope in [1.3, 1.7]; random: BF-EARLY slope in [1.0, 1.3]", "Slope 95% CI inside range"],
    ["P11", "D-LAZY faster than every Bellman–Ford variant at every *n* ≥ 2^{10} on rand and grid (claim C3)", "Medians, non-overlapping IQRs"],
    ["P12", "D-DK slower than D-LAZY at every size (C vs Python); D-LAZY uses more peak memory than D-DK at *n* ≥ 2^{12}; on dense graphs the RAM model favours D-ARR (exploratory)", "Medians; memory medians"],
], [1.0, 10.5, 5.2], size=8.5)

H("References")
for k in ["Cormen et al. (2009)", "Johnson, D. B. (1977)", "Python Software Foundation (n.d.-b)"]:
    hanging(doc, BY_KEY[k]["apa"], size=10)
doc.core_properties.title = "CICS 723 Project 2 Theoretical Analysis"
doc.core_properties.author = "Adeleke Joseph"
doc.save(OUT / "CICS723_P2_Theoretical_Analysis.docx")
print("saved theory")
