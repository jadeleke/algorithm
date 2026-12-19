"""Verified sources for Project 2 (APA 7th). Every DOI was resolved against the Crossref REST API on
10 December 2026 (see 02_Literature_Review/Reference_Verification_Log.csv); every URL returned HTTP 200 on that date.

Fields: key, apa, kind, identifier, verification, theme, contribution, use_in_study
"""

S = []


def add(key, apa, kind, ident, verification, theme, contribution, use):
    S.append(dict(key=key, apa=apa, kind=kind, id=ident, verification=verification, theme=theme,
                  contribution=contribution, use=use))


CR = "Crossref metadata matched (authors, year, title, venue, pages)"

add("Bannister & Eppstein (2012)",
    "Bannister, M. J., & Eppstein, D. (2012). Randomized speedup of the Bellman–Ford algorithm. In *2012 Proceedings of the Ninth Workshop on Analytic Algorithmics and Combinatorics (ANALCO)* (pp. 41–47). SIAM. https://doi.org/10.1137/1.9781611973020.6",
    "Conference paper", "10.1137/1.9781611973020.6", CR, "Bellman–Ford engineering",
    "Shows that processing vertices in a random order within Yen's variant reduces the expected worst-case number of relaxation passes by a further constant factor.",
    "Evidence that the processing order of Bellman–Ford matters; motivates recording and shuffling the edge order.")
add("Bast et al. (2016)",
    "Bast, H., Delling, D., Goldberg, A., Müller-Hannemann, M., Pajor, T., Sanders, P., Wagner, D., & Werneck, R. F. (2016). Route planning in transportation networks. In L. Kliemann & P. Sanders (Eds.), *Algorithm engineering* (Lecture Notes in Computer Science, Vol. 9220, pp. 19–80). Springer. https://doi.org/10.1007/978-3-319-49487-6_2",
    "Survey chapter", "10.1007/978-3-319-49487-6_2", "Crossref matched authors, year, title, pages; editors and LNCS volume number are not in Crossref and were taken from standard catalogue knowledge (re-check against the Springer page)", "Applications and engineering",
    "Surveys speed-up techniques for road networks, all built on Dijkstra's algorithm as the baseline query method.",
    "Context: grid-like sparse graphs as a stand-in for road networks; Dijkstra as the practical baseline.")
add("Bellman (1958)",
    "Bellman, R. (1958). On a routing problem. *Quarterly of Applied Mathematics, 16*(1), 87–90. https://doi.org/10.1090/qam/102435",
    "Journal article (primary)", "10.1090/qam/102435", CR, "Origins",
    "Formulates shortest routes as the solution of a functional equation solved by successive approximation, the basis of the Bellman–Ford method.",
    "Primary source for Bellman–Ford; the FIFO variant follows the successive-approximation idea.")
add("Bernstein et al. (2022)",
    "Bernstein, A., Nanongkai, D., & Wulff-Nilsen, C. (2022). Negative-weight single-source shortest paths in near-linear time. In *2022 IEEE 63rd Annual Symposium on Foundations of Computer Science (FOCS)* (pp. 600–611). IEEE. https://doi.org/10.1109/FOCS54457.2022.00063",
    "Conference paper", "10.1109/FOCS54457.2022.00063", CR, "Recent theory (negative weights)",
    "Gives a randomised near-linear-time algorithm for single-source shortest paths with negative integer weights.",
    "Shows that Bellman–Ford's O(VE) bound is not the frontier for integer weights; discussed as future work.")
add("Cherkassky et al. (1996)",
    "Cherkassky, B. V., Goldberg, A. V., & Radzik, T. (1996). Shortest paths algorithms: Theory and experimental evaluation. *Mathematical Programming, 73*(2), 129–174. https://doi.org/10.1007/BF02592101",
    "Journal article (experimental)", "10.1007/BF02592101", CR, "Experimental evaluation",
    "Implements and benchmarks a wide range of label-setting and label-correcting codes on generated families (grids, random graphs, hard instances); finds no single best code and strong family dependence, especially for Bellman–Ford-type methods.",
    "Closest prior experimental study; source of the grid and random families and of the FIFO Bellman–Ford variant.")
