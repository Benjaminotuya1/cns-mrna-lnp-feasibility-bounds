"""v4 additions: closed-form coverage, lever comparison, marginal brain-to-liver
gain law, and expected value of sample information.

Everything is derived from the same priors and the same cascade as v2/v3; nothing
here alters a published number.  Outputs -> results_v4/extra4.json
"""
from __future__ import annotations

import json
import os

import numpy as np
from scipy.stats import poisson

import model_v2 as M

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "results_v4")
os.makedirs(OUT, exist_ok=True)

ROUTES = ["Standard IV", "BBB-shuttle IV", "Intranasal", "FUS-BBB + IV", "ICV/IT"]
# peak mRNA copies per cell (Table S13) and median peak protein (summary.json)
LAM = {"Standard IV": 1.46, "BBB-shuttle IV": 25.04, "Intranasal": 0.35,
       "FUS-BBB + IV": 48.84, "ICV/IT": 20.55}
PMED = {"Standard IV": 641.0, "BBB-shuttle IV": 10938.0, "Intranasal": 152.0,
        "FUS-BBB + IV": 21430.0, "ICV/IT": 9039.0}
N_HUMAN_MG = 1.0e10


def cover(lam, G, theta):
    """Exact P(protein per cell >= theta): Poisson arrivals, G protein per mRNA."""
    k = max(int(np.ceil(theta / G)), 1)
    return float(poisson.sf(k - 1, lam)), k


def coverage_section():
    G = {r: PMED[r] / LAM[r] for r in ROUTES}
    out = dict(G_per_mRNA=G, G_median=float(np.median(list(G.values()))))
    for theta in (1e3, 1e4):
        rows = {}
        for r in ROUTES:
            f, k = cover(LAM[r], G[r], theta)
            # lever test: double delivered mass (lambda -> 2 lambda) versus
            # halve the number of molecules needed (G -> 2G, i.e. k -> k/2),
            # each a doubling of one lever with the others fixed
            f_del, _ = cover(2 * LAM[r], G[r], theta)
            f_pot, _ = cover(LAM[r], 2 * G[r], theta)
            rows[r] = dict(lam=LAM[r], G=G[r], k=k, f=f,
                           f_if_delivery_doubled=f_del,
                           f_if_potency_doubled=f_pot,
                           gain_delivery=f_del - f,
                           gain_potency=f_pot - f,
                           delivery_wins=bool(f_del > f_pot),
                           fold_delivery_needed=float(k / LAM[r]),
                           fold_potency_needed=float(theta / G[r]))
        out[f"theta_{theta:g}"] = rows
    # coverage against lambda at the two thresholds, for the figure
    grid = np.exp(np.linspace(np.log(0.05), np.log(150), 160))
    Gmed = out["G_median"]
    out["curve"] = [[float(l), float(cover(l, Gmed, 1e3)[0]),
                     float(cover(l, Gmed, 1e4)[0])] for l in grid]
    return out


def marginal_law():
    xs = np.linspace(0.0, 4.0, 81)
    out = dict(curve=[[float(x), float(1.0 / (1.0 + x) ** 2)] for x in xs],
               at_1_km=0.25, at_2_km=1.0 / 9.0, at_3_km=1.0 / 16.0)
    red = {}
    for km in (15.0, 50.0):
        red[f"Km_{km:g}"] = dict(
            at_7mg=float(1.0 / (1 + 7.0 / km) ** 2),
            at_35mg=float(1.0 / (1 + 35.0 / km) ** 2),
            at_70mg=float(1.0 / (1 + 70.0 / km) ** 2),
        )
    out["route_reduction"] = red
    return out


# ------------------------------------------------------------------------ EVSI
def peak_unit(te, eta, tm, kt, tp):
    ke, km, kp = np.log(2) / te, np.log(2) / tm, np.log(2) / tp
    t = M.T_GRID[None, :]
    ke_, km_, kp_ = ke[:, None], km[:, None], kp[:, None]
    eta_, kt_ = eta[:, None], kt[:, None]
    P = kt_ * eta_ * ke_ * (
        np.exp(-ke_ * t) / ((km_ - ke_) * (kp_ - ke_))
        + np.exp(-km_ * t) / ((ke_ - km_) * (kp_ - km_))
        + np.exp(-kp_ * t) / ((ke_ - kp_) * (km_ - kp_))
    )
    return np.maximum(P, 0.0).max(axis=1)


