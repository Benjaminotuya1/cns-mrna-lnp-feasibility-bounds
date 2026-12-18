"""
Generate 4 publication-grade 300-DPI figures for 009_CNS_mRNA_LNP_Feasibility_Bounds
strictly from results_009/ single-source-of-truth outputs.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

OUT = Path(__file__).resolve().parent
RES = OUT / "results_009"
FIG = OUT / "figures_pub"
FIG.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.titlesize": 9.8,
    "axes.labelsize": 8.8,
    "xtick.labelsize": 8.0,
    "ytick.labelsize": 8.0,
    "legend.fontsize": 7.6,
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
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.4), dpi=300, gridspec_kw={"width_ratios": [1.35, 1.0]})

    scenarios = [
        ("Mouse_WholeBrain_Microglia", "Mouse Whole-Brain MG (0.45 g)", "#636363"),
        ("Human_WholeBrain_Microglia", "Human Whole-Brain MG (1,400 g)", "#d95f02"),
        ("Human_WholeBrain_Neurons",   "Human Whole-Brain Neurons",      "#b2182b"),
        ("Human_Focal_Zone_Microglia", "Human Focal Delivery Zone MG",   "#1b7837"),
    ]
    y = np.arange(len(ROUTE_ORDER))
    h = 0.19

    for idx, (sid, label, col) in enumerate(scenarios):
        sub = df_mc[df_mc["Scenario_ID"] == sid].set_index("Route").loc[ROUTE_ORDER]
        vals = sub["Median_Pmax_copies"].values
        q25 = sub["Pmax_P25"].values
        q75 = sub["Pmax_P75"].values
        offset = (idx - 1.5) * h
        ax1.barh(y + offset, vals, height=h * 0.92, color=col, alpha=0.88, edgecolor="#222222", lw=0.45, label=label)
        ax1.errorbar(
            vals, y + offset,
            xerr=[np.maximum(0, vals - q25), np.maximum(0, q75 - vals)],
            fmt="none", ecolor="#222222", elinewidth=0.75, capsize=1.6, zorder=5
        )

    ax1.set_xscale("log")
    ax1.set_xlim(0.5, 5e6)
    ax1.axvline(1e3, color="#222222", ls="--", lw=1.2, label="Minimal threshold (10³ prot/cell)")
    ax1.axvline(1e4, color="#1b7837", ls=":", lw=1.6, label="Robust receptor threshold (10⁴ prot/cell)")
    ax1.set_yticks(y)
    ax1.set_yticklabels(ROUTE_ORDER, fontweight="bold")
    ax1.invert_yaxis()
    ax1.set_xlabel("Peak Translated Protein, Pmax (copies / target cell, log scale)", fontweight="bold")
    ax1.set_title("A. Peak Intracellular Protein Across Species & Target Geometries", fontweight="bold", pad=40)
    ax1.legend(frameon=True, facecolor="white", framealpha=0.95, edgecolor="#cccccc",
               loc="upper center", bbox_to_anchor=(0.5, 1.135), ncol=3, fontsize=6.8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel B: Mouse-to-Human Translational Cliff Fold-Drop
    cliff = ssot["mouse_to_human_cliff"]
    drops = [cliff[r]["mouse_to_human_cliff_fold"] for r in ROUTE_ORDER]
    cols = [ROUTE_COLORS[r] for r in ROUTE_ORDER]
    ax2.barh(y, drops, height=0.55, color=cols, alpha=0.88, edgecolor="#222222", lw=0.6)
    ax2.set_xscale("log")
    ax2.set_xlim(1, 2.5e5)
    ax2.set_yticks(y)
    ax2.set_yticklabels([""] * len(ROUTE_ORDER))
    ax2.invert_yaxis()
    notes = [
        "Allometric brain mass\n(0.45 g -> 1,400 g)",
        "Allometric scaling +\nsaturable transcytosis",
        "3–5% human olfactory area\n+ 0.3 mL nasal volume cap",
        "1–8% focal sonication\nvs. whole-brain dilution",
        "1–2.5 mm CSF diffusion\nvs. human brain depth",
    ]
    for i, (d, note) in enumerate(zip(drops, notes)):
        ax2.text(d * 1.18, i, f"{d:,.1f}×  ({note})", va="center", fontsize=7.2, fontweight="bold", color="#222222")
    ax2.set_xlabel("Mouse-to-Human Whole-Brain Fold Drop (log scale)", fontweight="bold")
    ax2.set_title("B. Translational Cliff (Mouse vs. Human Whole-Brain MG)", fontweight="bold", pad=8)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout()
    plt.savefig(FIG / "Figure_1_Mouse_vs_Human_Cliff.png", dpi=300)
    plt.close()


def make_fig2(kin):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 4.9), dpi=300, sharey=True)

    for ax, scen_id, title in [
        (ax1, "Human_WholeBrain_Microglia", "A. Human Whole-Brain Diffuse Microglia (10¹⁰ cells)"),
        (ax2, "Human_Focal_Zone_Microglia", "B. Human Focal Delivery Zone Microglia (Local Footprint)"),
    ]:
        for r in ROUTE_ORDER:
            d = kin[f"{scen_id}__{r}"]
            t = np.array(d["t_h"])
            p25 = np.maximum(0.5, np.array(d["p25"]))
            p50 = np.maximum(0.5, np.array(d["p50"]))
            p75 = np.maximum(0.5, np.array(d["p75"]))
            c = ROUTE_COLORS[r]
            ax.plot(t, p50, color=c, lw=2.0, label=r)
            ax.fill_between(t, p25, p75, color=c, alpha=0.14)
        ax.axhline(1e3, color="#222222", ls="--", lw=1.1, label="10³ copies/cell (minimal)")
        ax.axhline(1e4, color="#1b7837", ls=":", lw=1.5, label="10⁴ copies/cell (receptor)")
        ax.set_yscale("log")
        ax.set_ylim(1, 4e6)
        ax.set_xlim(0, 168)
        ax.set_xticks([0, 24, 48, 72, 96, 120, 144, 168])
        ax.set_xlabel("Time Post-Dose (hours)", fontweight="bold")
        ax.set_title(title, fontweight="bold", pad=8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(True, which="major", ls=":", alpha=0.35)

    ax1.set_ylabel("Translated Therapeutic Protein P(t) (copies / cell)", fontweight="bold")
    ax2.legend(frameon=True, facecolor="white", edgecolor="#cccccc", loc="lower right", fontsize=7.5)
    plt.tight_layout()
    plt.savefig(FIG / "Figure_2_Intracellular_PKPD_Kinetics.png", dpi=300)
    plt.close()


def make_fig3(df_lber, df_sobol):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 5.2), dpi=300, gridspec_kw={"width_ratios": [1.0, 1.25]})

    sub_l = df_lber.set_index("Route").loc[ROUTE_ORDER]
    y = np.arange(len(ROUTE_ORDER))
    lbers = sub_l["Median_LBER_Liver_to_Brain"].values
    cols = [ROUTE_COLORS[r] for r in ROUTE_ORDER]

    ax1.barh(y, lbers, height=0.55, color=cols, alpha=0.88, edgecolor="#222222", lw=0.6)
    ax1.set_xscale("log")
    ax1.set_xlim(0.05, 1.5e4)
    ax1.axvline(1.0, color="#1b7837", ls="--", lw=1.2, label="Brain-selective parity (LBER = 1)")
    ax1.set_yticks(y)
    ax1.set_yticklabels(ROUTE_ORDER, fontweight="bold")
    ax1.invert_yaxis()
    for i, (lv, mtd_x) in enumerate(zip(lbers, sub_l["Req_Liver_Load_vs_MTD_Fold"].values)):
        mtd_str = "<0.01× MTD" if mtd_x < 0.01 else f"{mtd_x:.2f}× MTD"
        ax1.text(lv * 1.28, i, f"{lv:,.1f}×  ({mtd_str})", va="center", fontsize=7.5, fontweight="bold")
    ax1.set_xlabel("Liver-to-Brain Exposure Ratio (LBER, log scale)", fontweight="bold")
    ax1.set_title("A. Off-Target Hepatic Sink & MTD Safety Margin", fontweight="bold", pad=8)
    ax1.legend(frameon=True, facecolor="white", edgecolor="#cccccc", loc="lower right", fontsize=7.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel B: Sobol Total-Order Sensitivity Indices (BBB-Shuttle IV vs ICV/IT)
    s_bbb = df_sobol[df_sobol["Route"] == "BBB-Shuttle IV LNP"].set_index("Parameter")
    s_icv = df_sobol[df_sobol["Route"] == "ICV / Intrathecal LNP"].set_index("Parameter")
    params = list(s_bbb.index)
    # Sort by mean ST descending
    params.sort(key=lambda p: 0.5 * (s_bbb.loc[p, "Sobol_ST"] + s_icv.loc[p, "Sobol_ST"]), reverse=True)
    yp = np.arange(len(params))
    h = 0.36
    ax2.barh(yp - h/2, [s_bbb.loc[p, "Sobol_ST"] for p in params], height=h, color="#d95f02", alpha=0.88, edgecolor="#222222", lw=0.5, label="BBB-Shuttle IV LNP (Total-order ST)")
    ax2.barh(yp + h/2, [s_icv.loc[p, "Sobol_ST"] for p in params], height=h, color="#1b7837", alpha=0.88, edgecolor="#222222", lw=0.5, label="ICV / Intrathecal LNP (Total-order ST)")
    for i, p in enumerate(params):
        v1, v2 = s_bbb.loc[p, "Sobol_ST"], s_icv.loc[p, "Sobol_ST"]
        ax2.text(v1 + 0.008, i - h/2, f"{v1:.3f}", va="center", fontsize=7.2)
        ax2.text(v2 + 0.008, i + h/2, f"{v2:.3f}", va="center", fontsize=7.2)
    ax2.set_yticks(yp)
    ax2.set_yticklabels(params, fontweight="bold")
    ax2.invert_yaxis()
    ax2.set_xlim(0, 0.52)
    ax2.set_xlabel("Sobol Total-Order Sensitivity Index (ST on log10 Pmax)", fontweight="bold")
    ax2.set_title("B. Global Variance Decomposition (QMC Saltelli Sobol)", fontweight="bold", pad=8)
    ax2.legend(frameon=True, facecolor="white", edgecolor="#cccccc", loc="lower right", fontsize=7.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout()
    plt.savefig(FIG / "Figure_3_Hepatic_Safety_and_Sobol.png", dpi=300)
    plt.close()


def make_fig4(grid_npz):
    fb = grid_npz["fb_grid"] * 100.0     # % ID
    eta = grid_npz["eta_grid"] * 100.0   # % escape
    p1e4 = grid_npz["prob_whole_1e4"]

    fig, ax = plt.subplots(figsize=(8.6, 5.8), dpi=300)
    X, Y = np.meshgrid(fb, eta)
    cmap = LinearSegmentedColormap.from_list("feas", ["#99000d", "#ef6548", "#fee391", "#78c679", "#005a32"])
    cf = ax.contourf(X, Y, p1e4, levels=np.linspace(0, 100, 21), cmap=cmap)
    cbar = plt.colorbar(cf, ax=ax, pad=0.02)
    cbar.set_label("Probability of Reaching ≥10⁴ Proteins / Microglia (%)", fontweight="bold")

    cs50 = ax.contour(X, Y, p1e4, levels=[50], colors=["white"], linewidths=1.8, linestyles="--")
    cs90 = ax.contour(X, Y, p1e4, levels=[90], colors=["#111111"], linewidths=2.0, linestyles="-")
    ax.clabel(cs50, fmt="50%% PRT", fontsize=8.2, inline=True)
    ax.clabel(cs90, fmt="90%% PRT (Target)", fontsize=8.5, inline=True)

    # Mark current empirical regimes
    ax.scatter([0.06], [2.0], s=110, c="#ffffff", edgecolors="#111111", lw=1.8, zorder=6, marker="o")
    ax.annotate("Standard IV LNP\n(~0.06% ID, ~2% escape)\nPRT < 2%", xy=(0.06, 2.0), xytext=(0.02, 7.5),
                fontsize=7.8, fontweight="bold", color="white",
                bbox=dict(boxstyle="round,pad=0.3", fc="#222222", alpha=0.82),
                arrowprops=dict(arrowstyle="->", color="white", lw=1.2))

    ax.scatter([0.8], [2.0], s=110, c="#ffed6f", edgecolors="#111111", lw=1.8, zorder=6, marker="D")
    ax.annotate("Current BBB-Shuttle IV\n(~0.8% ID, ~2% escape)\nPRT ~50%", xy=(0.8, 2.0), xytext=(0.25, 18.0),
                fontsize=7.8, fontweight="bold", color="#111111",
                bbox=dict(boxstyle="round,pad=0.3", fc="#ffed6f", alpha=0.92),
                arrowprops=dict(arrowstyle="->", color="#111111", lw=1.2))

    ax.scatter([2.5], [10.0], s=130, c="#00ff88", edgecolors="#111111", lw=1.8, zorder=6, marker="*")
    ax.annotate("Next-Gen Engineering Target\n(≥2.5% ID + ≥10% escape)\nPRT > 90% at 0.5 mg/kg MTD", xy=(2.5, 10.0), xytext=(3.8, 22.0),
                fontsize=7.8, fontweight="bold", color="#111111",
                bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.94),
                arrowprops=dict(arrowstyle="->", color="#111111", lw=1.2))

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.01, 30.0)
    ax.set_ylim(0.5, 50.0)
    ax.set_xlabel("Brain Parenchymal Fraction of IV Dose (% ID, log scale)", fontweight="bold")
    ax.set_ylabel("Cytosolic Endosomal Escape Efficiency (%, log scale)", fontweight="bold")
    ax.set_title("Reverse-Engineered Iso-Feasibility Frontier at Clinical IV MTD (0.5 mg/kg = 35 mg)\nTarget: Whole-Brain Human Microglia (10¹⁰ cells; ≥10⁴ Translated Proteins/Cell)", fontweight="bold", pad=10)
    plt.tight_layout()
    plt.savefig(FIG / "Figure_4_Engineering_Frontier.png", dpi=300)
    plt.close()


def main():
    df_mc = pd.read_csv(RES / "table2_mouse_vs_human_feasibility.csv")
    df_lber = pd.read_csv(RES / "table3_hepatic_safety_lber.csv")
    df_sobol = pd.read_csv(RES / "table4_sobol_sensitivity.csv")
    ssot = json.loads((RES / "single_source_of_truth_009.json").read_text())
    kin = json.loads((RES / "kinetics_timecourses.json").read_text())
    grid = np.load(RES / "iso_feasibility_grid.npz")

    make_fig1(df_mc, ssot)
    make_fig2(kin)
    make_fig3(df_lber, df_sobol)
    make_fig4(grid)
    print("SUCCESS: Generated Figures 1-4 in", FIG)


if __name__ == "__main__":
    main()
