"""Verified sources for Project 3 (APA 7th). Every DOI was resolved against the Crossref REST API on
10 December 2026 (see 02_Literature_Review/Reference_Verification_Log.csv); every URL returned HTTP 200 on that date.

Fields: key, apa, kind, identifier, verification, theme, contribution, use_in_study
"""

S = []


def add(key, apa, kind, ident, verification, theme, contribution, use):
    S.append(dict(key=key, apa=apa, kind=kind, id=ident, verification=verification, theme=theme,
                  contribution=contribution, use=use))


CR = "Crossref metadata matched (authors, year, title, venue, pages)"
URL = "URL returned HTTP 200 on 10 Dec 2026"

add("Abboud et al. (2015)",
    "Abboud, A., Backurs, A., & Williams, V. V. (2015). Tight hardness results for LCS and other sequence similarity measures. In *2015 IEEE 56th Annual Symposium on Foundations of Computer Science* (pp. 59–78). IEEE. https://doi.org/10.1109/FOCS.2015.14",
    "Conference paper", "10.1109/FOCS.2015.14", CR, "Lower bounds",
    "Extends the conditional quadratic lower bound to LCS and related similarity measures, under SETH and related conjectures.",
    "With Backurs and Indyk, explains why the study compares quadratic algorithms only.")
add("Backurs & Indyk (2018)",
    "Backurs, A., & Indyk, P. (2018). Edit distance cannot be computed in strongly subquadratic time (unless SETH is false). *SIAM Journal on Computing, 47*(3), 1087–1097. https://doi.org/10.1137/15M1053128",
    "Journal article", "10.1137/15M1053128", CR + "; conference version STOC 2015, pp. 51–58, https://doi.org/10.1145/2746539.2746612, also verified", "Lower bounds",
    "Proves that an O(n^(2−ε)) algorithm for edit distance would refute the Strong Exponential Time Hypothesis.",
    "Justifies treating Θ(mn) as the practical target; frames the Discussion of what 'faster' can mean.")
add("Bachmann (2025)",
    "Bachmann, M. (2025). *RapidFuzz* (Version 3.14.7) [Computer software]. https://github.com/rapidfuzz/RapidFuzz",
    "Software", "https://github.com/rapidfuzz/RapidFuzz", URL + "; version and author taken from the installed package metadata (pip show rapidfuzz)", "Implementation",
    "C++ library with Python bindings for string metrics, including Levenshtein distance computed with bit-parallel algorithms.",
    "Independent correctness oracle and a compiled reference line on the timing plots.")
add("Bellman (1957)",
    "Bellman, R. (1957). *Dynamic programming*. Princeton University Press.",
    "Book (primary)", "Reprint DOI 10.1515/9781400835386 (2010)", "Crossref record of the 2010 Princeton reprint matched (author, title, publisher)", "Dynamic programming",
    "Founding text of dynamic programming: optimal decisions built from optimal solutions to subproblems.",
    "Origin of the optimal-substructure idea used in the recurrence.")
add("Bringmann & Künnemann (2015)",
    "Bringmann, K., & Künnemann, M. (2015). Quadratic conditional lower bounds for string problems and dynamic time warping. In *2015 IEEE 56th Annual Symposium on Foundations of Computer Science* (pp. 79–97). IEEE. https://doi.org/10.1109/FOCS.2015.15",
    "Conference paper", "10.1109/FOCS.2015.15", CR + " (Crossref spells the second author 'Kunnemann')", "Lower bounds",
    "Shows that quadratic lower bounds under SETH hold even for binary strings and for dynamic time warping.",
    "Supports including the binary alphabet family as a hard case, not an easy one.")
add("Cormen et al. (2009)",
    "Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2009). *Introduction to algorithms* (3rd ed.). MIT Press.",
    "Textbook", "ISBN 978-0-262-03384-8", "Local PDF copy read; section and page numbers checked against it (printed page + 21 = PDF page)", "Core theory",
    "Ch. 15: elements of dynamic programming (optimal substructure, overlapping subproblems, pp. 378–389), top-down memoisation versus bottom-up tabulation (pp. 365, 387–388), LCS (§15.4, pp. 390–396) and Problem 15-5 on edit distance (pp. 406–408).",
    "Primary reference for the strategies compared, the recurrence, and the space-reduction exercise.")
