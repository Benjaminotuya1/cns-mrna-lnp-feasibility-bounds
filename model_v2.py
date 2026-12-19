"""Mass-conserving exposure model for CNS mRNA-LNP delivery (v2).

Design rules (these are the corrections that define this version):

1. ONE mass convention.  f_brain is the fraction of the administered dose that
   reaches brain parenchyma (total, whole organ).  phi is the fraction of the
   target-cell population that lies inside the volume actually reached.
       whole-brain mean per cell  E_w = D*C*f_brain*f_cell / N          (Eq. 1)
       per cell inside the reached volume  E_f = E_w / phi              (Eq. 2)
   Eq. 2 reduces to Eq. 1 at phi = 1, and the ratio E_f/E_w is exactly 1/phi.
   No quantity is ever multiplied by phi and divided by phi in the same model.

2. Explicit parameter semantics.  A route that delivers to a focal volume
   (FUS, intranasal, ICV/IT) reports the fraction of dose reaching parenchyma
   *inside that volume*; the dilution across the whole organ is carried by phi,
   not by a second factor.

3. Continuous output.  The primary reported quantity is the full distribution of
   peak protein copies per cell.  P(>=1e3) and P(>=1e4) are reported as
   illustrative threshold crossings, never as binary verdicts.

4. Sensitivity is reported twice: against the prior widths actually used (the
   analytic identity for multiplicative models) and against narrowed,
   data-justified priors.  The identity is a diagnostic, not a finding.
"""
from __future__ import annotations

import numpy as np

COPIES_PER_MG = 7.30e14          # 2,500-nt mRNA, ~825 kDa
MTD_HEPATIC_MG = 47.0            # 1.0 mg/kg x 67% hepatic sequestration, 70 kg
N_HUMAN_MICROGLIA = 1.0e10
N_HUMAN_NEURONS = 8.6e10

# ------------------------------------------------------------------ parameters
INTRACELLULAR = {
    "t_half_endo_h": (1.0, 4.0),
    "endo_escape": (0.01, 0.04),
    "t_half_mrna_h": (8.0, 24.0),
    "k_trans_h": (10.0, 100.0),
    "t_half_prot_h": (12.0, 72.0),
}

# human: dose (mg), f_brain (%ID to parenchyma, total), phi (cell fraction reached),
#        f_cell (target-cell share of cells), f_liver (%ID)
HUMAN_ROUTES = {
    "Standard IV": dict(dose=(7.0, 70.0), f_brain=(0.0002, 0.0020),
                        phi=(1.0, 1.0), f_cell=(0.05, 0.20), f_liver=(0.55, 0.80)),
    "BBB-shuttle IV": dict(dose=(7.0, 70.0), f_brain=(0.0030, 0.0200),
                           phi=(1.0, 1.0), f_cell=(0.08, 0.25), f_liver=(0.45, 0.75)),
    "Intranasal": dict(dose=(0.2, 1.5), f_brain=(0.0010, 0.0150),
                       phi=(0.05, 0.15), f_cell=(0.10, 0.25), f_liver=(0.01, 0.05)),
    "FUS-BBB + IV": dict(dose=(7.0, 70.0), f_brain=(0.0050, 0.0300),
                         phi=(0.01, 0.08), f_cell=(0.10, 0.30), f_liver=(0.50, 0.78)),
    "ICV/IT": dict(dose=(0.5, 10.0), f_brain=(0.0100, 0.1500),
                   phi=(0.05, 0.18), f_cell=(0.15, 0.35), f_liver=(0.02, 0.10)),
}

# legacy ICV retention (10-40 %ID) retained only for the sensitivity comparison
ICV_LEGACY_F_BRAIN = (0.10, 0.40)

# mouse: 25 g animal, 0.45 g brain.  microglia count is sampled 3.5-7.0e6
MOUSE_ROUTES = {
    "Standard IV": dict(dose=(0.025, 0.075), f_brain=(0.0005, 0.0030),
                        phi=(0.90, 1.00), f_cell=(0.08, 0.25), f_liver=(0.55, 0.80)),
    "BBB-shuttle IV": dict(dose=(0.025, 0.075), f_brain=(0.0080, 0.0400),
                           phi=(0.90, 1.00), f_cell=(0.10, 0.30), f_liver=(0.45, 0.75)),
    "Intranasal": dict(dose=(0.010, 0.040), f_brain=(0.0100, 0.0500),
                       phi=(0.40, 0.75), f_cell=(0.10, 0.30), f_liver=(0.01, 0.05)),
    "FUS-BBB + IV": dict(dose=(0.025, 0.075), f_brain=(0.0150, 0.0600),
                         phi=(0.25, 0.55), f_cell=(0.10, 0.30), f_liver=(0.50, 0.78)),
    "ICV/IT": dict(dose=(0.002, 0.020), f_brain=(0.1500, 0.4500),
                   phi=(0.55, 0.85), f_cell=(0.15, 0.40), f_liver=(0.02, 0.10)),
}
MOUSE_MICROGLIA = (3.5e6, 7.0e6)

