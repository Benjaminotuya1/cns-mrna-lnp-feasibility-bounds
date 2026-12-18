"""
Generate two high-value additions for the unified JPKPD v2.1 package:
  1. Monte Carlo Convergence Verification (10k / 25k / 50k / 100k draws) on our single-convention v2 model
  2. Crisp 300-DPI rendered LaTeX equation images (Eq. 1 to Eq. 6) via matplotlib mathtext
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from run_cns_lnp_v2_reconstructed import (
    ROUTES_HUMAN, INTRACELLULAR, COPIES_PER_MG_MRNA, N_MICROGLIA_HUMAN,
    REF_HIGH, sample_loguniform, solve_intracellular_pkpd
)

OUT = Path(__file__).resolve().parent
RES = OUT / "results_v2"
EQ_DIR = OUT / "equations_unified"
EQ_DIR.mkdir(exist_ok=True)


def run_convergence():
    t_grid = np.linspace(0.0, 168.0, 169)
    p = ROUTES_HUMAN["BBB-Shuttle IV LNP"]
    rows = []
    for n in [10000, 25000, 50000, 100000]:
        rng = np.random.default_rng(20261225 + n)
        dose = sample_loguniform(rng, *p["dose_mg"], n)
        fb   = sample_loguniform(rng, *p["brain_frac"], n)
        fc   = sample_loguniform(rng, *p["mg_share"], n)
        te   = sample_loguniform(rng, *INTRACELLULAR["t_half_endo_h"], n)
        eta  = sample_loguniform(rng, *INTRACELLULAR["endo_escape"], n)
        tm   = sample_loguniform(rng, *INTRACELLULAR["t_half_mrna_h"], n)
        kt   = sample_loguniform(rng, *INTRACELLULAR["k_trans_h"], n)
        tp   = sample_loguniform(rng, *INTRACELLULAR["t_half_prot_h"], n)
        E0 = (dose * COPIES_PER_MG_MRNA * fb * fc) / N_MICROGLIA_HUMAN
        _, P_max, _, _, _ = solve_intracellular_pkpd(E0, te, eta, tm, kt, tp, t_grid)
        rows.append({
            "Draws_N": n,
            "Median_Pmax": round(float(np.median(P_max)), 1),
            "P05": round(float(np.percentile(P_max, 5)), 1),
            "P95": round(float(np.percentile(P_max, 95)), 1),
            "Exceed_1e4_Pct": round(100.0 * float(np.mean(P_max >= REF_HIGH)), 2),
        })
    df = pd.DataFrame(rows)
    df.to_csv(RES / "table_mc_convergence_v2.csv", index=False)
    print("=== MONTE CARLO CONVERGENCE CHECK (BBB-Shuttle IV, Human Whole-Brain MG) ===")
    print(df.to_string(index=False))


def render_equations():
    eqs = [
        ("eq1.png", r"$E_{0,\mathrm{whole}} = \frac{D \cdot C_{\mathrm{mRNA}} \cdot f_{\mathrm{brain}} \cdot f_{\mathrm{cell}}}{N_{\mathrm{target}}} \qquad (1)$"),
        ("eq2.png", r"$E_{0,\mathrm{focal}} = \frac{D \cdot C_{\mathrm{mRNA}} \cdot f_{\mathrm{brain}} \cdot f_{\mathrm{cell}}}{N_{\mathrm{target}} \cdot f_{\mathrm{spatial}}} = \frac{E_{0,\mathrm{whole}}}{f_{\mathrm{spatial}}} \qquad (2)$"),
        ("eq3.png", r"$P(t) = k_{\mathrm{trans}}\,\eta_{\mathrm{esc}}\,k_e\,E_0\left[\frac{e^{-k_e t}}{(k_m-k_e)(k_p-k_e)} + \frac{e^{-k_m t}}{(k_e-k_m)(k_p-k_m)} + \frac{e^{-k_p t}}{(k_e-k_p)(k_m-k_p)}\right] \qquad (3)$"),
        ("eq4.png", r"$p_{\mathrm{hit}} = 1 - \exp\!\left(-\frac{E_0}{N_{\mathrm{mRNA/LNP}}}\right), \qquad \mathrm{Frac}(P \geq P_{\mathrm{ref}}) = p_{\mathrm{hit}}\left[1 - \Phi\!\left(\frac{\ln P_{\mathrm{ref}} - \ln(P_{\max}/p_{\mathrm{hit}})}{\sigma}\right)\right] \qquad (4)$"),
        ("eq5.png", r"$f_{\mathrm{brain}}(D) = f_{\mathrm{passive}} + \frac{f_{\mathrm{shuttle,max}}}{1 + D / K_m} \qquad (5)$"),
        ("eq6.png", r"$\mathrm{AUC}_{\mathrm{mult}}(r) = \frac{1}{CL_{\mathrm{liver}}(1-r) + CL_{\mathrm{brain}}(D) + CL_{\mathrm{other}}}, \qquad \mathrm{LBER} = \frac{f_{\mathrm{liver}}}{f_{\mathrm{brain}}} \qquad (6)$"),
    ]
    for fname, tex in eqs:
        fig = plt.figure(figsize=(8.2, 0.72), dpi=300)
        fig.patch.set_facecolor("white")
        fig.text(0.5, 0.5, tex, ha="center", va="center", fontsize=11.5, color="#111111")
        plt.savefig(EQ_DIR / fname, dpi=300, bbox_inches="tight", pad_inches=0.08, facecolor="white")
        plt.close(fig)
    print(f"SUCCESS: Rendered {len(eqs)} LaTeX equation PNGs -> {EQ_DIR}")


if __name__ == "__main__":
    run_convergence()
    render_equations()
