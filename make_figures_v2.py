"""Figures for the v2 manuscript.  Outputs 300-dpi PNGs to figures_v2/."""
from __future__ import annotations

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import model_v2 as M

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures_v2")
os.makedirs(OUT, exist_ok=True)

S = json.load(open(os.path.join(HERE, "results_v2", "summary.json")))
ROUTES = list(M.HUMAN_ROUTES)
LABEL = {"Standard IV": "Standard IV", "BBB-shuttle IV": "BBB-shuttle IV",
         "Intranasal": "Intranasal", "FUS-BBB + IV": "FUS-BBB + IV", "ICV/IT": "ICV/IT"}
COL = {"Standard IV": "#4d4d4d", "BBB-shuttle IV": "#1f6fb4", "Intranasal": "#c0392b",
       "FUS-BBB + IV": "#e08e0b", "ICV/IT": "#2e8b57"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8,
                     "axes.linewidth": 0.8, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 300})

# ------------------------------------------------------------------ Figure 1
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(wspace=0.35))
x = np.arange(len(ROUTES))
mw = [S["scenarios"][f"mouse_wb::{r}"]["median_Pmax"] for r in ROUTES]
hw = [S["scenarios"][f"human_wb_mg::{r}"]["median_Pmax"] for r in ROUTES]
lo_m = [S["scenarios"][f"mouse_wb::{r}"]["q25"] for r in ROUTES]
hi_m = [S["scenarios"][f"mouse_wb::{r}"]["q75"] for r in ROUTES]
lo_h = [S["scenarios"][f"human_wb_mg::{r}"]["q25"] for r in ROUTES]
hi_h = [S["scenarios"][f"human_wb_mg::{r}"]["q75"] for r in ROUTES]

ax[0].bar(x - 0.2, mw, 0.38, color="#9ecae1", edgecolor="#4a7fa5", linewidth=0.6,
          label="mouse, 0.45 g", yerr=[np.array(mw) - np.array(lo_m), np.array(hi_m) - np.array(mw)],
          capsize=2, error_kw=dict(lw=0.6))
ax[0].bar(x + 0.2, hw, 0.38, color="#2b6c9b", edgecolor="#1b4a6b", linewidth=0.6,
          label="human, 1,400 g", yerr=[np.array(hw) - np.array(lo_h), np.array(hi_h) - np.array(hw)],
          capsize=2, error_kw=dict(lw=0.6))
ax[0].axhline(1e3, ls=":", lw=0.8, color="0.35")
ax[0].axhline(1e4, ls="--", lw=0.8, color="0.35")
ax[0].set_xlim(-0.55, 5.05)
ax[0].text(4.98, 1.3e3, "$10^3$", fontsize=6.5, color="0.35", ha="right",
           bbox=dict(fc="white", ec="none", pad=0.8))
ax[0].text(4.98, 1.3e4, "$10^4$", fontsize=6.5, color="0.35", ha="right",
           bbox=dict(fc="white", ec="none", pad=0.8))
ax[0].set_yscale("log")
ax[0].set_ylabel("peak protein, copies per target cell")
ax[0].set_xticks(x)
ax[0].set_xticklabels([LABEL[r] for r in ROUTES], rotation=25, ha="right", fontsize=7)
ax[0].legend(frameon=False, fontsize=6.5, loc="upper left")
ax[0].set_title("A  whole-brain mean per cell", fontsize=8.5, loc="left")

fold = [S["cliff"][r]["fold"] for r in ROUTES]
ax[1].barh(x, fold, color=[COL[r] for r in ROUTES], height=0.55)
for i, v in enumerate(fold):
    ax[1].text(v * 1.05, i, (f"{v:.1f}-fold" if v < 20 else f"{v:.0f}-fold"), va="center", fontsize=6.5)