T_GRID = np.linspace(0.0, 168.0, 337)   # 0.5 h resolution over 7 days
DT = T_GRID[1] - T_GRID[0]


def draw(lo, hi, n, rng):
    """Log-uniform draw on [lo, hi] (deterministic if lo == hi)."""
    if hi <= lo:
        return np.full(n, float(lo))
    return np.exp(rng.uniform(np.log(lo), np.log(hi), size=n))


# --------------------------------------------------------------- intracellular
def peak_metrics(E0, te, eta, tm, kt, tp, thresholds=(1e3, 1e4)):
    """Vectorised peak / duration / AUC for the three-state linear cascade.

    E0, te, eta, tm, kt, tp are arrays of equal length (draws).  Returns dict of
    arrays: Pmax, Mmax, t_peak, auc7, dur_1e3, dur_1e4.
    """
    ke = np.log(2.0) / te
    km = np.log(2.0) / tm
    kp = np.log(2.0) / tp

    # guard near-degenerate eigenvalues (1e-4 relative perturbation)
    for a, b in ((ke, km), (ke, kp), (km, kp)):
        same = np.abs(a - b) < 1e-6 * np.maximum(a, b)
        b += same * 1e-4 * b

    n = E0.size
    Pmax = np.zeros(n)
    Mmax = np.zeros(n)
    t_peak = np.zeros(n)
    auc = np.zeros(n)
    dur = {th: np.zeros(n) for th in thresholds}

    for t in T_GRID:
        e_ke = np.exp(-ke * t)
        e_km = np.exp(-km * t)
        e_kp = np.exp(-kp * t)
        M = eta * ke * E0 / (ke - km) * (e_km - e_ke)
        P = (kt * eta * ke * E0) * (
            e_ke / ((km - ke) * (kp - ke))
            + e_km / ((ke - km) * (kp - km))
            + e_kp / ((ke - kp) * (km - kp))
        )
        P = np.maximum(P, 0.0)
        upd = P > Pmax
        Pmax = np.where(upd, P, Pmax)
        t_peak = np.where(upd, t, t_peak)
        Mmax = np.maximum(Mmax, M)
        auc += P * DT
        for th in thresholds:
            dur[th] += (P >= th) * DT

    out = dict(Pmax=Pmax, Mmax=Mmax, t_peak=t_peak, auc7=auc)
    for th in thresholds:
        tag = "1e3" if th == 1e3 else ("1e4" if th == 1e4 else f"{th:g}")
        out[f"dur_{tag}"] = dur[th]
    return out


def sample_intracellular(n, rng):
    return {k: draw(*v, n, rng) for k, v in INTRACELLULAR.items()}


def solve_route(params, n_target, n, rng, phi_override=None, f_brain_override=None,
                focal=False, seed_offsets=0):
    """Draw a scenario and return per-draw arrays of exposure and PK metrics."""
    dose = draw(*params["dose"], n, rng)
    fb = draw(*(f_brain_override or params["f_brain"]), n, rng)
    phi = np.ones(n) if phi_override is not None else draw(*params["phi"], n, rng)
    fc = draw(*params["f_cell"], n, rng)
    fl = draw(*params["f_liver"], n, rng)
    ic = sample_intracellular(n, rng)

    E_w = dose * COPIES_PER_MG * fb * fc / n_target
    E = E_w / phi if focal else E_w
    m = peak_metrics(E, ic["t_half_endo_h"], ic["endo_escape"], ic["t_half_mrna_h"],
                     ic["k_trans_h"], ic["t_half_prot_h"])
    m.update(dose=dose, f_brain=fb, phi=phi, f_cell=fc, f_liver=fl, E0=E)
    m.update({k: v for k, v in ic.items()})
    return m


