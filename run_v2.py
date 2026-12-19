"""Driver: produce every number used in the v2 manuscript.

Outputs -> results_v2/
    summary.json               headline numbers (single source of truth)
    table2_exposure.csv        exposure/feasibility across scenarios
    table3_hepatic.csv         hepatic exposure, LBER, required dose, MTD ratio
    table4_sensitivity.csv     prior widths, predicted vs estimated S1, narrowed S1
    iso_grid.npz               iso-feasibility surface
"""
from __future__ import annotations

import json
import os

import numpy as np

import model_v2 as M

N = 100_000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_v2")
os.makedirs(OUT, exist_ok=True)

SEEDS = {"Standard IV": 101, "BBB-shuttle IV": 102, "Intranasal": 103,
         "FUS-BBB + IV": 104, "ICV/IT": 105}

summary = {"N_draws": N, "MTD_mg": M.MTD_HEPATIC_MG}
scenarios = {}


def run_block(label, routes, n_target_fn, focal, seed_shift):
    out = {}
    for r, p in routes.items():
        rng = np.random.default_rng(SEEDS[r] + seed_shift)
        m = M.solve_route(p, n_target_fn(r), N, rng, focal=focal)
        out[r] = M.summarise(m, r)
        scenarios[f"{label}::{r}"] = out[r]
    return out


print("human whole-brain microglia ...")
human_wb_mg = run_block("human_wb_mg", M.HUMAN_ROUTES, lambda r: M.N_HUMAN_MICROGLIA, False, 0)
print("human whole-brain neurons ...")
human_wb_ne = run_block("human_wb_ne", M.HUMAN_ROUTES, lambda r: M.N_HUMAN_NEURONS, False, 10)
print("human focal ...")
human_focal = run_block("human_focal", M.HUMAN_ROUTES, lambda r: M.N_HUMAN_MICROGLIA, True, 20)


def mouse_target(r):
    return M.draw(*M.MOUSE_MICROGLIA, N, np.random.default_rng(SEEDS[r] + 30))


print("mouse whole-brain microglia ...")
mouse_wb = {}
for r, p in M.MOUSE_ROUTES.items():
    rng = np.random.default_rng(SEEDS[r] + 30)
    m = M.solve_route(p, mouse_target(r), N, rng, focal=False)
    mouse_wb[r] = M.summarise(m, r)
    scenarios[f"mouse_wb::{r}"] = mouse_wb[r]

print("mouse focal ...")
mouse_focal = {}
for r, p in M.MOUSE_ROUTES.items():
    rng = np.random.default_rng(SEEDS[r] + 40)
    m = M.solve_route(p, mouse_target(r), N, rng, focal=True)
    mouse_focal[r] = M.summarise(m, r)
    scenarios[f"mouse_focal::{r}"] = mouse_focal[r]

cliff = {}
for r in M.HUMAN_ROUTES:
    mw, hw = mouse_wb[r]["median_Pmax"], human_wb_mg[r]["median_Pmax"]
    cliff[r] = dict(mouse=mw, human=hw, fold=mw / hw if hw > 0 else float("inf"))
    # focal comparison: mouse focal vs human focal
    cliff[r]["fold_focal"] = (mouse_focal[r]["median_Pmax"] /
                              human_focal[r]["median_Pmax"]
                              if human_focal[r]["median_Pmax"] > 0 else float("inf"))
summary["cliff"] = cliff
summary["scenarios"] = scenarios

# -------------------------------------------------- ICV retention sensitivity
print("ICV/IT retention sensitivity ...")
icv = {}
for tag, fb in (("literature_anchored_1_15pct", (0.010, 0.150)),
                ("previously_assumed_10_40pct", M.ICV_LEGACY_F_BRAIN)):
    p2 = dict(M.HUMAN_ROUTES["ICV/IT"], f_brain=fb)
    rng = np.random.default_rng(777)
    mw = M.solve_route(p2, M.N_HUMAN_MICROGLIA, N, rng, focal=False)
    mf = M.solve_route(p2, M.N_HUMAN_MICROGLIA, N, rng, focal=True)
    icv[tag] = dict(whole=M.summarise(mw, tag), focal=M.summarise(mf, tag))
