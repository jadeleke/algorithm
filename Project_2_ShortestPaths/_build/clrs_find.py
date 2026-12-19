"""Find printed page numbers in CLRS (3rd ed.) where a phrase occurs. PDF page index i -> printed = i + 1 - 21."""
import sys
import pymupdf

d = pymupdf.open(r"C:\Users\akdel\Documents\Algorithm\Cormen Introduction to Algorithms.pdf")
lo, hi = int(sys.argv[1]), int(sys.argv[2])
for phrase in sys.argv[3:]:
    hits = []
    for printed in range(lo, hi + 1):
        t = " ".join(d[printed + 20].get_text().split())
        if phrase.lower() in t.lower():
            hits.append(printed)
    print(f"{phrase!r}: {hits}")