add("Cormen et al. (2009)",
    "Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2009). *Introduction to algorithms* (3rd ed.). MIT Press.",
    "Textbook", "ISBN 978-0-262-03384-8", "Local PDF copy read; section and page numbers checked against it (printed page + 21 = PDF page)", "Core theory",
    "Ch. 24: relaxation and its properties (pp. 648–650), BELLMAN-FORD (§24.1, pp. 651–655, Lemma 24.2, Theorem 24.4), DIJKSTRA (§24.3, pp. 658–662, Theorem 24.6), proofs (§24.5, pp. 671–676); §6.5 priority queues (pp. 162–165); Problem 24-1 Yen's improvement (p. 678).",
    "Primary theoretical source: pseudocode, correctness proofs, running-time analysis.")
add("Dial (1969)",
    "Dial, R. B. (1969). Algorithm 360: Shortest-path forest with topological ordering [H]. *Communications of the ACM, 12*(11), 632–633. https://doi.org/10.1145/363269.363610",
    "Journal article (primary)", "10.1145/363269.363610", CR, "Priority-queue variants",
    "Bucket-based implementation of Dijkstra's method for small integer arc lengths.",
    "Alternative priority structure for integer weights; discussed, not implemented.")
add("Dijkstra (1959)",
    "Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik, 1*(1), 269–271. https://doi.org/10.1007/BF01386390",
    "Journal article (primary)", "10.1007/BF01386390", CR, "Origins",
    "Introduces the label-setting method for the shortest path between two nodes with non-negative lengths (and a minimum spanning tree method).",
    "Primary source for Dijkstra's algorithm and its non-negativity precondition.")
add("Duan et al. (2025)",
    "Duan, R., Mao, J., Mao, X., Shu, X., & Yin, L. (2025). Breaking the sorting barrier for directed single-source shortest paths. In *Proceedings of the 57th Annual ACM Symposium on Theory of Computing* (pp. 36–44). ACM. https://doi.org/10.1145/3717823.3718179",
    "Conference paper", "10.1145/3717823.3718179", CR, "Recent theory (non-negative weights)",
    "Gives a deterministic O(m log^(2/3) n) algorithm for directed SSSP with non-negative real weights in the comparison–addition model, beating Dijkstra with Fibonacci heaps on sparse graphs.",
    "Shows that Dijkstra's O(m + n log n) is not optimal for sparse directed graphs; context for the asymptotic discussion.")
add("Fineman (2024)",
    "Fineman, J. T. (2024). Single-source shortest paths with negative real weights in Õ(mn^(8/9)) time. In *Proceedings of the 56th Annual ACM Symposium on Theory of Computing* (pp. 3–14). ACM. https://doi.org/10.1145/3618260.3649614",
    "Conference paper", "10.1145/3618260.3649614", CR, "Recent theory (negative weights)",
    "First strongly polynomial algorithm to beat Bellman–Ford's O(mn) bound for negative real weights (randomised).",
    "Context: the O(VE) bound analysed here was the best for real weights for decades.")
add("Ford (1956)",
    "Ford, L. R., Jr. (1956). *Network flow theory* (RAND Paper P-923). RAND Corporation. https://www.rand.org/pubs/papers/P923.html",
    "Technical report (primary)", "RAND P-923", "Publisher page returned HTTP 200 on 10 Dec 2026; title, author, year and series number matched", "Origins",
    "Early statement of the arc-correction (relaxation) procedure for shortest paths.",
    "Primary source for the 'Ford' in Bellman–Ford and for relaxation.")
add("Fredman & Tarjan (1987)",
    "Fredman, M. L., & Tarjan, R. E. (1987). Fibonacci heaps and their uses in improved network optimization algorithms. *Journal of the ACM, 34*(3), 596–615. https://doi.org/10.1145/28869.28874",
    "Journal article", "10.1145/28869.28874", CR, "Priority-queue variants",
    "Introduces Fibonacci heaps with O(1) amortised DECREASE-KEY, giving Dijkstra in O(E + V log V).",
    "Theoretical alternative to the binary heaps measured here; explains why DECREASE-KEY cost matters.")
