# Route-Dependent Scaling of mRNA-LNP Delivery to the Human Brain (v2 Reconstructed)

Deterministic, single-convention mass-balance code and outputs accompanying:
> **Otuya, B. G.** *Route-Dependent Scaling of mRNA-Lipid Nanoparticle Delivery to the Human Brain: An Assumption-Explicit Quantitative Feasibility Analysis Across Five Administration Routes.* (2026).

## Quick Start (Single-Command Reproduction)
```bash
pip install -r requirements.txt
python run_cns_lnp_v2_reconstructed.py && python make_009_v2_figures.py
```

## Key Invariants Verified in Code
- **Single mass-conserving convention:** Automated assertion verifies `Focal / Whole == 1 / f_spatial` (applied once) across all five routes.
- **Strict MTD compliance:** Automated assertion verifies 0% of systemic IV draws exceed the 47 mg hepatic MTD ceiling.
- **Structural sensitivity:** Includes Poisson-log-normal discrete particle arrival, 0.5%–40% ICV/IT retention sweep, Michaelis-Menten saturable BBB transcytosis, and competing-clearance hepatic detargeting.
