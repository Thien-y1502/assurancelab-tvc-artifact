#!/usr/bin/env python3
"""Generate Figure 2: Six-Phase Stale Exposure Timeline & Recorded Temporal Contract Trace (V2)."""
import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parent
PAPER_DIR = OUT.parents[1]
OVERLEAF_PDF = PAPER_DIR / "overleaf_package" / "fig2.pdf"

for cand in (OUT.parent, PAPER_DIR.parent / "_SHARED_Q1_STUDIO_V2"):
    if (cand / "q1_figure_kit.py").is_file():
        sys.path.insert(0, str(cand))
        break
import q1_figure_kit as qk

qk.apply_style(preset="ieee_journal", base_font=9.5, title_font=10.0, tick_font=9.0, legend_font=9.0)
OI = qk.OI

rows = list(csv.DictReader((OUT / "plot_data.csv").open(encoding="utf-8")))

fig, (ax1, ax2) = plt.subplots(
    2, 1, figsize=(7.16, 4.40), gridspec_kw={"height_ratios": [1.32, 1.0]}, constrained_layout=True
)

ax1.axvspan(0.00, 0.14, color="#EAF7F1", alpha=0.80, zorder=0)
ax1.axvspan(0.14, 0.18, color="#D6ECFA", alpha=0.55, zorder=0)
ax1.axvspan(0.18, 0.24, color="#FFF2D6", alpha=0.55, zorder=0)
ax1.axvspan(0.24, 0.44, color="#FCE5D6", alpha=0.50, zorder=0)
ax1.axvspan(0.44, 0.70, color="#F4F4F6", alpha=0.65, zorder=0)

t_evt = [0.00, 0.14, 0.14, 0.18, 0.18, 0.44, 0.70]
y_evt = [0.00, 0.00, 1.00, 1.00, 0.00, 0.00, 0.00]
t_pol = [0.00, 0.14, 0.14, 0.24, 0.24, 0.44, 0.70]
y_pol = [0.00, 0.00, 1.00, 1.00, 0.00, 0.00, 0.00]
t_ttl = [0.00, 0.14, 0.14, 0.44, 0.44, 0.70]
y_ttl = [0.00, 0.00, 1.00, 1.00, 0.00, 0.00]

ax1.fill_between([0.14, 0.44], [0, 0], [1.0, 1.0], color=OI["orange"], alpha=0.10, zorder=1)
ax1.fill_between([0.14, 0.24], [0, 0], [1.0, 1.0], color=OI["blue"], alpha=0.12, zorder=1)
ax1.fill_between([0.14, 0.18], [0, 0], [1.0, 1.0], color=OI["green"], alpha=0.18, zorder=1)

ax1.plot(t_ttl, y_ttl, color=OI["orange"], ls=":", lw=2.2, label=r"Fixed TTL (waits for $t_x$ or $H$)", zorder=3)
ax1.plot(t_pol, y_pol, color=OI["blue"], ls="--", lw=2.0, label=r"Periodic Polling ($L_{\mathrm{poll}} = h\lceil T_d/h\rceil - T_d$)", zorder=4)
ax1.plot(t_evt, y_evt, color=OI["green"], ls="-", lw=2.2, label=r"Event-Aware ($L_{\mathrm{event}} = \lambda(T_d,\omega)$)", zorder=5)

ax1.axvline(0.14, color=OI["slate"], ls="-", lw=1.1, zorder=4)
ax1.text(0.07, 1.17, "1. Valid\n(Affirm.)", fontsize=9.0, color="#006B4E", ha="center", va="center", fontweight="bold")
ax1.text(0.146, 1.33, r"2. Drift ($T_d$)", fontsize=9.0, color=OI["slate"], ha="left", va="center", fontweight="bold")
ax1.text(0.57, 1.17, r"6. Re-Verify ($H=0.70$ s)", fontsize=9.0, color="#444444", ha="center", va="center", fontweight="bold")

qk.add_clean_lateral_callout(ax1, xy=(0.18, 0.86), xytext=(0.31, 1.15), text=r"3. Event ($T_{\mathrm{evt}}$)", color=OI["green"], side="right", ha="center", shrinkB=5.0, fontsize=9.0)
qk.add_clean_lateral_callout(ax1, xy=(0.24, 0.56), xytext=(0.35, 0.62), text="4. Poll\n(may precede)", color=OI["blue"], side="right", ha="center", shrinkB=5.0, fontsize=9.0)
qk.add_clean_lateral_callout(ax1, xy=(0.44, 0.42), xytext=(0.56, 0.62), text=r"5. TTL ($t_x$)", color=OI["orange"], side="right", ha="center", shrinkB=5.0, fontsize=9.0)

