import pymupdf, sys
d = pymupdf.open(sys.argv[1])
for i in [int(x) for x in sys.argv[3:]]:
    d[i].get_pixmap(dpi=70).save(f"{sys.argv[2]}_p{i+1}.png")
print(len(d))
