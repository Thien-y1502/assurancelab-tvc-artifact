#!/usr/bin/env python3
"""Generate Figure 4: Kaplan-Meier Undetected Fraction & 0.7 s RMST Intervals (V2)."""
import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent
PAPER_DIR = OUT.parents[1]
OVERLEAF_PDF = PAPER_DIR / "overleaf_package" / "fig4.pdf"

for cand in (OUT.parent, PAPER_DIR.parent / "_SHARED_Q1_STUDIO_V2"):
    if (cand / "q1_figure_kit.py").is_file():
        sys.path.insert(0, str(cand))
        break
import q1_figure_kit as qk

qk.apply_style(preset="ieee_journal", base_font=9.5, title_font=10.0, tick_font=9.0, legend_font=9.0)
OI = qk.OI

rows = list(csv.DictReader((OUT / "plot_data.csv").open(encoding="utf-8")))

fig, (ax1, ax2) = plt.subplots(
    1, 2, figsize=(7.16, 3.25), gridspec_kw={"width_ratios": [1.15, 1.0]}, constrained_layout=True
)

km_rows = [r for r in rows if r["panel"] == "km_curve"]
rmst_rows = {r["policy"]: r for r in rows if r["panel"] == "rmst"}

styles = [
    ("validity-aware-event", "Event-Aware", OI["orange"], "-", "D"),
    ("periodic-poll", "Periodic Poll", OI["blue"], "--", "s"),
    ("fixed-ttl", "Fixed TTL", OI["purple"], "-", "o"),
]

last_observed_ttl = 0.2916098077866994
ax1.axvspan(last_observed_ttl, 0.70, color="#F5EFF4", alpha=0.75, zorder=0)

for m, label, col, ls, mk in styles:
    series = [r for r in km_rows if r["policy"] == m]
    xs = [0.0] + [float(pt["time_s"]) for pt in series]
    ys = [1.0] + [float(pt["survival"]) for pt in series]
    ev_cnt = int(float(rmst_rows[m]["events"]))
    if m == "fixed-ttl":
        ax1.step(xs + [last_observed_ttl], ys + [ys[-1]], where="post", label=f"{label} ({ev_cnt}/180)", color=col, ls=ls, lw=1.9, zorder=3)
        ax1.plot([last_observed_ttl, 0.70], [ys[-1], ys[-1]], linestyle=":", color=col, lw=1.9, zorder=3)
        ax1.axvline(last_observed_ttl, color=col, linestyle="--", alpha=0.65, lw=1.0, zorder=2)
        qk.add_clean_lateral_callout(
            ax1, xy=(last_observed_ttl, ys[-1]), xytext=(0.50, 0.62),
            text="Risk set empty\nafter 0.29161 s",
            color="#6A2C50", side="right", ha="center", shrinkB=5.0, fontsize=9.0,
        )
    else:
        ax1.step(xs + [0.70], ys + [ys[-1]], where="post", label=f"{label} ({ev_cnt}/180)", color=col, ls=ls, lw=1.9, zorder=4)

ax1.set_xlim(0.0, 0.70)
ax1.set_ylim(-0.02, 1.04)
ax1.set_xlabel("Elapsed time after drift (s)")
ax1.set_ylabel(r"Undetected $\widehat{S}_\pi(u)$")
ax1.set_title("(a) Kaplan\u2013Meier survival ($N=180$)")
qk.style_axes(ax1)
qk.place_top_legend(fig, ncol=3, fontsize=8.8)

order = [
    ("validity-aware-event", "Event-Aware\n(7.8% cens.)", OI["orange"], "D"),
    ("periodic-poll", "Periodic Poll\n(22.8% cens.)", OI["blue"], "s"),
    ("fixed-ttl", "Fixed TTL*\n(59.4% cens.)", OI["purple"], "o"),
]
for i, (m, lbl, col, mk) in enumerate(order):
    r = rmst_rows[m]
    est, lo, hi = float(r["rmst_s"]), float(r["ci_lo"]), float(r["ci_hi"])
    ax2.errorbar(
        est, i, xerr=[[est - lo], [hi - est]], fmt=mk, markersize=6.0,
        color=col, ecolor=col, elinewidth=1.6, capsize=3.2,
        markerfacecolor="white" if m == "fixed-ttl" else col, markeredgewidth=1.4, zorder=4,
    )
    ax2.text(
        est, i - 0.26, f"{est:.5f} [{lo:.5f}, {hi:.5f}]",
        fontsize=9.0, fontweight="bold", color=col,
        ha="left" if est < 0.2 else "right", va="bottom",
    )

ax2.set_yticks(range(len(order)))
ax2.set_yticklabels([x[1] for x in order])
ax2.invert_yaxis()
ax2.set_xlim(0.0, 0.45)
ax2.set_ylim(2.58, -0.62)
ax2.set_xlabel(r"0.7-s RMST $\widehat{\mu}_\pi(0.7)$ (s)")
ax2.set_title("(b) 0.7-s RMST (95% bootstrap)")
qk.style_axes(ax2)
ax2.grid(axis="y", visible=False)
ax2.text(0.44, 2.45, "*Tail carried past 0.29161 s", fontsize=9.0, color="#475569", ha="right", va="bottom")

qk.export_figure(
    fig, OUT, "fig4", overleaf_pdf=OVERLEAF_PDF,
    source_csvs=[OUT / "plot_data.csv"], preset="ieee_journal", dpi=600,
    notes="V2 IEEE STIX redraw of Kaplan-Meier survival and 0.7-s RMST intervals.",
)
print("Generated V2 fig4")