add("Georges et al. (2007)",
    "Georges, A., Buytaert, D., & Eeckhout, L. (2007). Statistically rigorous Java performance evaluation. In *Proceedings of the 22nd Annual ACM SIGPLAN Conference on Object-Oriented Programming Systems, Languages and Applications* (pp. 57–76). ACM. https://doi.org/10.1145/1297027.1297033",
    "Conference paper", "10.1145/1297027.1297033", CR, "Methodology",
    "Shows that single-run or best-of comparisons of managed-runtime performance can mislead; recommends repeated measurement and confidence intervals.",
    "Justifies repeated trials, medians, IQRs and bootstrap intervals.")
add("Gilbert (1959)",
    "Gilbert, E. N. (1959). Random graphs. *The Annals of Mathematical Statistics, 30*(4), 1141–1144. https://doi.org/10.1214/aoms/1177706098",
    "Journal article (primary)", "10.1214/aoms/1177706098", CR, "Workloads",
    "Defines the G(n, p) random graph model in which each edge is present independently with probability p.",
    "Model for the dense workload family.")
add("Goldberg (1995)",
    "Goldberg, A. V. (1995). Scaling algorithms for the shortest paths problem. *SIAM Journal on Computing, 24*(3), 494–504. https://doi.org/10.1137/S0097539792231179",
    "Journal article", "10.1137/S0097539792231179", CR, "Negative weights (integer)",
    "Gives an O(√V E log N) scaling algorithm for integer weights at least −N.",
    "Context for the negative-weight discussion.")
add("Goldberg & Radzik (1993)",
    "Goldberg, A. V., & Radzik, T. (1993). A heuristic improvement of the Bellman–Ford algorithm. *Applied Mathematics Letters, 6*(3), 3–6. https://doi.org/10.1016/0893-9659(93)90022-F",
    "Journal article", "10.1016/0893-9659(93)90022-F", CR, "Bellman–Ford engineering",
    "Orders each pass by a topological sort of the current admissible graph, keeping the O(VE) bound while often reducing work greatly in practice.",
    "Engineered Bellman–Ford alternative; discussed as an extension.")
add("Haeupler et al. (2024)",
    "Haeupler, B., Hladík, R., Rozhoň, V., Tarjan, R. E., & Tětek, J. (2024). Universal optimality of Dijkstra via beyond-worst-case heaps. In *2024 IEEE 65th Annual Symposium on Foundations of Computer Science (FOCS)* (pp. 2099–2130). IEEE. https://doi.org/10.1109/FOCS61266.2024.00125",
    "Conference paper", "10.1109/FOCS61266.2024.00125", CR, "Recent theory (non-negative weights)",
    "Proves that Dijkstra's algorithm with a suitably designed heap is universally optimal for the problem of ordering vertices by distance.",
    "Shows that the heap, not the algorithmic idea, is where Dijkstra's cost lies; motivates comparing heap implementations.")
add("Johnson, D. B. (1973)",
    "Johnson, D. B. (1973). A note on Dijkstra's shortest path algorithm. *Journal of the ACM, 20*(3), 385–388. https://doi.org/10.1145/321765.321768",
    "Journal article", "10.1145/321765.321768", CR, "Negative weights and Dijkstra",
    "Examines Dijkstra-style algorithms when some arc lengths are negative; a variant that re-scans vertices stays correct (without negative cycles) but its running time can grow exponentially.",
    "Explains why the CLRS settled-set Dijkstra is fast but wrong under negative arcs, and why 'fixing' it by re-insertion is not free.")
