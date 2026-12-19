"""Sensitivity analysis for the v2 model.

Two questions are kept separate, because the previous version conflated them:

  (i)  How is the variance of log10(Pmax) partitioned among the inputs, given
       the priors actually used?  For this model six inputs enter as exact
       multiplicative factors (dose, f_brain, f_cell, phi, endosomal escape,
       translation rate), so their first-order indices are analytic:
           S1_j = (Dlog10_j)^2 / 12 / Var(log10 Pmax)
       and the pairwise ratios of S1 are exactly the ratios of squared log
       widths.  The two half-lives enter nonlinearly and are decomposed
       numerically.

  (ii) Does the ranking survive a change of priors?  Recomputing under
       equal, narrow, data-justified widths answers that directly.

A Saltelli/Jansen estimator is run alongside as an independent check.
"""
from __future__ import annotations

import numpy as np

import model_v2 as M

KEYS = ["dose", "f_brain", "f_cell", "phi", "eta_esc", "k_trans",
        "t_half_mrna", "t_half_prot"]
MULTIPLICATIVE = {"dose", "f_brain", "f_cell", "phi", "eta_esc", "k_trans"}


def bounds(route, key, narrow=False):
    p = M.HUMAN_ROUTES[route]
    if key in p:
        lo, hi = p[key]
    elif key == "eta_esc":
        lo, hi = M.INTRACELLULAR["endo_escape"]
    elif key == "k_trans":
        lo, hi = M.INTRACELLULAR["k_trans_h"]
    elif key == "t_half_mrna":
        lo, hi = M.INTRACELLULAR["t_half_mrna_h"]
    elif key == "t_half_prot":
        lo, hi = M.INTRACELLULAR["t_half_prot_h"]
    else:
        raise KeyError(key)
    if narrow:
        gm = np.sqrt(lo * hi)
        half = M.NARROWED[key]
        lo, hi = gm / half, gm * half
    return lo, hi


def active_keys(route):
    p = M.HUMAN_ROUTES[route]
    return [k for k in KEYS if k != "phi" or p["phi"][1] > p["phi"][0]]


def sample_y(route, narrow=False, n=100_000, seed=11):
    rng = np.random.default_rng(seed)
    v = {}
    for k in active_keys(route):
        lo, hi = bounds(route, k, narrow)
        v[k] = M.draw(lo, hi, n, rng)
    phi = v.get("phi", np.ones(n))
    E0 = (v["dose"] * M.COPIES_PER_MG * v["f_brain"] * v["f_cell"] / M.N_HUMAN_MICROGLIA) / phi
    m = M.peak_metrics(E0, np.full(n, 2.5), v["eta_esc"], v["t_half_mrna"],
                       v["k_trans"], v["t_half_prot"])
    Y = np.log10(np.maximum(m["Pmax"], 1e-30))
    return v, Y, m


def decompose(route, narrow=False, n=100_000, n_bins=40, seed=11):
    v, Y, _ = sample_y(route, narrow=narrow, n=n, seed=seed)
    var = float(np.var(Y))
    out = {"var_log10_Pmax": var}
    for k in v:
        lo, hi = bounds(route, k, narrow)
        d = np.log10(hi / lo)
        if k in MULTIPLICATIVE:
            s1 = (d ** 2 / 12.0) / var
        else:                                        # binned conditional mean
            order = np.argsort(v[k])
            bins = np.array_split(order, n_bins)
            means = np.array([Y[b].mean() for b in bins])
            s1 = float(np.var(means) / var)
        out[k] = dict(log10_width=float(d), S1=float(s1))
    return out


def saltelli(route, keys, n_base=16384, seed=17):
    bounds_ = {k: bounds(route, k) for k in keys}

    def model(A):
        v = {k: np.exp(np.log(bounds_[k][0]) + A[:, i] *
                       np.log(bounds_[k][1] / bounds_[k][0]))
             for i, k in enumerate(keys)}
        phi = v.get("phi", np.ones(A.shape[0]))
        E0 = (v["dose"] * M.COPIES_PER_MG * v["f_brain"] * v["f_cell"]
              / M.N_HUMAN_MICROGLIA) / phi
        m = M.peak_metrics(E0, np.full(A.shape[0], 2.5), v["eta_esc"],
                           v["t_half_mrna"], v["k_trans"], v["t_half_prot"])
        return np.log10(np.maximum(m["Pmax"], 1e-30))

    return M.saltelli_first_total(model, n_base=n_base, seed=seed, names=keys)


if __name__ == "__main__":
    import json
    res = {}
    for r in ("Standard IV", "BBB-shuttle IV", "Intranasal", "FUS-BBB + IV", "ICV/IT"):
        wide = decompose(r)
        narr = decompose(r, narrow=True)
        S1, ST = saltelli(r, active_keys(r))
        res[r] = dict(wide=wide, narrow=narr, saltelli_S1=S1, saltelli_ST=ST)
        print(r, "var", round(wide["var_log10_Pmax"], 4),
              "| S1 dose", round(wide["dose"]["S1"], 4),
              "| est", round(S1["dose"], 4))
    json.dump(res, open("results_v2/sensitivity.json", "w"), indent=2)
    print("saved results_v2/sensitivity.json")