def peak_mrna_unit(te, eta, tm):
    ke, km = np.log(2) / te, np.log(2) / tm
    t = M.T_GRID[None, :]
    M_ = eta[:, None] * ke[:, None] / (ke - km)[:, None] * (
        np.exp(-km[:, None] * t) - np.exp(-ke[:, None] * t))
    return np.maximum(M_, 0.0).max(axis=1)


def evsi(n=20000, n_true=400, seed=11):
    rng = np.random.default_rng(seed)
    route = M.HUMAN_ROUTES["BBB-shuttle IV"]
    dose = M.draw(*route["dose"], n, rng)
    fb = M.draw(*route["f_brain"], n, rng)
    fc = M.draw(*route["f_cell"], n, rng)
    te = M.draw(*M.INTRACELLULAR["t_half_endo_h"], n, rng)
    eta = M.draw(*M.INTRACELLULAR["endo_escape"], n, rng)
    tm = M.draw(*M.INTRACELLULAR["t_half_mrna_h"], n, rng)
    kt = M.draw(*M.INTRACELLULAR["k_trans_h"], n, rng)
    tp = M.draw(*M.INTRACELLULAR["t_half_prot_h"], n, rng)

    E0 = dose * M.COPIES_PER_MG * fb * fc / N_HUMAN_MG
    h = peak_mrna_unit(te, eta, tm)
    G = peak_unit(te, eta, tm, kt, tp) / np.maximum(h, 1e-12)
    lam = E0 * h
    k = np.maximum(np.ceil(1e4 / G), 1)
    s = poisson.sf(k - 1, lam)

    THR, DEC = 0.70, 0.70
    truth = s >= THR
    val_prior = float(np.mean((s.mean() >= DEC) == truth))

    exps = [
        ("biodistribution, f_brain (n = 6, CV 30%)", np.log(fb), 0.30, 6),
        ("escape assay, eta (n = 3, CV 25%)", np.log(eta), 0.25, 3),
        ("cell-free translation, kt (n = 3, CV 20%)", np.log(kt), 0.20, 3),
        ("single-cell mRNA counts, lambda (n = 3, CV 25%)", np.log(lam), 0.25, 3),
    ]
    idx = rng.choice(n, size=n_true, replace=False)
    res = []
    for label, logx, cv, reps in exps:
        sigma = cv / np.sqrt(reps)
        ok = []
        for i in idx:
            d = logx[i] + rng.normal(0, sigma)
            w = np.exp(-0.5 * ((d - logx) / sigma) ** 2)
            post = float(np.sum(w * s) / w.sum())
            ok.append((post >= DEC) == truth[i])
        v = float(np.mean(ok))
        res.append(dict(experiment=label, sigma=sigma, value=v,
                        evsi_pts=100 * (v - val_prior)))
    return dict(prior_prob_mean=float(s.mean()), threshold=THR, decision=DEC,
                value_prior=val_prior, value_perfect=1.0,
                evppi_pts=100 * (1.0 - val_prior), experiments=res,
                frac_ge_070=float(100 * np.mean(s >= DEC)))


def main():
    out = dict(coverage=coverage_section(), marginal=marginal_law(), evsi=evsi())
    with open(os.path.join(OUT, "extra4.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)

    c = out["coverage"]
    print(f"G per mRNA (median) = {c['G_median']:.1f}")
    for key in ("theta_1000", "theta_10000"):
        print(f"\n{key}")
        for r, row in c[key].items():
            print(f"  {r:16s} lam={row['lam']:6.2f} k={row['k']:4d} "
                  f"f={row['f']*100:8.4f}%  double-delivery->{row['f_if_delivery_doubled']*100:8.4f}% "
                  f" double-potency->{row['f_if_potency_doubled']*100:8.4f}%  "
                  f"winner={'delivery' if row['delivery_wins'] else 'potency'}")
    e = out["evsi"]
    print(f"\nEVSI: prior correct {e['value_prior']:.3f}; EVPPI {e['evppi_pts']:.1f} pts; "
          f"P(advance under prior) = {e['prior_prob_mean']:.3f}")
    for r in e["experiments"]:
        print(f"  {r['experiment']:48s} EVSI = {r['evsi_pts']:5.1f} pts")


if __name__ == "__main__":
    main()