add("Johnson, D. B. (1977)",
    "Johnson, D. B. (1977). Efficient algorithms for shortest paths in sparse networks. *Journal of the ACM, 24*(1), 1–13. https://doi.org/10.1145/321992.321993",
    "Journal article", "10.1145/321992.321993", CR, "Negative weights (reweighting)",
    "Uses vertex potentials to reweight arcs so that all become non-negative, allowing Dijkstra to be used after one Bellman–Ford run (all-pairs in sparse graphs).",
    "The negative-weight generator applies the same potential transformation in reverse.")
add("Johnson, D. S. (2002)",
    "Johnson, D. S. (2002). A theoretician's guide to the experimental analysis of algorithms. In M. H. Goldwasser, D. S. Johnson, & C. C. McGeoch (Eds.), *Data structures, near neighbor searches, and methodology: Fifth and sixth DIMACS implementation challenges* (pp. 215–250). American Mathematical Society. https://doi.org/10.1090/dimacs/059/11",
    "Book chapter", "10.1090/dimacs/059/11", CR, "Methodology",
    "Practical rules for experimental algorithmics: state questions first, use diverse and adversarial instances, report variation and keep data.",
    "Experimental protocol.")
add("Kalibera & Jones (2013)",
    "Kalibera, T., & Jones, R. (2013). Rigorous benchmarking in reasonable time. In *Proceedings of the 2013 International Symposium on Memory Management* (pp. 63–74). ACM. https://doi.org/10.1145/2464157.2464160",
    "Conference paper", "10.1145/2464157.2464160", CR, "Methodology",
    "Shows how to plan repetitions so that benchmark comparisons carry meaningful uncertainty estimates.",
    "Justifies the number of trials and the reporting of dispersion.")
add("Larkin et al. (2014)",
    "Larkin, D. H., Sen, S., & Tarjan, R. E. (2014). A back-to-basics empirical study of priority queues. In *2014 Proceedings of the Sixteenth Workshop on Algorithm Engineering and Experiments (ALENEX)* (pp. 61–72). SIAM. https://doi.org/10.1137/1.9781611973198.7",
    "Conference paper (experimental)", "10.1137/1.9781611973198.7", CR, "Priority-queue variants",
    "Benchmarks many heap implementations, including in Dijkstra-like workloads; simple implicit (array-based) heaps are generally competitive with structures that have better theoretical bounds.",
    "Motivates measuring a DECREASE-KEY heap against a lazy-deletion array heap rather than assuming the theory decides.")
add("McGeoch (2012)",
    "McGeoch, C. C. (2012). *A guide to experimental algorithmics*. Cambridge University Press. https://doi.org/10.1017/CBO9780511843747",
    "Book", "10.1017/CBO9780511843747", CR, "Methodology",
    "Textbook treatment of designing, running and analysing algorithm experiments, including counting operations as cost proxies.",
    "Separating operation counts from times; pilot studies; caps.")
add("Mehlhorn & Sanders (2008)",
    "Mehlhorn, K., & Sanders, P. (2008). *Algorithms and data structures: The basic toolbox*. Springer. https://doi.org/10.1007/978-3-540-77978-0",
    "Book", "10.1007/978-3-540-77978-0", "Crossref matched title, year, publisher (book record lists no authors; authors from standard catalogue knowledge)", "Core theory (secondary)",
    "Textbook chapter on shortest paths covering Dijkstra with different priority queues, Bellman–Ford and their implementation trade-offs.",
    "Secondary theoretical source used to cross-check CLRS.")
add("Mytkowicz et al. (2009)",
    "Mytkowicz, T., Diwan, A., Hauswirth, M., & Sweeney, P. F. (2009). Producing wrong data without doing anything obviously wrong! *ACM SIGPLAN Notices, 44*(3), 265–276. https://doi.org/10.1145/1508284.1508275",
    "Journal article", "10.1145/1508284.1508275", CR, "Methodology",
    "Demonstrates measurement bias from seemingly irrelevant setup details (e.g., environment size, link order).",
    "Threats to validity; randomised algorithm order per trial.")
