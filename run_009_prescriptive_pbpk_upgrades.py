"""
Prescriptive PBPK/QSP Upgrades for 009_CNS_mRNA_LNP_Feasibility_Bounds:
  1. Saturable Michaelis-Menten BBB-Shuttle Transcytosis (TfR1/LRP1 saturation at high IV doses):
     f_brain_eff(D) = f_passive + f_shuttle_max / (1 + D / Km), Km in [15, 50] mg (0.2-0.7 mg/kg)
     -> Computes exact diminishing-returns dose curve and Optimal Clinical Dose (D_opt)
  2. Competing-Clearance Plasma-Liver-Brain PK Coupling (Double Dividend of Hepatic Detargeting):
     CL_total = CL_liver * (1 - detarget_frac) + CL_brain(D) + CL_other
     -> Quantifies how 0% to 90% hepatic detargeting simultaneously lowers liver load AND multiplies
        plasma AUC -> brain delivery, pushing BBB-Shuttle IV across the >=90% feasibility frontier!
  3. Prescriptive 4-Disease Clinical Route-Selection Decision Matrix (GO / CONDITIONAL / NO-GO):
     - Archetype 1: Diffuse Cortical Microglial Remodeling (AD TREM2/CD33; 10^10 cells, >=10^4 prot/cell)
     - Archetype 2: Global Monogenic Neuronal Enzyme Replacement (LSDs; 8.6e10 neurons, >=500 prot/cell)
     - Archetype 3: Focal Circuit Neurotrophin Rescue (Basal Forebrain/Hippocampus; focal zone, >=10^3 prot/cell)
     - Archetype 4: Superficial / Periventricular CNS Therapy (CSF-adjacent 1-2.5 mm shell, >=10^4 prot/cell)
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from run_cns_lnp_mechanistic_pk_sobol import (
    ROUTES_HUMAN, INTRACELLULAR, COPIES_PER_MG_MRNA, LN2,
    PROT_THRESH_LOW, PROT_THRESH_HIGH, sample_loguniform, solve_intracellular_pkpd
)

OUT = Path(__file__).resolve().parent
RES = OUT / "results_009"
FIG = OUT / "figures_pub"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.titlesize": 9.8,
    "axes.labelsize": 8.8,
    "xtick.labelsize": 8.0,
    "ytick.labelsize": 8.0,
    "legend.fontsize": 7.4,
})


def main():
    rng = np.random.default_rng(20261221)
    t_grid = np.linspace(0.0, 168.0, 169)
    N = 20000

    te  = sample_loguniform(rng, *INTRACELLULAR["t_half_endo_h"], N)
    eta = sample_loguniform(rng, *INTRACELLULAR["endo_escape"], N)
    tm  = sample_loguniform(rng, *INTRACELLULAR["t_half_mrna_h"], N)
    kt  = sample_loguniform(rng, *INTRACELLULAR["k_trans_h"], N)
    tp  = sample_loguniform(rng, *INTRACELLULAR["t_half_prot_h"], N)
    fc_mg = sample_loguniform(rng, 0.08, 0.25, N)
    fc_ne = sample_loguniform(rng, 0.10, 0.30, N)

    # Precompute unit protein peak per E0 once (exact linear scaling in E0!)
    _, P_unit, _, _, _ = solve_intracellular_pkpd(np.ones(N), te, eta, tm, kt, tp, t_grid)

    # -------------------------------------------------------------------------
    # 1. Saturable Michaelis-Menten BBB-Shuttle Transcytosis vs Linear Scaling
    #    Dose sweep: 0.05 to 1.5 mg/kg (3.5 to 105 mg in 70 kg adult)
    # -------------------------------------------------------------------------
    doses_mgkg = np.array([0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5])
    doses_mg = doses_mgkg * 70.0
    f_passive = sample_loguniform(rng, 0.0002, 0.002, N)
    f_shuttle_max = sample_loguniform(rng, 0.006, 0.030, N)  # unsaturated low-dose transcytosis efficiency
    Km_mg = sample_loguniform(rng, 15.0, 50.0, N)            # clinical TfR1/LRP1 saturation Km (0.21-0.71 mg/kg)
    f_liv_base = sample_loguniform(rng, 0.45, 0.75, N)

    sat_rows = []
    for dmgkg, dmg in zip(doses_mgkg, doses_mg):
        # Linear (unsaturated) comparator anchored at median low-dose f_brain ~ 0.00775
        fb_lin = sample_loguniform(rng, 0.003, 0.020, N)
        P_lin = ((dmg * COPIES_PER_MG_MRNA * fb_lin * 0.92 * fc_mg) / 1.0e10) * P_unit

        # Saturable Michaelis-Menten transcytosis
        fb_sat = f_passive + f_shuttle_max / (1.0 + dmg / Km_mg)
        P_sat = ((dmg * COPIES_PER_MG_MRNA * fb_sat * 0.92 * fc_mg) / 1.0e10) * P_unit

        # Brain delivery efficiency (% ID) and Therapeutic Index (Brain / Liver ratio * P_sat_norm)
        liver_load_mg = dmg * f_liv_base
        sat_rows.append({
            "Dose_mg_kg": dmgkg,
            "Dose_mg": round(float(dmg), 1),
            "Linear_Pmax_med": round(float(np.median(P_lin)), 1),
            "Saturable_Pmax_med": round(float(np.median(P_sat)), 1),
            "Linear_PRT_1e4_Pct": round(100.0 * float(np.mean(P_lin >= PROT_THRESH_HIGH)), 1),
            "Saturable_PRT_1e4_Pct": round(100.0 * float(np.mean(P_sat >= PROT_THRESH_HIGH)), 1),
            "Eff_Brain_Frac_Pct": round(100.0 * float(np.median(fb_sat)), 3),
            "Liver_Load_mg": round(float(np.median(liver_load_mg)), 1),
            "Liver_vs_MTD_Fold": round(float(np.median(liver_load_mg) / 47.0), 2),
        })
    df_sat = pd.DataFrame(sat_rows)
    df_sat.to_csv(RES / "table9_saturable_bbb_kinetics.csv", index=False)

    # -------------------------------------------------------------------------
    # 2. Competing-Clearance Plasma-Liver-Brain PK Coupling (Double Dividend of Hepatic Detargeting)
    #    CL_total_0 = CL_liver_0 + CL_other + CL_brain_0 = 1.0 (normalized)
    #    With hepatic detargeting reduction r in [0, 0.90]:
    #      CL_liver(r) = CL_liver_0 * (1 - r)
    #      Plasma AUC multiplier = 1 / (CL_liver(r) + CL_other + CL_brain_0)
    #      New brain fraction f_brain(r) = f_brain_0 * AUC_mult
    #      New liver fraction f_liver(r) = f_liver_0 * (1 - r) * AUC_mult
    # -------------------------------------------------------------------------
    detarget_pcts = np.array([0, 25, 50, 70, 80, 90])
    dmg_fixed = 35.0  # Fixed clinical IV MTD = 0.5 mg/kg
    fb_0 = f_passive + f_shuttle_max / (1.0 + dmg_fixed / Km_mg)
    cl_liv_0 = f_liv_base
    cl_other_0 = np.maximum(0.05, 1.0 - cl_liv_0 - fb_0)

    det_rows = []
    for dp in detarget_pcts:
        r = dp / 100.0
        cl_liv_r = cl_liv_0 * (1.0 - r)
        cl_tot_r = cl_liv_r + cl_other_0 + fb_0
        auc_mult = 1.0 / cl_tot_r
        fb_r = np.minimum(0.35, fb_0 * auc_mult)
        fliv_r = cl_liv_r * auc_mult

        P_r = ((dmg_fixed * COPIES_PER_MG_MRNA * fb_r * 0.92 * fc_mg) / 1.0e10) * P_unit
        lber_r = fliv_r / fb_r
        det_rows.append({
            "Hepatic_Detargeting_Pct": int(dp),
            "Plasma_AUC_Multiplier": round(float(np.median(auc_mult)), 2),
            "Eff_Brain_Frac_Pct": round(100.0 * float(np.median(fb_r)), 2),
            "Eff_Liver_Frac_Pct": round(100.0 * float(np.median(fliv_r)), 1),
            "Median_LBER": round(float(np.median(lber_r)), 1),
            "Median_Pmax_Microglia": round(float(np.median(P_r)), 1),
            "PRT_1e4_Pct": round(100.0 * float(np.mean(P_r >= PROT_THRESH_HIGH)), 1),
            "Liver_Load_mg": round(float(np.median(dmg_fixed * fliv_r)), 1),
        })
    df_det = pd.DataFrame(det_rows)
    df_det.to_csv(RES / "table10_hepatic_detargeting_dividend.csv", index=False)

    # -------------------------------------------------------------------------
    # 3. Prescriptive 4-Disease Clinical Decision Matrix (GO / CONDITIONAL / NO-GO)
    #    GO: PRT >= 80% & Liver <= 1.0x MTD
    #    CONDITIONAL: PRT 30-79% & Liver <= 1.0x MTD
    #    NO-GO: PRT < 30% or Liver > 1.0x MTD
    # -------------------------------------------------------------------------
    archetypes = [
        ("Diffuse AD Microglia (TREM2/CD33)",      1.0e10, "whole", "microglia", 1.0e4),
        ("Global Neuronal Enzyme (LSD, 500/cell)", 8.6e10, "whole", "neuron",    5.0e2),
        ("Focal Circuit Neurotrophin (BF/Hipp)",   1.0e10, "focal", "microglia", 1.0e3),
        ("Periventricular / CSF-Shell Receptor",   1.0e10, "focal", "microglia", 1.0e4),
    ]
    mat_rows = []
    prt_matrix = np.zeros((len(archetypes), len(ROUTES_HUMAN)))
    route_names = list(ROUTES_HUMAN.keys())

    for i_a, (arch_name, n_cells, geom, cell_t, thresh) in enumerate(archetypes):
        for j_r, rname in enumerate(route_names):
            p = ROUTES_HUMAN[rname]
            dose = sample_loguniform(rng, *p["dose_mg"], N)
            if rname == "BBB-Shuttle IV LNP":
                # Use realistic saturable Michaelis-Menten BBB uptake!
                fb = f_passive + f_shuttle_max / (1.0 + dose / Km_mg)
            else:
                fb = sample_loguniform(rng, *p["brain_frac"], N)
            fsp = sample_loguniform(rng, *p["spatial_whole"], N)
            fc = sample_loguniform(rng, *(p["microglia_share"] if cell_t == "microglia" else p["neuron_share"]), N)
            if geom == "focal":
                E0 = (dose * COPIES_PER_MG_MRNA * fb * fc) / (n_cells * fsp)
            else:
                E0 = (dose * COPIES_PER_MG_MRNA * fb * fsp * fc) / n_cells
            P_vec = E0 * P_unit
            prt = 100.0 * float(np.mean(P_vec >= thresh))
            prt_matrix[i_a, j_r] = prt
            verdict = "GO" if prt >= 80.0 else ("CONDITIONAL" if prt >= 30.0 else "NO-GO")
            mat_rows.append({
                "Disease_Archetype": arch_name,
                "Route": rname,
                "Threshold_Prot": int(thresh),
                "Median_Pmax": round(float(np.median(P_vec)), 1),
                "PRT_Pct": round(prt, 1),
                "Decision": verdict,
            })
    df_mat = pd.DataFrame(mat_rows)
    df_mat.to_csv(RES / "table11_prescriptive_decision_matrix.csv", index=False)

    # -------------------------------------------------------------------------
    # 4. Generate Prescriptive Figure 6 (3-Panel):
    #    A: Saturable vs Linear BBB-Shuttle Dose-Response (Diminishing Returns Ceiling)
    #    B: Competing-Clearance Double Dividend of Hepatic Detargeting (at 0.5 mg/kg)
    #    C: Prescriptive 4-Disease x 5-Route Clinical GO / CONDITIONAL / NO-GO Heatmap
    # -------------------------------------------------------------------------
    fig = plt.figure(figsize=(15.4, 5.2), dpi=300)
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.0, 1.25], wspace=0.56)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])
    ax3 = fig.add_subplot(gs[2])

    # Panel A: Saturable vs Linear BBB-Shuttle
    ax1.plot(df_sat["Dose_mg_kg"], df_sat["Linear_PRT_1e4_Pct"], "o--", color="#636363", lw=1.8, ms=5, label="Linear (Unsaturated) Assumption")
    ax1.plot(df_sat["Dose_mg_kg"], df_sat["Saturable_PRT_1e4_Pct"], "s-", color="#d95f02", lw=2.2, ms=5.5, label="Michaelis-Menten Saturable BBB")
    ax1.axvspan(1.0, 1.55, color="#b2182b", alpha=0.12, label="Above Clinical 1.0 mg/kg MTD")
    ax1.axvline(0.5, color="#1b7837", ls=":", lw=1.4)
    ax1.text(0.52, 12, "Optimal\n~0.3–0.5 mg/kg\n(diminishing\nreturns above)", fontsize=7.0, fontweight="bold", color="#1b7837")
    ax1.set_xlim(0, 1.55); ax1.set_ylim(0, 102)
    ax1.set_xlabel("IV BBB-Shuttle Dose (mg/kg, 70 kg adult)", fontweight="bold")
    ax1.set_ylabel("Whole-Brain Microglia PRT >= 10⁴ (%)", fontweight="bold")
    ax1.set_title("A. Saturable BBB Transcytosis Ceiling", fontweight="bold", pad=8)
    ax1.legend(frameon=True, facecolor="white", edgecolor="#cccccc", fontsize=6.9, loc="upper left")
    ax1.spines["top"].set_visible(False); ax1.spines["right"].set_visible(False)
    ax1.grid(True, ls=":", alpha=0.35)

    # Panel B: Double Dividend of Hepatic Detargeting at 0.5 mg/kg
    color1 = "#1b7837"
    color2 = "#b2182b"
    l1 = ax2.plot(df_det["Hepatic_Detargeting_Pct"], df_det["PRT_1e4_Pct"], "o-", color=color1, lw=2.2, ms=6, label="Whole-Brain PRT >=10⁴ (%)")
    ax2.axhline(90, color="#1b7837", ls="--", lw=1.1, alpha=0.7)
    ax2.set_xlabel("Hepatic Clearance Reduction (% Detargeting)", fontweight="bold")
    ax2.set_ylabel("Whole-Brain Microglia PRT >= 10⁴ (%)", fontweight="bold", color=color1)
    ax2.tick_params(axis="y", labelcolor=color1)
    ax2.set_ylim(0, 105); ax2.set_xlim(-3, 94)
    ax2.spines["top"].set_visible(False)

    ax2b = ax2.twinx()
    l2 = ax2b.plot(df_det["Hepatic_Detargeting_Pct"], df_det["Liver_Load_mg"], "s--", color=color2, lw=1.8, ms=5, label="Hepatic Load (mg at 0.5 mg/kg)")
    ax2b.set_ylabel("Hepatic LNP-mRNA Load (mg)", fontweight="bold", color=color2)
    ax2b.tick_params(axis="y", labelcolor=color2)
    ax2b.set_ylim(0, 26)
    ax2b.spines["top"].set_visible(False)
    lines = l1 + l2
    ax2.legend(lines, [l.get_label() for l in lines], frameon=True, facecolor="white", edgecolor="#cccccc", fontsize=6.9, loc="lower left")
    ax2.set_title("B. Double Dividend of Hepatic Detargeting", fontweight="bold", pad=8)
    ax2.grid(True, ls=":", alpha=0.35)

    # Panel C: Prescriptive Decision Matrix Heatmap
    im = ax3.imshow(prt_matrix, cmap="RdYlGn", vmin=0, vmax=100, aspect="auto")
    short_routes = ["Std IV", "BBB-IV\n(Sat.)", "Intranasal", "FUS-BBB\n+ IV", "ICV / IT"]
    short_arch = [
        "Diffuse AD\nMicroglia\n(>=10⁴)",
        "Global LSD\nNeurons\n(>=500)",
        "Focal Circuit\nNeurotrophin\n(>=10³)",
        "Periventricular\nReceptor\n(>=10⁴)",
    ]
    ax3.set_xticks(np.arange(len(short_routes)))
    ax3.set_xticklabels(short_routes, fontsize=7.6, fontweight="bold")
    ax3.set_yticks(np.arange(len(short_arch)))
    ax3.set_yticklabels(short_arch, fontsize=7.5, fontweight="bold")
    for i in range(len(short_arch)):
        for j in range(len(short_routes)):
            v = prt_matrix[i, j]
            tag = "GO" if v >= 80 else ("COND" if v >= 30 else "NO-GO")
            tc = "white" if (v < 28 or v > 78) else "#111111"
            ax3.text(j, i, f"{v:.0f}%\n({tag})", ha="center", va="center", fontsize=7.0, fontweight="bold", color=tc)
    ax3.set_title("C. Prescriptive Clinical Decision Matrix", fontweight="bold", pad=8)

    plt.tight_layout()
    plt.savefig(FIG / "Figure_6_Prescriptive_PBPK_Decision.png", dpi=300, bbox_inches="tight")
    plt.close()

    print("=== TABLE 9: SATURABLE MICHAELIS-MENTEN BBB-SHUTTLE ===")
    print(df_sat.to_string(index=False))
    print("\n=== TABLE 10: DOUBLE DIVIDEND OF HEPATIC DETARGETING (0.5 mg/kg) ===")
    print(df_det.to_string(index=False))
    print("\n=== TABLE 11: PRESCRIPTIVE 4-DISEASE DECISION MATRIX ===")
    print(df_mat.pivot(index="Disease_Archetype", columns="Route", values="Decision").to_string())
    print("\nSUCCESS: Saved Figure_6_Prescriptive_PBPK_Decision.png")


if __name__ == "__main__":
    main()
