# Quantitative Dose-to-Target Feasibility Bounds for CNS mRNA-LNP Therapeutics

Reproducibility code and datasets accompanying:
> **Otuya, B. G.** *Quantitative Dose-to-Target Feasibility Bounds and Mouse-to-Human Translational Cliffs for Central Nervous System mRNA-Lipid Nanoparticle Therapeutics Across Five Delivery Routes.* (Submitted to *The AAPS Journal*, 2026).

## Quick Start
```bash
pip install -r requirements.txt
python run_cns_lnp_mechanistic_pk_sobol.py
python run_009_methodological_upgrades.py
python run_009_prescriptive_pbpk_upgrades.py
python make_009_figures.py
```

## Repository Contents
- `run_cns_lnp_mechanistic_pk_sobol.py`: Closed-form 3-state intracellular PK/PD ODE solver, 100,000-draw Monte Carlo propagation across 4 mouse/human target scenarios x 5 routes, hepatic LBER & MTD safety analysis, QMC Saltelli Sobol sensitivity (`N_base = 16,384`), and 60x60 2D iso-feasibility contour grid.
- `run_009_methodological_upgrades.py`: Single-cell log-normal transfection heterogeneity (`sigma` in `{0.5, 1.0, 1.5}`), unfitted mouse external empirical predictive checks, 28-day multi-dose repeat regimens (`Q72h`, `Q1W`, `Q2W`) with ABC attenuation, and prior-width-independent 2x engineering lever elasticities (generates Figure 5).
- `run_009_prescriptive_pbpk_upgrades.py`: Michaelis-Menten saturable BBB transcytosis (`0.05-1.5 mg/kg`), competing-clearance plasma-liver-brain hepatic detargeting double-dividend model, and prescriptive 4-disease GO / CONDITIONAL / NO-GO clinical route-selection decision matrix (generates Figure 6).
- `make_009_figures.py`: Generates Figures 1-4 (300 DPI) strictly from `results_009/`.
- `results_009/`: Processed CSV summary tables (`table1`-`table11`) and `single_source_of_truth_009.json`.
- `figures/`: Publication Figures 1-6.
