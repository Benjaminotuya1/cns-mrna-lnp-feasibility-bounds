"""Supplementary calculations for the v2 package.

Produces:
  * convergence of the Monte Carlo estimates with sample size (Table S2)
  * the earlier-convention audit table (Table S3)
  * the cell-to-cell heterogeneity table (Table S4)
  * the repeat-dosing table (Table S5)
  * the elasticity table (Table S6)
Writes supp_v2.json next to the results folder.
"""
from __future__ import annotations

import json
import os

import numpy as np

import model_v2 as M

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "results_v2", "supp_v2.json")

SEEDS = {"Standard IV": 101, "BBB-shuttle IV": 202, "Intranasal": 303,
         "FUS-BBB + IV": 404, "ICV/IT": 505}


def convergence():
    out = {}
    for route in ("Standard IV", "BBB-shuttle IV"):
        rows = []
        base = SEEDS[route]
        for n in (25_000, 50_000, 100_000):
            rng = np.random.default_rng(base + n)
            m = M.solve_route(M.HUMAN_ROUTES[route], M.N_HUMAN_MICROGLIA, n, rng)
            d = M.summarise(m, route)
            rows.append(dict(n=n, median=d["median_Pmax"], q25=d["q25"], q75=d["q75"],
                             p3=d["p_ge_1e3"], p4=d["p_ge_1e4"]))
        out[route] = rows
    return out


def decile_split():
    """Median from the first and last decile of the draw index (100k draws)."""
    out = {}
    for route in ("Standard IV", "BBB-shuttle IV"):
        rng = np.random.default_rng(SEEDS[route] + 100_000)
        m = M.solve_route(M.HUMAN_ROUTES[route], M.N_HUMAN_MICROGLIA, 100_000, rng)
        P = m["Pmax"]
        k = P.size // 10
        out[route] = dict(first=float(np.median(P[:k])), last=float(np.median(P[-k:])),
                          all=float(np.median(P)))
    return out


def old_convention():
    """Audit of the two-factor convention: ratio 1/f_sp^2 instead of 1/f_sp."""
    recorded = {"Standard IV": 1.176, "BBB-shuttle IV": 1.177, "Intranasal": 132.9,
                "FUS-BBB + IV": 1248.8, "ICV/IT": 111.6}
    rows = []
    for route, ratio in recorded.items():
        fsp = 1.0 / np.sqrt(ratio)
        rows.append(dict(route=route, old_ratio=ratio, implied_fsp=fsp,
                         corrected_ratio=1.0 / fsp, inflation=1.0 / fsp))
    return rows


def main():
    res = dict(convergence=convergence(), deciles=decile_split(),
               old_convention=old_convention())
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps(res, indent=1)[:2000])
    print("written", OUT)


if __name__ == "__main__":
    main()
