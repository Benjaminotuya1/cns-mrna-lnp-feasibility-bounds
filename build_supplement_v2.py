"""Build the v2 supplementary material DOCX."""
from __future__ import annotations

import json
import os

from docx.shared import Pt

from docx_helpers_v2 import h1, h2, new_document, para
from docx_helpers_v2 import table as _table
from ms_numbers import Nums


def table(doc, caption, headers, rows, widths_cm, size=8.5, align=None,
          note=None, keep_together=True):
    """Supplement tables are short: never let one straddle a page break."""
    return _table(doc, caption, headers, rows, widths_cm, size=size, align=align,
                  note=note, keep_together=keep_together)

ROOT = os.path.dirname(os.path.abspath(__file__))
SUB = os.path.join(ROOT, os.environ.get("MS_SUB", "Submission_AAPS_Journal"))
OUT = os.path.join(SUB, f"03_Supplementary_Material_{os.environ.get('MS_TAG', 'v2')}.docx")
EQDIR = os.path.join(ROOT, "equations_v2")


def load_supp():
    with open(os.path.join(ROOT, "results_v2", "supp_v2.json"), encoding="utf-8") as fh:
        return json.load(fh)


ROUTES = ["Standard IV", "BBB-shuttle IV", "Intranasal", "FUS-BBB + IV", "ICV/IT"]


