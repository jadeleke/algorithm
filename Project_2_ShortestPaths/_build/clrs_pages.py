"""Print the first lines of CLRS (3rd ed.) pages to confirm section/page citations. PDF page = printed + 21."""
import sys
import pymupdf

d = pymupdf.open(r"C:\Users\akdel\Documents\Algorithm\Cormen Introduction to Algorithms.pdf")
for arg in sys.argv[1:]:
    printed = int(arg)
    t = d[printed + 21 - 1].get_text()
    lines = [l.strip() for l in t.splitlines() if l.strip()][:5]
    print(printed, "|", " / ".join(lines)[:220])
