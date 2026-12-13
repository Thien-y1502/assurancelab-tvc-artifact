#!/usr/bin/env python3
"""Generate Figure 1: Two-Layer Temporal Validity Contract Architecture (V4 IEEE-readable large typography)."""
import csv
import sys
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle, Arc

OUT = Path(__file__).resolve().parent
PAPER_DIR = OUT.parents[1]
OVERLEAF_PDF = PAPER_DIR / "overleaf_package" / "fig1.pdf"
FIG4_CSV = OUT.parent / "fig4" / "plot_data.csv"

for cand in (OUT.parent, PAPER_DIR.parent / "_SHARED_Q1_STUDIO_V2"):
    if (cand / "q1_figure_kit.py").is_file():
        sys.path.insert(0, str(cand))
        break
import q1_figure_kit as qk

qk.apply_style(preset="ieee_journal", base_font=10.5, title_font=11.5, tick_font=10.0, legend_font=10.0)
OI = qk.OI


def rbox(ax, x, y, w, h, fc="white", ec=OI["slate"], lw=1.15, r=0.10, ls="-", zorder=2, alpha=1.0):
    p = FancyBboxPatch(
        (x, y), w, h, boxstyle=f"round,pad=0.0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=zorder, alpha=alpha,
    )
    ax.add_patch(p)
    return p


def ortho_arrow(ax, pts, color=OI["slate"], lw=1.45, ls="-", arrow=True, zorder=6):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if len(pts) > 2:
        ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, solid_capstyle="round", solid_joinstyle="round", zorder=zorder)
    if arrow:
        arr = FancyArrowPatch(
            pts[-2], pts[-1], arrowstyle="-|>,head_length=5.5,head_width=3.2",
            color=color, lw=lw, linestyle=ls, shrinkA=0, shrinkB=0, mutation_scale=1.0, zorder=zorder + 0.2,
        )
        ax.add_patch(arr)
    else:
        ax.plot(xs[-2:], ys[-2:], color=color, lw=lw, ls=ls, solid_capstyle="round", zorder=zorder)


def draw_db_cylinder(ax, cx, cy, w=0.46, h=0.64, fc=OI["green_bg"], ec=OI["green"], zorder=5):
    eh = h * 0.24
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2 + eh / 2), w, h - eh, fc=fc, ec="none", zorder=zorder))
    ax.add_patch(Ellipse((cx, cy - h / 2 + eh / 2), w, eh, fc=fc, ec=ec, lw=1.15, zorder=zorder + 0.1))
    ax.plot([cx - w / 2, cx - w / 2], [cy - h / 2 + eh / 2, cy + h / 2 - eh / 2], color=ec, lw=1.15, zorder=zorder + 0.2)
    ax.plot([cx + w / 2, cx + w / 2], [cy - h / 2 + eh / 2, cy + h / 2 - eh / 2], color=ec, lw=1.15, zorder=zorder + 0.2)
    ax.add_patch(Arc((cx, cy - 0.02), w, eh * 0.85, theta1=195, theta2=345, color=ec, lw=0.9, zorder=zorder + 0.25))
    ax.add_patch(Ellipse((cx, cy + h / 2 - eh / 2), w, eh, fc="#D1FAE5", ec=ec, lw=1.15, zorder=zorder + 0.3))


def draw_shield_check(ax, cx, cy, s=0.28, fc=OI["gold_bg"], ec=OI["gold"], zorder=5):
    pts = [
        (cx, cy + s * 0.92), (cx + s * 0.78, cy + s * 0.56), (cx + s * 0.72, cy - s * 0.12),
        (cx, cy - s * 0.90), (cx - s * 0.72, cy - s * 0.12), (cx - s * 0.78, cy + s * 0.56),
    ]
    ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=1.25, zorder=zorder))
    ax.plot(
        [cx - s * 0.28, cx - s * 0.05, cx + s * 0.34],
        [cy - s * 0.02, cy - s * 0.24, cy + s * 0.24],
        color=ec, lw=1.8, solid_capstyle="round", solid_joinstyle="round", zorder=zorder + 0.2,
    )


# Load real Kaplan-Meier survival curves from fig4/plot_data.csv (fail-closed)
if not FIG4_CSV.is_file():
    raise FileNotFoundError(f"Required source CSV missing: {FIG4_CSV}")