summary["icv_retention_sensitivity"] = icv

# --------------------------------------------------------- single-cell spread
print("cell-to-cell heterogeneity ...")
het = {}
for tag, routes, n_t in (("human_wb_mg", M.HUMAN_ROUTES, M.N_HUMAN_MICROGLIA),
                         ("human_focal", M.HUMAN_ROUTES, M.N_HUMAN_MICROGLIA),
                         ("mouse_wb", M.MOUSE_ROUTES, None)):
    for r, p in routes.items():
        rng = np.random.default_rng(SEEDS[r] + 50)
        nt = n_t if n_t is not None else M.draw(*M.MOUSE_MICROGLIA, 30_000,
                                                np.random.default_rng(SEEDS[r] + 51))
        m = M.solve_route(p, nt, 30_000, rng, focal="focal" in tag)
        row = {}
        for s in (0.5, 1.0, 1.5):
            row[f"pct_1e3_sigma{s}"] = float(100 * np.mean(
                M.frac_cells_above(m["Pmax"], s, 1e3)))
            row[f"pct_1e4_sigma{s}"] = float(100 * np.mean(
                M.frac_cells_above(m["Pmax"], s, 1e4)))
        het[f"{tag}::{r}"] = row
summary["heterogeneity"] = het

# ------------------------------------------------------------ sensitivity panel
print("sensitivity: analytic decomposition + Saltelli check ...")
import sensitivity_v2 as S

sens = {}
for route in ("Standard IV", "BBB-shuttle IV", "Intranasal", "FUS-BBB + IV", "ICV/IT"):
    wide = S.decompose(route)
    narr = S.decompose(route, narrow=True)
    S1, ST = S.saltelli(route, S.active_keys(route), n_base=16384)
    sens[route] = dict(wide=wide, narrow=narr, saltelli_S1=S1, saltelli_ST=ST)
summary["sensitivity"] = sens

# ---------------------------------------------------------------- elasticities
print("elasticities ...")
ic_med = {k: float(np.sqrt(v[0] * v[1])) for k, v in (
    ("te", M.INTRACELLULAR["t_half_endo_h"]),
    ("eta", M.INTRACELLULAR["endo_escape"]),
    ("tm", M.INTRACELLULAR["t_half_mrna_h"]),
    ("kt", M.INTRACELLULAR["k_trans_h"]),
    ("tp", M.INTRACELLULAR["t_half_prot_h"]),
)}
elas = {}
for lever in ("dose", "f_brain", "f_cell", "eta_esc", "k_trans", "t_half_mrna", "t_half_prot"):
    pm, au = M.elasticity_2fold(1.0e4, ic_med, lever)
    elas[lever] = dict(pmax_fold=pm, auc_fold=au)
summary["elasticity"] = elas

# ------------------------------------------------------------- iso-feasibility
print("iso-feasibility grid ...")
fb_grid = np.logspace(np.log10(1e-4), np.log10(0.30), 40)
esc_grid = np.logspace(np.log10(0.005), np.log10(0.50), 40)
prt = M.iso_feasibility(fb_grid, esc_grid, dose_mg=35.0, n=400, seed=3)
np.savez(os.path.join(OUT, "iso_grid.npz"), fb=fb_grid, esc=esc_grid, prt=prt)
contours = {}
for level in (50.0, 90.0):
    vals = []
    for j, esc in enumerate(esc_grid):
        col = prt[:, j]
        if col.min() <= level <= col.max():
            i = int(np.argmin(np.abs(col - level)))
            vals.append([float(esc), float(fb_grid[i]), float(fb_grid[i] * esc)])
    contours[f"p{int(level)}"] = vals
summary["iso_contours"] = contours
summary["iso_contour_product"] = {
    k: [min(x[2] for x in v), max(x[2] for x in v)] for k, v in contours.items() if v}

