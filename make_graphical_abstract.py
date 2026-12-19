"""Graphical abstract: one convention, two outputs (copies per cell, cells above threshold)."""
from __future__ import annotations

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "figures_v4")
os.makedirs(OUT, exist_ok=True)

S = json.load(open(os.path.join(ROOT, "results_v2", "summary.json"), encoding="utf-8"))
V4 = json.load(open(os.path.join(ROOT, "results_v4", "extra4.json"), encoding="utf-8"))

ROUTES = ["Standard IV", "BBB-shuttle IV", "Intranasal", "FUS-BBB + IV", "ICV/IT"]
LAB = {"Standard IV": "Standard IV", "BBB-shuttle IV": "BBB-shuttle",
       "Intranasal": "Intranasal", "FUS-BBB + IV": "FUS-BBB", "ICV/IT": "ICV/IT"}
COL = {"Standard IV": "#4d4d4d", "BBB-shuttle IV": "#1f6fb4", "Intranasal": "#c0392b",
       "FUS-BBB + IV": "#2e8b57", "ICV/IT": "#8e6c1f"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8,
                     "axes.linewidth": 0.7, "savefig.dpi": 400})


def peak(route):
    return S["scenarios"]["human_wb_mg::" + route]["median_Pmax"]


fig = plt.figure(figsize=(7.0, 3.9))

# ------------------------------------------------------------------ flow band
ax = fig.add_axes([0.03, 0.60, 0.94, 0.34])
ax.set_xlim(0, 100)
ax.set_ylim(0, 30)
ax.axis("off")

boxes = [
    (1.5, 13.0, "dose $D$\n(%ID in blood)", "#eef2f6"),
    (19.0, 12.5, "brain uptake\n$f_{brain}$", "#e7eef7"),
    (36.0, 16.5, "mRNA per cell\n$\\lambda = D f_{brain} f_{cell}/N$", "#dce8f4"),
    (57.0, 13.5, "protein per cell\n$P = G\\,\\lambda$", "#e8f1e6"),
    (75.0, 23.0, "cells above $\\theta$\n$\\Pr[\\mathrm{Poisson}(\\lambda)\\geq \\theta/G]$",
     "#f6ece0"),
]
for x, w, txt, fc in boxes:
    ax.add_patch(FancyBboxPatch((x, 8.0), w, 14, boxstyle="round,pad=0.6,rounding_size=1.2",
                                linewidth=0.8, edgecolor="#5b6b7c", facecolor=fc))
    ax.text(x + w / 2, 15.0, txt, ha="center", va="center", fontsize=7.0, color="#1a1a1a")

for x0, x1 in ((15.0, 18.4), (32.1, 35.4), (53.0, 56.4), (70.9, 74.4)):
    ax.add_patch(FancyArrowPatch((x0, 15.0), (x1, 15.0), arrowstyle="-|>", mutation_scale=9,
                                 linewidth=1.0, color="#5b6b7c"))

ax.text(50, 27.2, "One mass convention, two outputs: copies per cell and the fraction of cells "
                  "above threshold", ha="center", va="center", fontsize=9.4, weight="bold",
        color="#12283d")
ax.text(50, 4.2, "the reached volume enters exactly once, as a concentration ($1/\\phi$); "
                 "it is neither re-applied nor cancelled", ha="center", va="center",
        fontsize=7.6, color="#4a5a6a", style="italic")

# ------------------------------------------------------------------ ranking
ax2 = fig.add_axes([0.09, 0.08, 0.86, 0.42])
vals = [peak(r) for r in ROUTES]
order = sorted(range(len(ROUTES)), key=lambda i: vals[i])
xs = range(len(ROUTES))
for pos, i in enumerate(order):
    r = ROUTES[i]
    cov = 100 * V4["coverage"]["theta_10000"][r]["f"]
    ax2.bar(pos, vals[i], width=0.62, color=COL[r], edgecolor="white", linewidth=0.8)
    txt = f"{cov:.0f}%" if cov >= 1 else ("<0.01%" if cov < 0.01 else f"{cov:.2f}%")
    ax2.text(pos, vals[i] * 1.9, txt, ha="center", va="bottom", fontsize=7.6,
             color=COL[r], weight="bold")
ax2.set_yscale("log")
ax2.set_ylim(80, 6e5)
ax2.set_xlim(-0.75, len(ROUTES) - 0.4)
ax2.set_xticks(list(xs))
ax2.set_xticklabels([LAB[ROUTES[i]] for i in order], fontsize=8.2)
ax2.set_ylabel("peak protein copies per cell", fontsize=8.2)
ax2.axhline(1e4, color="#c0392b", ls="--", linewidth=1.0)
ax2.text(-0.72, 1.3e4, "10,000 copies per cell", ha="left", va="bottom",
         fontsize=7.2, color="#c0392b")
for s in ("top", "right"):
    ax2.spines[s].set_visible(False)
ax2.set_title("Median human microglial exposure and the share of cells above threshold "
              "(labels)", fontsize=8.0, loc="left", color="#12283d")

path = os.path.join(OUT, "Graphical_Abstract.png")
fig.savefig(path, bbox_inches="tight", facecolor="white")
print("wrote", path)

