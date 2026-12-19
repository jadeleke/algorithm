import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from litdata import SOURCES

OUT = sys.argv[1]
NAVY = "1F3864"; ZEBRA = "EEF2F8"
thin = Side(style="thin", color="C9D1E0"); B = Border(left=thin, right=thin, top=thin, bottom=thin)
wb = Workbook(); ws = wb.active; ws.title = "Literature Matrix"
hdr = ["#", "Key", "APA 7 reference", "Type", "Peer-reviewed", "Theme", "Method", "Key contribution",
       "Relevance to this study (RQ / C1–C3 / O1–O3)", "Limitation or gap relative to this study", "Use in term paper", "DOI / ISBN / URL", "Verified via (5 Dec 2026)"]
ws.append(hdr)
for i, s in enumerate(sorted(SOURCES, key=lambda s: (s[4], s[0])), 1):
    ref = s[1].replace("*", "")
    ws.append([i, s[0], ref, s[2], s[3], s[4], s[5], s[6], s[7], s[8], s[9], s[10], s[11]])
widths = [4, 15, 60, 16, 14, 22, 18, 50, 50, 34, 22, 30, 16]
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(wrap_text=True, vertical="center"); c.border = B
for r, row in enumerate(ws.iter_rows(min_row=2)):
    for c in row:
        c.alignment = Alignment(wrap_text=True, vertical="top"); c.border = B
        if r % 2: c.fill = PatternFill("solid", fgColor=ZEBRA)
for i, w in enumerate(widths):
    ws.column_dimensions[chr(65 + i)].width = w
ws.freeze_panes = "D2"; ws.auto_filter.ref = ws.dimensions

# theme summary sheet
ws2 = wb.create_sheet("Themes")
ws2.append(["Theme", "Sources", "Count"])
themes = {}
for s in SOURCES: themes.setdefault(s[4], []).append(s[0])
for t, ks in sorted(themes.items()):
    ws2.append([t, ", ".join(sorted(ks)), len(ks)])
for c in ws2[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=NAVY)
for row in ws2.iter_rows(min_row=2):
    for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
ws2.column_dimensions["A"].width = 32; ws2.column_dimensions["B"].width = 80; ws2.column_dimensions["C"].width = 8
wb.save(OUT); print("saved", OUT, len(SOURCES), "sources")
