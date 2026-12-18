"""
Generate 5 assumption-explicit, 300-DPI publication figures for the reconstructed v2 manuscript
strictly from results_v2/.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

OUT = Path(__file__).resolve().parent
RES = OUT / "results_v2"
FIG = OUT / "figures_v2"
FIG.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.4,
    "axes.titlesize": 9.6,
    "axes.labelsize": 8.6,
    "xtick.labelsize": 7.9,
    "ytick.labelsize": 7.9,
    "legend.fontsize": 7.2,
})

ROUTE_ORDER = [
    "Standard IV LNP",
    "BBB-Shuttle IV LNP",
    "Intranasal LNP",
    "FUS-BBB + IV LNP",
    "ICV / Intrathecal LNP",
]
ROUTE_COLORS = {
    "Standard IV LNP": "#b2182b",
    "BBB-Shuttle IV LNP": "#d95f02",
    "Intranasal LNP": "#7570b3",
    "FUS-BBB + IV LNP": "#1f78b4",
    "ICV / Intrathecal LNP": "#1b7837",
}


def make_fig1(df_mc, ssot):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.4, 5.5), dpi=300, gridspec_kw={"width_ratios": [1.35, 1.0]})

    scens = [
        ("Mouse_WholeBrain_MG",  "Mouse Whole-Brain MG (3.5×10⁶)", "#636363"),
        ("Human_WholeBrain_MG",  "Human Whole-Brain MG (10¹⁰)",    "#d95f02"),
        ("Human_WholeBrain_Neu", "Human Whole-Brain Neurons",       "#b2182b"),
        ("Human_Focal_Zone_MG",  "Human Focal Zone MG (1/f_sp)",    "#1b7837"),
    ]
    y = np.arange(len(ROUTE_ORDER))
    h = 0.19

    for idx, (sid, lbl, col) in enumerate(scens):
        sub = df_mc[df_mc["Scenario_ID"] == sid].set_index("Route").loc[ROUTE_ORDER]
        med = sub["Median_Pmax"].values
        p05 = sub["P05"].values
        p95 = sub["P95"].values
        off = (idx - 1.5) * h
        ax1.barh(y + off, med, height=h * 0.92, color=col, alpha=0.88, edgecolor="#222222", lw=0.45, label=lbl)
        ax1.errorbar(
            med, y + off,
            xerr=[np.maximum(0, med - p05), np.maximum(0, p95 - med)],
            fmt="none", ecolor="#222222", elinewidth=0.75, capsize=1.5, zorder=5
        )

    ax1.set_xscale("log")
    ax1.set_xlim(1, 5e6)
    ax1.axvline(1e3, color="#222222", ls="--", lw=1.2, label="Illustrative 10³ copies/cell")
    ax1.axvline(1e4, color="#1b7837", ls=":", lw=1.5, label="Illustrative 10⁴ copies/cell")
    ax1.set_yticks(y); ax1.set_yticklabels(ROUTE_ORDER, fontweight="bold")
    ax1.invert_yaxis()
    ax1.set_xlabel("Predicted Peak Protein Pmax (copies/cell; median & 90% interval)", fontweight="bold")
    ax1.set_title("A. Continuous Predicted Protein Copy Numbers (Single Mass Convention)", fontweight="bold", pad=40)
    ax1.legend(frameon=True, facecolor="white", edgecolor="#cccccc", loc="upper center", bbox_to_anchor=(0.5, 1.135), ncol=3, fontsize=6.7)
    ax1.spines["top"].set_visible(False); ax1.spines["right"].set_visible(False)

    # Panel B: Mouse-to-Human Ratio vs Focal Concentration Ratio (1/f_spatial ONCE)
    ratios = ssot["ratios"]
    mh = [ratios[r]["mouse_to_human_whole_ratio"] for r in ROUTE_ORDER]
    fw = [ratios[r]["focal_to_whole_ratio"] for r in ROUTE_ORDER]
    ax2.barh(y - 0.18, mh, height=0.34, color="#525252", alpha=0.88, edgecolor="#222222", lw=0.5, label="Mouse / Human Whole-Brain Ratio")
    ax2.barh(y + 0.18, fw, height=0.34, color="#1b7837", alpha=0.88, edgecolor="#222222", lw=0.5, label="Focal / Whole-Brain Factor (1/f_spatial)")
    ax2.set_xscale("log"); ax2.set_xlim(0.8, 3e4)
    ax2.set_yticks(y); ax2.set_yticklabels([""] * len(ROUTE_ORDER)); ax2.invert_yaxis()
    for i, (r1, r2) in enumerate(zip(mh, fw)):
        s1 = f"~{r1:,.0f}×" if r1 >= 100 else f"{r1:.0f}×"
        s2 = f"{r2:.1f}×" if r2 < 10 else f"{r2:.0f}×"
        ax2.text(r1 * 1.18, i - 0.18, s1, va="center", fontsize=7.6, fontweight="bold", color="#222222")
        ax2.text(r2 * 1.18, i + 0.18, s2, va="center", fontsize=7.6, fontweight="bold", color="#1b7837")
    ax2.set_xlabel("Dimensionless Scaling Ratio (log scale)", fontweight="bold")
    ax2.set_title("B. Species Scaling Ratio & Exact 1/f_spatial Factor", fontweight="bold", pad=40)
    ax2.legend(frameon=True, facecolor="white", edgecolor="#cccccc", loc="upper center", bbox_to_anchor=(0.5, 1.135), ncol=1, fontsize=7.0)
    ax2.spines["top"].set_visible(False); ax2.spines["right"].set_visible(False)

    plt.tight_layout()
    plt.savefig(FIG / "Figure_1_Continuous_CopyNumbers.png", dpi=300)
    plt.close()


def make_fig2(kin, df_pois):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 5.0), dpi=300)

    # Panel A: 7-Day Kinetics (Human Focal Zone MG solid, Whole-Brain MG dashed for FUS & ICV)
    for r in ROUTE_ORDER:
        d_w = kin[f"Human_WholeBrain_MG__{r}"]
        t = np.array(d_w["t_h"])
        p50_w = np.maximum(0.5, np.array(d_w["p50"]))
        c = ROUTE_COLORS[r]
        ax1.plot(t, p50_w, color=c, lw=1.9, ls="-", label=f"{r} (Whole)")
        if r in ("FUS-BBB + IV LNP", "ICV / Intrathecal LNP"):
            d_f = kin[f"Human_Focal_Zone_MG__{r}"]
            p50_f = np.maximum(0.5, np.array(d_f["p50"]))
            ax1.plot(t, p50_f, color=c, lw=1.9, ls="--", alpha=0.85, label=f"{r} (Focal)")
    ax1.axhline(1e3, color="#222222", ls="--", lw=1.0)
    ax1.axhline(1e4, color="#1b7837", ls=":", lw=1.4)
    ax1.set_yscale("log"); ax1.set_ylim(1, 3e5); ax1.set_xlim(0, 168)
    ax1.set_xticks([0, 24, 48, 72, 96, 120, 144, 168])
    ax1.set_xlabel("Time Post-Dose (hours)", fontweight="bold")
    ax1.set_ylabel("Median Predicted Protein P(t) (copies/cell)", fontweight="bold")
    ax1.set_title("A. 7-Day Human Microglial Kinetics (Whole vs. Focal)", fontweight="bold", pad=8)
    ax1.legend(frameon=True, facecolor="white", edgecolor="#cccccc", fontsize=6.7, loc="lower right", ncol=2)
    ax1.spines["top"].set_visible(False); ax1.spines["right"].set_visible(False)
    ax1.grid(True, ls=":", alpha=0.35)

    # Panel B: Stochastic Particle-Count Poisson + Log-Normal Single-Cell Fractions
    sub_w = df_pois[df_pois["Scenario_ID"] == "Human_WholeBrain_MG"].set_index("Route").loc[ROUTE_ORDER]
    sub_f = df_pois[df_pois["Scenario_ID"] == "Human_Focal_Zone_MG"].set_index("Route").loc[ROUTE_ORDER]
    y = np.arange(len(ROUTE_ORDER))
    h = 0.25
    ax2.barh(y - h, sub_w["Pct_Cells_ge_1_LNP"], height=h, color="#bdbdbd", edgecolor="#222222", lw=0.5, label="Whole-Brain: Cells >=1 LNP (Poisson)")
    ax2.barh(y,     sub_w["Pct_Cells_ge_1e4_PoissonLN"], height=h, color="#d95f02", edgecolor="#222222", lw=0.5, label="Whole-Brain: Cells >=10⁴ prot")
    ax2.barh(y + h, sub_f["Pct_Cells_ge_1e4_PoissonLN"], height=h, color="#1b7837", edgecolor="#222222", lw=0.5, label="Focal Zone: Cells >=10⁴ prot")
    for i in range(len(ROUTE_ORDER)):
        v1 = sub_w["Pct_Cells_ge_1_LNP"].iloc[i]
        v2 = sub_w["Pct_Cells_ge_1e4_PoissonLN"].iloc[i]
        v3 = sub_f["Pct_Cells_ge_1e4_PoissonLN"].iloc[i]
        ax2.text(v1 + 1.2, i - h, f"{v1:.0f}%", va="center", fontsize=7.0)
        ax2.text(v2 + 1.2, i,     f"{v2:.0f}%", va="center", fontsize=7.0, fontweight="bold")
        ax2.text(v3 + 1.2, i + h, f"{v3:.0f}%", va="center", fontsize=7.0, fontweight="bold", color="#1b7837")
    ax2.set_yticks(y); ax2.set_yticklabels(ROUTE_ORDER, fontweight="bold"); ax2.invert_yaxis()
    ax2.set_xlim(0, 114)
    ax2.set_xlabel("Estimated Fraction of Target Microglia (%)", fontweight="bold")
    ax2.set_title("B. Stochastic Particle-Count Delivery (Poisson + Log-Normal)", fontweight="bold", pad=34)
    ax2.legend(frameon=True, facecolor="white", edgecolor="#cccccc", fontsize=6.7,
               loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=2)
    ax2.spines["top"].set_visible(False); ax2.spines["right"].set_visible(False)

    plt.tight_layout()
    plt.savefig(FIG / "Figure_2_Kinetics_and_Poisson.png", dpi=300)
    plt.close()


def make_fig3(df_lber, df_icv, df_loc):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.0), dpi=300)

    # Panel A: LBER (cleanest organ-selectivity metric)
    sub_l = df_lber.set_index("Route").loc[ROUTE_ORDER]
    y = np.arange(len(ROUTE_ORDER))
    lbers = sub_l["Median_LBER"].values
    cols = [ROUTE_COLORS[r] for r in ROUTE_ORDER]
    ax1.barh(y, lbers, height=0.54, color=cols, alpha=0.88, edgecolor="#222222", lw=0.6)
    ax1.set_xscale("log"); ax1.set_xlim(0.1, 2e4)
    ax1.axvline(1.0, color="#1b7837", ls="--", lw=1.2, label="Brain-liver parity (LBER = 1)")
    ax1.set_yticks(y); ax1.set_yticklabels(ROUTE_ORDER, fontweight="bold"); ax1.invert_yaxis()
    for i, (lv, rng_s) in enumerate(zip(lbers, sub_l["LBER_P05_P95"].values)):
        s = f"~{lv:,.0f}×" if lv >= 100 else (f"{lv:.0f}×" if lv >= 10 else f"{lv:.1f}×")
        ax1.text(lv * 1.25, i, f"{s}  (90%: {rng_s})", va="center", fontsize=7.2, fontweight="bold")
    ax1.set_xlabel("Liver-to-Brain Exposure Ratio (LBER, log scale)", fontweight="bold")
    ax1.set_title("A. Off-Target Hepatic Exposure Ratio (Organ Selectivity)", fontweight="bold", pad=8)
    ax1.legend(frameon=True, facecolor="white", edgecolor="#cccccc", loc="lower right", fontsize=7.2)
    ax1.spines["top"].set_visible(False); ax1.spines["right"].set_visible(False)

    # Panel B: Assumption-Explicit Sensitivity — ICV/IT Retention Sweep (0.5% to 40%)
    ax2.plot(df_icv["ICV_Retention_Pct"], df_icv["WholeBrain_Exc_1e4_Pct"], "o-", color="#1b7837", lw=2.0, ms=5.5, label="ICV/IT Whole-Brain (>=10⁴)")
    ax2.plot(df_icv["ICV_Retention_Pct"], df_icv["FocalShell_Exc_1e4_Pct"], "s--", color="#1f78b4", lw=2.0, ms=5.5, label="ICV/IT Periventricular Shell (>=10⁴)")
    ax2.axvspan(1.0, 15.0, color="#1b7837", alpha=0.10, label="Conservative human prior (1–15%)")
    ax2.set_xscale("log"); ax2.set_xlim(0.4, 48); ax2.set_ylim(0, 105)
    ax2.set_xlabel("Assumed ICV/IT Brain Parenchymal Retention (% ID, log scale)", fontweight="bold")
    ax2.set_ylabel("Prior-Conditional Exceedance >= 10⁴ (%)", fontweight="bold")
    ax2.set_title("B. Sensitivity of ICV/IT Verdict to Parenchymal Retention", fontweight="bold", pad=8)
    ax2.legend(frameon=True, facecolor="white", edgecolor="#cccccc", loc="lower right", fontsize=7.1)
    ax2.spines["top"].set_visible(False); ax2.spines["right"].set_visible(False)
    ax2.grid(True, ls=":", alpha=0.35)

    plt.tight_layout()
    plt.savefig(FIG / "Figure_3_LBER_and_Assumption_Sensitivity.png", dpi=300)
    plt.close()


def make_fig4(grid_npz):
    fb = grid_npz["fb_grid"] * 100.0
    eta = grid_npz["eta_grid"] * 100.0
    exc = grid_npz["exc_grid"]

    fig, ax = plt.subplots(figsize=(8.6, 5.7), dpi=300)
    X, Y = np.meshgrid(fb, eta)
    cmap = LinearSegmentedColormap.from_list("feas", ["#99000d", "#ef6548", "#fee391", "#78c679", "#005a32"])
    cf = ax.contourf(X, Y, exc, levels=np.linspace(0, 100, 21), cmap=cmap)
    cbar = plt.colorbar(cf, ax=ax, pad=0.02)
    cbar.set_label("Prior-Conditional Exceedance >= 10⁴ copies/cell (%)", fontweight="bold")

    cs50 = ax.contour(X, Y, exc, levels=[50], colors=["white"], linewidths=1.8, linestyles="--")
    cs90 = ax.contour(X, Y, exc, levels=[90], colors=["#111111"], linewidths=2.0, linestyles="-")
    ax.clabel(cs50, fmt="50%%", fontsize=8.2, inline=True)
    ax.clabel(cs90, fmt="90%%", fontsize=8.5, inline=True)

    # Overlay empirical prior BOXES (not single points!)
    r1 = Rectangle((0.02, 1.0), 0.18, 3.0, linewidth=1.8, edgecolor="white", facecolor="none", ls="-", zorder=6)
    ax.add_patch(r1)
    ax.text(0.022, 4.6, "Standard IV Prior Box\n(0.02–0.20% ID, 1–4% esc)", color="white", fontsize=7.4, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", fc="#222222", alpha=0.8))

    r2 = Rectangle((0.30, 1.0), 1.70, 3.0, linewidth=1.8, edgecolor="#111111", facecolor="#ffed6f", alpha=0.35, zorder=6)
    ax.add_patch(r2)
    ax.text(0.32, 4.6, "BBB-Shuttle IV Prior Box\n(0.30–2.0% ID, 1–4% esc)", color="#111111", fontsize=7.4, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", fc="#ffed6f", alpha=0.9))

    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(0.01, 30.0); ax.set_ylim(0.5, 50.0)
    ax.set_xlabel("Assumed Brain Parenchymal Arrival Fraction (% ID, log scale)", fontweight="bold")
    ax.set_ylabel("Assumed Cytosolic Endosomal Escape Efficiency (%, log scale)", fontweight="bold")
    ax.set_title("Algebraic Design Chart at Fixed 0.5 mg/kg IV Dose (35 mg)\nHyperbolic Iso-Exceedance Contours (f_brain × eta_esc = constant)", fontweight="bold", pad=10)
    plt.tight_layout()
    plt.savefig(FIG / "Figure_4_Design_Chart.png", dpi=300)
    plt.close()


def make_fig5(df_sat, df_det):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 5.0), dpi=300)

    # Panel A: Linear vs Michaelis-Menten Saturable BBB Transcytosis (strictly <= 1.0 mg/kg MTD)
    ax1.plot(df_sat["Dose_mg_kg"], df_sat["Linear_Exc_1e4_Pct"], "o--", color="#636363", lw=1.8, ms=5.5, label="Linear (Unsaturated) Structure")
    ax1.plot(df_sat["Dose_mg_kg"], df_sat["Saturable_Exc_1e4_Pct"], "s-", color="#d95f02", lw=2.2, ms=6.0, label="Michaelis-Menten Saturable Structure")
    ax1.axvline(0.50, color="#1b7837", ls=":", lw=1.4)
    ax1.text(0.52, 18, "Diminishing returns\nabove ~0.3–0.5 mg/kg", fontsize=7.4, fontweight="bold", color="#1b7837")
    ax1.set_xlim(0, 1.05); ax1.set_ylim(0, 100)
    ax1.set_xlabel("Systemic IV BBB-Shuttle Dose (mg/kg, <= 1.0 mg/kg MTD)", fontweight="bold")
    ax1.set_ylabel("Prior-Conditional Exceedance >= 10⁴ (%)", fontweight="bold")
    ax1.set_title("A. Structural Sensitivity: Linear vs. Saturable BBB", fontweight="bold", pad=8)
    ax1.legend(frameon=True, facecolor="white", edgecolor="#cccccc", fontsize=7.4, loc="upper left")
    ax1.spines["top"].set_visible(False); ax1.spines["right"].set_visible(False)
    ax1.grid(True, ls=":", alpha=0.35)

    # Panel B: Competing-Clearance Hepatic Detargeting at 0.5 mg/kg
    c1, c2 = "#1b7837", "#b2182b"
    l1 = ax2.plot(df_det["Detargeting_Pct"], df_det["Exceed_1e4_Pct"], "o-", color=c1, lw=2.2, ms=6, label="Whole-Brain Exceedance >=10⁴ (%)")
    ax2.set_xlabel("Hepatic Clearance Reduction (% Detargeting)", fontweight="bold")
    ax2.set_ylabel("Prior-Conditional Exceedance >= 10⁴ (%)", fontweight="bold", color=c1)
    ax2.tick_params(axis="y", labelcolor=c1); ax2.set_ylim(0, 102); ax2.set_xlim(-3, 94)
    ax2.spines["top"].set_visible(False)

    ax2b = ax2.twinx()
    l2 = ax2b.plot(df_det["Detargeting_Pct"], df_det["Liver_Load_mg"], "s--", color=c2, lw=1.8, ms=5.5, label="Hepatic Load (mg at 0.5 mg/kg)")
    ax2b.set_ylabel("Hepatic LNP-mRNA Load (mg)", fontweight="bold", color=c2)
    ax2b.tick_params(axis="y", labelcolor=c2); ax2b.set_ylim(0, 26)
    ax2b.spines["top"].set_visible(False)
    ax2.legend(l1 + l2, [x.get_label() for x in l1 + l2], frameon=True, facecolor="white", edgecolor="#cccccc", fontsize=7.2, loc="lower left")
    ax2.set_title("B. Competing-Clearance Hepatic Detargeting (0.5 mg/kg)", fontweight="bold", pad=8)
    ax2.grid(True, ls=":", alpha=0.35)

    plt.tight_layout()
    plt.savefig(FIG / "Figure_5_Nonlinear_PBPK_Structure.png", dpi=300)
    plt.close()


def main():
    df_mc   = pd.read_csv(RES / "table2_single_convention_v2.csv")
    df_pois = pd.read_csv(RES / "table_poisson_singlecell_v2.csv")
    df_lber = pd.read_csv(RES / "table3_lber_v2.csv")
    df_icv  = pd.read_csv(RES / "table_icv_retention_sweep_v2.csv")
    df_loc  = pd.read_csv(RES / "table_prior_location_sensitivity_v2.csv")
    df_sat  = pd.read_csv(RES / "table4_saturable_bbb_v2.csv")
    df_det  = pd.read_csv(RES / "table5_hepatic_detargeting_v2.csv")
    ssot    = json.loads((RES / "ssot_v2.json").read_text())
    kin     = json.loads((RES / "kinetics_v2.json").read_text())
    grid    = np.load(RES / "design_chart_grid_v2.npz")

    make_fig1(df_mc, ssot)
    make_fig2(kin, df_pois)
    make_fig3(df_lber, df_icv, df_loc)
    make_fig4(grid)
    make_fig5(df_sat, df_det)
    print("SUCCESS: Generated all 5 reconstructed v2 figures in", FIG)


if __name__ == "__main__":
    main()
