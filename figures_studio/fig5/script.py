#!/usr/bin/env python3
"""Generate Figure 5: Paired Event-Aware vs Periodic Exposure Distribution (N=180) (V2)."""
import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent
PAPER_DIR = OUT.parents[1]
OVERLEAF_PDF = PAPER_DIR / "overleaf_package" / "fig5.pdf"

for cand in (OUT.parent, PAPER_DIR.parent / "_SHARED_Q1_STUDIO_V2"):
    if (cand / "q1_figure_kit.py").is_file():
        sys.path.insert(0, str(cand))
        break
import q1_figure_kit as qk

qk.apply_style(preset="ieee_journal", base_font=9.5, title_font=10.0, tick_font=9.0, legend_font=9.0)
OI = qk.OI

rows = list(csv.DictReader((OUT / "plot_data.csv").open(encoding="utf-8")))

fig, (ax1, ax2) = plt.subplots(
    1, 2, figsize=(7.16, 3.20), gridspec_kw={"width_ratios": [1.12, 1.0]}, constrained_layout=True
)

diffs = np.sort([float(r["event_minus_poll"]) for r in rows])
n_fast = int(np.sum(diffs < -1e-10))
n_tie = int(np.sum(np.abs(diffs) <= 1e-10))
n_slow = int(np.sum(diffs > 1e-10))
mean_d = float(np.mean(diffs))

idx = np.arange(len(diffs))
mask_fast = diffs < -1e-10
mask_tie = np.abs(diffs) <= 1e-10
mask_slow = diffs > 1e-10

ax1.axvspan(0, n_fast - 0.5, color="#EAF7F1", alpha=0.65, zorder=0)
ax1.axvspan(n_fast + n_tie - 0.5, len(diffs) - 1, color="#FFF0E6", alpha=0.65, zorder=0)
ax1.axhline(0.0, color=OI["slate"], ls="-", lw=1.0, zorder=2)
ax1.axhline(mean_d, color=OI["blue"], ls="--", lw=1.2, label=f"Mean = {mean_d:+.5f} s", zorder=3)

ax1.plot(idx[mask_fast], diffs[mask_fast], "o", ms=3.5, color=OI["green"], label=f"Event shorter ({n_fast})", zorder=4)
ax1.plot(idx[mask_tie], diffs[mask_tie], "s", ms=3.6, color=OI["slate"], label=f"Tie ({n_tie})", zorder=4)
ax1.plot(idx[mask_slow], diffs[mask_slow], "D", ms=3.5, color=OI["orange"], label=f"Poll shorter ({n_slow})", zorder=4)

ax1.text(72, -0.055, "Event shorter\n(98/180)", fontsize=9.0, fontweight="bold", color="#006B4E", ha="center", va="center")
ax1.text(146, 0.056, "Poll shorter\n(68/180)", fontsize=9.0, fontweight="bold", color="#9E3B00", ha="center")

ax1.set_xlim(-3, 184)
ax1.set_ylim(-0.075, 0.092)
ax1.set_xlabel(r"Sorted rank ($D_i = X_{i,e} - X_{i,p}$)")
ax1.set_ylabel(r"Paired diff. $D_i$ (s)")
ax1.set_title(r"(a) Paired exposure contrasts ($N=180$)")
qk.style_axes(ax1)
ax1.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CBD5E1")

for key, lbl, col, ls in [
    ("validity-aware-event", "Event-Aware (0.04536 s)", OI["orange"], "-"),
    ("periodic-poll", "Periodic Poll (0.05119 s)", OI["blue"], "--"),
    ("fixed-ttl", "Fixed TTL (0.12341 s)", OI["purple"], "-."),
]:
    vals = np.sort([float(r[key]) for r in rows])
    ecdf = np.arange(1, len(vals) + 1) / len(vals)
    ax2.step(vals, ecdf, where="post", color=col, ls=ls, lw=1.9, label=lbl)

ax2.set_xlim(0.0, 0.305)
ax2.set_ylim(0.0, 1.04)
ax2.set_xlabel(r"Stale exposure $X^{\mathrm{exp}}_\pi$ (s)")
ax2.set_ylabel("Cumulative fraction")
ax2.set_title("(b) Cohort exposure ECDFs")
qk.style_axes(ax2)
ax2.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1")

qk.export_figure(
    fig, OUT, "fig5", overleaf_pdf=OVERLEAF_PDF,
    source_csvs=[OUT / "plot_data.csv"], preset="ieee_journal", dpi=600,
    notes="V2 IEEE STIX redraw of paired exposure contrasts and cohort ECDFs.",
)
print("Generated V2 fig5")
