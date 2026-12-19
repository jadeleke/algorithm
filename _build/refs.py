"""Initial bibliography (APA 7th). DOIs verified against the Crossref REST API on 5 December 2026;
documentation URLs checked (HTTP 200) on the same date."""

REFERENCES = [
    "Bentley, J. L., & McIlroy, M. D. (1993). Engineering a sort function. *Software: Practice and Experience, 23*(11), 1249–1265. https://doi.org/10.1002/spe.4380231105",
    "Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2009). *Introduction to algorithms* (3rd ed.). MIT Press.",
    "Hoare, C. A. R. (1962). Quicksort. *The Computer Journal, 5*(1), 10–16. https://doi.org/10.1093/comjnl/5.1.10",
    "Johnson, D. S. (2002). A theoretician’s guide to the experimental analysis of algorithms. In M. H. Goldwasser, D. S. Johnson, & C. C. McGeoch (Eds.), *Data structures, near neighbor searches, and methodology: Fifth and sixth DIMACS implementation challenges* (pp. 215–250). American Mathematical Society. https://doi.org/10.1090/dimacs/059/11",
    "Knuth, D. E. (1998). *The art of computer programming: Vol. 3. Sorting and searching* (2nd ed.). Addison-Wesley.",
    "McGeoch, C. C. (2012). *A guide to experimental algorithmics*. Cambridge University Press. https://doi.org/10.1017/CBO9780511843747",
    "McIlroy, M. D. (1999). A killer adversary for quicksort. *Software: Practice and Experience, 29*(4), 341–344. https://doi.org/10.1002/(SICI)1097-024X(19990410)29:4<341::AID-SPE237>3.0.CO;2-R",
    "Musser, D. R. (1997). Introspective sorting and selection algorithms. *Software: Practice and Experience, 27*(8), 983–993. https://doi.org/10.1002/(SICI)1097-024X(199708)27:8<983::AID-SPE117>3.0.CO;2-#",
    "Python Software Foundation. (n.d.). *tracemalloc — Trace memory allocations*. Python 3 documentation. Retrieved December 5, 2026, from https://docs.python.org/3/library/tracemalloc.html",
    "Sedgewick, R. (1978). Implementing Quicksort programs. *Communications of the ACM, 21*(10), 847–857. https://doi.org/10.1145/359619.359631",
]

# Structured version for the tracker
REF_TABLE = [
    # key, citation, type, identifier, verification, role
    ("Bentley & McIlroy (1993)", "Engineering a sort function", "Journal article", "10.1002/spe.4380231105", "Crossref metadata matched (authors, year, vol 23(11), pp 1249–1265)", "Practical quicksort engineering; context for limitations"),
    ("Cormen et al. (2009)", "Introduction to algorithms (3rd ed.)", "Textbook", "ISBN 978-0-262-03384-8 (print); PDF supplied by student", "Local copy read; section/page numbers checked against PDF", "Primary theoretical source: §2.3, Ch 4, §5.3, Ch 7, §8.1"),
    ("Hoare (1962)", "Quicksort", "Journal article (primary)", "10.1093/comjnl/5.1.10", "Crossref metadata matched (vol 5(1), pp 10–16)", "Original Quick Sort paper"),
    ("Hoare (1961)", "Algorithm 64: Quicksort", "Journal article (primary)", "10.1145/366622.366644", "Crossref metadata matched (CACM 4(7), p 321)", "Earliest published Quick Sort (candidate for Phase 2)"),
    ("Johnson (2002)", "A theoretician's guide to the experimental analysis of algorithms", "Book chapter", "10.1090/dimacs/059/11", "Crossref metadata matched (pp 215–250); editors to be re-confirmed in Phase 2", "Experimental methodology"),
    ("Knuth (1998)", "TAOCP Vol. 3: Sorting and searching (2nd ed.)", "Book", "ISBN 0-201-89685-0", "Bibliographic details from standard catalogue knowledge; section numbers to be confirmed in Phase 2", "Classical analysis of comparison counts"),
    ("McGeoch (2012)", "A guide to experimental algorithmics", "Book", "10.1017/CBO9780511843747", "Crossref metadata matched", "Experimental methodology"),
    ("McIlroy (1999)", "A killer adversary for quicksort", "Journal article", "10.1002/(SICI)1097-024X(19990410)29:4<341::AID-SPE237>3.0.CO;2-R", "Crossref metadata matched (vol 29(4), pp 341–344)", "Adversarial inputs; limitations"),
    ("Musser (1997)", "Introspective sorting and selection algorithms", "Journal article", "10.1002/(SICI)1097-024X(199708)27:8<983::AID-SPE117>3.0.CO;2-#", "Crossref metadata matched (vol 27(8), pp 983–993)", "Hybrid sorting; future work"),
    ("Python Software Foundation (n.d.)", "tracemalloc documentation", "Web documentation", "https://docs.python.org/3/library/tracemalloc.html", "URL returned HTTP 200 on 5 Dec 2026", "Memory measurement method"),
    ("Sedgewick (1978)", "Implementing Quicksort programs", "Journal article", "10.1145/359619.359631", "Crossref metadata matched (CACM 21(10), pp 847–857)", "Quick Sort implementation and analysis"),
]