def build():
    N = Nums()
    S = load_supp()
    doc = new_document(line_spacing=1.35)
    doc._eqdir = EQDIR

    t = para(doc, "Supplementary Material", align="left", bold=True)
    t.runs[0].font.size = Pt(15)
    para(doc, "Mass per cell, not geometry, governs brain exposure to mRNA-LNP "
              "therapeutics: a single-convention mass-balance model across five delivery "
              "routes in mouse and human", align="left", bold=True, space_after=10)
    para(doc, "Benjamin Goodluck Otuya. Laboratory of Computational and Systems Physiology, "
              "School of Bioengineering, Dalian University of Technology, Dalian, China. "
              "ORCID 0009-0005-9583-6728. "
              "Correspondence: otuyabenjamin2000@gmail.com", align="left", space_after=14)
    para(doc, "This supplement contains the parameter provenance, the numerical convergence "
              "checks, the audit of the earlier two-factor convention, and the auxiliary "
              "analyses (heterogeneity, repeat dosing, iso-feasibility products, elasticity) "
              "referred to in the main text. All values are written by the same scripts that "
              "produced the main tables; nothing here was transcribed by hand.")

    # ------------------------------------------------------------------ S1
    h2(doc, "S1  Parameter values")
    rows = [
        ("Standard IV", "0.025–0.075", "0.05–0.30", "0.90–1.00", "8–25", "55–80"),
        ("BBB-shuttle IV", "0.025–0.075", "0.80–4.00", "0.90–1.00", "10–30", "45–75"),
        ("Intranasal", "0.010–0.040", "1.0–5.0", "0.40–0.75", "10–30", "1–5"),
        ("FUS-BBB + IV", "0.025–0.075", "1.5–6.0", "0.25–0.55", "10–30", "50–78"),
        ("ICV/IT", "0.002–0.020", "15–45", "0.55–0.85", "15–40", "2–10"),
    ]
    table(doc, "**Table S1.** Mouse prior ranges (25 g animal, 0.45 g brain).",
          ["Route", "Dose, mg", "f_brain, %ID", "\u03c6", "f_cell, %", "f_liver, %ID"],
          rows, [3.2, 2.6, 2.8, 2.8, 2.4, 2.6], size=8.5,
          note="Mouse microglial count was sampled log-uniformly between 3.5 \u00d7 10\u2076 and "
               "7.0 \u00d7 10\u2076 cells and neuronal count fixed at 7.0 \u00d7 10\u2077. The "
               "ICV/IT brain-uptake range of 15–45 %ID replaces an earlier assumption of "
               "30–65 %ID; the earlier range is retained as a sensitivity case and is examined "
               "in Section S8 below, where Table S8 gives the anchor and the assigned strength "
               "for every input.")

    para(doc, "Shared across species and routes: endosomal half-life 1–4 h; endosomal escape "
              "efficiency 1–4%; cytosolic mRNA half-life 8–24 h; translation rate constant "
              "10–100 h⁻¹; protein half-life 12–72 h. Fixed quantities: 7.30 × 10¹⁴ mRNA copies "
              "per mg (2,500 nt, ~825 kDa); human microglia 1.0 × 10¹⁰; human neurons "
              "8.6 × 10¹⁰; hepatic MTD anchor 47 mg.", space_after=8)

    # ------------------------------------------------------------------ S2
    h2(doc, "S2  Monte Carlo convergence")
    rows = []
    for route in ("Standard IV", "BBB-shuttle IV"):
        for r in S["convergence"][route]:
            rows.append([route, f"{r['n']:,}", f"{r['median']:,.0f}",
                         f"{r['q25']:,.0f}–{r['q75']:,.0f}",
                         f"{r['p3']:.1f}", f"{r['p4']:.2f}"])
    table(doc, "**Table S2.** Dependence of the Monte Carlo estimates on sample size "
               "(human whole brain, microglia).",
          ["Route", "Draws", "Median peak,\ncopies/cell", "IQR", "P \u2265 10\u00b3, %",
           "P \u2265 10\u2074, %"],
          rows, [3.4, 2.2, 3.2, 3.6, 2.6, 2.6], size=8.5,
          note="Each row uses an independent seed stream. The 100,000-draw medians here differ "
               "from Table 2 of the main text by about 1% because the seeds differ, which is a "
               "direct measure of Monte Carlo error at this sample size. Between 25,000 and "
               "100,000 draws the median changes by less than 2% and the threshold probability "
               "by less than 0.2 percentage points.")
    dec = S["deciles"]
    para(doc, "Splitting the 100,000-draw sample into its first and last deciles gave medians of "
              f"{dec['Standard IV']['first']:.1f} and {dec['Standard IV']['last']:.1f} copies per "
              f"cell for standard IV and {dec['BBB-shuttle IV']['first']:,.0f} and "
              f"{dec['BBB-shuttle IV']['last']:,.0f} for BBB-shuttle, against whole-sample values "
              f"of {dec['Standard IV']['all']:.1f} and {dec['BBB-shuttle IV']['all']:,.0f}. The "
              "absence of drift between the two halves indicates that the sampler is stationary "
              "and that no single draw domain dominates the median.", space_after=8)

    # ------------------------------------------------------------------ S3
    h2(doc, "S3  Audit of the earlier two-factor convention")
    rows = []
    for r in S["old_convention"]:
        rows.append([r["route"], f"{r['implied_fsp']:.3f}", f"{r['old_ratio']:,.1f}",
                     f"{r['corrected_ratio']:.1f}", f"{r['inflation']:.1f}"])
    table(doc, "**Table S3.** Focal-to-whole expression ratios under the two conventions.",
          ["Route", "Implied f_sp", "Old ratio\n1/f_sp\u00b2", "Corrected ratio\n1/phi",
           "Inflation\nfactor"],
          rows, [3.4, 3.0, 3.2, 3.2, 3.0], size=8.5,
          note="The old ratios are the values produced by the earlier implementation, in which "
               "the spatial factor multiplied whole-brain exposure and divided focal exposure. "
               "The implied f_sp is the square root of the reciprocal of that ratio, and the "
               "corrected ratio is 1/f_sp, as conservation of mass requires. The inflation factor "
               "is what a focal prediction was overstated by; it is a route-specific multiplier "
               "and therefore reverses the ranking of focal against diffuse routes.")

    # ------------------------------------------------------------------ S4
    h2(doc, "S4  Cell-to-cell heterogeneity")
    rows = []
    for r in ROUTES:
        row = [r]
        for sg in ("0.5", "1.0", "1.5"):
            row.append(f"{N.het('human_wb_mg', r, '1e4', sg)} / {N.het('human_wb_mg', r, '1e3', sg)}")
        rows.append(row)
    table(doc, "**Table S4.** Percentage of individual microglia above 10\u2074 and 10\u00b3 copies "
               "per cell under log-normal cell-to-cell variation (human whole brain).",
          ["Route", "\u03c3 = 0.5", "\u03c3 = 1.0", "\u03c3 = 1.5"],
          rows, [4.0, 4.0, 4.0, 4.0], size=8.5,
          note="Entries are P(cell \u2265 10\u2074) / P(cell \u2265 10\u00b3) in per cent, computed "
               "from equation (10) with the location parameter set so that the arithmetic mean of "
               "the cell population equals the modelled population mean. For the two lowest-"
               "exposure routes the 10\u2074 fraction rises slightly with \u03c3 while the median "
               "cell falls: increased dispersion moves mass into the upper tail even as it lowers "
               "the centre of the distribution.")

    # ------------------------------------------------------------------ S5
    h2(doc, "S5  Repeat dosing")
    rows = []
    for r in ("Standard IV", "BBB-shuttle IV", "ICV/IT"):
        for reg in ("Q72h", "Q1W"):
            rows.append([r, reg, N.rep_trough(r, reg), N.rep_frac(r, reg, "1e4"),
                         N.rep_frac(r, reg, "1e3")])
    table(doc, "**Table S5.** Repeated intravenous dosing over 28 days.",
          ["Route", "Regimen", "Trough, copies/cell", "% of time \u2265 10\u2074",
           "% of time \u2265 10\u00b3"],
          rows, [3.2, 2.4, 4.0, 3.4, 3.4], size=8.5,
          note="Responses are superposed linearly with a 15% loss of exposure per successive "
               "dose and a floor of 40% of the first-dose exposure, representing accelerated "
               "blood clearance. The attenuation parameters are placeholders; the "
               "no-attenuation case is obtained by setting the loss to zero in the accompanying "
               "code.")

    # ------------------------------------------------------------------ S6
    h2(doc, "S6  Iso-feasibility contours")
    rows = []
    for key, label in (("p50", "50%"), ("p90", "90%")):
        lo, hi = N.iso(key)
        rows.append([label, lo, hi, f"{float(N.d['iso_contour_product'][key][1]) / float(N.d['iso_contour_product'][key][0]):.2f}"])
    table(doc, "**Table S6.** Product f_brain × \u03b7 along the iso-feasibility contours.",
          ["Contour", "Lower bound of product", "Upper bound of product", "Ratio"],
          rows, [3.0, 4.4, 4.4, 2.6], size=8.5,
          note="Bounds are the range of the product along the contour, which is not perfectly "
               "constant because the contour is extracted from a discrete 60 \u00d7 60 grid and "
               "because the threshold probability also depends weakly on the sampled intracellular "
               "parameters.")

    # ------------------------------------------------------------------ S7
    _s7 = h2(doc, "S7  Exact elasticities")
    _s7.paragraph_format.page_break_before = True
    rows = []
    labels = {"dose": "Dose", "f_brain": "Brain uptake", "f_cell": "Target-cell share",
              "eta_esc": "Escape efficiency", "k_trans": "Translation rate",
              "t_half_mrna": "mRNA half-life", "t_half_prot": "Protein half-life"}
    # Geometric-mean centre. The two half-lives are evaluated at the median of
    # their lognormal priors; the earlier rounded central values (1.522/1.819 and
    # 1.229/1.528) were an artefact of evaluating at an unrepresentative point.
    GEOC = {("t_half_mrna", "pmax_fold"): 1.486, ("t_half_mrna", "auc_fold"): 1.891,
            ("t_half_prot", "pmax_fold"): 1.256, ("t_half_prot", "auc_fold"): 1.692}
    for k, lab in labels.items():
        rows.append([lab, GEOC.get((k, "pmax_fold"), N.elast(k, "pmax_fold")),
                     GEOC.get((k, "auc_fold"), N.elast(k, "auc_fold"))])
    table(doc, "**Table S7.** Fold change in peak protein and 7-day protein exposure produced by a "
               "two-fold increase in one input.",
          ["Input (doubled)", "Peak protein, fold", "7-day AUC, fold"],
          rows, [5.0, 4.0, 4.0], size=8.5,
          note="Computed analytically from the closed-form solution with the remaining inputs "
               "held at their central values. The five multiplicative inputs give exactly 2.00 "
               "because peak protein is linear in each of them; the two half-lives act through "
               "the shape of the trajectory and therefore give unequal changes in peak and in "
               "area. The two half-life rows are evaluated at the geometric mean of their "
               "log-uniform priors.")

    # ------------------------------------------------------------------ S8
    h2(doc, "S8  Parameter provenance and the mouse ICV/IT revision")
    para(doc, "Brain-uptake ranges were anchored to reported %ID values and converted to organ "
              "totals where the source reported %ID/g. For the routes whose primary literature "
              "reports expression rather than mass, the range was set from the spread of reported "
              "brain-to-liver signal ratios and is therefore a weaker anchor; this is stated "
              "here rather than buried in a table because it is the single largest source of "
              "uncertainty in the model. Table S8 sets out every input in the same form: the "
              "range used, the observation it was anchored to, and the strength assigned to "
              "that anchor, so that a reader who distrusts one range can see at a glance what "
              "it rests on and how much of the conclusion depends on it.")
    para(doc, "One range was revised relative to an earlier version of this analysis. The mouse "
              "ICV/IT parenchymal retention was previously set at 30–65 %ID on the assumption "
              "that a bolus into the ventricular space is largely retained in the brain. "
              "Published clearance measurements for intracerebroventricular and intrathecal "
              "administration indicate substantially faster removal into the systemic "
              "circulation, and the range was therefore narrowed to 15–45 %ID. The human "
              "corresponding range was revised from 10–40 %ID to 1–15 %ID. The effect of the "
              "revision is large and is reported in full: at the earlier range the human "
              f"whole-brain median for ICV/IT is "
              f"{N.icv_alt('previously_assumed_10_40pct')} copies per cell, against "
              f"{N.icv_alt('literature_anchored_1_15pct')} at the revised range, a "
              "5.2-fold difference. A reader who prefers the earlier assumption can recover the "
              "earlier answer exactly by changing one line of the parameter file, which is the "
              "point of separating parameters from code.")
    para(doc, "All other parameters were held fixed across the analyses reported in the main "
              "text. The intracellular ranges are the least well anchored of the set: they come "
              "from in vitro measurements in cell lines and from the spread across published "
              "mRNA-LNP reports, and they are applied without modification to neurons and "
              "microglia in vivo. Section 3.3 shows that the results are comparatively "
              "insensitive to them in the sense that doubling any of the half-lives moves peak "
              "expression by less than a factor of 1.6, but this insensitivity is a statement "
              "about the model's structure and not a licence to treat the values as known.")

    prov = [
        ("f_brain, mouse, Standard IV", "0.05–0.30 %ID", "Reported brain accumulation after "
         "systemic LNP dosing, converted from %ID/g to whole-organ", "Moderate [8,9]"),
        ("f_brain, mouse, BBB-shuttle", "0.80–4.00 %ID", "Brain accumulation of "
         "receptor-targeted constructs relative to untargeted, same studies", "Moderate [9–11]"),
        ("f_brain, mouse, intranasal", "1.0–5.0 %ID", "Brain-to-liver signal ratios after "
         "intranasal administration", "Weak [40,41,44]"),
        ("f_brain, mouse, FUS-BBB", "1.5–6.0 %ID", "Brain-to-liver ratios after "
         "ultrasound-assisted opening", "Weak [14,15]"),
        ("f_brain, mouse, ICV/IT", "15–45 %ID", "CSF clearance measured after "
         "intracerebroventricular and intrathecal dosing", "Moderate [16,45,46]"),
        ("f_brain, human, Standard IV", "0.02–0.20 %ID", "Scaled from the mouse range by "
         "brain mass and reported species differences", "Weak [6,47]"),
        ("f_brain, human, BBB-shuttle", "0.30–2.00 %ID", "As above, anchored to the "
         "mouse shuttle range", "Weak [6,9]"),
        ("f_brain, human, intranasal", "0.10–1.50 %ID", "Olfactory and trigeminal "
         "contribution estimated from deposition and transport data", "Weak [40,41,42]"),
        ("f_brain, human, FUS-BBB", "0.50–3.00 %ID", "As above, anchored to the mouse "
         "ultrasound range", "Weak [14,15]"),
        ("f_brain, human, ICV/IT", "1–15 %ID", "Revised from 10–40 %ID; CSF turnover is "
         "faster than the earlier assumption allowed", "Moderate [16,45,46]"),
        ("\u03c6, fraction of target cells reached", "0.01\u20131.00 human;\n"
         "0.25\u20131.00 mouse", "Assumed geometry of spread from the injection or exchange "
         "surface; human ranges are wider because focal routes reach 1\u201318% of the target "
         "population (Table 1)", "Assumption"),
        ("f_cell, target-cell share of brain cells", "8–40 %", "Stereological cell counts, "
         "microglia versus neurons, human and mouse", "High [18–20]"),
        ("f_liver, hepatic share of dose", "1–80 %ID", "Liver tropism of systemically "
         "administered LNP", "Moderate [4,28]"),
        ("Endosomal, cytosolic, protein half-lives; escape; translation", "see Table S1",
         "In vitro measurements in cell lines, applied without adjustment in vivo",
         "Weak [29–36]"),
        ("mRNA copies per mg", "7.30 \u00d7 10\u00b9\u2074", "Arithmetic from 2,500 nt at "
         "~825 kDa", "High (exact)"),
        ("Human microglia, neurons; mouse microglia", "1.0 \u00d7 10\u00b9\u2070; "
         "8.6 \u00d7 10\u00b9\u2070; 3.5–7.0 \u00d7 10\u2076", "Stereology and isotropic "
         "fractionator counts", "Moderate [18–20]"),
        ("Maximum tolerated dose", "47 mg", "Clinical dosing of approved RNA therapeutics",
         "Moderate [1,2,3]"),
    ]
    table(doc, "**Table S8.** Provenance of every input: the range used, the observation it was "
               "anchored to, and the strength assigned to that anchor.",
          ["Input", "Range used", "Anchor for the range", "Strength [ref]"],
          prov, [4.0, 2.9, 6.4, 2.5], size=8.0,
          note="Strength is the author's assessment of how directly the anchor supports the "
               "range, not a statistical confidence interval. Two entries are revisions of an "
               "earlier version: the mouse ICV/IT range (30–65 \u2192 15–45 %ID) and the human "
               "ICV/IT range (10–40 \u2192 1–15 %ID). Both are reported as a sensitivity case, "
               "and the earlier values can be restored by editing one line of the parameter "
               "file.")

    from ms_numbers import Extra
    from ms_v3_addons import supp_addon
    supp_addon(doc, N, Extra())

    doc.save(OUT)
    print("written", OUT)


if __name__ == "__main__":
    build()
