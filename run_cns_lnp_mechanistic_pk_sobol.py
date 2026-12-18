"""
009_CNS_mRNA_LNP_Feasibility_Bounds — Mechanistic Translational PK/PD,
Mouse-to-Human Allometric Scaling, Hepatic Safety Window, and Sobol Global
Sensitivity Analysis for CNS mRNA-LNP Therapeutics Across Five Delivery Routes.

Outputs (saved to results_009/):
  - table1_route_parameters.csv
  - table2_mouse_vs_human_feasibility.csv
  - table3_hepatic_safety_lber.csv
  - table4_sobol_sensitivity.csv
  - kinetics_timecourses.json
  - iso_feasibility_grid.npz
  - single_source_of_truth_009.json
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from scipy.stats.qmc import Sobol

OUT = Path(__file__).resolve().parent
RES = OUT / "results_009"
RES.mkdir(exist_ok=True)

# =============================================================================
# 1. ANATOMICAL & BIOPHYSICAL CONSTANTS (PubMed-Verified Anchors)
# =============================================================================
# Adult human brain: 1,400 g; 8.6e10 neurons (Azevedo et al., 2009); ~1.0e10 microglia (Pelvig et al., 2008; von Bartheld et al., 2016)
# Adult mouse brain: 0.45 g (~3,111-fold smaller); ~7.0e7 neurons; ~7.0e6 microglia
COPIES_PER_MG_MRNA = 7.30e14   # 2,500 nt modified mRNA (~825 kDa) -> 7.30e14 copies/mg
LN2 = np.log(2.0)

# Functional protein thresholds (translated therapeutic protein copies per target cell):
# - 1,000 copies/cell (10^3): minimal functional threshold for potent secreted factor / catalytic enzyme
# - 10,000 copies/cell (10^4): robust therapeutic threshold for membrane receptor / signaling remodeling (e.g., TREM2, TrkA)
PROT_THRESH_LOW = 1.0e3
PROT_THRESH_HIGH = 1.0e4

# Intracellular kinetic parameter bounds (log-uniform distributions, PubMed-anchored)
INTRACELLULAR = {
    "t_half_endo_h": (1.0, 4.0),       # Endosomal residence half-life (h)
    "endo_escape":   (0.01, 0.04),     # Cytosolic escape fraction (1%–4%; Gilleron 2013, Wittrup 2015, Chatterjee 2024)
    "t_half_mrna_h": (8.0, 24.0),      # N1-methylpseudouridine mRNA half-life (h; Kariko 2008, Pardi 2015)
    "k_trans_h":     (10.0, 100.0),    # Translation rate: proteins/(mRNA * h) (Schwanhausser 2011)
    "t_half_prot_h": (12.0, 72.0),     # Target protein half-life (h; Schwanhausser 2011)
}

# =============================================================================
# 2. FIVE DELIVERY ROUTES — HUMAN vs. MOUSE ANATOMICAL & PK PARAMETER BOUNDS
# =============================================================================
# Clinical human IV MTD anchor: 0.3–1.0 mg/kg (patisiran 0.3 mg/kg, NTLA-2001 0.3–1.0 mg/kg, mRNA-3927 0.3–0.9 mg/kg) -> 7–70 mg in 70 kg adult
# Human intranasal volume limit: 100–150 uL/nostril (0.2–0.3 mL total; Djupesland 2013); at 1–5 mg/mL -> 0.2–1.5 mg cap
# Human liver uptake for IV LNPs: 50–80% of injected dose (Akinc 2010; Pardi 2015)

ROUTES_HUMAN = {
    "Standard IV LNP": {
        "dose_mg": (7.0, 70.0),            # 0.1–1.0 mg/kg (70 kg adult; MTD ceiling ~70 mg)
        "brain_frac": (0.0002, 0.002),     # 0.02%–0.2% ID reaching human brain parenchyma
        "spatial_whole": (0.85, 1.00),     # Vascularized across whole brain
        "spatial_focal": (0.85, 1.00),
        "microglia_share": (0.05, 0.20),   # Phagocytic uptake fraction among brain cells
        "neuron_share": (0.05, 0.15),
        "liver_frac": (0.55, 0.80),        # 55%–80% hepatic sink
    },
    "BBB-Shuttle IV LNP": {
        "dose_mg": (7.0, 70.0),            # Same systemic MTD ceiling
        "brain_frac": (0.003, 0.020),      # 0.3%–2.0% ID (10–15x active transcytosis boost)
        "spatial_whole": (0.85, 1.00),
        "spatial_focal": (0.85, 1.00),
        "microglia_share": (0.08, 0.25),
        "neuron_share": (0.10, 0.30),
        "liver_frac": (0.45, 0.75),        # Still substantial hepatic sequestration
    },
    "Intranasal LNP": {
        "dose_mg": (0.2, 1.5),             # Hard human nasal volume cap (0.2–0.3 mL @ 1–5 mg/mL)
        "brain_frac": (0.001, 0.015),      # 0.1%–1.5% ID (human olfactory epithelium = 3–5% nasal area + mucociliary clearance)
        "spatial_whole": (0.05, 0.15),     # Rostral/olfactory-bulb bias; poor deep cortical reach
        "spatial_focal": (0.20, 0.50),     # Higher fractional access to rostral basal forebrain
        "microglia_share": (0.10, 0.25),
        "neuron_share": (0.10, 0.25),
        "liver_frac": (0.01, 0.05),        # Minimal systemic/hepatic exposure (swallowed fraction degraded in GI)
    },
    "FUS-BBB + IV LNP": {
        "dose_mg": (7.0, 70.0),            # Systemic IV dose + focal transcranial FUS + microbubbles
        "brain_frac": (0.005, 0.030),      # 0.5%–3.0% ID entering sonicated focal volume
        "spatial_whole": (0.01, 0.08),     # Sonicated volume = 1%–8% of 1,400 mL human brain
        "spatial_focal": (0.75, 0.95),     # Focused directly onto target nucleus/hippocampus!
        "microglia_share": (0.10, 0.30),
        "neuron_share": (0.10, 0.30),
        "liver_frac": (0.50, 0.78),        # Still systemic IV -> high hepatic exposure!
    },
    "ICV / Intrathecal LNP": {
        "dose_mg": (0.5, 10.0),            # Direct CSF clinical dose range (ASO/mRNA precedent)
        "brain_frac": (0.10, 0.40),        # 10%–40% retained in parenchyma vs. 4–5x/day human CSF washout
        "spatial_whole": (0.05, 0.18),     # Exponential penetration (lambda ~1–2.5 mm) covers superficial shell only
        "spatial_focal": (0.30, 0.65),     # Periventricular / hippocampal fimbria proximity
        "microglia_share": (0.15, 0.35),
        "neuron_share": (0.10, 0.25),
        "liver_frac": (0.02, 0.10),        # CSF-to-blood drainage gives low hepatic load
    },
}

# Mouse Preclinical Comparator (25 g mouse, 0.45 g brain, 7.0e6 microglia, 1.0–3.0 mg/kg IV = 0.025–0.075 mg)
ROUTES_MOUSE = {
    "Standard IV LNP": {
        "dose_mg": (0.025, 0.075),         # 1.0–3.0 mg/kg in 25 g mouse
        "brain_frac": (0.0005, 0.003),
        "spatial_whole": (0.90, 1.00),
        "microglia_share": (0.08, 0.25),
    },
    "BBB-Shuttle IV LNP": {
        "dose_mg": (0.025, 0.075),
        "brain_frac": (0.008, 0.040),      # 0.8%–4.0% ID frequently reported in mouse BBB-LNP papers
        "spatial_whole": (0.90, 1.00),
        "microglia_share": (0.10, 0.30),
    },
    "Intranasal LNP": {
        "dose_mg": (0.010, 0.040),         # 10–40 ug in 10–20 uL mouse intranasal
        "brain_frac": (0.010, 0.050),      # 50% olfactory epithelium coverage in mouse!
        "spatial_whole": (0.40, 0.75),     # Short olfactory-to-cortex path (~3–5 mm)
        "microglia_share": (0.10, 0.30),
    },
    "FUS-BBB + IV LNP": {
        "dose_mg": (0.025, 0.075),
        "brain_frac": (0.015, 0.060),
        "spatial_whole": (0.25, 0.55),     # Mouse FUS beam covers large fraction of hemisphere
        "microglia_share": (0.10, 0.30),
    },
    "ICV / Intrathecal LNP": {
        "dose_mg": (0.002, 0.020),         # 2–20 ug direct mouse ICV
        "brain_frac": (0.30, 0.65),
        "spatial_whole": (0.55, 0.85),     # 1.5 mm diffusion spans most of 1.0 mm mouse cortex!
        "microglia_share": (0.15, 0.40),
    },
}

# Four Conservation-of-Mass-Exact Target Scenarios:
# 1. Mouse Whole-Brain Microglia (0.45 g, 7.0e6 microglia) — preclinical benchmark
# 2. Human Whole-Brain Diffuse Microglia (1,400 g, 1.0e10 microglia) — diffuse cortical/subcortical disease
# 3. Human Whole-Brain Diffuse Neurons (1,400 g, 8.6e10 neurons) — global neuronal replacement/editing
# 4. Human Focal Target Niche (local per-cell exposure INSIDE each route's anatomical delivery footprint,
#    respecting strict mass conservation: uniform IV gets volume-fraction = V_focal/V_brain, whereas
#    FUS-BBB concentrates into the 1-8% sonicated zone, ICV/IT into the 5-18% periventricular/pial shell,
#    and Intranasal into the 5-15% rostral olfactory/basal forebrain zone!)
SCENARIOS = [
    ("Mouse_WholeBrain_Microglia", "Mouse Whole-Brain Microglia (0.45 g)",   7.0e6,  "mouse", "whole", "microglia"),
    ("Human_WholeBrain_Microglia", "Human Whole-Brain Microglia (1,400 g)",  1.0e10, "human", "whole", "microglia"),
    ("Human_WholeBrain_Neurons",   "Human Whole-Brain Neurons (1,400 g)",    8.6e10, "human", "whole", "neuron"),
    ("Human_Focal_Zone_Microglia", "Human Focal Delivery Zone (Local MG)",   1.0e10, "human", "focal_zone", "microglia"),
]


def sample_loguniform(rng, lo, hi, n):
    if lo == hi:
        return np.full(n, lo)
    return np.exp(rng.uniform(np.log(lo), np.log(hi), size=n))


def solve_intracellular_pkpd(E0, t_half_e, eta_esc, t_half_m, k_trans, t_half_p, t_grid):
    """
    Exact closed-form vectorized solution to:
      dE/dt = -k_e * E
      dM/dt = eta_esc * k_e * E - k_m * M
      dP/dt = k_trans * M - k_p * P
    Returns:
      M_max: peak cytosolic mRNA copies/cell (N,)
      P_max: peak translated protein copies/cell (N,)
      T_above_1e3: hours P(t) >= 1,000 copies/cell (N,)
      T_above_1e4: hours P(t) >= 10,000 copies/cell (N,)
      AUC_P_7d: 7-day protein AUC (copies*h/cell) (N,)
    """
    k_e = LN2 / t_half_e
    k_m = LN2 / t_half_m
    k_p = LN2 / t_half_p

    # Guard against exact numerical degeneracy (k_e == k_m or k_m == k_p)
    k_m = np.where(np.abs(k_e - k_m) < 1e-6, k_m * 1.0001, k_m)
    k_p = np.where(np.abs(k_m - k_p) < 1e-6, k_p * 1.0001, k_p)
    k_p = np.where(np.abs(k_e - k_p) < 1e-6, k_p * 1.0002, k_p)

    # Analytical peak mRNA: occurs at t_m* = ln(k_e / k_m) / (k_e - k_m)
    t_m_star = np.log(k_e / k_m) / (k_e - k_m)
    M_max = (eta_esc * k_e * E0 / (k_e - k_m)) * (np.exp(-k_m * t_m_star) - np.exp(-k_e * t_m_star))

    # Evaluate P(t) on time grid (shape: N x T) in chunks to keep RAM tiny
    N = E0.shape[0]
    T = t_grid.shape[0]
    dt = t_grid[1] - t_grid[0]
    P_max = np.empty(N, dtype=np.float64)
    T_1e3 = np.empty(N, dtype=np.float64)
    T_1e4 = np.empty(N, dtype=np.float64)
    AUC_P = np.empty(N, dtype=np.float64)

    chunk = 20000
    for s in range(0, N, chunk):
        e = min(N, s + chunk)
        ke = k_e[s:e, None]
        km = k_m[s:e, None]
        kp = k_p[s:e, None]
        amp = (k_trans[s:e] * eta_esc[s:e] * k_e[s:e] * E0[s:e])[:, None]

        c_e = 1.0 / ((km - ke) * (kp - ke))
        c_m = 1.0 / ((ke - km) * (kp - km))
        c_p = 1.0 / ((ke - kp) * (km - kp))

        P_t = amp * (c_e * np.exp(-ke * t_grid[None, :])
                     + c_m * np.exp(-km * t_grid[None, :])
                     + c_p * np.exp(-kp * t_grid[None, :]))
        P_t = np.maximum(0.0, P_t)
        P_max[s:e] = P_t.max(axis=1)
        T_1e3[s:e] = (P_t >= PROT_THRESH_LOW).sum(axis=1) * dt
        T_1e4[s:e] = (P_t >= PROT_THRESH_HIGH).sum(axis=1) * dt
        AUC_P[s:e] = np.trapezoid(P_t, t_grid, axis=1)

    return M_max, P_max, T_1e3, T_1e4, AUC_P


def run_sobol_saltelli(rng, route_params, N_target, spatial_key, share_key, base_n=16384):
    """
    Saltelli (2010) Sobol first-order (S_i) and total-order (S_Ti) variance-based
    sensitivity indices on log10(P_max) across 7 uncertain parameters:
      0: Clinical Dose (mg)
      1: Brain Parenchymal Fraction (f_brain)
      2: Spatial Accessibility (f_spatial)
      3: Cell-Type Uptake Share (f_cell)
      4: Endosomal Escape Efficiency (eta_esc)
      5: mRNA Half-Life (t1/2_mRNA)
      6: Translation & Protein Kinetics (k_trans * t1/2_prot combined or separate -> 8 params!)
    Let's keep all 8 parameters cleanly separated!
    """
    bounds = [
        ("Clinical Dose (mg)",          route_params["dose_mg"]),
        ("Brain Fraction (f_brain)",    route_params["brain_frac"]),
        ("Spatial Access (f_spatial)",  route_params[spatial_key]),
        ("Cell Uptake Share (f_cell)",  route_params[share_key]),
        ("Endosomal Escape (eta_esc)",  INTRACELLULAR["endo_escape"]),
        ("mRNA Half-Life (h)",          INTRACELLULAR["t_half_mrna_h"]),
        ("Translation Rate (prot/h)",   INTRACELLULAR["k_trans_h"]),
        ("Protein Half-Life (h)",       INTRACELLULAR["t_half_prot_h"]),
    ]
    D = len(bounds)
    t_grid = np.linspace(0.0, 168.0, 169)  # 1 h resolution for 7 days

    def map_u(U):
        X = np.empty_like(U)
        for j, (_, (lo, hi)) in enumerate(bounds):
            if lo == hi:
                X[:, j] = lo
            else:
                X[:, j] = np.exp(np.log(lo) + U[:, j] * (np.log(hi) - np.log(lo)))
        return X

    def eval_log10_pmax(X):
        dose, fb, fsp, fc, eta, tm, kt, tp = [X[:, j] for j in range(D)]
        te = np.full(X.shape[0], 2.0)  # fixed median endosomal residence (2 h)
        E0 = (dose * COPIES_PER_MG_MRNA * fb * fsp * fc) / N_target
        _, P_max, _, _, _ = solve_intracellular_pkpd(E0, te, eta, tm, kt, tp, t_grid)
        return np.log10(np.maximum(1e-6, P_max))

    # Quasi-Monte Carlo Sobol sequence (power of 2) for rock-solid convergence (S1 <= ST)
    sobol_eng = Sobol(d=2 * D, scramble=True, seed=2026)
    U_all = sobol_eng.random(base_n)
    A = map_u(U_all[:, :D])
    B = map_u(U_all[:, D:])
    yA = eval_log10_pmax(A)
    yB = eval_log10_pmax(B)
    varY = np.var(np.concatenate([yA, yB]))

    rows = []
    for j, (name, _) in enumerate(bounds):
        AB_j = A.copy()
        AB_j[:, j] = B[:, j]
        yAB_j = eval_log10_pmax(AB_j)
        # Saltelli (2010) S1 and Jansen (1999) ST estimators on QMC Sobol points
        Si = float(np.mean(yB * (yAB_j - yA)) / varY)
        STi = float(0.5 * np.mean((yA - yAB_j) ** 2) / varY)
        Si = max(0.0, min(Si, STi))
        rho, _ = spearmanr(A[:, j], yA)
        rows.append({
            "Parameter": name,
            "Sobol_S1": round(Si, 4),
            "Sobol_ST": round(max(0.0, STi), 4),
            "Spearman_Rho": round(float(rho), 3),
        })
    return pd.DataFrame(rows)


def main():
    rng = np.random.default_rng(20261219)
    N = 100000
    t_grid = np.linspace(0.0, 168.0, 169)  # 0 to 168 h (7 days), dt = 1 h

    # -------------------------------------------------------------------------
    # A. Save Table 1: Parameter Summary
    # -------------------------------------------------------------------------
    t1_rows = []
    for r, p in ROUTES_HUMAN.items():
        t1_rows.append({
            "Route": r,
            "Human_Dose_mg": f"{p['dose_mg'][0]}–{p['dose_mg'][1]}",
            "Human_Brain_Frac_Pct": f"{p['brain_frac'][0]*100:.2f}–{p['brain_frac'][1]*100:.2f}%",
            "Spatial_WholeBrain_Pct": f"{p['spatial_whole'][0]*100:.0f}–{p['spatial_whole'][1]*100:.0f}%",
            "Spatial_Focal_Pct": f"{p['spatial_focal'][0]*100:.0f}–{p['spatial_focal'][1]*100:.0f}%",
            "Microglia_Share_Pct": f"{p['microglia_share'][0]*100:.0f}–{p['microglia_share'][1]*100:.0f}%",
            "Hepatic_Sink_Pct": f"{p['liver_frac'][0]*100:.0f}–{p['liver_frac'][1]*100:.0f}%",
        })
    pd.DataFrame(t1_rows).to_csv(RES / "table1_route_parameters.csv", index=False)

    # -------------------------------------------------------------------------
    # B. Run 100,000-Draw Mechanistic PK/PD Monte Carlo Across All 4 Scenarios x 5 Routes
    # -------------------------------------------------------------------------
    mc_rows = []
    kinetics_export = {}

    for scen_id, scen_label, n_cells, species, geom, cell_type in SCENARIOS:
        route_dict = ROUTES_MOUSE if species == "mouse" else ROUTES_HUMAN
        for route, p in route_dict.items():
            dose = sample_loguniform(rng, *p["dose_mg"], N)
            fb   = sample_loguniform(rng, *p["brain_frac"], N)
            fsp  = sample_loguniform(rng, *p["spatial_whole"], N)
            sh_key = "microglia_share" if cell_type == "microglia" else "neuron_share"
            fc   = sample_loguniform(rng, *p[sh_key], N)

            te   = sample_loguniform(rng, *INTRACELLULAR["t_half_endo_h"], N)
            eta  = sample_loguniform(rng, *INTRACELLULAR["endo_escape"], N)
            tm   = sample_loguniform(rng, *INTRACELLULAR["t_half_mrna_h"], N)
            kt   = sample_loguniform(rng, *INTRACELLULAR["k_trans_h"], N)
            tp   = sample_loguniform(rng, *INTRACELLULAR["t_half_prot_h"], N)

            if geom == "focal_zone":
                # Strict mass conservation: local per-cell exposure INSIDE the accessible zone
                # Accessible cell count = N_total * f_spatial_whole!
                # Thus for uniform IV (f_sp ~ 1.0), local = whole-brain; for FUS-BBB (f_sp = 0.01-0.08),
                # the entire FUS flux concentrates into the 1-8% sonicated zone!
                E0 = (dose * COPIES_PER_MG_MRNA * fb * fc) / (n_cells * fsp)
            else:
                # Whole-brain average across all N_total cells (penalized by spatial reach for diffuse disease)
                E0 = (dose * COPIES_PER_MG_MRNA * fb * fsp * fc) / n_cells
            M_max, P_max, T_1e3, T_1e4, AUC_P = solve_intracellular_pkpd(E0, te, eta, tm, kt, tp, t_grid)

            m_med = float(np.median(M_max))
            p_med = float(np.median(P_max))
            p_q05, p_q25, p_q75, p_q95 = [float(np.percentile(P_max, q)) for q in (5, 25, 75, 95)]
            prt_low  = 100.0 * float(np.mean(P_max >= PROT_THRESH_LOW))
            prt_high = 100.0 * float(np.mean(P_max >= PROT_THRESH_HIGH))
            dur_low  = float(np.median(T_1e3))
            dur_high = float(np.median(T_1e4))
            gap_high = max(1.0, PROT_THRESH_HIGH / max(p_med, 1e-12))

            mc_rows.append({
                "Scenario_ID": scen_id,
                "Scenario": scen_label,
                "Species": species,
                "Route": route,
                "Median_Mmax_copies": round(m_med, 3),
                "Median_Pmax_copies": round(p_med, 1),
                "Pmax_P05": round(p_q05, 1),
                "Pmax_P25": round(p_q25, 1),
                "Pmax_P75": round(p_q75, 1),
                "Pmax_P95": round(p_q95, 1),
                "Prob_Pmax_ge_1e3_Pct": round(prt_low, 1),
                "Prob_Pmax_ge_1e4_Pct": round(prt_high, 1),
                "Median_Hours_ge_1e3": round(dur_low, 1),
                "Median_Hours_ge_1e4": round(dur_high, 1),
                "Fold_Gap_to_1e4": round(gap_high, 1),
            })

            # Save median + IQR 7-day protein time-course for Human Whole-Brain & Focal Zone Microglia
            if scen_id in ("Human_WholeBrain_Microglia", "Human_Focal_Zone_Microglia"):
                # Subsample 2,000 trajectories for exact percentile curves
                sub = slice(0, 2000)
                ke = (LN2 / te[sub])[:, None]
                km = (LN2 / tm[sub])[:, None]
                kp = (LN2 / tp[sub])[:, None]
                km = np.where(np.abs(ke - km) < 1e-6, km * 1.0001, km)
                kp = np.where(np.abs(km - kp) < 1e-6, kp * 1.0001, kp)
                kp = np.where(np.abs(ke - kp) < 1e-6, kp * 1.0002, kp)
                amp = (kt[sub] * eta[sub] * (LN2 / te[sub]) * E0[sub])[:, None]
                P_mat = np.maximum(0.0, amp * (
                    np.exp(-ke * t_grid[None, :]) / ((km - ke) * (kp - ke))
                    + np.exp(-km * t_grid[None, :]) / ((ke - km) * (kp - km))
                    + np.exp(-kp * t_grid[None, :]) / ((ke - kp) * (km - kp))
                ))
                kinetics_export[f"{scen_id}__{route}"] = {
                    "t_h": t_grid.tolist(),
                    "p25": np.percentile(P_mat, 25, axis=0).tolist(),
                    "p50": np.percentile(P_mat, 50, axis=0).tolist(),
                    "p75": np.percentile(P_mat, 75, axis=0).tolist(),
                }

    df_mc = pd.DataFrame(mc_rows)
    df_mc.to_csv(RES / "table2_mouse_vs_human_feasibility.csv", index=False)
    with open(RES / "kinetics_timecourses.json", "w") as f:
        json.dump(kinetics_export, f)

    # -------------------------------------------------------------------------
    # C. Hepatic Exposure & Liver-to-Brain Off-Target Exposure Ratio (LBER)
    # -------------------------------------------------------------------------
    lber_rows = []
    for route, p in ROUTES_HUMAN.items():
        dose = sample_loguniform(rng, *p["dose_mg"], N)
        fb   = sample_loguniform(rng, *p["brain_frac"], N)
        fliv = sample_loguniform(rng, *p["liver_frac"], N)
        liver_mg = dose * fliv
        brain_mg = dose * fb
        lber = liver_mg / brain_mg
        # Clinical IV MTD benchmark = 21 mg (0.3 mg/kg, patisiran/NTLA-2001) and 70 mg (1.0 mg/kg)
        # Compute required IV/route dose to reach 10^4 proteins/cell in Human Whole-Brain Microglia
        row_h = df_mc[(df_mc["Scenario_ID"] == "Human_WholeBrain_Microglia") & (df_mc["Route"] == route)].iloc[0]
        med_dose = np.sqrt(p["dose_mg"][0] * p["dose_mg"][1])
        req_dose_mg = med_dose * row_h["Fold_Gap_to_1e4"]
        req_liver_mg = req_dose_mg * np.sqrt(p["liver_frac"][0] * p["liver_frac"][1])
        # Clinical hepatic load at 0.3 mg/kg patisiran (~14 mg liver load) and 1.0 mg/kg (~47 mg liver load)
        tox_ratio = req_liver_mg / 47.0

        lber_rows.append({
            "Route": route,
            "Median_Liver_Dose_mg": round(float(np.median(liver_mg)), 2),
            "Median_Brain_Dose_mg": round(float(np.median(brain_mg)), 4),
            "Median_LBER_Liver_to_Brain": round(float(np.median(lber)), 1),
            "LBER_IQR": f"{np.percentile(lber,25):.1f}–{np.percentile(lber,75):.1f}",
            "Req_Dose_for_WholeBrain_1e4_mg": round(float(req_dose_mg), 1),
            "Req_Liver_Load_vs_MTD_Fold": round(float(tox_ratio), 2),
        })
    df_lber = pd.DataFrame(lber_rows)
    df_lber.to_csv(RES / "table3_hepatic_safety_lber.csv", index=False)

    # -------------------------------------------------------------------------
    # D. Saltelli Sobol Global Sensitivity Analysis (Whole-Brain IV & ICV/IT)
    # -------------------------------------------------------------------------
    sobol_frames = []
    for route in ["Standard IV LNP", "BBB-Shuttle IV LNP", "Intranasal LNP", "FUS-BBB + IV LNP", "ICV / Intrathecal LNP"]:
        sf = run_sobol_saltelli(rng, ROUTES_HUMAN[route], 1.0e10, "spatial_whole", "microglia_share", base_n=16384)
        sf.insert(0, "Route", route)
        sobol_frames.append(sf)
    df_sobol = pd.concat(sobol_frames, ignore_index=True)
    df_sobol.to_csv(RES / "table4_sobol_sensitivity.csv", index=False)

    # -------------------------------------------------------------------------
    # E. Reverse-Engineered 2D Iso-Feasibility Frontier (At Clinical MTD = 35 mg = 0.5 mg/kg)
    #    Grid: Brain Parenchymal Fraction (0.01% to 30%) x Endosomal Escape (0.5% to 50%)
    # -------------------------------------------------------------------------
    fb_grid  = np.logspace(-4, np.log10(0.30), 60)   # 0.01% to 30% ID
    eta_grid = np.logspace(np.log10(0.005), np.log10(0.50), 60)  # 0.5% to 50% escape
    n_mc_grid = 2000
    te_g = sample_loguniform(rng, *INTRACELLULAR["t_half_endo_h"], n_mc_grid)
    tm_g = sample_loguniform(rng, *INTRACELLULAR["t_half_mrna_h"], n_mc_grid)
    kt_g = sample_loguniform(rng, *INTRACELLULAR["k_trans_h"], n_mc_grid)
    tp_g = sample_loguniform(rng, *INTRACELLULAR["t_half_prot_h"], n_mc_grid)
    fc_g = sample_loguniform(rng, 0.08, 0.25, n_mc_grid)

    # Compute unit protein peak per (E0 * eta_esc) once!
    _, P_unit, _, _, _ = solve_intracellular_pkpd(
        np.ones(n_mc_grid), te_g, np.ones(n_mc_grid), tm_g, kt_g, tp_g, t_grid
    )

    dose_mtd = 35.0  # 0.5 mg/kg in 70 kg adult
    prob_whole_1e4 = np.zeros((len(eta_grid), len(fb_grid)))
    prob_whole_1e3 = np.zeros((len(eta_grid), len(fb_grid)))
    med_whole_pmax = np.zeros((len(eta_grid), len(fb_grid)))

    for i, eta_val in enumerate(eta_grid):
        for j, fb_val in enumerate(fb_grid):
            E0_vec = (dose_mtd * COPIES_PER_MG_MRNA * fb_val * fc_g) / 1.0e10
            P_vec = E0_vec * eta_val * P_unit
            prob_whole_1e4[i, j] = 100.0 * np.mean(P_vec >= PROT_THRESH_HIGH)
            prob_whole_1e3[i, j] = 100.0 * np.mean(P_vec >= PROT_THRESH_LOW)
            med_whole_pmax[i, j] = np.median(P_vec)

    np.savez(
        RES / "iso_feasibility_grid.npz",
        fb_grid=fb_grid, eta_grid=eta_grid,
        prob_whole_1e4=prob_whole_1e4, prob_whole_1e3=prob_whole_1e3,
        med_whole_pmax=med_whole_pmax,
    )

    # -------------------------------------------------------------------------
    # F. Compute Mouse-to-Human Translational Cliff Ratios & Save SSOT JSON
    # -------------------------------------------------------------------------
    cliff = {}
    for r in ROUTES_HUMAN.keys():
        m_val = float(df_mc[(df_mc["Scenario_ID"] == "Mouse_WholeBrain_Microglia") & (df_mc["Route"] == r)]["Median_Pmax_copies"].iloc[0])
        h_val = float(df_mc[(df_mc["Scenario_ID"] == "Human_WholeBrain_Microglia") & (df_mc["Route"] == r)]["Median_Pmax_copies"].iloc[0])
        f_val = float(df_mc[(df_mc["Scenario_ID"] == "Human_Focal_Zone_Microglia") & (df_mc["Route"] == r)]["Median_Pmax_copies"].iloc[0])
        cliff[r] = {
            "mouse_pmax": m_val,
            "human_whole_pmax": h_val,
            "human_focal_pmax": f_val,
            "mouse_to_human_cliff_fold": round(m_val / max(h_val, 1e-6), 1),
        }

    ssot = {
        "n_monte_carlo": N,
        "sobol_base_n": 16384,
        "prot_thresh_low": PROT_THRESH_LOW,
        "prot_thresh_high": PROT_THRESH_HIGH,
        "mouse_to_human_cliff": cliff,
        "table2_rows": df_mc.to_dict(orient="records"),
        "table3_lber": df_lber.to_dict(orient="records"),
        "sobol_standard_iv": df_sobol[df_sobol["Route"] == "Standard IV LNP"].to_dict(orient="records"),
        "sobol_bbb_shuttle": df_sobol[df_sobol["Route"] == "BBB-Shuttle IV LNP"].to_dict(orient="records"),
        "sobol_icv_it": df_sobol[df_sobol["Route"] == "ICV / Intrathecal LNP"].to_dict(orient="records"),
    }
    with open(RES / "single_source_of_truth_009.json", "w") as f:
        json.dump(ssot, f, indent=2)

    print("=== TABLE 2: MOUSE VS HUMAN FEASIBILITY ===")
    print(df_mc[["Scenario_ID", "Route", "Median_Mmax_copies", "Median_Pmax_copies", "Prob_Pmax_ge_1e3_Pct", "Prob_Pmax_ge_1e4_Pct", "Fold_Gap_to_1e4"]].to_string(index=False))
    print("\n=== TABLE 3: HEPATIC SAFETY & LBER ===")
    print(df_lber.to_string(index=False))
    print("\n=== TABLE 4: SOBOL SENSITIVITY (BBB-Shuttle IV & ICV/IT) ===")
    print(df_sobol[df_sobol["Route"].isin(["BBB-Shuttle IV LNP", "ICV / Intrathecal LNP"])].to_string(index=False))
    print("\n=== MOUSE-TO-HUMAN TRANSLATIONAL CLIFF ===")
    for r, v in cliff.items():
        print(f"  {r:24s} | Mouse={v['mouse_pmax']:10.1f} | HumanWhole={v['human_whole_pmax']:8.1f} | Cliff={v['mouse_to_human_cliff_fold']:6.1f}x | HumanFocal={v['human_focal_pmax']:10.1f}")


if __name__ == "__main__":
    main()
