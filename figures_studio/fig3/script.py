#!/usr/bin/env python3
"""Generate Figure 3: Semantic Fixtures, Adversarial Perturbations & Docker Business Outcomes (V2)."""
import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

OUT = Path(__file__).resolve().parent
PAPER_DIR = OUT.parents[1]
OVERLEAF_PDF = PAPER_DIR / "overleaf_package" / "fig3.pdf"

for cand in (OUT.parent, PAPER_DIR.parent / "_SHARED_Q1_STUDIO_V2"):
    if (cand / "q1_figure_kit.py").is_file():
        sys.path.insert(0, str(cand))
        break
import q1_figure_kit as qk

qk.apply_style(preset="ieee_journal", base_font=9.5, title_font=10.0, tick_font=9.0, legend_font=9.0)
OI = qk.OI

rows = list(csv.DictReader((OUT / "plot_data.csv").open(encoding="utf-8")))

fig, (ax1, ax2, ax3) = plt.subplots(
    1, 3, figsize=(7.16, 3.25), gridspec_kw={"width_ratios": [1.18, 1.15, 0.92]}, constrained_layout=True
)

# Panel (a): 8 Semantic Fixtures agreement heatmap
fix_rows = [r for r in rows if r["panel"] == "fixture"]
m_cols = ["m1", "m2", "m3", "m4", "m5"]
m_labels = ["Chk.", "Xwk.", "Risk", "Rule", "Typed"]
mat = np.array([[int(r[mc] == r["key"]) for mc in m_cols] for r in fix_rows])

cmap = ListedColormap(["#FDE8DF", OI["blue"]])
ax1.imshow(mat, cmap=cmap, vmin=0, vmax=1, aspect="auto", interpolation="nearest")
for i in range(mat.shape[0]):
    for j in range(mat.shape[1]):
        match = mat[i, j] == 1
        sym = "OK" if match else "No"
        ax1.text(
            j, i, sym, ha="center", va="center",
            fontsize=9.0, fontweight="bold",
            color="white" if match else "#9E3B00",
        )

for x in np.arange(-0.5, len(m_cols), 1):
    ax1.axvline(x, color="white", lw=1.1)
for y in np.arange(-0.5, len(fix_rows), 1):
    ax1.axhline(y, color="white", lw=1.1)

short_state = {
    "Affirmative": "Affirm.",
    "Control Failure": "Ctrl.Fail",
    "Expired": "Expired",
    "Incomplete": "Incomp.",
    "Conflicting": "Conflict",
}
ax1.set_xticks(range(len(m_cols)))
ax1.set_xticklabels(m_labels, rotation=32, ha="right")
ax1.set_yticks(range(len(fix_rows)))
ax1.set_yticklabels([f"{r['id']}:{short_state.get(r['key'], r['key'])}" for r in fix_rows])
ax1.tick_params(length=0)
ax1.set_title(r"(a) Fixtures ($n=8$)")

# Panel (b): 400 Adversarial Perturbations
adv_rows = [r for r in rows if r["panel"] == "adversarial"]
mode_labels = ["Exp.\nall", "Confl.", "Miss\nRTO", "Miss\ncap.", "Exp.\nRPO"]
x_adv = np.arange(len(adv_rows))
typed_vals = [int(r["m1"]) for r in adv_rows]
base_vals = [int(r["m2"]) for r in adv_rows]
false_app = [int(r["m3"]) for r in adv_rows]

w = 0.36
ax2.bar(x_adv - w / 2, typed_vals, width=w, color=OI["blue"], label="Typed (80/80)")
ax2.bar(x_adv + w / 2, base_vals, width=w, color=OI["orange"], label="Threshold")
for i, (tv, bv, fa) in enumerate(zip(typed_vals, base_vals, false_app)):
    ax2.text(i - w / 2, tv + 2.0, f"{tv}", ha="center", va="bottom", fontsize=9.0, rotation=90, color=OI["blue"], fontweight="bold")
    lbl_b = f"{bv} ({fa}F)" if fa > 0 else f"{bv}"
    ax2.text(i + w / 2, bv + 2.0, lbl_b, ha="center", va="bottom", fontsize=9.0, rotation=90, color=OI["orange"], fontweight="bold")

ax2.set_xticks(x_adv)
ax2.set_xticklabels(mode_labels)
ax2.set_ylim(0, 128)
ax2.set_ylabel("Matched cases (/80)")
ax2.set_title(r"(b) Matrix ($N=400$)")
qk.style_axes(ax2)
ax2.grid(axis="x", visible=False)
ax2.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#CBD5E1")

# Panel (c): 13 Docker Business Scenarios
dock_rows = [r for r in rows if r["panel"] == "docker"]
settings = ["Single service", "Multi-service"]
x_doc = np.arange(len(settings))
methods = [
    ("assurance_lab", "Typed", OI["blue"], -0.24),
    ("naive_business", "Bus.-Aware", OI["green"], 0.00),
    ("order_only", "Order-Only", OI["grey"], 0.24),
]
for mkey, mlbl, col, dx in methods:
    vals = []
    labs = []
    for st in settings:
        rec = next(r for r in dock_rows if r["id"] == st and r["key"] == mkey)
        c, n = int(rec["m1"]), int(rec["m2"])
        vals.append(100.0 * c / n)
        labs.append(f"{c}/{n}")
    ax3.bar(x_doc + dx, vals, width=0.22, color=col, label=mlbl)
    for xi, v, lb in zip(x_doc + dx, vals, labs):
        ax3.text(xi, v + 2.5, lb, ha="center", va="bottom", fontsize=9.0, rotation=90, color=col, fontweight="bold")

ax3.set_xticks(x_doc)
ax3.set_xticklabels(["Single\n(7)", "Multi\n(6)"])
ax3.set_ylim(0, 132)
ax3.set_ylabel("Agreement (%)")
ax3.set_title(r"(c) Docker ($N=13$)")
qk.style_axes(ax3)
ax3.grid(axis="x", visible=False)
ax3.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1")

qk.export_figure(
    fig, OUT, "fig3", overleaf_pdf=OVERLEAF_PDF,
    source_csvs=[OUT / "plot_data.csv"], preset="ieee_journal", dpi=600,
    notes="V2 IEEE STIX redraw of fixtures, adversarial matrix, and Docker business agreement.",
)
print("Generated V2 fig3")