ax[1].set_xscale("log")
ax[1].set_yticks(x)
ax[1].set_yticklabels([LABEL[r] for r in ROUTES], fontsize=7)
ax[1].set_xlabel("mouse-to-human drop in per-cell exposure (fold)")
ax[1].set_title("B  species scaling of the same route", fontsize=8.5, loc="left")
ax[1].invert_yaxis()
fig.savefig(os.path.join(OUT, "Figure_1_exposure_and_cliff.png"), bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------ Figure 2
T = M.T_GRID
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw=dict(wspace=0.3))
for focal, panel in ((False, 0), (True, 1)):
    for r in ROUTES:
        rng = np.random.default_rng(2027)
        m = M.solve_route(M.HUMAN_ROUTES[r], M.N_HUMAN_MICROGLIA, 4000, rng, focal=focal)
        ic = {k: m[k] for k in M.INTRACELLULAR}
        P = M.peak_curve(m["E0"], ic, T)
        med = np.median(P, axis=0)
        ax[panel].plot(T, med, color=COL[r], lw=1.4, label=LABEL[r])
        ax[panel].fill_between(T, np.percentile(P, 25, axis=0), np.percentile(P, 75, axis=0),
                               color=COL[r], alpha=0.13, lw=0)
    ax[panel].axhline(1e3, ls=":", lw=0.8, color="0.35")
    ax[panel].axhline(1e4, ls="--", lw=0.8, color="0.35")
    ax[panel].set_yscale("log")
    ax[panel].set_xlabel("time after dose (h)")
    ax[panel].set_ylim(1, 1e7)
    ax[panel].text(166, 1.7e3, "$10^3$", fontsize=6.5, color="0.35", ha="right",
                   bbox=dict(fc="white", ec="none", pad=0.8))
    ax[panel].text(166, 1.7e4, "$10^4$", fontsize=6.5, color="0.35", ha="right",
                   bbox=dict(fc="white", ec="none", pad=0.8))
ax[0].set_ylabel("protein copies per cell")
ax[0].set_title("A  whole-brain mean per cell", fontsize=8.5, loc="left")
ax[1].set_title("B  inside the volume each route actually reaches", fontsize=8.5, loc="left")
ax[0].legend(fontsize=6.2, loc="upper left", frameon=True, framealpha=0.9,
             edgecolor="none", handlelength=2.2, borderpad=0.5)
fig.savefig(os.path.join(OUT, "Figure_2_kinetics.png"), bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------ Figure 3
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.8), gridspec_kw=dict(wspace=0.42))
lber = [S["scenarios"][f"human_wb_mg::{r}"]["lber_median"] for r in ROUTES]
liqr = [S["scenarios"][f"human_wb_mg::{r}"]["lber_iqr"] for r in ROUTES]
ax[0].barh(x, lber, color=[COL[r] for r in ROUTES], height=0.55,
           xerr=[np.array(lber) - np.array([q[0] for q in liqr]),
                 np.array([q[1] for q in liqr]) - np.array(lber)],
           error_kw=dict(lw=0.7, capsize=2))
ax[0].set_xscale("log")
ax[0].axvline(1.0, ls="--", lw=0.8, color="0.3")
ax[0].set_yticks(x)
ax[0].set_yticklabels([LABEL[r] for r in ROUTES], fontsize=7)
ax[0].invert_yaxis()
ax[0].set_xlabel("liver-to-brain exposure ratio")
ax[0].set_title("A  off-target hepatic exposure", fontsize=8.5, loc="left")

mtd = [S["scenarios"][f"human_wb_mg::{r}"]["mtd_ratio"] for r in ROUTES]
ax[1].barh(x, mtd, color=[COL[r] for r in ROUTES], height=0.55)
ax[1].axvline(1.0, ls="--", lw=0.8, color="0.3")
ax[1].set_xscale("log")
ax[1].set_yticks(x)
ax[1].set_yticklabels([LABEL[r] for r in ROUTES], fontsize=7)
ax[1].invert_yaxis()
ax[1].set_xlabel("hepatic load for $10^4$ copies/cell, $\\times$ 47 mg anchor")
ax[1].set_title("B  dose escalation required", fontsize=8.5, loc="left")
for i, v in enumerate(mtd):
    ax[1].text(v * 1.15, i, f"{v:.3g}x", va="center", fontsize=6.5)