km_curves = {"validity-aware-event": [(0.0, 1.0)], "periodic-poll": [(0.0, 1.0)], "fixed-ttl": [(0.0, 1.0)]}
with FIG4_CSV.open(encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        if r["panel"] == "km_curve" and r["policy"] in km_curves:
            km_curves[r["policy"]].append((float(r["time_s"]), float(r["survival"])))
for pol, pts in km_curves.items():
    if len(pts) <= 1:
        raise ValueError(f"Missing km_curve points for {pol} in {FIG4_CSV}")
    pts.sort()

fig, ax = plt.subplots(figsize=(9.6, 5.95))
ax.set_xlim(0.0, 9.6)
ax.set_ylim(0.0, 5.95)
ax.axis("off")

# =====================================================================
# UPPER SCIENTIFIC LAYER
# =====================================================================
rbox(ax, 0.12, 3.22, 9.36, 2.60, fc=OI["blue_bg"], ec=OI["blue"], lw=1.25, ls="--", r=0.13, zorder=1, alpha=0.55)
ax.text(
    0.26, 5.60,
    "Upper Scientific Layer: Typed Validity Algebra, Closure & Exposure Estimands",
    ha="left", va="center", fontsize=10.6, fontweight="bold", color=OI["blue"], zorder=4,
)
ax.text(
    9.34, 5.60,
    "vs. Static Checklists / TTL",
    ha="right", va="center", fontsize=9.5, color=OI["slate"], style="italic", zorder=4,
)

# Card geometry across 0.26 .. 9.34 (4 cards with 0.20 gaps -> sum = 8.48)
# C1: 0.26..2.22 (w=1.96, cx=1.24)
# C2: 2.42..4.44 (w=2.02, cx=3.43)
# C3: 4.64..6.94 (w=2.30, cx=5.79)
# C4: 7.14..9.34 (w=2.20, cx=8.24)

# U1: Contract & Acyclic Closure DAG glyph
rbox(ax, 0.26, 3.40, 1.96, 1.96, fc="white", ec=OI["blue"], lw=1.2, r=0.09, zorder=3)
ax.text(1.24, 5.14, "Contract & Closure", ha="center", va="center", fontsize=10.2, fontweight="bold", color=OI["blue"], zorder=5)
nodes = [(0.58, 4.66, r"$r_1$"), (0.58, 4.20, r"$r_2$"), (1.22, 4.43, r"$r_3$"), (1.88, 4.43, r"$b_k$")]
for i, j in [(0, 2), (1, 2), (2, 3)]:
    ax.plot([nodes[i][0], nodes[j][0]], [nodes[i][1], nodes[j][1]], color=OI["blue"], lw=1.35, zorder=4.5)
for nx, ny, nlbl in nodes:
    fc_n = OI["green_bg"] if nlbl == r"$b_k$" else OI["blue_bg"]
    ec_n = OI["green"] if nlbl == r"$b_k$" else OI["blue"]
    ax.add_patch(Circle((nx, ny), 0.165, fc=fc_n, ec=ec_n, lw=1.15, zorder=5))
    ax.text(nx, ny, nlbl, ha="center", va="center", fontsize=9.0, fontweight="bold", color=ec_n, zorder=5.5)
ax.text(1.24, 3.84, r"Service $s\in\mathcal{I},\;C_s=\{r_j\}$", ha="center", va="center", fontsize=9.3, color=OI["black"], zorder=5)
ax.text(1.24, 3.57, r"Acyclic $\mathrm{Dep}_C(r)$", ha="center", va="center", fontsize=9.3, color=OI["slate"], zorder=5)

# U2: Admission Guard alpha_C + Validity Window glyph
rbox(ax, 2.42, 3.40, 2.02, 1.96, fc="white", ec=OI["blue"], lw=1.2, r=0.09, zorder=3)
ax.text(3.43, 5.14, r"Admission Guard $\alpha_C$", ha="center", va="center", fontsize=10.2, fontweight="bold", color=OI["blue"], zorder=5)
ax.plot([2.58, 4.28], [4.42, 4.42], color="#CBD5E1", lw=2.6, zorder=4)
rbox(ax, 2.74, 4.24, 1.38, 0.36, fc=OI["green_bg"], ec=OI["green"], lw=1.1, r=0.05, zorder=4.5)
ax.text(3.43, 4.42, r"$\mathcal{V}(e)=[t_o,t_x]$", ha="center", va="center", fontsize=9.0, color=OI["green"], fontweight="bold", zorder=5)
ax.add_patch(
    FancyArrowPatch(
        (3.78, 4.80), (3.78, 4.60),
        arrowstyle="-|>,head_length=4.2,head_width=2.6",
        color=OI["blue"], lw=1.35, shrinkA=0, shrinkB=0, mutation_scale=1.0, zorder=5.5,
    )
)
ax.text(3.78, 4.89, r"$t$", ha="center", va="center", fontsize=9.4, color=OI["blue"], fontweight="bold", zorder=5.5)
ax.text(3.43, 3.90, r"$s(e)=s,\;p(e),\;h(e)$", ha="center", va="center", fontsize=9.4, color=OI["black"], zorder=5)
ax.text(3.43, 3.59, r"Excludes $s(e)\neq s$", ha="center", va="center", fontsize=9.4, color=OI["slate"], zorder=5)

# U3: Six-State Lattice S (true ordered lattice glyph)
rbox(ax, 4.64, 3.40, 2.30, 1.96, fc="white", ec=OI["purple"], lw=1.2, r=0.09, zorder=3)
ax.text(5.79, 5.14, r"Six-State Lattice $\mathcal{S}$", ha="center", va="center", fontsize=10.2, fontweight="bold", color=OI["purple"], zorder=5)
lat_items = [
    (4.76, 4.62, 0.98, "Affirmative", OI["green_bg"], OI["green"]),
    (5.84, 4.62, 0.98, "Incomplete", OI["blue_bg"], OI["blue"]),
    (4.76, 4.22, 0.98, "Ctrl Fail", OI["gold_bg"], OI["gold"]),
    (5.84, 4.22, 0.98, "Expired", OI["orange_bg"], OI["orange"]),
    (4.76, 3.82, 0.98, "Conflicting", OI["purple_bg"], OI["purple"]),
    (5.84, 3.82, 0.98, "Untested", OI["slate_bg"], OI["slate"]),
]
for bx, by, bw, lbl, bfc, bec in lat_items:
    rbox(ax, bx, by, bw, 0.31, fc=bfc, ec=bec, lw=0.95, r=0.05, zorder=5)
    ax.text(bx + bw / 2, by + 0.155, lbl, ha="center", va="center", fontsize=8.8, fontweight="bold", color=bec, zorder=6)
ax.text(
    5.79, 3.58,
    r"$\mathrm{Aff} \prec \dots \prec \mathrm{Conf};\;\varnothing\to\mathrm{Unt}$",
    ha="center", va="center", fontsize=9.0, color=OI["slate"], zorder=5,
)

# U4: Exposure Estimands + Real KM Survival Plot from fig4/plot_data.csv
rbox(ax, 7.14, 3.40, 2.20, 1.96, fc="white", ec=OI["blue"], lw=1.25, r=0.09, zorder=3)
ax.text(8.24, 5.14, "Exposure Estimands", ha="center", va="center", fontsize=10.2, fontweight="bold", color=OI["blue"], zorder=5)
kx, ky, kw, kh = 7.28, 3.84, 1.92, 1.08
rbox(ax, kx, ky, kw, kh, fc="#FAFCFF", ec="#CBD5E1", lw=0.9, r=0.04, zorder=4)


def map_km(t_s, s_val):
    lx = kx + 0.10 + (min(t_s, 0.70) / 0.70) * (kw - 0.18)
    ly = ky + 0.08 + s_val * (kh - 0.16)
    return lx, ly


for pol, col, ls in [("fixed-ttl", OI["orange"], ":"), ("periodic-poll", OI["gold"], "--"), ("validity-aware-event", OI["blue"], "-")]:
    pts = [map_km(t, s) for t, s in km_curves[pol]]
    if pol == "fixed-ttl":
        ax.step([p[0] for p in pts], [p[1] for p in pts], where="post", color=col, lw=1.55, ls="-", zorder=5)
        ax.plot([pts[-1][0], map_km(0.70, 0.0)[0]], [pts[-1][1], pts[-1][1]], color=col, lw=1.55, ls=":", zorder=5)
    else:
        pts_ext = pts + [map_km(0.70, km_curves[pol][-1][1])]
        ax.step([p[0] for p in pts_ext], [p[1] for p in pts_ext], where="post", color=col, lw=1.55, ls=ls, zorder=5)
ax.text(kx + kw - 0.08, ky + kh - 0.14, "TTL", fontsize=8.6, color=OI["orange"], ha="right", fontweight="bold", zorder=6)
ax.text(kx + 0.56, ky + 0.24, "Event", fontsize=8.6, color=OI["blue"], ha="left", fontweight="bold", zorder=6)
ax.text(8.24, 3.58, r"KM $\widehat{S}_\pi(u)$, $\tau$-RMST $\widehat{\mu}_\pi(\tau)$", ha="center", va="center", fontsize=9.1, color=OI["black"], zorder=5)

# =====================================================================
# INFORMATION BOUNDARY (WIDE CLEAN MID-GUTTER)
# =====================================================================
mid_y = 2.54
ax.plot([0.12, 9.48], [mid_y, mid_y], color=OI["slate"], lw=1.25, ls=":", zorder=2)
rbox(ax, 3.60, mid_y - 0.19, 2.02, 0.38, fc="white", ec=OI["slate"], lw=1.0, r=0.07, zorder=4)
ax.text(4.61, mid_y, r"Info. Boundary $W_t$ vs. $E_s$", ha="center", va="center", fontsize=9.4, fontweight="bold", color=OI["slate"], zorder=5)

# =====================================================================
# LOWER ENGINEERING LAYER
# =====================================================================
rbox(ax, 0.12, 0.10, 9.36, 2.06, fc=OI["green_bg"], ec=OI["green"], lw=1.25, ls="--", r=0.13, zorder=1, alpha=0.55)
ax.text(
    0.26, 0.30,
    "Lower Engineering Layer: Telemetry Collector, Guards & Scheduler",
    ha="left", va="center", fontsize=10.6, fontweight="bold", color=OI["green"], zorder=4,
)
ax.text(
    9.34, 0.30,
    "Disabled guards do not certify provenance",
    ha="right", va="center", fontsize=9.3, color=OI["slate"], style="italic", zorder=4,
)

# L1: Telemetry Collector E with DB Cylinder
rbox(ax, 0.26, 0.52, 1.96, 1.48, fc="white", ec=OI["green"], lw=1.2, r=0.09, zorder=3)
ax.text(1.24, 1.80, r"Telemetry Collector $E$", ha="center", va="center", fontsize=10.0, fontweight="bold", color=OI["green"], zorder=5)
draw_db_cylinder(ax, 0.58, 1.12, w=0.40, h=0.62, fc=OI["green_bg"], ec=OI["green"], zorder=5)
ax.text(1.48, 1.40, r"Records $e_i$:", ha="center", va="center", fontsize=9.2, fontweight="bold", color=OI["black"], zorder=5)
ax.text(1.48, 1.10, r"$(a,v,s,t_o,t_x,p,h)$", ha="center", va="center", fontsize=8.4, color=OI["slate"], zorder=5)
ax.text(1.48, 0.78, r"Filter $s(e)\neq s$", ha="center", va="center", fontsize=9.0, color=OI["green"], fontweight="bold", zorder=5)

# L2: Configured Guard Pipeline with Shield
rbox(ax, 2.42, 0.52, 2.02, 1.48, fc="white", ec=OI["gold"], lw=1.2, r=0.09, zorder=3)
ax.text(3.43, 1.80, "Guard Pipeline", ha="center", va="center", fontsize=10.2, fontweight="bold", color=OI["gold"], zorder=5)
draw_shield_check(ax, 2.67, 1.12, s=0.23, fc=OI["gold_bg"], ec=OI["gold"], zorder=5)
ax.text(3.64, 1.42, r"Subject slice $E_s$", ha="center", va="center", fontsize=9.0, color=OI["black"], zorder=5)
ax.text(3.64, 1.12, "Auth / Integrity", ha="center", va="center", fontsize=9.0, color=OI["slate"], zorder=5)
ax.text(3.64, 0.80, "Freshness & Replay", ha="center", va="center", fontsize=8.6, color=OI["gold"], fontweight="bold", zorder=5)

# L3: Reason-Preserving Engine
rbox(ax, 4.64, 0.52, 2.30, 1.48, fc="white", ec=OI["green"], lw=1.2, r=0.09, zorder=3)
ax.text(5.79, 1.80, "Reason-Preserving Engine", ha="center", va="center", fontsize=10.0, fontweight="bold", color=OI["green"], zorder=5)
rbox(ax, 4.74, 1.08, 2.10, 0.48, fc=OI["green_bg"], ec=OI["green"], lw=0.95, r=0.06, zorder=5)
ax.text(5.79, 1.32, r"Alg. 1: $\max_\prec Z$ + reasons $R$", ha="center", va="center", fontsize=9.0, fontweight="bold", color=OI["green"], zorder=6)
ax.text(5.79, 0.78, "Fail-closed non-affirmation", ha="center", va="center", fontsize=9.2, color=OI["slate"], zorder=5)

# L4: Observation Scheduler pi with mini pulse-poll timeline glyph
rbox(ax, 7.14, 0.52, 2.20, 1.48, fc="white", ec=OI["orange"], lw=1.2, r=0.09, zorder=3)
ax.text(8.24, 1.80, r"Observation Scheduler $\pi$", ha="center", va="center", fontsize=10.0, fontweight="bold", color=OI["orange"], zorder=5)
for ry, rcol, rlbl in [(1.46, OI["orange"], "TTL"), (1.20, OI["gold"], "Poll"), (0.94, OI["blue"], "Event")]:
    ax.plot([7.82, 9.16], [ry, ry], color="#CBD5E1", lw=1.35, zorder=4.5)
    ax.text(7.28, ry, rlbl, ha="left", va="center", fontsize=8.8, color=rcol, fontweight="bold", zorder=5)
for px_dot in [7.94, 8.34, 8.74, 9.14]:
    ax.plot(px_dot, 1.20, marker="o", ms=4.2, color=OI["gold"], zorder=5.5)
ax.plot(8.08, 0.94, marker="D", ms=4.8, color=OI["blue"], zorder=5.5)
ax.plot(8.92, 1.46, marker="s", ms=4.2, color=OI["orange"], zorder=5.5)
ax.text(8.24, 0.68, r"Emits time-indexed $A_\pi(t)$", ha="center", va="center", fontsize=9.0, color=OI["slate"], zorder=5)

# =====================================================================
# STRICT ORTHOGONAL ROUTING ARROWS
# =====================================================================
ortho_arrow(ax, [(2.22, 4.38), (2.42, 4.38)], color=OI["slate"], lw=1.45)
ortho_arrow(ax, [(4.44, 4.38), (4.64, 4.38)], color=OI["slate"], lw=1.45)
ortho_arrow(ax, [(6.94, 4.38), (7.14, 4.38)], color=OI["blue"], lw=1.5)

ortho_arrow(ax, [(2.22, 1.26), (2.42, 1.26)], color=OI["slate"], lw=1.45)
ortho_arrow(ax, [(4.44, 1.26), (4.64, 1.26)], color=OI["slate"], lw=1.45)
ortho_arrow(ax, [(6.94, 1.26), (7.14, 1.26)], color=OI["green"], lw=1.5)

# Inter-layer orthogonal links (all labels cleanly placed in open gutter strip y=2.98 or open right-lower strip)
ortho_arrow(ax, [(1.24, 3.40), (1.24, 2.00)], color=OI["blue"], lw=1.45)
ax.text(
    1.34, 2.96, r"Contract $C_s, \mathcal{R}_s$", ha="left", va="center",
    fontsize=9.2, fontweight="bold", color=OI["blue"],
    bbox=dict(fc="white", ec="none", pad=1.2), zorder=7,
)

ortho_arrow(ax, [(3.43, 2.00), (3.43, 3.40)], color=OI["green"], lw=1.45)
ax.text(
    3.53, 2.96, r"Admitted $E_j(C_s,t)$", ha="left", va="center",
    fontsize=9.2, fontweight="bold", color=OI["green"],
    bbox=dict(fc="white", ec="none", pad=1.2), zorder=7,
)

ortho_arrow(ax, [(5.79, 3.40), (5.79, 2.00)], color=OI["purple"], lw=1.45, ls="--")
ax.text(
    5.89, 2.96, r"State $\max_\prec$ & $R$", ha="left", va="center",
    fontsize=9.2, fontweight="bold", color=OI["purple"],
    bbox=dict(fc="white", ec="none", pad=1.2), zorder=7,
)

ortho_arrow(ax, [(8.24, 2.00), (8.24, 3.40)], color=OI["orange"], lw=1.45, ls="--")
ax.text(
    8.14, 2.30, r"Censored $X_\pi, \delta_\pi$", ha="right", va="center",
    fontsize=9.2, fontweight="bold", color=OI["orange"],
    bbox=dict(fc="white", ec="none", pad=1.2), zorder=7,
)

qk.export_figure(
    fig, OUT, "fig1", overleaf_pdf=OVERLEAF_PDF, source_csvs=[FIG4_CSV],
    preset="ieee_journal", dpi=300,
    notes="V4 IEEE-readable large-typography upgrade of Temporal Validity Contract Architecture.",
)
print("Generated V4 04_J36 fig1")