# -------------------------------------------------------------- repeat dosing
print("repeat dosing ...")
rep = {}
for r in ("Standard IV", "BBB-shuttle IV", "ICV/IT"):
    rep[r] = {}
    for tag, interval, nd in (("Q72h", 72, 10), ("Q1W", 168, 4)):
        out = M.repeat_dose_series(M.HUMAN_ROUTES[r], M.N_HUMAN_MICROGLIA, interval, nd, n=800)
        out.pop("series_median")
        out.pop("t")
        rep[r][tag] = out
summary["repeat_dosing"] = rep

# ------------------------------------------------------------- consistency
cons = {
    "bbb_vs_std_mouse_fold": mouse_wb["BBB-shuttle IV"]["median_Pmax"] /
                             mouse_wb["Standard IV"]["median_Pmax"],
    "fus_vs_std_mouse_fold": mouse_wb["FUS-BBB + IV"]["median_Pmax"] /
                             mouse_wb["Standard IV"]["median_Pmax"],
    "icv_vs_std_mouse_fold": mouse_wb["ICV/IT"]["median_Pmax"] /
                             mouse_wb["Standard IV"]["median_Pmax"],
    "icv_vs_std_human_focal_fold": human_focal["ICV/IT"]["median_Pmax"] /
                                   human_focal["Standard IV"]["median_Pmax"],
}
summary["consistency_fold_effects"] = cons

# ------------------------------------------------------------------- write out
json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=2)

with open(os.path.join(OUT, "table2_exposure.csv"), "w") as f:
    f.write("scenario,route,median_Mmax,median_Pmax,q25,q75,p_ge_1e3,p_ge_1e4,"
            "gap_to_1e4,median_dur_1e3_h,median_dur_1e4_h,median_auc7,median_t_peak_h\n")
    for k, v in scenarios.items():
        sc, rt = k.split("::")
        f.write(f"{sc},{rt},{v['median_Mmax']:.4g},{v['median_Pmax']:.5g},"
                f"{v['q25']:.5g},{v['q75']:.5g},{v['p_ge_1e3']:.1f},{v['p_ge_1e4']:.1f},"
                f"{v['gap_to_1e4']:.2f},{v['median_dur_1e3']:.0f},{v['median_dur_1e4']:.0f},"
                f"{v['median_auc7']:.5g},{v['median_t_peak']:.1f}\n")

with open(os.path.join(OUT, "table3_hepatic.csv"), "w") as f:
    f.write("route,median_liver_mg,median_brain_mg,lber,lber_iqr,req_dose_mg,"
            "hepatic_load_mg,mtd_ratio\n")
    for r in M.HUMAN_ROUTES:
        v = human_wb_mg[r]
        f.write(f"{r},{v['median_liver_mg']:.4g},{v['median_brain_mg']:.4g},"
                f"{v['lber_median']:.4g},{v['lber_iqr'][0]:.4g}-{v['lber_iqr'][1]:.4g},"
                f"{v['req_dose_mg']:.2f},{v['hepatic_load_mg']:.3f},{v['mtd_ratio']:.3f}\n")

with open(os.path.join(OUT, "table4_sensitivity.csv"), "w") as f:
    f.write("route,input,log10_width,S1_analytic,S1_saltelli,ST_saltelli,ratio,"
            "S1_narrow_prior\n")
    for r, d in sens.items():
        for nm, row in d["wide"].items():
            if not isinstance(row, dict):
                continue
            s1s = d["saltelli_S1"].get(nm, float("nan"))
            f.write(f"{r},{nm},{row['log10_width']:.4f},{row['S1']:.4f},"
                    f"{s1s:.4f},{d['saltelli_ST'].get(nm, float('nan')):.4f},"
                    f"{s1s / row['S1'] if row['S1'] > 0 else float('nan'):.3f},"
                    f"{d['narrow'][nm]['S1']:.4f}\n")

print("done ->", OUT)
