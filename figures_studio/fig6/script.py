#!/usr/bin/env python3
"""Generate Figure 6: Drift-Family Exposure Breakdown & Three-Seed Censoring Fractions (V2)."""
import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent
PAPER_DIR = OUT.parents[1]
OVERLEAF_PDF = PAPER_DIR / "overleaf_package" / "fig6.pdf"

for cand in (OUT.parent, PAPER_DIR.parent / "_SHARED_Q1_STUDIO_V2"):
    if (cand / "q1_figure_kit.py").is_file():
        sys.path.insert(0, str(cand))
        break
import q1_figure_kit as qk

qk.apply_style(preset="ieee_journal", base_font=9.5, title_font=10.0, tick_font=9.0, legend_font=9.0)
OI = qk.OI

rows = list(csv.DictReader((OUT / "plot_data.csv").open(encoding="utf-8")))

fig, (ax1, ax2) = plt.subplots(
    1, 2, figsize=(7.16, 3.35), gridspec_kw={"width_ratios": [1.18, 1.0]}, constrained_layout=True
)

drift_rows = [r for r in rows if r["panel"] == "drift"]
drift_rows.sort(key=lambda r: float(r["val"]))

y = np.arange(len(drift_rows))
for j, r in enumerate(drift_rows):
    val = float(r["val"])
    e_b, p_b, tie = int(r["c1"]), int(r["c2"]), int(r["c3"])
    col = OI["orange"] if val > 0 else OI["blue"]
    ax1.plot([0.0, val], [j, j], color=col, lw=2.0, alpha=0.75, zorder=3)
    ax1.plot(val, j, "D" if val > 0 else "o", color=col, ms=6.0, zorder=4)
    sign_s = "\u2212" if val < 0 else "+"
    lbl = f"{sign_s}{abs(val):.5f} ({e_b}/{p_b}/{tie})"
    if val < 0:
        ax1.text(0.0025, j, lbl, fontsize=9.0, color=col, fontweight="bold", ha="left", va="center")
    else:
        ax1.text(-0.0025, j, lbl, fontsize=9.0, color=col, fontweight="bold", ha="right", va="center")

ax1.axvline(0.0, ls="--", color=OI["slate"], lw=1.0, zorder=2)
ax1.set_yticks(y)
ax1.set_yticklabels([r["group"].capitalize() for r in drift_rows])
ax1.invert_yaxis()
ax1.set_xlim(-0.045, 0.048)
ax1.set_ylim(len(drift_rows) - 0.35, -0.65)
ax1.set_xlabel(r"Mean paired $D$ (s) [Ev/Po/Tie]")
ax1.set_title(r"(a) Family contrasts ($n=30$ each)")
qk.style_axes(ax1)
ax1.grid(axis="y", visible=False)

seed_rows = [r for r in rows if r["panel"] == "seed_censor"]
seeds = sorted({r["subkey"] for r in seed_rows})
x = np.arange(len(seeds))

for policy, lbl, col, mk, ls in [
    ("fixed-ttl", "Fixed TTL (56.7–61.7%)", OI["purple"], "o", "-."),
    ("periodic-poll", "Periodic Poll (18.3–26.7%)", OI["blue"], "s", "--"),
    ("validity-aware-event", "Event-Aware (3.3–11.7%)", OI["orange"], "D", "-"),
]:
    ys = [100.0 * float(next(r["val"] for r in seed_rows if r["group"] == policy and r["subkey"] == s)) for s in seeds]
    ax2.plot(x, ys, ls=ls, marker=mk, color=col, lw=1.8, ms=6.0, label=lbl, zorder=4)
    for xi, yi in zip(x, ys):
        ax2.text(xi, yi + 2.8, f"{yi:.1f}%", fontsize=9.0, color=col, ha="center", va="bottom")

ax2.set_xticks(x)
ax2.set_xticklabels([f"S{i+1}\n({s[-4:]})" for i, s in enumerate(seeds)])
ax2.set_xlim(-0.35, 2.35)
ax2.set_ylim(0, 76)
ax2.set_ylabel("Censored (% of 60)")
ax2.set_title("(b) Three-seed censoring")
qk.style_axes(ax2)
ax2.grid(axis="x", visible=False)
qk.place_panel_top_legend(ax2, ncol=1, fontsize=8.5, pad=4.0)

qk.export_figure(
    fig, OUT, "fig6", overleaf_pdf=OVERLEAF_PDF,
    source_csvs=[OUT / "plot_data.csv"], preset="ieee_journal", dpi=600,
    notes="V2 IEEE STIX redraw of drift-family contrasts and three-seed censoring fractions.",
)
print("Generated V2 fig6")