ax1.set_xlim(0.00, 0.70)
ax1.set_ylim(-0.06, 1.46)
ax1.set_yticks([0.0, 1.0])
ax1.set_yticklabels(["Invalidity\nReflected (0)", "Stale\nAffirm. (1)"])
ax1.set_xlabel("Elapsed time across benchmark horizon (s)")
ax1.set_title("(a) Six-phase stale-assurance exposure timeline")
qk.style_axes(ax1, grid="")
qk.place_top_legend(fig, ncol=2, fontsize=8.8)

# Panel (b): Recorded 6-Stage Local Temporal Trace (2 rows x 3 cols so >= 9.0 pt fits comfortably)
ax2.set_xlim(0, 12.0)
ax2.set_ylim(0, 3.25)
ax2.axis("off")
ax2.set_title("(b) Six-step observed local trace (arrows indicate fixture order, not Markov chains)")

trace_rows = [r for r in rows if r["panel"] == "trace179"]
box_colors = [
    (OI["green"], OI["green_bg"]),
    (OI["gold"], OI["gold_bg"]),
    (OI["blue"], OI["blue_bg"]),
    (OI["purple"], OI["purple_bg"]),
    (OI["orange"], OI["orange_bg"]),
    (OI["slate"], OI["slate_bg"]),
]
short_notes = [
    r"Guards valid ($\mathrm{cap} \geq 0.8$)",
    r"Aged support ($t > t_x$)",
    "Payment dep. absent",
    "Disagreeing health recs.",
    "Business gate false",
    r"Empty scoped $E_s$",
]

# 2x3 orthogonal snake layout: Top row t0 -> t1 -> t2; orthogonal drop -> Bottom row t3 -> t4 -> t5
coords = [
    (2.0, 2.42), (6.0, 2.42), (10.0, 2.42),
    (2.0, 0.66), (6.0, 0.66), (10.0, 0.66),
]
bw, bh = 3.35, 0.96

for idx, (tr, (cx, cy), (ec, fc), sn) in enumerate(zip(trace_rows, coords, box_colors, short_notes)):
    patch = FancyBboxPatch(
        (cx - bw / 2, cy - bh / 2), bw, bh,
        boxstyle="round,pad=0.03,rounding_size=0.08",
        linewidth=1.25, edgecolor=ec, facecolor=fc, zorder=3,
    )
    ax2.add_patch(patch)
    ax2.text(cx, cy + 0.19, f"Step t{idx}: {tr['state']}", fontsize=9.2, fontweight="bold", color=ec, ha="center", va="center", zorder=5)
    ax2.text(cx, cy - 0.21, sn, fontsize=9.0, color="#1F2937", ha="center", va="center", zorder=5)

for a, b in [(0, 1), (1, 2), (3, 4), (4, 5)]:
    x1 = coords[a][0] + bw / 2 + 0.04
    x2 = coords[b][0] - bw / 2 - 0.04
    yy = coords[a][1]
    ax2.add_patch(FancyArrowPatch((x1, yy), (x2, yy), arrowstyle="-|>,head_length=4.5,head_width=2.8", mutation_scale=1.0, lw=1.2, color=OI["slate"], zorder=4))

# Orthogonal connector from t2.south -> mid -> t3.north
y_mid = 1.54
x_r, y_top_b = coords[2][0], coords[2][1] - bh / 2 - 0.04
x_l, y_bot_t = coords[3][0], coords[3][1] + bh / 2 + 0.04
ax2.plot([x_r, x_r, x_l], [y_top_b, y_mid, y_mid], color=OI["slate"], lw=1.2, zorder=4)
ax2.add_patch(FancyArrowPatch((x_l, y_mid), (x_l, y_bot_t), arrowstyle="-|>,head_length=4.5,head_width=2.8", mutation_scale=1.0, lw=1.2, color=OI["slate"], zorder=4))

qk.export_figure(
    fig, OUT, "fig2", overleaf_pdf=OVERLEAF_PDF,
    source_csvs=[OUT / "plot_data.csv"], preset="ieee_journal", dpi=600,
    notes="V2 IEEE STIX redraw of exposure timeline (ortho_callout) and 6-stage recorded trace.",
)
print("Generated V2 fig2")
