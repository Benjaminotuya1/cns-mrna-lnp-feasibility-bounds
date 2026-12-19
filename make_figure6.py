"""Figure 6: coverage, the marginal-gain law, and the value of a measurement."""
from __future__ import annotations

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "figures_v4")
os.makedirs(OUT, exist_ok=True)

D = json.load(open(os.path.join(ROOT, "results_v4", "extra4.json"), encoding="utf-8"))
C = D["coverage"]
E = D["evsi"]

COL = {"Standard IV": "#4d4d4d", "BBB-shuttle IV": "#1f6fb4", "Intranasal": "#c0392b",
       "FUS-BBB + IV": "#2e8b57", "ICV/IT": "#8e6c1f"}
LAB = {"Standard IV": "Standard IV", "BBB-shuttle IV": "BBB-shuttle",
       "Intranasal": "Intranasal", "FUS-BBB + IV": "FUS-BBB", "ICV/IT": "ICV/IT"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8,
                     "axes.linewidth": 0.7, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 300})

fig, ax = plt.subplots(1, 3, figsize=(7.4, 2.85),
                       gridspec_kw=dict(wspace=0.95, width_ratios=[0.85, 1.15, 1.0]))

# ---------------------------------------------------------------- panel A
m = np.array(D["marginal"]["curve"])
a = ax[0]
a.plot(m[:, 0], m[:, 1], color="#8e6c1f", lw=1.6)
for x, lab in ((1.0, "$\\times 1/4$"), (2.0, "$\\times 1/9$")):
    y = 1.0 / (1 + x) ** 2
    a.plot([x], [y], "o", ms=4, color="#8e6c1f")
    a.annotate(lab, (x, y), textcoords="offset points", xytext=(6, 4), fontsize=6.5,
               color="#5d4713")
a.set_xlabel("$D/K_m$")
a.set_ylabel("marginal brain gain\nper unit liver load")
a.set_title("A  Escalation has squared costs", fontsize=7.6, loc="left")
a.set_xlim(0, 4)
a.set_ylim(0, 1.05)

# ---------------------------------------------------------------- panel B
curve = np.array(C["curve"])
b = ax[1]
b.semilogx(curve[:, 0], 100 * curve[:, 2], color="#1f6fb4", lw=1.4,
           label="$\\theta = 10^4$")
b.semilogx(curve[:, 0], 100 * curve[:, 1], color="#8a8a8a", lw=1.0, ls="--",
           label="$\\theta = 10^3$")
b.axvline(1.0, color="0.55", ls=":", lw=0.9)
b.text(1.12, 52, "$\\lambda = 1$", fontsize=6.2, color="0.35", rotation=90,
       va="center")
rows = C["theta_10000"]
for r, v in rows.items():
    b.plot([v["lam"]], [100 * v["f"]], "o", ms=4.2, color=COL[r],
           markeredgecolor="white", markeredgewidth=0.6, zorder=5)
for r in ("Intranasal", "ICV/IT", "BBB-shuttle IV"):
    v = rows[r]
    dx, dy, ha = {"Intranasal": (2, 9, "left"), "ICV/IT": (-8, 4, "right"),
                  "BBB-shuttle IV": (-8, 4, "right")}[r]
    b.annotate(LAB[r], (v["lam"], 100 * v["f"]), textcoords="offset points",
               xytext=(dx, dy), fontsize=6.0, color=COL[r], ha=ha)
b.set_xlim(0.05, 150)
b.set_ylim(-3, 105)
b.set_xlabel("mean mRNA copies per cell, $\\lambda$")
b.set_ylabel("cells above threshold, %")
b.set_title("B  Coverage is an arrival problem", fontsize=7.6, loc="left")
b.legend(frameon=False, fontsize=6.0, loc="upper left", handlelength=1.4,
         borderaxespad=0.2)

# ---------------------------------------------------------------- panel C
c = ax[2]
ex = E["experiments"]
lab = ["biodistribution\n($f_{brain}$, n = 6)",
       "escape assay\n($\\eta$, n = 3)",
       "translation assay\n($k_{trans}$, n = 3)",
       "single-cell counts\n($\\lambda$, n = 3)"]
vals = [e["evsi_pts"] for e in ex]
order = np.argsort(vals)
y = np.arange(len(ex))
c.barh(y, [vals[i] for i in order], height=0.55, color="#9ecae1",
       edgecolor="#4a7fa5", linewidth=0.6)
c.set_yticks(y)
c.set_yticklabels([lab[i] for i in order], fontsize=6.2)
c.axvline(E["evppi_pts"], color="#c0392b", ls="--", lw=0.9)
c.text(E["evppi_pts"] - 2.0, 0.75, "perfect\ninformation", fontsize=5.8,
       color="#c0392b", ha="right", va="center")
c.set_xlabel("wrong decisions prevented, points")
c.set_title("C  Which experiment first", fontsize=7.6, loc="left")
c.set_xlim(0, max(E["evppi_pts"], max(vals)) * 1.15)
c.set_ylim(-0.8, len(ex) - 0.4)

fig.savefig(os.path.join(OUT, "Figure_6_levers_and_decisions.png"),
            bbox_inches="tight", facecolor="white")
print("wrote", os.path.join(OUT, "Figure_6_levers_and_decisions.png"))
print("EVSI:", [round(v, 1) for v in vals], "EVPPI:", round(E["evppi_pts"], 1))