add("Python Software Foundation (n.d.-a)",
    "Python Software Foundation. (n.d.-a). *heapq — Heap queue algorithm*. Python 3 documentation. Retrieved December 10, 2026, from https://docs.python.org/3/library/heapq.html",
    "Web documentation", "https://docs.python.org/3/library/heapq.html", "URL returned HTTP 200 on 10 Dec 2026", "Implementation",
    "Documents the binary-heap functions used by the lazy Dijkstra and notes that heapq offers no decrease-key; recommends marking stale entries instead.",
    "Basis of the lazy-deletion design.")
add("Python Software Foundation (n.d.-b)",
    "Python Software Foundation. (n.d.-b). *tracemalloc — Trace memory allocations*. Python 3 documentation. Retrieved December 10, 2026, from https://docs.python.org/3/library/tracemalloc.html",
    "Web documentation", "https://docs.python.org/3/library/tracemalloc.html", "URL returned HTTP 200 on 10 Dec 2026", "Implementation",
    "Documents Python-heap allocation tracing, including peak tracking.",
    "Memory measurement method.")
add("Schrijver (2012)",
    "Schrijver, A. (2012). On the history of the shortest path problem. In M. Grötschel (Ed.), *Optimization stories* (Documenta Mathematica, Extra Volume ISMP, pp. 155–167). EMS Press. https://doi.org/10.4171/dms/6/19",
    "Book chapter (history)", "10.4171/dms/6/19", "Crossref matched author, year, title, pages; editor name not in Crossref (re-check against the EMS Press page)", "Origins",
    "Traces the shortest-path problem and the parallel discoveries of Ford, Bellman, Moore and Dijkstra in the 1950s.",
    "Historical framing of the two algorithms.")
add("Tarjan (1983)",
    "Tarjan, R. E. (1983). *Data structures and network algorithms*. Society for Industrial and Applied Mathematics. https://doi.org/10.1137/1.9781611970265",
    "Book", "10.1137/1.9781611970265", CR, "Core theory (secondary)",
    "Presents shortest-path algorithms within a general labelling (scanning) framework that covers both label-setting and label-correcting methods.",
    "Unifying view used to compare Dijkstra and the FIFO Bellman–Ford variant.")
add("Thorup (1999)",
    "Thorup, M. (1999). Undirected single-source shortest paths with positive integer weights in linear time. *Journal of the ACM, 46*(3), 362–394. https://doi.org/10.1145/316542.316548",
    "Journal article", "10.1145/316542.316548", CR, "Recent theory (non-negative weights)",
    "Linear-time SSSP for undirected graphs with positive integer weights, avoiding a sorting bottleneck.",
    "Context: model assumptions (integer weights, RAM model) change the achievable bound.")
add("Virtanen et al. (2020)",
    "Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., Burovski, E., Peterson, P., Weckesser, W., Bright, J., van der Walt, S. J., Brett, M., Wilson, J., Millman, K. J., Mayorov, N., Nelson, A. R. J., Jones, E., Kern, R., Larson, E., … SciPy 1.0 Contributors. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261–272. https://doi.org/10.1038/s41592-019-0686-2",
    "Journal article (software)", "10.1038/s41592-019-0686-2", CR, "Implementation",
    "Describes SciPy, including the compiled csgraph shortest-path routines.",
    "Independent correctness oracle (scipy.sparse.csgraph).")
add("Yen (1970)",
    "Yen, J. Y. (1970). An algorithm for finding shortest routes from all source nodes to a given destination in general networks. *Quarterly of Applied Mathematics, 27*(4), 526–530. https://doi.org/10.1090/qam/253822",
    "Journal article", "10.1090/qam/253822", CR, "Bellman–Ford engineering",
    "Improves Bellman–Ford by alternating forward and backward vertex orders, roughly halving the number of passes in the worst case (cf. CLRS Problem 24-1).",
    "Shows that pass count, not only asymptotics, is a target of engineering; discussed as an extension.")

SOURCES = S
BY_KEY = {s["key"]: s for s in S}

# APA reference list sorted alphabetically
def apa_list():
    return [s["apa"] for s in sorted(S, key=lambda s: s["apa"].lower())]