add("Damerau (1964)",
    "Damerau, F. J. (1964). A technique for computer detection and correction of spelling errors. *Communications of the ACM, 7*(3), 171–176. https://doi.org/10.1145/363958.363994",
    "Journal article (primary)", "10.1145/363958.363994", CR, "Origins and variants",
    "Observes that most spelling errors are a single insertion, deletion, substitution or transposition of adjacent letters.",
    "Motivates the edit model; transpositions (Damerau–Levenshtein) are noted as out of scope.")
add("Georges et al. (2007)",
    "Georges, A., Buytaert, D., & Eeckhout, L. (2007). Statistically rigorous Java performance evaluation. In *Proceedings of the 22nd Annual ACM SIGPLAN Conference on Object-Oriented Programming Systems, Languages and Applications* (pp. 57–76). ACM. https://doi.org/10.1145/1297027.1297033",
    "Conference paper", "10.1145/1297027.1297033", CR, "Methodology",
    "Shows that single-run or best-of comparisons on managed runtimes can mislead; recommends repeated runs and confidence intervals.",
    "Basis for repeated trials, medians, IQRs and bootstrap intervals.")
add("Gusfield (1997)",
    "Gusfield, D. (1997). *Algorithms on strings, trees, and sequences: Computer science and computational biology*. Cambridge University Press. https://doi.org/10.1017/CBO9780511574931",
    "Book", "10.1017/CBO9780511574931", CR, "Core theory (secondary)",
    "Standard text on string algorithms; treats edit distance, alignment, the DP table, traceback and linear-space alignment.",
    "Secondary reference for traceback and for the Hirschberg divide-and-conquer argument.")
add("Hirschberg (1975)",
    "Hirschberg, D. S. (1975). A linear space algorithm for computing maximal common subsequences. *Communications of the ACM, 18*(6), 341–343. https://doi.org/10.1145/360825.360861",
    "Journal article (primary)", "10.1145/360825.360861", CR, "Space reduction",
    "Recovers an optimal LCS in linear space and quadratic time by divide and conquer on forward and reverse score rows.",
    "Primary source for the Hirschberg variant implemented and for the ≤ 2mn cell bound tested.")
add("Hirschberg (1977)",
    "Hirschberg, D. S. (1977). Algorithms for the longest common subsequence problem. *Journal of the ACM, 24*(4), 664–675. https://doi.org/10.1145/322033.322044",
    "Journal article", "10.1145/322033.322044", CR, "Output-sensitive algorithms",
    "Gives LCS algorithms whose cost depends on the length of the answer, faster when the strings are similar.",
    "Background for the similarity-dependent behaviour examined in the sweep.")
add("Johnson, D. S. (2002)",
    "Johnson, D. S. (2002). A theoretician's guide to the experimental analysis of algorithms. In M. H. Goldwasser, D. S. Johnson, & C. C. McGeoch (Eds.), *Data structures, near neighbor searches, and methodology: Fifth and sixth DIMACS implementation challenges* (pp. 215–250). American Mathematical Society. https://doi.org/10.1090/dimacs/059/11",
    "Book chapter", "10.1090/dimacs/059/11", CR, "Methodology",
    "Practical rules for experimental algorithmics: state questions first, use diverse and adversarial instances, report variation and keep data.",
    "Shapes the pre-registered predictions and the choice of workload families.")
add("Kalibera & Jones (2013)",
    "Kalibera, T., & Jones, R. (2013). Rigorous benchmarking in reasonable time. In *Proceedings of the 2013 International Symposium on Memory Management* (pp. 63–74). ACM. https://doi.org/10.1145/2464157.2464160",
    "Conference paper", "10.1145/2464157.2464160", CR, "Methodology",
    "Shows how to plan repetitions so that benchmark comparisons carry meaningful uncertainty estimates.",
    "Supports the number of trials and the reporting of intervals.")
add("Kruskal (1983)",
    "Kruskal, J. B. (1983). An overview of sequence comparison: Time warps, string edits, and macromolecules. *SIAM Review, 25*(2), 201–237. https://doi.org/10.1137/1025045",
    "Survey article", "10.1137/1025045", CR, "History and survey",
    "Surveys the independent discovery of the edit-distance recurrence in speech processing, computer science and molecular biology.",
    "Historical context: the same DP was found many times, for different purposes.")