def summarise(m, label=""):
    P = m["Pmax"]
    q = np.percentile(P, [25, 50, 75])
    d = dict(
        label=label,
        median_Pmax=float(q[1]), q25=float(q[0]), q75=float(q[2]),
        median_Mmax=float(np.median(m["Mmax"])),
        median_t_peak=float(np.median(m["t_peak"])),
        p_ge_1e3=float(100 * np.mean(P >= 1e3)),
        p_ge_1e4=float(100 * np.mean(P >= 1e4)),
        median_dur_1e3=float(np.median(m["dur_1e3"])),
        median_dur_1e4=float(np.median(m["dur_1e4"])),
        median_auc7=float(np.median(m["auc7"])),
        gap_to_1e4=float(max(1.0, 1e4 / q[1])),
    )
    # per-draw dose required to put the median cell at 1e4 (exact, because
    # Pmax is linear in dose for fixed intracellular parameters)
    req = m["dose"] * (1e4 / np.maximum(P, 1e-30))
    d["req_dose_mg"] = float(np.median(req))
    d["hepatic_load_mg"] = float(np.median(req * m["f_liver"]))
    d["mtd_ratio"] = d["hepatic_load_mg"] / MTD_HEPATIC_MG
    lber = m["f_liver"] / m["f_brain"]
    d["lber_median"] = float(np.median(lber))
    d["lber_iqr"] = [float(np.percentile(lber, 25)), float(np.percentile(lber, 75))]
    d["median_dose_mg"] = float(np.median(m["dose"]))
    d["median_liver_mg"] = float(np.median(m["dose"] * m["f_liver"]))
    # mass that must reach parenchyma at the required dose (NOT at the prior dose)
    d["median_brain_mg"] = float(np.median(req * m["f_brain"]))
    d["median_phi"] = float(np.median(m["phi"]))
    return d


def frac_cells_above(Pmax, sigma, threshold):
    """Fraction of cells above threshold under log-normal cell-to-cell uptake."""
    mu = np.log(np.maximum(Pmax, 1e-30)) - 0.5 * sigma ** 2
    from math import erf, sqrt
    z = (np.log(threshold) - mu) / sigma
    # standard normal upper tail, vectorised
    return 0.5 * (1.0 - np.vectorize(erf)(z / sqrt(2.0)))


# ---------------------------------------------------------------- sensitivity
def prior_widths(params, route_phi=True):
    """Log-widths of every multiplicative input of the model."""
    w = {
        "dose": np.log(params["dose"][1] / params["dose"][0]),
        "f_brain": np.log(params["f_brain"][1] / params["f_brain"][0]),
        "f_cell": np.log(params["f_cell"][1] / params["f_cell"][0]),
        "eta_esc": np.log(INTRACELLULAR["endo_escape"][1] / INTRACELLULAR["endo_escape"][0]),
        "k_trans": np.log(INTRACELLULAR["k_trans_h"][1] / INTRACELLULAR["k_trans_h"][0]),
        "t_half_mrna": np.log(INTRACELLULAR["t_half_mrna_h"][1] / INTRACELLULAR["t_half_mrna_h"][0]),
        "t_half_prot": np.log(INTRACELLULAR["t_half_prot_h"][1] / INTRACELLULAR["t_half_prot_h"][0]),
    }
    if route_phi and params["phi"][1] > params["phi"][0]:
        w["phi"] = np.log(params["phi"][1] / params["phi"][0])
    return w


def predicted_first_order(widths):
    """S1_j = (dl_j)^2 / sum (dl)^2 for a product of independent factors."""
    tot = sum(v ** 2 for v in widths.values())
    return {k: v ** 2 / tot for k, v in widths.items()}


NARROWED = {
    "dose": 2.0,        # within-indication clinical range
    "f_brain": 2.0,     # within-route replicate spread
    "f_cell": 1.5,
    "eta_esc": 1.5,
    "k_trans": 3.0,     # codon/UTR optimisation gives at most ~3-fold
    "t_half_mrna": 2.0,
    "t_half_prot": 2.0,
    "phi": 2.0,
}


def narrowed_widths(params):
    keys = prior_widths(params).keys()
    return {k: np.log(NARROWED[k]) for k in keys if k in NARROWED}


def saltelli_first_total(model, n_base=8192, seed=7, names=None):
    """Saltelli/Jansen S1 and ST for an arbitrary scalar model(x) on [0,1]^d."""
    rng = np.random.default_rng(seed)
    names = names or list(range(model.d))
    d = len(names)
    A = rng.random((n_base, d))
    B = rng.random((n_base, d))
    fA = model(A)
    fB = model(B)
    var = np.var(np.concatenate([fA, fB]))
    S1, ST = {}, {}
    for j, nm in enumerate(names):
        AB = A.copy()
        AB[:, j] = B[:, j]
        BA = B.copy()
        BA[:, j] = A[:, j]
        fAB = model(AB)
        fBA = model(BA)
        S1[nm] = float(np.mean(fB * (fAB - fA)) / var) if var > 0 else 0.0
        ST[nm] = float(0.5 * np.mean((fA - fAB) ** 2) / var) if var > 0 else 0.0
    return S1, ST


def prcc(X, y):
    """Partial rank correlation of each column of X with y (linear, no controls)."""
    from scipy.stats import rankdata
    yr = rankdata(y)
    out = {}
    for j in range(X.shape[1]):
        xr = rankdata(X[:, j])
        out[j] = float(np.corrcoef(xr, yr)[0, 1])
    return out


