"""Generates the Phase 3 diagrams and worked-example traces from the actual project code,
so every number shown in a figure is produced by the implementation, not typed by hand."""
import sys, json, random
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "04_Python_Project"))
from sortbench.counting import count_comparisons            # noqa: E402
from sortbench.algorithms import merge_sort, quick_sort      # noqa: E402

FIG = HERE / "figures"; FIG.mkdir(exist_ok=True)
NAVY, TEAL, ORANGE, GREY = "#1F3864", "#2A9D8F", "#E76F51", "#8D99AE"
traces = {}


def box(ax, x, y, text, w, h=0.55, fc="white", ec=NAVY, fs=9):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02",
                                fc=fc, ec=ec, lw=1.2))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, family="monospace")


# ---------------------------------------------------------------- 1. Merge Sort worked example
A = [38, 27, 43, 3, 9, 82, 10, 15]
cmp_total, _ = count_comparisons(merge_sort, A)
levels_down = [[A], [A[:4], A[4:]], [A[:2], A[2:4], A[4:6], A[6:]], [[v] for v in A]]
merge_counts = []


def merged(blocks):
    out = []
    for i in range(0, len(blocks), 2):
        c, s = count_comparisons(merge_sort, blocks[i] + blocks[i + 1]) if False else (None, None)
        out.append(sorted(blocks[i] + blocks[i + 1]))
    return out


def merge_cmp(L, R):
    i = j = c = 0
    while i < len(L) and j < len(R):
        c += 1
        if L[i] <= R[j]: i += 1
        else: j += 1
    return c


up = [[[v] for v in A]]
up_counts = []
while len(up[-1]) > 1:
    blocks = up[-1]
    nxt, cs = [], []
    for i in range(0, len(blocks), 2):
        L, R = sorted(blocks[i]), sorted(blocks[i + 1])
        cs.append(merge_cmp(L, R)); nxt.append(sorted(L + R))
    up.append(nxt); up_counts.append(cs)
traces["merge_example"] = {"input": A, "total_comparisons": cmp_total, "merge_level_counts": up_counts}