add("Landau & Vishkin (1989)",
    "Landau, G. M., & Vishkin, U. (1989). Fast parallel and serial approximate string matching. *Journal of Algorithms, 10*(2), 157–169. https://doi.org/10.1016/0196-6774(89)90010-2",
    "Journal article", "10.1016/0196-6774(89)90010-2", CR, "Output-sensitive algorithms",
    "Computes k-differences matching in O(kn) time using diagonal transitions accelerated by constant-time longest-common-extension queries.",
    "Shows how matching characters can be skipped in bulk; context for the match-shortcut memoisation.")
add("Levenshtein (1966)",
    "Levenshtein, V. I. (1966). Binary codes capable of correcting deletions, insertions, and reversals. *Soviet Physics Doklady, 10*(8), 707–710.",
    "Journal article (primary, translation)", "No DOI", "No DOI exists; bibliographic details checked against standard catalogue records (re-check volume and pages against a library catalogue)", "Origins and variants",
    "Introduces the distance between strings counted in insertions, deletions and substitutions, in the context of error-correcting codes.",
    "Definition of the problem studied.")
add("Masek & Paterson (1980)",
    "Masek, W. J., & Paterson, M. S. (1980). A faster algorithm computing string edit distances. *Journal of Computer and System Sciences, 20*(1), 18–31. https://doi.org/10.1016/0022-0000(80)90002-1",
    "Journal article", "10.1016/0022-0000(80)90002-1", CR, "Faster algorithms",
    "Uses the Four Russians technique to compute edit distance in O(n^2 / log n) time for constant-size alphabets.",
    "Best known worst-case improvement over Θ(n^2); out of scope but cited for completeness.")
add("McGeoch (2012)",
    "McGeoch, C. C. (2012). *A guide to experimental algorithmics*. Cambridge University Press. https://doi.org/10.1017/CBO9780511843747",
    "Book", "10.1017/CBO9780511843747", CR, "Methodology",
    "Textbook treatment of designing, running and analysing algorithm experiments, including counting operations as cost proxies.",
    "Basis for counting table cells and recursive calls as machine-independent costs.")
add("Michie (1968)",
    "Michie, D. (1968). “Memo” functions and machine learning. *Nature, 218*(5136), 19–22. https://doi.org/10.1038/218019a0",
    "Journal article (primary)", "10.1038/218019a0", CR, "Dynamic programming",
    "Introduces 'memo functions' that store and reuse previously computed results, the origin of the term memoisation.",
    "Primary source for the top-down strategy.")
add("Myers (1986)",
    "Myers, E. W. (1986). An O(ND) difference algorithm and its variations. *Algorithmica, 1*(1–4), 251–266. https://doi.org/10.1007/BF01840446",
    "Journal article", "10.1007/BF01840446", CR, "Output-sensitive algorithms",
    "Gives a greedy O(ND) algorithm for shortest edit scripts (insertions and deletions), where D is the edit distance; the basis of the Unix diff tool.",
    "Context for why similar strings can be compared much faster than random ones.")
add("Myers (1999)",
    "Myers, G. (1999). A fast bit-vector algorithm for approximate string matching based on dynamic programming. *Journal of the ACM, 46*(3), 395–415. https://doi.org/10.1145/316542.316550",
    "Journal article", "10.1145/316542.316550", CR, "Faster algorithms",
    "Encodes DP columns as bit vectors so that a whole column is updated with a few word operations.",
    "Explains the speed of the compiled reference (RapidFuzz uses bit-parallel methods).")
add("Myers & Miller (1988)",
    "Myers, E. W., & Miller, W. (1988). Optimal alignments in linear space. *Bioinformatics, 4*(1), 11–17. https://doi.org/10.1093/bioinformatics/4.1.11",
    "Journal article", "10.1093/bioinformatics/4.1.11", CR + " (journal then titled CABIOS)", "Space reduction",
    "Extends Hirschberg's linear-space method to alignments with affine gap costs.",
    "Shows the space-reduction technique generalises beyond unit costs.")
add("Mytkowicz et al. (2009)",
    "Mytkowicz, T., Diwan, A., Hauswirth, M., & Sweeney, P. F. (2009). Producing wrong data without doing anything obviously wrong! *ACM SIGPLAN Notices, 44*(3), 265–276. https://doi.org/10.1145/1508284.1508275",
    "Journal article", "10.1145/1508284.1508275", CR, "Methodology",
    "Demonstrates measurement bias from seemingly irrelevant setup details (e.g., environment size, link order).",
    "Motivates shuffling algorithm order and recording the environment.")
