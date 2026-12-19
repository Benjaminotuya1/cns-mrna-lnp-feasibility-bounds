"""v3 add-on analyses.

1. Threshold sweep: P(>=T) for T from 1e2 to 1e6, and whether the route ranking
   survives a change of T (this is the answer to "why 1e4?").
2. Required parenchymal uptake: the f_brain that would have to hold for 50% and
   90% of draws to cross 1e4, expressed against the prior median.
3. Value of information: share of predictive SD (log10 Pmax) that disappears if
   one input is measured exactly = 1 - sqrt(1 - S1).
4. Saturating uptake: brain mass delivered ~ D/(1 + D/Km); effect on escalation.
5. Concentration equivalence of copy-number thresholds.

Writes results_v3/extra.json.  Does not touch results_v2/.
"""
from __future__ import annotations

import json
import os

import numpy as np

import model_v2 as M

N = 100_000
SEEDS = {"Standard IV": 101, "BBB-shuttle IV": 102, "Intranasal": 103,
         "FUS-BBB + IV": 104, "ICV/IT": 105}
THRESHOLDS = [1e2, 3e2, 1e3, 3e3, 1e4, 3e4, 1e5, 1e6]
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "results_v3")
os.makedirs(OUT, exist_ok=True)


def pct_above(P, ths=THRESHOLDS):
    return {f"{t:g}": float(100.0 * np.mean(P >= t)) for t in ths}


def run_route(params, n_target, seed, focal=False):
    rng = np.random.default_rng(seed)
    return M.solve_route(params, n_target, N, rng, focal=focal)


extra = {"N_draws": N, "thresholds": THRESHOLDS, "human": {}, "mouse": {}}

# ---------------------------------------------------------------- threshold sweep
print("human threshold sweep ...")
for r, p in M.HUMAN_ROUTES.items():
    m = run_route(p, M.N_HUMAN_MICROGLIA, SEEDS[r])
    P = m["Pmax"]
    k = P / np.maximum(m["f_brain"], 1e-30)          # Pmax per unit f_brain
    fb_prior_med = float(np.sqrt(p["f_brain"][0] * p["f_brain"][1]))
    fb50 = 1e4 / float(np.median(k))
    fb90 = 1e4 / float(np.percentile(k, 10))          # 10% below -> 90% above
    extra["human"][r] = dict(
        p_ge=pct_above(P),
        fb_req_50=fb50, fb_req_90=fb90,
        fb_prior_median=fb_prior_med,
        fb_req_50_fold=fb50 / fb_prior_med,
        fb_req_90_fold=fb90 / fb_prior_med,
    )
    print(f"  {r:16s} fb50={fb50:.2e} ({fb50/fb_prior_med:.2f}x prior median)")

print("mouse threshold sweep ...")
for r, p in M.MOUSE_ROUTES.items():
    nt = M.draw(*M.MOUSE_MICROGLIA, N, np.random.default_rng(SEEDS[r] + 30))
    m = run_route(p, nt, SEEDS[r] + 30)
    extra["mouse"][r] = dict(p_ge=pct_above(m["Pmax"]))

# ------------------------------------------------------------------- ranking
rank = {}
for t in THRESHOLDS:
    key = f"{t:g}"
    order = sorted(M.HUMAN_ROUTES, key=lambda r: -extra["human"][r]["p_ge"][key])
    rank[key] = order
extra["ranking_by_threshold"] = rank
extra["ranking_invariant"] = len({tuple(v) for v in rank.values()}) == 1
ref = rank[f"{1e4:g}"]
extra["ranking_stable_band"] = [t for t in THRESHOLDS if rank[f"{t:g}"] == ref]
extra["ranking_reference"] = ref

# ------------------------------------------------------------------ value of info
with open(os.path.join(ROOT, "results_v2", "summary.json"), encoding="utf-8") as fh:
    base = json.load(fh)
voi = {}
for route, d in base["sensitivity"].items():
    voi[route] = {k: 1.0 - float(np.sqrt(max(0.0, 1.0 - v["S1"])))
                  for k, v in d["wide"].items() if isinstance(v, dict)}
extra["voi_reduction"] = voi

# --------------------------------------------------------------- saturation
print("saturating uptake ...")
DOSES = [7.0, 20.0, 35.0, 47.0, 70.0]
KM = [15.0, 50.0]
sat = {}
for route in ("Standard IV", "BBB-shuttle IV", "FUS-BBB + IV"):
    sat[route] = {}
    for D in DOSES:
        p2 = dict(M.HUMAN_ROUTES[route], dose=(D, D))
        rng = np.random.default_rng(int(SEEDS[route]))
        m = M.solve_route(p2, M.N_HUMAN_MICROGLIA, 20_000, rng)
        row = {}
        for km in [None] + KM:
            atten = 1.0 if km is None else 1.0 / (1.0 + D / km)
            P = m["Pmax"] * atten
            brain_mg = D * float(np.median(m["f_brain"])) * atten
            liver_mg = D * float(np.median(m["f_liver"]))
            row["linear" if km is None else f"Km{int(km)}"] = dict(
                median_Pmax=float(np.median(P)),
                p_ge_1e4=float(100.0 * np.mean(P >= 1e4)),
                brain_mg=brain_mg,
                liver_mg=liver_mg,
                ratio=brain_mg / liver_mg,
            )
        sat[route][f"{D:g}"] = row
extra["saturation"] = {"doses": DOSES, "Km_mg": KM, "rows": sat}

# doubling from Km to 2*Km increases delivered mass by 4/3
extra["saturation"]["doubling_gain_at_Km"] = 4.0 / 3.0

# ------------------------------------------------- concentration equivalence
NA = 6.02214076e23
conc = {}
for th in (1e3, 1e4, 1e5):
    row = {}
    for pL in (1.0, 2.0, 4.0):
        litres = pL * 1e-12
        row[f"V{pL:g}pL"] = th / (litres * NA) * 1e9      # nM
    conc[f"{th:g}"] = row
extra["concentration_nM"] = conc

with open(os.path.join(OUT, "extra.json"), "w", encoding="utf-8") as fh:
    json.dump(extra, fh, indent=2)

print("ranking invariant:", extra["ranking_invariant"])
print("done ->", OUT)