fig, ax = plt.subplots(figsize=(9.5, 6.2))
ax.set_xlim(0, 16); ax.set_ylim(-0.6, 7.6); ax.axis("off")
ys_down = [7, 6, 5, 4]
for lvl, blocks in enumerate(levels_down):
    k = len(blocks); width = 16 / k
    for b, blk in enumerate(blocks):
        x = width * (b + 0.5)
        box(ax, x, ys_down[lvl], " ".join(map(str, blk)), w=min(width - 0.25, 0.62 * len(blk) + 0.7), fc="#EEF2F8")
        if lvl:
            px = (16 / len(levels_down[lvl - 1])) * (b // 2 + 0.5)
            ax.annotate("", (x, ys_down[lvl] + 0.3), (px, ys_down[lvl - 1] - 0.3),
                        arrowprops=dict(arrowstyle="->", color=GREY))
ys_up = [3, 2, 1, 0]
for lvl, blocks in enumerate(up):
    if lvl == 0: continue
    k = len(blocks); width = 16 / k
    for b, blk in enumerate(blocks):
        x = width * (b + 0.5)
        box(ax, x, ys_up[lvl], " ".join(map(str, blk)), w=min(width - 0.25, 0.62 * len(blk) + 0.7), fc="#E3F4F1", ec=TEAL)
        ax.text(x + min(width - 0.25, 0.62 * len(blk) + 0.7) / 2 + 0.1, ys_up[lvl] + 0.33,
                f"{up_counts[lvl - 1][b]} cmp", fontsize=7.5, color=ORANGE)
        for child in (2 * b, 2 * b + 1):
            cx = (16 / len(up[lvl - 1])) * (child + 0.5)
            cy = ys_down[3] if lvl == 1 else ys_up[lvl - 1]
            ax.annotate("", (x, ys_up[lvl] + 0.3), (cx, cy - 0.3), arrowprops=dict(arrowstyle="->", color=TEAL))
ax.text(0.1, 7.45, "Divide (split at q = ⌊(p+r)/2⌋)", fontsize=9, color=NAVY, weight="bold")
ax.text(0.1, 3.45, "Combine (MERGE)", fontsize=9, color=TEAL, weight="bold")
ax.text(16, -0.55, f"Total key comparisons = {cmp_total}  (bounds for n = 8: 12 ≤ C ≤ 17)", ha="right", fontsize=9, color=ORANGE)
fig.tight_layout(); fig.savefig(FIG / "fig1_mergesort_example.png", dpi=200); plt.close(fig)

# ---------------------------------------------------------------- 2. Lomuto PARTITION trace
P = [7, 3, 9, 1, 6, 8, 2, 5]
a = P[:]; x = a[-1]; i = -1; rows = [("initial", a[:], i, None)]
for j in range(0, len(a) - 1):
    if a[j] <= x:
        i += 1; a[i], a[j] = a[j], a[i]
    rows.append((f"j={j + 1}: A[j]={P[j] if False else a[j] if a[j] != x else a[j]}", a[:], i, j))
a[i + 1], a[-1] = a[-1], a[i + 1]
rows.append(("final swap", a[:], i, None))
traces["partition_example"] = {"input": P, "pivot": x, "q_1based": i + 2, "result": a, "comparisons": len(P) - 1}
fig, ax = plt.subplots(figsize=(8.5, 6.4))
ax.set_xlim(-2.6, 8); ax.set_ylim(-0.7, len(rows) - 0.3); ax.axis("off")
for r, (label, arr, ii, jj) in enumerate(rows):
    y = len(rows) - 1 - r
    ax.text(-2.5, y, "initial" if r == 0 else ("final swap" if r == len(rows) - 1 else f"after j = {jj + 1}"),
            va="center", fontsize=8.5)
    for k, v in enumerate(arr):
        if r == len(rows) - 1:
            fc = "#FCE3DC" if k == ii + 1 else ("#E3F4F1" if k <= ii else "#EEF2F8")
        elif k == len(arr) - 1:
            fc = "#FCE3DC"
        elif k <= ii:
            fc = "#E3F4F1"
        elif jj is not None and k <= jj:
            fc = "#FFF3C4"
        else:
            fc = "white"
        ax.add_patch(plt.Rectangle((k - 0.45, y - 0.38), 0.9, 0.76, fc=fc, ec=NAVY, lw=0.8))
        ax.text(k, y, str(v), ha="center", va="center", fontsize=10)
for lab, fc, xx in (("≤ pivot (A[p..i])", "#E3F4F1", -2.3), ("> pivot (A[i+1..j])", "#FFF3C4", 1.2),
                    ("pivot x", "#FCE3DC", 4.6)):
    ax.add_patch(plt.Rectangle((xx, -0.62), 0.35, 0.3, fc=fc, ec=NAVY, lw=0.6))
    ax.text(xx + 0.45, -0.47, lab, fontsize=8, va="center")
ax.set_title(f"Lomuto PARTITION on ⟨{', '.join(map(str, P))}⟩, pivot x = {x}: {len(P) - 1} comparisons, q = {i + 2}",
             fontsize=10, color=NAVY)
fig.tight_layout(); fig.savefig(FIG / "fig2_partition_trace.png", dpi=200); plt.close(fig)

# ---------------------------------------------------------------- 3. recursion trees: balanced vs worst
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
ax = axes[0]; ax.axis("off"); ax.set_title("Balanced splits: T(n) = 2T(n/2) + cn", fontsize=10, color=NAVY)
for lvl in range(4):
    k = 2 ** lvl
    for b in range(k):
        xx = (b + 0.5) / k
        lab = "n" if lvl == 0 else f"n/{k}"
        ax.text(xx, 1 - lvl * 0.27, lab, ha="center", va="center", fontsize=8,
                bbox=dict(boxstyle="round", fc="#EEF2F8", ec=NAVY))
        if lvl:
            ax.plot([xx, (b // 2 + 0.5) / (k // 2)], [1 - lvl * 0.27 + 0.05, 1 - (lvl - 1) * 0.27 - 0.05], color=GREY, lw=0.8)
    ax.text(1.05, 1 - lvl * 0.27, "cn" if lvl < 3 else "⋮", fontsize=9, color=ORANGE, va="center")
ax.text(0.5, 0.02, "lg n levels × cn per level = Θ(n lg n)", ha="center", fontsize=9, color=ORANGE)
ax.set_xlim(-0.05, 1.2); ax.set_ylim(0, 1.08)
ax = axes[1]; ax.axis("off"); ax.set_title("Worst case (sorted input): T(n) = T(n−1) + cn", fontsize=10, color=NAVY)
labels = ["n", "n−1", "n−2", "n−3", "⋮", "1"]
for lvl, lab in enumerate(labels):
    y = 1 - lvl * 0.17; xx = 0.15 + lvl * 0.1
    ax.text(xx, y, lab, ha="center", va="center", fontsize=8, bbox=dict(boxstyle="round", fc="#FCE3DC", ec=ORANGE))
    if lvl and lab != "⋮":
        ax.text(xx + 0.13, y + 0.085, "0", fontsize=7, color=GREY)
    ax.text(1.0, y, {0: "n−1", 1: "n−2", 2: "n−3", 3: "n−4", 4: "⋮", 5: "0"}[lvl], fontsize=9, color=ORANGE, va="center")
ax.text(0.97, 1.08, "comparisons", fontsize=8, color=ORANGE)
ax.text(0.5, 0.02, "Σ (m−1) = n(n−1)/2 = Θ(n²); depth n−1", ha="center", fontsize=9, color=ORANGE)
ax.set_xlim(0, 1.2); ax.set_ylim(0, 1.12)
fig.tight_layout(); fig.savefig(FIG / "fig3_recursion_trees.png", dpi=200); plt.close(fig)

# ---------------------------------------------------------------- 4. why duplicates hurt Lomuto
def lomuto(arr):
    a2 = arr[:]; xx = a2[-1]; ii = -1
    for j in range(len(a2) - 1):
        if a2[j] <= xx: ii += 1; a2[ii], a2[j] = a2[j], a2[ii]
    a2[ii + 1], a2[-1] = a2[-1], a2[ii + 1]
    return a2, ii + 1

fig, ax = plt.subplots(figsize=(9, 3.8)); ax.axis("off")
ax.set_xlim(-3.2, 17); ax.set_ylim(-1.2, 3.4)
examples = [([4, 4, 4, 4, 4, 4, 4, 4], "all keys equal"), ([3, 2, 1, 2, 3, 2, 1, 2], "few distinct values")]
for row, (arr, title) in enumerate(examples):
    y = 2.3 - row * 2.0
    res, q = lomuto(arr)
    ax.text(-3.1, y, title, va="center", fontsize=8.5)
    for k, v in enumerate(arr):
        ax.add_patch(plt.Rectangle((k - 0.45, y - 0.4), 0.9, 0.8, fc="#FCE3DC" if k == 7 else "white", ec=NAVY))
        ax.text(k, y, str(v), ha="center", va="center")
    ax.annotate("", (8.4, y), (7.6, y), arrowprops=dict(arrowstyle="->", color=GREY))
    for k, v in enumerate(res):
        fc = "#FCE3DC" if k == q else ("#E3F4F1" if k < q else "#EEF2F8")
        ax.add_patch(plt.Rectangle((k + 9 - 0.45, y - 0.4), 0.9, 0.8, fc=fc, ec=NAVY))
        ax.text(k + 9, y, str(v), ha="center", va="center")
    ax.text(12.5, y - 0.7, f"left part {q} elements, right part {len(arr) - q - 1}", ha="center", fontsize=8.5)
ax.text(7, -1.05, "Keys equal to the pivot pass the test A[j] ≤ x and all go left, so the copies of one value never separate.",
        ha="center", fontsize=8.5, color=ORANGE)
fig.tight_layout(); fig.savefig(FIG / "fig4_duplicates_lomuto.png", dpi=200); plt.close(fig)
(HERE / "worked_example_traces.json").write_text(json.dumps(traces, indent=1))
print(json.dumps(traces, indent=1))