fig.savefig(os.path.join(OUT, "Figure_3_hepatic.png"), bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------ Figure 4
d = np.load(os.path.join(HERE, "results_v2", "iso_grid.npz"))
fb, esc, prt = d["fb"], d["esc"], d["prt"]
fig, ax = plt.subplots(figsize=(4.4, 3.4))
cs = ax.contourf(fb * 100, esc * 100, prt.T, levels=np.arange(0, 101, 10), cmap="viridis")
cb = fig.colorbar(cs, ax=ax, pad=0.02)
cb.set_label("P(≥$10^4$ copies/cell), %", fontsize=7)
cs2 = ax.contour(fb * 100, esc * 100, prt.T, levels=[50, 90], colors=["white", "black"],
                 linewidths=[1.0, 1.4])
ax.text(0.023, 11.0, "50%", color="white", fontsize=7.0, rotation=-46,
        fontweight="bold")
ax.text(0.062, 30.0, "90%", color="black", fontsize=7.0, rotation=-46,
        fontweight="bold")
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("brain parenchymal delivery, % of injected dose")
ax.set_ylabel("cytosolic endosomal escape, %")
# empirical ranges as boxes
ax.add_patch(plt.Rectangle((0.02, 1.0), 0.18, 3.0, fill=False, ec="white", lw=0.9, ls="--"))
ax.text(0.022, 1.12, "standard IV", color="white", fontsize=5.8,
        bbox=dict(fc="black", ec="none", alpha=0.45, pad=1.0))
ax.add_patch(plt.Rectangle((0.30, 1.0), 1.70, 3.0, fill=False, ec="white", lw=0.9, ls="-"))
ax.text(0.33, 1.12, "BBB-shuttle", color="white", fontsize=5.8,
        bbox=dict(fc="black", ec="none", alpha=0.45, pad=1.0))
fig.savefig(os.path.join(OUT, "Figure_4_iso_feasibility.png"), bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------ Figure 5
sens = S["sensitivity"]["BBB-shuttle IV"]
keys = [k for k in sens["wide"] if isinstance(sens["wide"][k], dict)]
s1 = [sens["wide"][k]["S1"] for k in keys]
st = [sens["saltelli_ST"][k] for k in keys]
s1n = [sens["narrow"][k]["S1"] for k in keys]
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw=dict(wspace=0.4))
y = np.arange(len(keys))
ax[0].barh(y - 0.19, s1, 0.36, color="#2b6c9b", label="S1, analytic")
ax[0].barh(y + 0.19, st, 0.36, color="#9ecae1", label="ST, Jansen estimate")
ax[0].set_yticks(y)
ax[0].set_yticklabels(keys, fontsize=7)
ax[0].invert_yaxis()
ax[0].set_xlabel("share of variance in log$_{10}$ peak protein")
ax[0].set_title("A  priors as specified", fontsize=8.5, loc="left")
ax[0].legend(frameon=False, fontsize=6.3, loc="lower right")

ax[1].barh(y - 0.19, s1, 0.36, color="#bdbdbd", label="wide priors")
ax[1].barh(y + 0.19, s1n, 0.36, color="#c0392b", label="within-route priors (2\u00d7\u20133\u00d7)")
ax[1].set_yticks(y)
ax[1].set_yticklabels(keys, fontsize=7)
ax[1].invert_yaxis()
ax[1].set_xlabel("share of variance in log$_{10}$ peak protein")
ax[1].set_title("B  same model, narrower priors", fontsize=8.5, loc="left")
ax[1].legend(frameon=False, fontsize=6.3, loc="lower right")
fig.savefig(os.path.join(OUT, "Figure_5_sensitivity.png"), bbox_inches="tight")
plt.close(fig)

print("figures ->", OUT)
print(os.listdir(OUT))