add("Navarro (2001)",
    "Navarro, G. (2001). A guided tour to approximate string matching. *ACM Computing Surveys, 33*(1), 31–88. https://doi.org/10.1145/375360.375365",
    "Survey article", "10.1145/375360.375365", CR, "History and survey",
    "Comprehensive survey of edit-distance-based matching: DP, automata, bit-parallelism and filtering, with experiments.",
    "Main survey for the related-work section.")
add("Needleman & Wunsch (1970)",
    "Needleman, S. B., & Wunsch, C. D. (1970). A general method applicable to the search for similarities in the amino acid sequence of two proteins. *Journal of Molecular Biology, 48*(3), 443–453. https://doi.org/10.1016/0022-2836(70)90057-4",
    "Journal article (primary)", "10.1016/0022-2836(70)90057-4", CR, "Origins and variants",
    "Introduces global sequence alignment by dynamic programming over a two-dimensional table.",
    "Shows the same table-filling idea in computational biology.")
add("Python Software Foundation (n.d.-a)",
    "Python Software Foundation. (n.d.-a). *functools — Higher-order functions and operations on callable objects*. Python 3 documentation. Retrieved December 10, 2026, from https://docs.python.org/3/library/functools.html",
    "Web documentation", "https://docs.python.org/3/library/functools.html", URL, "Implementation",
    "Documents functools.cache and lru_cache, Python's built-in memoisation decorators.",
    "Explains why the memo variants use an explicit dictionary (to count states) rather than the decorator.")
add("Python Software Foundation (n.d.-b)",
    "Python Software Foundation. (n.d.-b). *sys — System-specific parameters and functions*. Python 3 documentation. Retrieved December 10, 2026, from https://docs.python.org/3/library/sys.html",
    "Web documentation", "https://docs.python.org/3/library/sys.html", URL, "Implementation",
    "Documents sys.setrecursionlimit and the interpreter's recursion limit.",
    "The top-down variants recurse to depth m + n; the limit is raised explicitly.")
add("Python Software Foundation (n.d.-c)",
    "Python Software Foundation. (n.d.-c). *tracemalloc — Trace memory allocations*. Python 3 documentation. Retrieved December 10, 2026, from https://docs.python.org/3/library/tracemalloc.html",
    "Web documentation", "https://docs.python.org/3/library/tracemalloc.html", URL, "Implementation",
    "Documents Python-heap allocation tracing, including peak tracking.",
    "Measurement of peak working memory.")
add("Sellers (1974)",
    "Sellers, P. H. (1974). On the theory and computation of evolutionary distances. *SIAM Journal on Applied Mathematics, 26*(4), 787–793. https://doi.org/10.1137/0126070",
    "Journal article", "10.1137/0126070", CR, "Origins and variants",
    "Shows that the edit distance with suitable costs is a metric and gives the DP for computing it.",
    "Supports the metric properties used in the tests (symmetry, triangle inequality).")
add("Ukkonen (1985a)",
    "Ukkonen, E. (1985a). Algorithms for approximate string matching. *Information and Control, 64*(1–3), 100–118. https://doi.org/10.1016/S0019-9958(85)80046-2",
    "Journal article", "10.1016/S0019-9958(85)80046-2", CR, "Output-sensitive algorithms",
    "Shows that only a diagonal band of the DP table is needed when the distance is small, giving O(d · min(m, n)) time.",
    "Theoretical basis for expecting the match-shortcut memo to evaluate fewer states on similar strings.")
add("Ukkonen (1985b)",
    "Ukkonen, E. (1985b). Finding approximate patterns in strings. *Journal of Algorithms, 6*(1), 132–137. https://doi.org/10.1016/0196-6774(85)90023-9",
    "Journal article", "10.1016/0196-6774(85)90023-9", CR, "Output-sensitive algorithms",
    "Computes only the 'active' part of each DP column when searching for a pattern with at most k differences.",
    "Further evidence that the useful part of the table can be much smaller than mn.")
add("Wagner & Fischer (1974)",
    "Wagner, R. A., & Fischer, M. J. (1974). The string-to-string correction problem. *Journal of the ACM, 21*(1), 168–173. https://doi.org/10.1145/321796.321811",
    "Journal article (primary)", "10.1145/321796.321811", CR, "Core algorithm",
    "Gives the O(mn) dynamic-programming algorithm for edit distance with traceback of an optimal edit script.",
    "Primary source for the tabulation algorithm implemented.")

SOURCES = sorted(S, key=lambda s: s["apa"])
BY_KEY = {s["key"]: s for s in S}


def apa_list():
    return [s["apa"] for s in SOURCES]