def elasticity_2fold(E0, ic, lever):
    """Exact response of Pmax and 7-day AUC to a 2-fold change in one lever.

    ic keys: te, eta, tm, kt, tp (scalars).  Multiplicative factors act on E0 or
    on eta; the two half-lives act through the kinetics.
    """
    base = peak_metrics(np.array([E0]), np.array([ic["te"]]), np.array([ic["eta"]]),
                        np.array([ic["tm"]]), np.array([ic["kt"]]), np.array([ic["tp"]]))
    ic2 = dict(ic)
    E2 = E0
    if lever in ("dose", "f_brain", "f_cell"):
        E2 = 2.0 * E0
    elif lever == "eta_esc":
        ic2["eta"] = 2.0 * ic["eta"]
    elif lever == "k_trans":
        ic2["kt"] = 2.0 * ic["kt"]
    elif lever == "t_half_mrna":
        ic2["tm"] = 2.0 * ic["tm"]
    elif lever == "t_half_prot":
        ic2["tp"] = 2.0 * ic["tp"]
    else:
        raise ValueError(lever)
    alt = peak_metrics(np.array([E2]), np.array([ic2["te"]]), np.array([ic2["eta"]]),
                       np.array([ic2["tm"]]), np.array([ic2["kt"]]), np.array([ic2["tp"]]))
    return (float(alt["Pmax"][0] / base["Pmax"][0]), float(alt["auc7"][0] / base["auc7"][0]))


def iso_feasibility(f_brain_grid, escape_grid, dose_mg=35.0, n=400, seed=3,
                    n_target=N_HUMAN_MICROGLIA, f_cell=0.15):
    """Probability of >=1e4 copies/cell on a (f_brain x escape) grid."""
    rng = np.random.default_rng(seed)
    ic = sample_intracellular(n, rng)
    prt = np.zeros((len(f_brain_grid), len(escape_grid)))
    for i, fb in enumerate(f_brain_grid):
        for j, esc in enumerate(escape_grid):
            E0 = dose_mg * COPIES_PER_MG * fb * f_cell / n_target
            m = peak_metrics(np.full(n, E0), ic["t_half_endo_h"], np.full(n, esc),
                             ic["t_half_mrna_h"], ic["k_trans_h"], ic["t_half_prot_h"])
            prt[i, j] = 100 * np.mean(m["Pmax"] >= 1e4)
    return prt


def repeat_dose_series(params, n_target, regimen_h, n_doses, n=2000, seed=11,
                       abc_loss=0.15, abc_floor=0.40):
    """Superposition of single-dose responses with per-dose ABC attenuation."""
    rng = np.random.default_rng(seed)
    m = solve_route(params, n_target, n, rng)
    ic = {k: m[k] for k in INTRACELLULAR}
    dose, fb, fc = m["dose"], m["f_brain"], m["f_cell"]
    E1 = dose * COPIES_PER_MG * fb * fc / n_target
    T = np.arange(0.0, regimen_h * n_doses + 1.0, 1.0)
    P_tot = np.zeros((n, T.size))
    for k in range(n_doses):
        scale = max(abc_floor, (1.0 - abc_loss) ** k)
        t_shift = k * regimen_h
        idx = T >= t_shift
        sub = peak_curve(E1 * scale, ic, T[idx] - t_shift)
        P_tot[:, idx] += sub
    trough = P_tot[:, -1]
    frac3 = 100 * np.mean(P_tot >= 1e3)
    frac4 = 100 * np.mean(P_tot >= 1e4)
    return dict(trough_median=float(np.median(trough)),
                median_frac_time_1e3=float(frac3),
                median_frac_time_1e4=float(frac4),
                series_median=np.median(P_tot, axis=0).tolist(),
                t=T.tolist())


def peak_curve(E0, ic, t):
    """P(t) for arrays of draws at times t (1-D)."""
    ke = np.log(2.0) / ic["t_half_endo_h"]
    km = np.log(2.0) / ic["t_half_mrna_h"]
    kp = np.log(2.0) / ic["t_half_prot_h"]
    for a, b in ((ke, km), (ke, kp), (km, kp)):
        same = np.abs(a - b) < 1e-6 * np.maximum(a, b)
        b += same * 1e-4 * b
    out = np.zeros((E0.size, t.size))
    for i, tt in enumerate(t):
        e_ke = np.exp(-ke * tt)
        e_km = np.exp(-km * tt)
        e_kp = np.exp(-kp * tt)
        out[:, i] = (ic["k_trans_h"] * ic["endo_escape"] * ke * E0) * (
            e_ke / ((km - ke) * (kp - ke))
            + e_km / ((ke - km) * (kp - km))
            + e_kp / ((ke - kp) * (km - kp))
        )
    return np.maximum(out, 0.0)
