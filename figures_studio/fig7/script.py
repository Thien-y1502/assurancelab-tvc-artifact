#!/usr/bin/env python3
"""Generate Figure 7: Public CISA KEV 1,815-CVE Patch-Window Drift Validation (V2)."""
import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent
PAPER_DIR = OUT.parents[1]
OVERLEAF_PDF = PAPER_DIR / "overleaf_package" / "fig7.pdf"

for cand in (OUT.parent, PAPER_DIR.parent / "_SHARED_Q1_STUDIO_V2"):
    if (cand / "q1_figure_kit.py").is_file():
        sys.path.insert(0, str(cand))
        break
import q1_figure_kit as qk

qk.apply_style(preset="ieee_journal", base_font=9.5, title_font=10.0, tick_font=9.0, legend_font=9.0)
OI = qk.OI

rows = list(csv.DictReader((OUT / "plot_data.csv").open(encoding="utf-8")))
cohort = {r["group"]: r for r in rows if r["panel"] == "cohort_rmst"}
strata = {r["group"]: r for r in rows if r["panel"] == "stratum"}

fig, (ax1, ax2) = plt.subplots(
    1, 2, figsize=(7.16, 3.30), gridspec_kw={"width_ratios": [1.0, 1.22]}, constrained_layout=True
)

# Panel (a): 21-day RMST and overdue censoring rate across all 1,815 KEV CVEs
pol_specs = [
    ("event-aware", "Event-Aware\n(0.06% over)", OI["green"], "D"),
    ("periodic-poll-7d", "Weekly Poll\n(9.04% over)", OI["blue"], "s"),
    ("fixed-ttl-30d", "Monthly TTL\n(41.16% over)", OI["orange"], "o"),
]
for i, (pkey, lbl, col, mk) in enumerate(pol_specs):
    r = cohort[pkey]
    rm = float(r["rmst_21d"])
    lo = float(r["rmst_21d_lo"])
    hi = float(r["rmst_21d_hi"])
    ax1.errorbar(
        rm, i, xerr=[[rm - lo], [hi - rm]], fmt=mk, markersize=6.0,
        color=col, ecolor=col, elinewidth=1.6, capsize=3.2, zorder=4,
    )
    ha = "left" if rm < 8.0 else "right"
    x_pos = hi + 0.5 if rm < 8.0 else lo - 0.5
    ax1.text(x_pos, i, f"{rm:.2f} d [{lo:.2f}, {hi:.2f}]", fontsize=9.0, fontweight="bold", color=col, ha=ha, va="center")

ax1.set_yticks(range(len(pol_specs)))
ax1.set_yticklabels([x[1] for x in pol_specs])
ax1.invert_yaxis()
ax1.set_xlim(-0.4, 18.2)
ax1.set_ylim(2.55, -0.55)
ax1.set_xlabel("21-day RMST detection delay (days)")
ax1.set_title(r"(a) CISA KEV cohort ($N=1{,}815$ CVEs)")
qk.style_axes(ax1)
ax1.grid(axis="y", visible=False)

# Panel (b): Statutory overdue censoring rate (%) by remediation-window stratum
st_specs = [
    ("urgent_le_7d", r"$\leq 7$ d" + "\n(226)"),
    ("short_8_to_14d", "8–14 d\n(300)"),
    ("standard_15_to_21d", "15–21 d\n(1,025)"),
    ("extended_gt_21d", r"$> 21$ d" + "\n(264)"),
]
xs = np.arange(len(st_specs))
w = 0.26
ov_arms = [
    ("rmst_21d_lo", "Event-Aware", OI["green"], ""),
    ("censor_pct", "Weekly Poll", OI["blue"], "//"),
    ("rmst_21d", "Monthly TTL", OI["orange"], ".."),
]
for j, (col_key, lbl, col, pat) in enumerate(ov_arms):
    vals = [float(strata[sk][col_key]) for sk, _ in st_specs]
    bars = ax2.bar(
        xs + (j - 1) * w, vals, width=w, color=col, edgecolor="#222222",
        linewidth=0.55, hatch=pat, label=lbl, zorder=3,
    )
    for b in bars:
        h = b.get_height()
        if h > 0:
            ax2.text(
                b.get_x() + b.get_width() / 2, h + 1.8, f"{h:.1f}%",
                ha="center", va="bottom", fontsize=8.8, rotation=90, color="#111827", zorder=5,
            )
        else:
            ax2.text(
                b.get_x() + b.get_width() / 2, 1.8, "0%",
                ha="center", va="bottom", fontsize=8.5, rotation=90, color=OI["slate"], zorder=5,
            )

qk.add_clean_lateral_callout(
    ax2, xy=(-0.10, 68.0), xytext=(-0.82, 92.0),
    text="3 Sunday pairs\n(poll earlier)",
    color=OI["blue"], side="left", ha="center", shrinkB=5.0, fontsize=8.8,
)

ax2.set_xticks(xs)
ax2.set_xticklabels([lbl for _, lbl in st_specs])
ax2.set_xlim(-1.45, 3.55)
ax2.set_yticks([0, 20, 40, 60, 80, 100])
ax2.set_ylim(0, 118)
ax2.set_ylabel("Overdue censoring rate (%)")
ax2.set_title("(b) Statutory deadline misses by window")
qk.style_axes(ax2)
ax2.grid(axis="x", visible=False)
qk.place_top_legend(fig, ncol=3, fontsize=8.8)

qk.export_figure(
    fig, OUT, "fig7", overleaf_pdf=OVERLEAF_PDF,
    source_csvs=[OUT / "plot_data.csv"], preset="ieee_journal", dpi=600,
    notes="V2 IEEE STIX figure for M2 CISA KEV 1,815-CVE temporal drift validation.",
)
print("Generated V2 fig7")
