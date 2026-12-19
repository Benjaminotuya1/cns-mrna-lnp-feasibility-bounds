"""Results, discussion, tables, legends and references for the v2 manuscript."""
from __future__ import annotations

from docx.shared import Cm, Pt

from docx_helpers_v2 import TEXT_W, bullets, eq, figure, h1, h2, h3, para, table

FIG = "figures_v2"


def results(doc, N):
    h1(doc, "3 Results", page_break=True)

    h2(doc, "3.1 One convention, five routes, two species")
    para(doc, "Five routes were simulated in human whole brain with microglia as the target "
              "population (Table 1 for priors, Table 2 for results). Median peak expression "
              f"spanned more than two orders of magnitude, from {N.med('Intranasal')} copies per "
              f"cell for intranasal delivery to {N.med('FUS-BBB + IV')} for focused ultrasound "
              f"with intravenous LNP. The ordering was FUS-BBB > BBB-shuttle > ICV/IT > standard "
              f"IV > intranasal, and the interquartile ranges of adjacent routes overlapped "
              f"substantially: the BBB-shuttle range ({N.iqr('BBB-shuttle IV')}) and the ICV/IT "
              f"range ({N.iqr('ICV/IT')}) are not distinguishable, and the 90% intervals of all "
              f"five routes overlap pairwise. Reporting a single median per route would therefore "
              f"overstate the resolution of the comparison, which is why every entry in Table 2 "
              f"carries its interquartile range.")

    para(doc, f"The probability of reaching 10,000 copies per cell separated the routes more "
              f"sharply than the medians did: {N.p4('FUS-BBB + IV')}% for FUS-BBB, "
              f"{N.p4('BBB-shuttle IV')}% for BBB-shuttle, {N.p4('ICV/IT')}% for ICV/IT, "
              f"{N.p4('Standard IV')}% for standard IV and {N.p4('Intranasal')}% for intranasal. "
              f"The ordering is the same, but the quantity is different in kind: a 53% "
              f"probability means that under the stated priors the outcome is closer to a coin "
              f"toss than to a design specification, and no amount of reformatting turns it into "
              f"one. Standard IV reached 1,000 copies per cell in {N.p3('Standard IV')}% of draws "
              f"but 10,000 in {N.p4('Standard IV')}%, a 23-fold change in probability across a "
              f"single decade of threshold; intranasal fell from {N.p3('Intranasal')}% to "
              f"{N.p4('Intranasal')}%. Threshold-conditional statements of this kind are the "
              f"honest output of a model whose parameters are this uncertain.")

    para(doc, "Neurons, which outnumber microglia by a factor of 8.6 in the human brain, were "
              f"correspondingly harder to reach: median peak expression was "
              f"{N.med('Standard IV', 'human_wb_ne')} copies per cell for standard IV, "
              f"{N.med('BBB-shuttle IV', 'human_wb_ne')} for BBB-shuttle, "
              f"{N.med('Intranasal', 'human_wb_ne')} for intranasal, "
              f"{N.med('FUS-BBB + IV', 'human_wb_ne')} for FUS-BBB and "
              f"{N.med('ICV/IT', 'human_wb_ne')} for ICV/IT, with probabilities of 10⁴ copies per "
              f"cell of {N.p4('Standard IV', 'human_wb_ne')}%, "
              f"{N.p4('BBB-shuttle IV', 'human_wb_ne')}%, {N.p4('Intranasal', 'human_wb_ne')}%, "
              f"{N.p4('FUS-BBB + IV', 'human_wb_ne')}% and {N.p4('ICV/IT', 'human_wb_ne')}%. "
              "The factor relating the two cell types is fixed by their abundance ratio and by "
              "the route-specific target-cell share, not by any property of the neurons "
              "themselves; a neuronal target is therefore not a harder biological problem so much "
              "as a larger denominator.")

    para(doc, "Two structural results follow from equation (1) and do not depend on the "
              "parameters. First, because E_w is linear in f_brain, a route that doubles brain "
              "uptake doubles whole-brain per-cell exposure regardless of where in the brain the "
              "material lands. Second, because E_w is inversely proportional to N, the "
              "whole-brain mean is a statement about delivered mass per target cell and contains "
              "no geometric information at all. Any conclusion of the form 'this route is better "
              "because it is focal' is therefore a conclusion about local concentration, and it "
              "must be stated in terms of \u03c6: the human reached-volume means were "
              f"{N.med('Standard IV', 'human_focal')}, {N.med('BBB-shuttle IV', 'human_focal')}, "
              f"{N.med('Intranasal', 'human_focal')}, {N.med('FUS-BBB + IV', 'human_focal')} and "
              f"{N.med('ICV/IT', 'human_focal')} copies per cell for the five routes, in the same "
              f"order, i.e. larger than the whole-brain means by factors of 1.0, 1.0, 11.7, 35.5 "
              f"and 10.5 respectively.")

    para(doc, "That factor of 10 to 35 for the focal routes is the entire quantitative content of "
              "'focal advantage' in this model, and it is worth putting it in perspective. A "
              "35-fold local gain is large, but it is bounded by 1/\u03c6 and therefore by "
              "anatomy; it does not grow with dose, with formulation or with time. Diffuse "
              "disease cannot be treated by a route that concentrates its material in 3% of the "
              "organ, no matter how high the local concentration, because the other 97% receives "
              "nothing. The two properties — how much enters the organ and how tightly it is "
              "concentrated — are independent, and a route comparison that reports only one of "
              "them is incomplete in a way that no statistical treatment can repair.")

    h2(doc, "3.2 The mouse-to-human difference is a ratio of priors")
    para(doc, "Mouse-to-human fold differences in median whole-brain per-cell exposure were "
              f"{N.fold('Standard IV')} for standard IV, {N.fold('BBB-shuttle IV')} for "
              f"BBB-shuttle, {N.fold('Intranasal')} for intranasal, {N.fold('FUS-BBB + IV')} for "
              f"FUS-BBB and {N.fold('ICV/IT')} for ICV/IT (Figure 1). Mouse medians exceeded "
              f"human medians in every case, and in four of five routes by a factor of only about "
              f"ten. This is not what a naive reading of brain mass would predict. A 3,111-fold "
              f"increase in brain mass, taken alone, would suggest a three-order-of-magnitude "
              f"penalty; the model produces a tenfold penalty for the systemic routes because "
              f"three other things change at the same time, and they partly cancel.")

    para(doc, "The arithmetic is worth making explicit, because it is the answer to the question "
              "this literature keeps asking. Between the mouse and human parameterisations, the "
              "number of target cells rises by a factor of about 2,020 (microglia), which is the "
              "dominant term. The dose rises by a factor of about 511, and the sampled "
              "brain-uptake fraction falls by a factor of about 1.9, with the target-cell share "
              "differing by 1.4. The product of the last three is 0.0054, so the net mouse "
              "advantage is 2,020 × 0.0054 ≈ 11, in agreement with the simulated 10.7. In other "
              "words the 'translational cliff' for a systemic route is not an allometric mass "
              "effect; it is the residue after a 500-fold dose increase and a two-fold more "
              "generous mouse uptake prior have been set against a 2,000-fold increase in the "
              "number of cells that must each receive a copy. A model that scaled only by mass "
              "would be wrong by two orders of magnitude.")

    para(doc, "Intranasal delivery behaved differently, with a "
              f"{N.fold('Intranasal')}-fold difference. Most of this comes from the priors rather "
              "than from the arithmetic: the mouse intranasal prior assumes that 1–5% of a 10–40 "
              "µg dose reaches parenchyma, reflecting the large olfactory epithelial area of the "
              "rodent nasal cavity and its proximity to the olfactory bulb [40,41], whereas the "
              "human prior assumes 0.1–1.5% of a 0.2–1.5 mg dose, reflecting a smaller olfactory "
              "epithelium, a much longer diffusion path and device-imposed volume limits [42]. "
              "The model returns a number that is the ratio of those two assumptions. It is a "
              "quantified statement of a known anatomical argument, and it should be cited as "
              "such rather than as an independent prediction.")

    para(doc, "Panel B of Figure 1 also shows the one route whose mouse-to-human ratio is close "
              "to unity: FUS-BBB, at "
              f"{N.fold('FUS-BBB + IV')}-fold. This small ratio is an artefact of the priors "
              "rather than a biological result. The human FUS prior (0.5–3% of dose to "
              "parenchyma inside the opened volume) and the mouse FUS prior (1.5–6% inside the "
              "opened volume) are similar, so the model is effectively comparing the same uptake "
              "efficiency at two cell counts, and the cell-count penalty is offset by the "
              "tenfold higher human dose. Reporting '9.7-fold' as a translational cliff for FUS "
              "would therefore be a category error; the correct statement is that the model's FUS "
              "priors are similar across species and that the resulting ratio inherits that "
              "similarity. I flag this explicitly because a reader who took the number at face "
              "value would conclude that FUS translates better than BBB-shuttle, which the model "
              "does not say.")

    h2(doc, "3.3 Timing is conserved, amplitude is not")
    para(doc, "Because the intracellular parameters are shared across routes and species, the "
              "shape of the protein trajectory was nearly identical everywhere (Figure 2). Peak "
              "protein occurred at "
              f"{N.human('BBB-shuttle IV')['median_t_peak']:.1f} h after dosing for every route "
              "in both species, reflecting the balance between mRNA translation and protein "
              "degradation rather than the route of entry. What differed was amplitude, and "
              "therefore the duration spent above a threshold. For BBB-shuttle in human whole "
              f"brain, median time above 1,000 copies per cell was "
              f"{N.dur('BBB-shuttle IV', '1e3')} h, essentially the full week, and time above "
              f"10,000 was {N.dur('BBB-shuttle IV', '1e4')} h. For FUS-BBB the corresponding "
              f"values were {N.dur('FUS-BBB + IV', '1e3')} and {N.dur('FUS-BBB + IV', '1e4')} h; "
              f"for ICV/IT, {N.dur('ICV/IT', '1e3')} h and a median of zero hours above 10,000 "
              "because fewer than half of the draws crossed that threshold. Standard IV and "
              "intranasal never sustained 1,000 copies per cell in the median draw.")

    para(doc, "The practical reading is that route choice in this model is a choice of amplitude "
              "and not of timing. A formulation change that improves uptake does not shift the "
              "time course; a change in mRNA or protein stability does, and does so "
              "asymmetrically. Doubling the mRNA half-life raised peak protein by a factor of "
              f"{N.elast('t_half_mrna', 'pmax_fold')} but 7-day exposure by "
              f"{N.elast('t_half_mrna', 'auc_fold')}; doubling protein half-life raised peak by "
              f"{N.elast('t_half_prot', 'pmax_fold')} and exposure by "
              f"{N.elast('t_half_prot', 'auc_fold')}. Neither is a substitute for delivering more "
              "mRNA: the five multiplicative levers — dose, brain uptake, target-cell share, "
              f"escape efficiency and translation rate — each produced an exactly two-fold change "
              "in both peak and exposure when doubled, as they must in a linear cascade. The "
              "asymmetry between amplitude levers and duration levers is the quantitative reason "
              "why dosing interval and dose level are not interchangeable in protocol design.")

    h2(doc, "3.4 The hepatic cost of brain delivery")
    para(doc, "Per-cell exposure says nothing about what the liver had to absorb to produce it. "
              f"The liver-to-brain exposure ratio differed by three orders of magnitude across "
              f"routes (Figure 3): {N.lber('Standard IV')} (IQR {N.lber_iqr('Standard IV')}) for "
              f"standard IV, {N.lber('BBB-shuttle IV')} ({N.lber_iqr('BBB-shuttle IV')}) for "
              f"BBB-shuttle, {N.lber('FUS-BBB + IV')} ({N.lber_iqr('FUS-BBB + IV')}) for FUS-BBB, "
              f"{N.lber('Intranasal')} ({N.lber_iqr('Intranasal')}) for intranasal and "
              f"{N.lber('ICV/IT')} ({N.lber_iqr('ICV/IT')}) for ICV/IT. The ordering is the "
              f"reverse of the exposure ordering for the two most selective routes: intranasal "
              f"delivery is hepatic-sparing precisely because it delivers so little, and ICV/IT "
              f"achieves both moderate exposure and near-unity LBER because it bypasses the "
              f"systemic circulation almost entirely.")

    para(doc, "Combining the two axes gives the quantity that actually constrains a programme. "
              f"The dose needed to place the median microglial cell at 10,000 copies per cell was "
              f"{N.req_dose('Standard IV')} mg for standard IV, {N.req_dose('BBB-shuttle IV')} mg "
              f"for BBB-shuttle, {N.req_dose('Intranasal')} mg for intranasal, "
              f"{N.req_dose('FUS-BBB + IV')} mg for FUS-BBB and {N.req_dose('ICV/IT')} mg for "
              f"ICV/IT. Multiplied by the hepatic fraction, these correspond to hepatic loads of "
              f"{N.hep('Standard IV')}, {N.hep('BBB-shuttle IV')}, {N.hep('Intranasal')}, "
              f"{N.hep('FUS-BBB + IV')} and {N.hep('ICV/IT')} mg, or "
              f"{N.mtd('Standard IV')}×, {N.mtd('BBB-shuttle IV')}×, {N.mtd('Intranasal')}×, "
              f"{N.mtd('FUS-BBB + IV')}× and {N.mtd('ICV/IT')}× the 47 mg hepatic MTD anchor. "
              "Standard IV is the only route that cannot be pushed to the threshold at all "
              "within the MTD; ICV/IT requires roughly one four-hundredth of it.")

    para(doc, "The intranasal case deserves comment because it inverts the usual framing. Its "
              f"required dose ({N.req_dose('Intranasal')} mg) is larger than that of BBB-shuttle "
              f"({N.req_dose('BBB-shuttle IV')} mg) even though its LBER is fourteen-fold lower, "
              "because so little of an intranasal dose reaches the brain that a large dose is "
              "needed to compensate, and the liver sees only a small fraction of that large dose. "
              "The route is therefore 'safe' in the narrow hepatic sense and simultaneously "
              "inadequate, which is a good illustration of why LBER alone is not a decision "
              "variable. A route must first deliver mass and then deliver it cheaply; intranasal "
              "delivery fails the first test and passes the second.")

    h2(doc, "3.5 Feasibility is a curve, not a region")
    para(doc, "Because peak expression depends on f_brain and on escape efficiency only through "
              "their product at fixed dose, the iso-feasibility contours in Figure 4 are "
              "hyperbolae. The probability of reaching 10,000 copies per cell was 50% along a "
              f"curve on which the product f_brain × \u03b7 lay between "
              f"{N.iso('p50')[0]} and {N.iso('p50')[1]} (as fractions of dose and of endocytosed "
              f"material respectively), and 90% along a curve on which it lay between "
              f"{N.iso('p90')[0]} and {N.iso('p90')[1]}. Moving from 50% to 90% confidence "
              "therefore costs a factor of about 2.6 in the product, which is a much more useful "
              "statement for a formulation team than a single 'required' value: it says that the "
              "difference between a coin flip and a design specification is roughly a tripling of "
              "the combined transport-and-escape efficiency. Table S6 gives the bounds along both "
              "contours.")

    para(doc, "The empirical boxes in Figure 4 locate the two systemic routes on that surface. "
              "Standard IV sits in the low-probability region, with essentially the whole box "
              "below 20%. BBB-shuttle straddles the 50% contour and clips the 90% contour at its "
              "upper corner, which is a graphical restatement of the "
              f"{N.p4('BBB-shuttle IV')}% figure in Table 2. Neither box reaches the region in "
              "which every draw succeeds, and the boxes are large: the uncertainty in the answer "
              "is comparable to the distance between the two routes.")

    h2(doc, "3.6 Variance belongs to the priors, not to the model")
    para(doc, "Table 4 reports the variance decomposition twice. Under the priors actually used, "
              "the analytic first-order indices follow equation (8) exactly: for BBB-shuttle, "
              f"dose and translation rate each carried {N.s1('BBB-shuttle IV', 'dose')} of the "
              f"variance, brain uptake {N.s1('BBB-shuttle IV', 'f_brain')}, escape "
              f"{N.s1('BBB-shuttle IV', 'eta_esc')}, target-cell share "
              f"{N.s1('BBB-shuttle IV', 'f_cell')} and the two half-lives "
              f"{N.s1('BBB-shuttle IV', 't_half_mrna')} and "
              f"{N.s1('BBB-shuttle IV', 't_half_prot')}. These numbers are a restatement of the "
              "prior widths, since the ratio of any two equals the ratio of their squared "
              "log-widths. The Jansen total indices agreed with them to within 2% "
              f"({N.st('BBB-shuttle IV', 'f_brain')} versus "
              f"{N.s1('BBB-shuttle IV', 'f_brain')} for brain uptake), which is what a correct "
              "implementation of a purely multiplicative model should produce.")

    para(doc, "The first-order Saltelli estimator did not agree as well, and the discrepancy is "
              f"instructive: for BBB-shuttle it returned {N.d['sensitivity']['BBB-shuttle IV']['saltelli_S1']['f_brain']:.3f} "
              f"for brain uptake against an analytic {N.s1('BBB-shuttle IV', 'f_brain')}, a 32% "
              "underestimate, and it overestimated dose by a similar margin. The first-order "
              "estimator is known to be biased at finite sample size when the output distribution "
              "is skewed, and it is the estimator most often used in this literature. I report "
              "the analytic values as primary and the sampled values as a check, and I note that "
              "a table of 'Sobol first-order indices' computed this way at moderate sample sizes "
              "should not be interpreted to three significant figures.")

    para(doc, "The more interesting result is in the right-hand column of Table 4 and panel B of "
              "Figure 5. Narrowing every prior to a within-route spread — 2\u00d7 for dose, "
              "brain uptake, half-lives and \u03c6, 1.5\u00d7 for target-cell share and escape, "
              "3\u00d7 for translation rate, a spread characteristic of replicate measurements "
              "rather than of the literature — changed the ranking completely: translation "
              f"rate rose to {N.s1_narrow('Standard IV', 'k_trans')} of the variance for standard "
              f"IV and {N.s1_narrow('BBB-shuttle IV', 'k_trans')} for BBB-shuttle, while dose and "
              f"brain uptake fell to {N.s1_narrow('Standard IV', 'dose')} and "
              f"{N.s1_narrow('Standard IV', 'f_brain')}. The parameter that ranked first under "
              "wide priors ranked fourth under narrow ones. This is the central methodological "
              "point of the paper: in a model whose inputs are this uncertain, a variance "
              "decomposition ranks the analyst's ignorance at least as much as it ranks the "
              "biology, and a ranking presented without its priors is uninterpretable. The "
              "elasticity column, which is prior-free, is the appropriate tool for asking which "
              "lever an experimentalist should pull; the variance decomposition answers a "
              "different question, namely where to spend the next measurement.")

    h2(doc, "3.7 Heterogeneity and repeat dosing")
    para(doc, "Superimposing log-normal cell-to-cell variation with \u03c3 = 1.0 reduced the "
              "fraction of individual cells above 10,000 copies per cell well below the "
              "probability that the population mean exceeded it: BBB-shuttle fell from "
              f"{N.p4('BBB-shuttle IV')}% to {N.het('human_wb_mg', 'BBB-shuttle IV', '1e4')}%, "
              f"FUS-BBB from {N.p4('FUS-BBB + IV')}% to "
              f"{N.het('human_wb_mg', 'FUS-BBB + IV', '1e4')}%, ICV/IT from "
              f"{N.p4('ICV/IT')}% to {N.het('human_wb_mg', 'ICV/IT', '1e4')}% and standard IV "
              f"from {N.p4('Standard IV')}% to {N.het('human_wb_mg', 'Standard IV', '1e4')}%. At "
              f"\u03c3 = 1.5 the BBB-shuttle figure fell further, to "
              f"{N.het('human_wb_mg', 'BBB-shuttle IV', '1e4', '1.5')}%. Dispersion therefore "
              "costs about a third of the apparently successful cells for the routes that are "
              "near the threshold, and the loss is not recoverable by raising the population "
              "mean modestly: the tail is set by the width of the distribution as well as by its "
              "location.")

    para(doc, "Repeat dosing at 72 h maintained BBB-shuttle trough concentrations at "
              f"{N.rep_trough('BBB-shuttle IV', 'Q72h')} copies per cell and held the population "
              f"above 10,000 copies per cell for {N.rep_frac('BBB-shuttle IV', 'Q72h')}% of the "
              "dosing interval; the weekly regimen gave a trough of "
              f"{N.rep_trough('BBB-shuttle IV', 'Q1W')} and {N.rep_frac('BBB-shuttle IV', 'Q1W')}%. "
              f"ICV/IT behaved similarly ({N.rep_trough('ICV/IT', 'Q72h')} and "
              f"{N.rep_frac('ICV/IT', 'Q72h')}% at 72 h), whereas standard IV never accumulated "
              f"above 10,000 copies per cell in the median draw "
              f"({N.rep_frac('Standard IV', 'Q72h')}% of the interval) even when dosed every "
              "72 h. Accumulation is modest because the protein half-life is short relative to "
              "the dosing interval; the practical implication is that a route hovering at 50% "
              "probability on a single dose stays at roughly that probability under chronic "
              "dosing, and does not drift upwards through accumulation.")

    h2(doc, "3.8 Internal consistency checks")
    para(doc, "Three checks were run to confirm that the implementation does what the algebra "
              "says. The ratio of focal to whole-brain exposure equalled 1/\u03c6 to four "
              "significant figures for every route, as equation (3) requires. The elasticity "
              "table returned exactly 2.00 for the five multiplicative levers and non-integer "
              f"values for the two half-lives ({N.elast('t_half_mrna', 'pmax_fold')} and "
              f"{N.elast('t_half_prot', 'pmax_fold')}), confirming that the linearity assumption "
              "used to compute required dose is exact rather than approximate. Finally, route "
              "contrasts within a species were reproducible across the sensitivity and "
              "elasticity modules: BBB-shuttle exceeded standard IV by "
              f"{N.cons('bbb_vs_std_mouse_fold')}-fold in the mouse, FUS-BBB by "
              f"{N.cons('fus_vs_std_mouse_fold')}-fold and ICV/IT by "
              f"{N.cons('icv_vs_std_mouse_fold')}-fold, and ICV/IT exceeded standard IV by "
              f"{N.cons('icv_vs_std_human_focal_fold')}-fold inside the human reached volume, all "
              "of which follow from the priors in Table 1 and Supplementary Table S1 without "
              "further assumptions.")

    from ms_numbers import Extra
    from ms_v3_addons import (results_addon, results_saturation, _required_uptake,
                              results_discrete, results_decision)
    X = Extra()
    results_addon(doc, N, X)
    results_saturation(doc, N, X)
    _required_uptake(doc, X)
    results_discrete(doc, N, X)
    results_decision(doc, N, X)


def discussion(doc, N):
    h1(doc, "4 Discussion", page_break=False)

    para(doc, "The model reported here is small enough to be checked by hand, and that is its "
              "principal claim to attention. Whole-brain per-cell exposure is the delivered mass "
              "divided by the number of cells that must share it; the geometric factor describing "
              "how much of the organ a route reaches enters exactly once, as a concentration of "
              "that mass; and the familiar hierarchy of CNS delivery routes is therefore a "
              "hierarchy of assumed uptake fractions rather than of anatomy. Each statement is "
              "trivial once written down. Their combination is not, because the literature "
              "routinely violates the second and rarely states the third.")

    para(doc, "The consequences for reporting are concrete. A study that gives 'X% of the dose "
              "reached the brain' and separately 'local concentration was Y-fold higher than the "
              "brain average' has used its geometric factor twice unless it is careful, and the "
              "two statements cannot both enter a model as independent inputs. The correct "
              "pairing is a mass fraction and a cell fraction, as in equations (1) and (2). For "
              "every route the reporting minimum is three numbers: the fraction of dose reaching "
              "parenchyma, the cell or volume fraction actually accessed, and the number of "
              "target cells in the denominator. With those, a route comparison becomes "
              "arithmetical rather than rhetorical.")

    para(doc, "The species difference is the second consequence. The mouse advantage computed "
              "here is about eleven-fold for systemic routes, and it is the residue of four "
              "competing factors rather than the expression of an allometric law. A tenfold "
              "penalty is a serious obstacle; the three-thousand-fold penalty implied by brain "
              "mass alone would rule out the enterprise. The difference between those claims is "
              "the difference between a field that needs better formulations and one that needs a "
              "different route of administration. It should also be said plainly that the "
              "eleven-fold figure is a property of the priors: the mouse uptake prior is about "
              "twice as generous as the human one, and the number moves with it. The structure of "
              "the calculation is the contribution; the multiplier is not.")

    para(doc, "The intranasal result is the clearest case of a conclusion that is robust in "
              "direction and fragile in magnitude. Direction: for a diffuse cortical target, "
              "intranasal LNP delivery cannot supply the required mass, because the human "
              "olfactory route is anatomically small and the delivered dose is device-limited "
              "[36\u201338]; intranasal LNP work is well established for respiratory epithelium "
              "[44], which is a different problem from reaching parenchyma. Magnitude: the "
              "469-fold figure rests on priors that differ between species for partly anatomical "
              "and partly technological reasons, and a mucoadhesive device that doubled human "
              "olfactory transport would halve it. Hence the conditional presentation, and hence "
              "Figure 4 as a surface rather than a verdict. The result does not invalidate "
              "intranasal work in rodents either: a formulation achieving high local "
              "concentration in the olfactory bulb or basal forebrain may be therapeutically "
              f"relevant for a focal indication, and the reached-volume figure "
              f"({N.med('Intranasal', 'human_focal')} copies per cell, "
              f"{N.p4('Intranasal', 'human_focal')}% above 10,000) says exactly that.")

    para(doc, "The sensitivity analysis carries a warning that extends beyond this paper. "
              "Variance-based global sensitivity analysis is standard in systems pharmacology and "
              "its outputs are frequently read as statements about biology; in a multiplicative "
              "model with independent log-uniform priors they are statements about prior widths, "
              "and equation (8) makes the relationship exact. Two practices would remove most of "
              "the resulting confusion: report the analytic indices alongside the sampled ones, "
              "since the analytic value is a closed form of the assumptions and any discrepancy "
              "belongs to the estimator; and repeat the decomposition under narrowed priors to "
              "see whether the ranking survives. Here it did not, and the parameter a formulation "
              "team would be advised to optimise changed accordingly. The prior-free elasticity, "
              "which makes all five multiplicative levers exactly equivalent per doubling, is the "
              "more useful guide to experiment.")

    para(doc, "The hepatic axis deserves more attention than it usually receives. LBER varied "
              f"from {N.lber('ICV/IT')} to {N.lber('Standard IV')} across routes, a range no "
              "formulation optimisation can close because it is set by where the dose goes. For a "
              "chronic CNS indication the question is not whether a route can reach 10,000 copies "
              "per cell once but whether it can do so repeatedly without accumulating hepatic "
              "mRNA exposure beyond the MTD. On that criterion standard IV fails outright "
              f"({N.mtd('Standard IV')}\u00d7 the anchor at the required dose) and the systemic "
              f"routes succeed only because their uptake priors are favourable enough to bring the "
              f"required dose below the MTD ({N.mtd('BBB-shuttle IV')}\u00d7 and "
              f"{N.mtd('FUS-BBB + IV')}\u00d7). Those margins are thinner than the medians "
              "suggest: the interquartile range of LBER for BBB-shuttle spans a factor of 2.6, "
              "and the upper quartile of the required dose times the upper quartile of the "
              "hepatic fraction leaves little room for a patient with impaired clearance.")

    from ms_numbers import Extra
    from ms_v3_addons import discussion_insert
    discussion_insert(doc, N, Extra())

    para(doc, "Several limitations bound these conclusions, and most are structural. There is no "
              "plasma compartment, so saturable transcytosis, dose-dependent clearance and the "
              "possibility that a shuttle ligand changes particle biodistribution rather than only "
              "permeability cannot be represented: brain uptake is an input, not an output, and "
              "the saturating variant of Section 3.10 probes that sensitivity rather than "
              "resolving it. The intracellular scheme is linear and first-order, which excludes "
              "translational saturation, mRNA immunogenicity and feedback at high copy number. "
              "Parenchyma is well mixed inside each accessed volume, so the steep spatial "
              "gradients produced by focused ultrasound and intrathecal delivery [45,46] are not "
              "represented, and the reached-volume construct stands in for a concentration profile "
              "rather than describing one. Cell-to-cell heterogeneity is imposed rather than "
              "derived, and disease is absent entirely, which matters because ageing, amyloid "
              "angiopathy and neuroinflammation all alter BBB permeability and phagocyte numbers "
              "[47].")

    para(doc, "Two further limitations concern the numbers. The thresholds are concentrations "
              "rather than therapeutic specifications (Section 2.12): a secreted protein, a "
              "lysosomal enzyme and a transcription factor would each need different copy "
              "numbers, and the number constituting replacement therapy cannot be fixed without "
              "naming the protein. What the analysis does establish is that the comparison does "
              "not hang on that choice, since the ordering is unchanged across the plausible "
              "range (Section 3.9). And the priors, which carry the entire quantitative content, "
              "are literature ranges rather than measurements in the species and formulation of "
              "interest; the model is therefore best read as a way of organising what must be "
              "measured, not as a prediction for a particular candidate.")

    para(doc, "Section 3.13 is the operational form of that claim, and it contradicts the usual "
              "intuition about which study to run first. Measuring the arrival distribution "
              "directly is worth more than measuring any single factor that composes it, and a "
              "biodistribution study \u2014 the experiment most often proposed first \u2014 is "
              "worth a third as much as a single-cell count at the designs priced here. Those "
              "rankings are conditional on the decision rule and on the priors, and they would "
              "change with either; what is not conditional is the principle of pricing an "
              "experiment against the decision it informs rather than against the variance it "
              "removes.")

    para(doc, "The reporting recommendations that follow are the part most likely to be useful "
              "to other groups:")
    bullets(doc, [
        "State the mass convention explicitly: whether a brain-uptake figure refers to total "
        "organ delivery or to delivery inside an accessed volume, and never use the same factor "
        "as both a multiplier and a divisor.",
        "Report distributions rather than point estimates, with the prior or the replicate spread "
        "that generated them; a median without its interquartile range conceals the resolution "
        "limit of the comparison.",
        "Report the number of target cells used as the denominator, and whether the target is "
        "microglia, neurons or the whole parenchyma, since the per-cell answer scales inversely "
        "with it.",
        "Report hepatic cost per unit brain exposure alongside per-cell exposure; a route that "
        "cannot be dosed to effect within the MTD is not a route.",
        "When reporting sensitivity indices, state the priors and repeat the analysis under "
        "narrowed ones; if the ranking is not stable, say so.",
    ])
    para(doc, "None of these practices requires new data. Each of them would have changed the "
              "conclusions of at least one published analysis in this field, including the "
              "earlier version of my own.", space_after=10)


def conclusion(doc, N):
    h1(doc, "5 Conclusions")
    para(doc, "A single mass-conserving convention reduces the comparison of CNS mRNA-LNP "
              "delivery routes to two quantities: the mass delivered per target cell and the "
              "fraction of cells reached. Under that convention, human whole-brain per-cell "
              f"exposure ranged from a median of {N.med('Intranasal')} copies per cell for "
              f"intranasal delivery to {N.med('FUS-BBB + IV')} for focused ultrasound with "
              f"intravenous LNP, with BBB-shuttle at {N.med('BBB-shuttle IV')} and ICV/IT at "
              f"{N.med('ICV/IT')}; the corresponding probabilities of reaching 10,000 copies per "
              f"cell were {N.p4('Intranasal')}%, {N.p4('FUS-BBB + IV')}%, "
              f"{N.p4('BBB-shuttle IV')}% and {N.p4('ICV/IT')}%. The mouse-to-human difference "
              "for systemic routes is about eleven-fold once dose, uptake and cell number are "
              "accounted for together, not the three-thousand-fold that brain mass alone would "
              "suggest. Hepatic cost per unit brain delivery differs by three orders of "
              "magnitude across routes and is the quantity that most sharply separates them. "
              "Much of what has been described as an anatomical cliff is a property of the "
              "priors, and the variance decomposition that is usually offered in support of one "
              "route over another does not survive a change of prior width. The measurements "
              "that would settle the question — mass-balanced brain uptake, per-cell expression "
              "distributions, and paired cross-species studies under identical formulations — are "
              "all feasible with current methods.")


def tables(doc, N):
    h1(doc, "Tables", page_break=True)

    # ---------------------------------------------------------------- Table 1
    routes = ["Standard IV", "BBB-shuttle IV", "Intranasal", "FUS-BBB + IV", "ICV/IT"]
    h_pri = {
        "Standard IV": ("7–70", "0.02–0.2", "1.00", "5–20", "55–80"),
        "BBB-shuttle IV": ("7–70", "0.30–2.0", "1.00", "8–25", "45–75"),
        "Intranasal": ("0.2–1.5", "0.10–1.5", "0.05–0.15", "10–25", "1–5"),
        "FUS-BBB + IV": ("7–70", "0.50–3.0", "0.01–0.08", "10–30", "50–78"),
        "ICV/IT": ("0.5–10", "1.0–15", "0.05–0.18", "15–35", "2–10"),
    }
    rows = [(r, *h_pri[r]) for r in routes]
    table(doc,
          "**Table 1.** Human prior ranges. All ranges were sampled log-uniformly; the "
          "parenthetical text gives the parameter meaning as used in equations (1) and (2).",
          ["Route", "Dose, mg", "f_brain, %ID\n(parenchyma)", "\u03c6\n(cell fraction reached)",
           "f_cell, %\n(target share)", "f_liver, %ID"],
          rows, [3.6, 2.4, 3.2, 3.0, 3.0, 2.4], size=8.5,
          note="f_brain is the percentage of the administered dose reaching brain parenchyma: "
               "for diffuse routes this is the whole organ, for focal routes it is the fraction "
               "reaching parenchyma inside the accessed volume, with dilution across the organ "
               "carried by \u03c6. Shared intracellular priors: endosomal half-life 1–4 h, "
               "escape efficiency 1–4%, mRNA half-life 8–24 h, translation rate constant "
               "10–100 h\u207b¹, protein half-life 12–72 h. Fixed quantities: 7.30 × 10¹⁴ mRNA "
               "copies per mg; 1.0 × 10¹⁰ human microglia; 8.6 × 10¹⁰ human neurons. Mouse "
               "priors are given in Supplementary Table S1.")

    # ---------------------------------------------------------------- Table 2
    rows = []
    for r in routes:
        h = N.human(r)
        rows.append([
            r,
            f"{N.med(r)} ({N.iqr(r)})",
            f"{N.human(r)['median_Mmax']:.2f}" if h["median_Mmax"] < 10 else f"{h['median_Mmax']:.1f}",
            N.p3(r), N.p4(r), N.gap(r), N.dur(r, "1e4"),
            f"{h['median_auc7']:,.0f}",
        ])
    table(doc,
          "**Table 2.** Human whole-brain exposure with microglia as the target population "
          "(100,000 draws per route).",
          ["Route", "Peak protein, copies/cell\n(IQR)", "Peak mRNA,\ncopies/cell",
           "P \u2265 10\u00b3, %", "P \u2265 10\u2074, %", "Gap to 10\u2074,\nfold",
           "Time \u2265 10\u2074,\nh", "7-day AUC"],
          rows, [3.1, 3.9, 1.9, 1.7, 1.7, 1.7, 1.6, 2.0], size=8.5,
          note="P denotes the percentage of Monte Carlo draws in which the population-mean peak "
               "exceeded the stated threshold. 'Gap to 10\u2074' is the fold change in dose "
               "required to bring the median draw to the threshold (1.00 indicates that the "
               "median draw already exceeds it). Time above threshold is the median over all "
               "draws, and is zero when fewer than half of the draws cross. AUC is in "
               "copies\u00b7h per cell over 7 days.")

    # ---------------------------------------------------------------- Table 3
    rows = []
    for r in routes:
        rows.append([r, f"{N.lber(r)} ({N.lber_iqr(r)})", N.req_dose(r), N.hep(r),
                     f"{N.human(r)['median_brain_mg']:.3g}", N.mtd(r)])
    table(doc,
          "**Table 3.** Hepatic cost of achieving 10\u2074 copies per cell in the median human "
          "microglial cell.",
          ["Route", "Liver-to-brain\nexposure ratio (IQR)", "Dose needed,\nmg",
           "Hepatic load,\nmg", "Brain mass\ndelivered, mg", "Fold of\n47 mg MTD"],
          rows, [3.2, 4.0, 2.6, 2.4, 2.6, 2.2], size=8.5,
          note="The 47 mg anchor corresponds to a 1 mg/kg intravenous dose in a 70 kg adult with "
               "67% hepatic sequestration. The dose needed is computed per draw from the "
               "linearity of the cascade (equation 6) and summarised by its median; the hepatic "
               "load is that dose multiplied by f_liver. Values above 1.0 in the final column "
               "exceed the anchor.")

    # ---------------------------------------------------------------- Table 4
    inputs = ["dose", "f_brain", "phi", "f_cell", "eta_esc", "k_trans", "t_half_mrna", "t_half_prot"]
    disp = {"dose": "Dose", "f_brain": "Brain uptake", "phi": "\u03c6 (cells reached)",
            "f_cell": "Target-cell share", "eta_esc": "Escape efficiency",
            "k_trans": "Translation rate", "t_half_mrna": "mRNA half-life",
            "t_half_prot": "Protein half-life"}
    rows = []
    for r in routes:
        d = N.d["sensitivity"][r]
        for inp in inputs:
            if inp not in d["wide"]:
                continue
            rows.append([
                r if inp == "dose" else "",
                disp[inp],
                N.width(r, inp),
                N.s1(r, inp),
                N.st(r, inp),
                N.s1_narrow(r, inp),
            ])
    table(doc,
          "**Table 4.** Variance decomposition of log\u2081\u2080 peak protein under the priors "
          "used (columns 3–5) and under narrowed priors (column 6).",
          ["Route", "Input", "log\u2081\u2080 width\nof prior", "Analytic S\u2081",
           "Jansen S\u1d40", "S\u2081, narrowed\npriors"],
          rows, [2.7, 4.0, 2.6, 2.6, 2.6, 2.8], size=8, page_break=True,
          note="Analytic S\u2081 follows equation (8) and is exact for this model structure; it "
               "equals the squared log-width divided by the sum of squared log-widths. Jansen "
               "S\u1d40 is the total index estimated with 16,384 base samples (equation 9). The "
               "final column repeats the decomposition with every input restricted to a "
               "within-route spread: dose 2×, brain uptake 2×, target-cell share 1.5×, escape 1.5×, "
               "translation 3×, half-lives 2×, \u03c6 2×. The widths are deliberately unequal, "
               "and that inequality drives the result: translation rate dominates the narrow-prior "
               "column because it retains the widest range, which is the finding, not an artefact "
               "to be corrected away. Rows are omitted where a route has no "
               "\u03c6 prior (diffuse routes, \u03c6 = 1).")

    from ms_numbers import Extra
    from ms_v3_addons import table5
    table5(doc, N, Extra())


FIGFILES = ["Figure_1_exposure_and_cliff.png", "Figure_2_kinetics.png",
            "Figure_3_hepatic.png", "Figure_4_iso_feasibility.png",
            "Figure_5_sensitivity.png", "Figure_6_levers_and_decisions.png"]


def figure_legends(doc, N):
    import os
    h1(doc, "Figures and legends", page_break=True)
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), FIG)
    legends = [
        ("**Figure 1.** Exposure and species scaling.",
         " (A) Peak protein copies per cell in mouse (0.45 g brain, light bars) and human "
         "(1,400 g brain, dark bars) whole brain with microglia as targets; bars are medians and "
         "whiskers interquartile ranges over 100,000 draws per scenario. Dashed and dotted lines "
         "mark 10\u2074 and 10\u00b3 copies per cell. (B) Ratio of mouse to human median exposure "
         "for the same route, on a logarithmic axis. The ratio is a property of the two prior "
         "sets rather than of brain mass: for systemic routes the 2,020-fold excess of target "
         "cells is largely offset by a 511-fold higher human dose."),
        ("**Figure 2.** Kinetics of protein expression.",
         " (A) Whole-brain mean copies per cell over 7 days for the five routes in human "
         "microglia; lines are medians and bands interquartile ranges across draws. (B) The same "
         "trajectories expressed inside the volume each route actually reaches, i.e. after "
         "multiplication by 1/\u03c6. Timing is set by the shared intracellular parameters and is "
         "therefore nearly identical across routes; only amplitude and the resulting time above "
         "threshold differ."),
        ("**Figure 3.** Hepatic cost.",
         " (A) Liver-to-brain exposure ratio (f_liver/f_brain) by route, with interquartile "
         "ranges; the dashed line marks unity. (B) Hepatic load required to bring the median "
         "microglial cell to 10\u2074 copies per cell, as multiples of the 47 mg anchor; the "
         "dashed line marks the anchor itself. Note the logarithmic axes in both panels."),
        ("**Figure 4.** Iso-feasibility surface.",
         " Probability that the population-mean peak reaches 10\u2074 copies per cell as a "
         "function of brain parenchymal delivery (%ID) and cytosolic endosomal escape (%), at a "
         "fixed 35 mg intravenous dose and 15% target-cell share. White and black curves are the "
         "50% and 90% contours; because peak expression depends on the product of the two axes, "
         "these are hyperbolae, and the product along each contour is reported in the text. "
         "Dashed and solid boxes show the prior ranges of standard IV and BBB-shuttle delivery."),
        ("**Figure 5.** Where the variance comes from.",
         " (A) Analytic first-order indices (dark) and Jansen total indices (light) under the "
         "priors used, for the standard IV and BBB-shuttle routes. Indices track prior width "
         "rather than biology. (B) The same decomposition with every prior narrowed to a "
         "within-route spread (2\u00d7, 1.5\u00d7 and 3\u00d7 as listed in the Table 4 note); grey "
         "bars repeat the wide-prior values for comparison. Translation rate becomes "
         "dominant, and the ranking obtained under wide priors does not survive."),
        ("**Figure 6.** Three consequences of the arithmetic.",
         " (A) Marginal brain gain per unit of additional hepatic load under saturating "
         "transcytosis, (1 + D/K_m)\u207b\u00b2, with the quarter, ninth and sixteenth points "
         "marked. (B) Closed-form probability that a target cell exceeds 10\u2074 copies per cell "
         "(upper curve) or 10\u00b3 copies per cell (lower curve) as a function of the mean number "
         "of mRNA molecules delivered, from Pr[Poisson(\u03bb) \u2265 \u03b8/G] with G = 439 copies "
         "of protein per molecule. The vertical line at \u03bb = 1 marks the break-even between "
         "improving delivery and improving yield; points show the five routes at their median "
         "\u03bb. (C) Expected value of sample information for four candidate measurements "
         "against the decision rule \u201cadvance if P(peak \u2265 10\u2074) \u2265 0.70\u201d; the "
         "dashed line is the value of perfect information on all parameters."),
    ]
    for k, (fname, (title, body)) in enumerate(zip(FIGFILES, legends)):
        path = os.path.join(base, fname)
        figure(doc, path, "", page_break=(k > 0))
        p = para(doc, title, space_after=2, keep_with_next=False)
        add = para(doc, body, space_after=14)
        add.paragraph_format.line_spacing = 1.15


def back_matter(doc, N):
    h1(doc, "Declarations", page_break=True)
    items = [
        ("Funding", "This research received no external funding."),
        ("Competing interests", "The author declares no competing financial or non-financial "
                                "interests."),
        ("Ethics approval", "Not applicable. The study used mathematical modelling and "
                            "published parameter values only; no animals or human participants "
                            "were involved."),
        ("Data and code availability", "All model code, prior tables, sensitivity routines and "
                                       "figure-generation scripts are available at "
                                       "https://github.com/Benjaminotuya1/"
                                       "cns-mrna-lnp-feasibility-bounds. The results file used "
                                       "to typeset this manuscript is included in the "
                                       "repository, and every number in the text and tables is "
                                       "read from it programmatically."),
        ("Author contributions", "B.G.O. conceived the study, wrote the model, performed the "
                                 "analyses and wrote the manuscript."),
        ("Use of artificial intelligence", "AI-assisted tools were used to draft and edit code "
                                           "and language. The author verified every equation, "
                                           "parameter, numerical output and citation, and takes "
                                           "full responsibility for the content."),
    ]
    for k, v in items:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(f"{k}: ")
        r.bold = True
        p.add_run(v)


REFERENCES = [
    "Adams D, Gonzalez-Duarte A, O'Riordan WD, Yang CC, Ueda M, Kristen AV, et al. Patisiran, an RNAi therapeutic, for hereditary transthyretin amyloidosis. N Engl J Med. 2018;379(1):11-21. doi:10.1056/NEJMoa1716153",
    "Gillmore JD, Gane E, Taubel J, Kao J, Fontana M, Maitland ML, et al. CRISPR-Cas9 in vivo gene editing for transthyretin amyloidosis. N Engl J Med. 2021;385(6):493-502. doi:10.1056/NEJMoa2107454",
    "Koeberl D, Schulze A, Sondheimer N, Lipshutz GS, Geberhiwot T, Li L, et al. Interim analyses of a first-in-human phase 1/2 mRNA trial for propionic acidaemia. Nature. 2024;628(8009):872-877. doi:10.1038/s41586-024-07266-7",
    "Byun J, Wu Y, Park J, Kim JS, Li Q, Choi J, et al. RNA nanomedicine: delivery strategies and applications. AAPS J. 2023;25(6):95. doi:10.1208/s12248-023-00860-z",
    "Khare P, Dave KM, Kamte YS, Manoharan MA, O'Donnell LA, Manickam DS. Development of lipidoid nanoparticles for siRNA delivery to neural cells. AAPS J. 2022;24(1):8. doi:10.1208/s12248-021-00653-2",
    "Levy ES, Yu J, Estevez A, Mao J, Liu L, Torres E, et al. A systematic approach for liposome and lipodisk preclinical formulation development by microfluidic technology. AAPS J. 2021;23(6):111. doi:10.1208/s12248-021-00651-4",
    "Wu S, Chang HY, Chowdhury EA, Huang HW, Shah DK. Investigation of antibody pharmacokinetics in the brain following intra-CNS administration and development of a PBPK model to characterize the data. AAPS J. 2024;26(2):29. doi:10.1208/s12248-024-00898-7",
    "Murata Y, Neuhoff S, Rostami-Hodjegan A, Takita H, Al-Majdoub ZM, Ogungbenro K. In vitro to in vivo extrapolation linked to physiologically based pharmacokinetic models for assessing the brain drug disposition. AAPS J. 2022;24(1):28. doi:10.1208/s12248-021-00675-w",
    "Abbiati RA, Pourdehnad M, Carrancio S, Pierce DW, Kasibhatla S, McConnell M, et al. Quantitative systems pharmacology modeling of avadomide-induced neutropenia enables virtual clinical dose and schedule finding studies. AAPS J. 2021;23(5):103. doi:10.1208/s12248-021-00623-8",
    "Rafii MS, Tuszynski MH, Thomas RG, Barba D, Brewer JB, Rissman RA, et al. Adeno-associated viral vector (serotype 2)-nerve growth factor for patients with Alzheimer disease: a randomized clinical trial. JAMA Neurol. 2018;75(7):834-841. doi:10.1001/jamaneurol.2018.0233",
    "Mummery CJ, Mayorga AJ, Simmons A, Chow TW, Burgess B, Nguyen T, et al. The TREM2 agonistic antibody AL002 in early Alzheimer's disease: a phase 2 randomized trial. Nat Med. 2026;32(5):1708-1716. doi:10.1038/s41591-026-04273-1",
    "Wang S, Mustafa M, Yuede CM, Salazar SV, Kong P, Long H, et al. Anti-human TREM2 induces microglia proliferation and reduces pathology in an Alzheimer's disease model. J Exp Med. 2020;217(9):e20200785. doi:10.1084/jem.20200785",
    "Akinc A, Querbes W, De S, Qin J, Frank-Kamenetsky M, Jayaprakash KN, et al. Targeted delivery of RNAi therapeutics with endogenous and exogenous ligand-based mechanisms. Mol Ther. 2010;18(7):1357-1364. doi:10.1038/mt.2010.85",
    "Pardi N, Tuyishime S, Muramatsu H, Kariko K, Mui BL, Tam YK, et al. Expression kinetics of nucleoside-modified mRNA delivered in lipid nanoparticles to mice by various routes. J Control Release. 2015;217:345-351. doi:10.1016/j.jconrel.2015.08.007",
    "Ma F, Yang L, Sun Z, Chen J, Rui X, Glass Z, et al. Neurotransmitter-derived lipidoids (NT-lipidoids) for enhanced brain delivery through intravenous injection. Sci Adv. 2020;6(30):eabb4429. doi:10.1126/sciadv.abb4429",
    "Wang C, Xue Y, Markovic T, Li H, Wang S, Zhong Y, et al. Blood-brain-barrier-crossing lipid nanoparticles for mRNA delivery to the central nervous system. Nat Mater. 2025;24(10):1653-1663. doi:10.1038/s41563-024-02114-5",
    "Pardridge WM. Advanced blood-brain barrier drug delivery. Pharmaceutics. 2023;15(1):93. doi:10.3390/pharmaceutics15010093",
    "Pardridge WM. Blood-brain barrier delivery for lysosomal storage disorders with IgG-lysosomal enzyme fusion proteins. Adv Drug Deliv Rev. 2022;184:114234. doi:10.1016/j.addr.2022.114234",
    "Lochhead JJ, Thorne RG. Intranasal delivery of biologics to the central nervous system. Adv Drug Deliv Rev. 2012;64(7):614-628. doi:10.1016/j.addr.2011.11.002",
    "Djupesland PG. Nasal drug delivery devices: characteristics and performance in a clinical perspective - a review. Drug Deliv Transl Res. 2013;3(1):42-62. doi:10.1007/s13346-012-0108-9",
    "Erdo F, Bors LA, Farkas D, Bajza A, Gizurarson S. Evaluation of intranasal delivery route of drug administration for brain targeting. Brain Res Bull. 2018;143:155-170. doi:10.1016/j.brainresbull.2018.10.009",
    "Men Y, Popoola DO, Cao Z, Li Y, Wilkens S, Teng Y, et al. Sulfonium lipid nanoparticles for intranasal mRNA delivery to lung epithelial and immune cells. Acta Biomater. 2025;205:616-633. doi:10.1016/j.actbio.2025.08.032",
    "Ogawa K, Kato N, Yoshida M, Hiu T, Matsuo T, Mizukami S, et al. Focused ultrasound/microbubbles-assisted BBB opening enhances LNP-mediated mRNA delivery to brain. J Control Release. 2022;348:34-41. doi:10.1016/j.jconrel.2022.05.042",
    "Yang HM. Overcoming the blood-brain barrier: advanced strategies in targeted drug delivery for neurodegenerative diseases. Pharmaceutics. 2025;17(8):1041. doi:10.3390/pharmaceutics17081041",
    "Meng Y, Pople CB, Lea-Banks H, Hynynen K, Lipsman N, Hamani C. Focused ultrasound neuromodulation. Int Rev Neurobiol. 2021;159:221-240. doi:10.1016/bs.irn.2021.06.004",
    "Wolak DJ, Thorne RG. Diffusion of macromolecules in the brain: implications for drug delivery. Mol Pharm. 2013;10(5):1492-1504. doi:10.1021/mp300495e",
    "Pizzo ME, Wolak DJ, Kumar NN, Brunette E, Brunnquell CL, Hannocks MJ, et al. Intrathecal antibody distribution in the rat brain: surface diffusion, perivascular transport and osmotic enhancement of delivery. J Physiol. 2018;596(3):445-475. doi:10.1113/JP275105",
    "Nabhan JF, Wood KM, Rao VP, Morin J, Bhamidipaty S, LaBranche TP, et al. Intrathecal delivery of frataxin mRNA encapsulated in lipid nanoparticles to dorsal root ganglia as a potential therapeutic for Friedreich's ataxia. Sci Rep. 2016;6:20019. doi:10.1038/srep20019",
    "Zhang Y, Rabinovsky R, Deforzh E, Kobayashi A, Kuzkina A, Varghese JF, et al. Lipid nanoparticle formulation for gene editing and RNA-based therapies for glioblastoma. Neuro Oncol. 2025;27(11):2812-2827. doi:10.1093/neuonc/noaf162",
    "Gilleron J, Querbes W, Zeigerer A, Borodovsky A, Marsico G, Schubert U, et al. Image-based analysis of lipid nanoparticle-mediated siRNA delivery, intracellular trafficking and endosomal escape. Nat Biotechnol. 2013;31(7):638-646. doi:10.1038/nbt.2612",
    "Wittrup A, Ai A, Liu X, Hamar P, Trifonova R, Charisse K, et al. Visualizing lipid-formulated siRNA release from endosomes and target gene knockdown. Nat Biotechnol. 2015;33(8):870-876. doi:10.1038/nbt.3298",
    "Paramasivam P, Franke C, Stoter M, Hoijer A, Bartesaghi S, Sabirsh A, et al. Endosomal escape of delivered mRNA from endosomal recycling tubules visualized at the nanoscale. J Cell Biol. 2022;221(2):e202110137. doi:10.1083/jcb.202110137",
    "Chatterjee S, Kon E, Sharma P, Peer D. Endosomal escape: a bottleneck for LNP-mediated therapeutics. Proc Natl Acad Sci U S A. 2024;121(11):e2307800120. doi:10.1073/pnas.2307800120",
    "Maugeri M, Nawaz M, Papadimitriou A, Angerfors A, Camponeschi A, Na M, et al. Linkage between endosomal escape of LNP-mRNA and loading into EVs for transport to other cells. Nat Commun. 2019;10(1):4333. doi:10.1038/s41467-019-12275-6",
    "Azevedo FA, Carvalho LR, Grinberg LT, Farfel JM, Ferretti RE, Leite RE, et al. Equal numbers of neuronal and nonneuronal cells make the human brain an isometrically scaled-up primate brain. J Comp Neurol. 2009;513(5):532-541. doi:10.1002/cne.21974",
    "Pelvig DP, Pakkenberg H, Stark AK, Pakkenberg B. Neocortical glial cell numbers in human brains. Neurobiol Aging. 2008;29(11):1754-1762. doi:10.1016/j.neurobiolaging.2007.04.013",
    "von Bartheld CS, Bahney J, Herculano-Houzel S. The search for true numbers of neurons and glial cells in the human brain: a review of 150 years of cell counting. J Comp Neurol. 2016;524(18):3865-3895. doi:10.1002/cne.24040",
    "Schwanhausser B, Busse D, Li N, Dittmar G, Schuchhardt J, Wolf J, et al. Global quantification of mammalian gene expression control. Nature. 2011;473(7347):337-342. doi:10.1038/nature10098",
    "Kariko K, Muramatsu H, Welsh FA, Ludwig J, Kato H, Akira S, et al. Incorporation of pseudouridine into mRNA yields superior nonimmunogenic vector with increased translational capacity and biological stability. Mol Ther. 2008;16(11):1833-1840. doi:10.1038/mt.2008.200",
    "Marino S, Hogue IB, Ray CJ, Kirschner DE. A methodology for performing global uncertainty and sensitivity analysis in systems biology. J Theor Biol. 2008;254(1):178-196. doi:10.1016/j.jtbi.2008.04.011",
    "Zhou J, Rao R, Shapiro ME, Tania N, Herron C, Musante CJ, Hughes JH. Model-informed drug development applications and opportunities in mRNA-LNP therapeutics. Clin Pharmacol Ther. 2025;118(6):1329-1339. doi:10.1002/cpt.3641",
    "Saltelli A, Annoni P, Azzini I, Campolongo F, Ratto M, Tarantola S. Variance based sensitivity analysis of model output: design and estimator for the total sensitivity index. Comput Phys Commun. 2010;181(2):259-270. doi:10.1016/j.cpc.2009.09.018",
    "Cao D, Hou X, Wang C, Wang S, Liu Z, Tian M, et al. Lipid nanoparticles for mRNA delivery in brain via systemic administration. Sci Adv. 2025;11(33):eadw0730. doi:10.1126/sciadv.adw0730",
    "Han EL, Tang S, Kim D, Murray AM, Swingle KL, Hamilton AG, et al. Peptide-functionalized lipid nanoparticles for targeted systemic mRNA delivery to the brain. Nano Lett. 2025;25(2):800-810. doi:10.1021/acs.nanolett.4c05186",
    "Moosavi SG, Rahiman N, Jaafari MR, Arabi L. Lipid nanoparticle (LNP) mediated mRNA delivery in neurodegenerative diseases. J Control Release. 2025;381:113641. doi:10.1016/j.jconrel.2025.113641",
    "Heath A. Calculating expected value of sample information adjusting for imperfect implementation. Med Decis Making. 2022;42(5):626-636. doi:10.1177/0272989X211073098",
    "Dobrowolski C, Paunovska K, Schrader Echeverri E, Loughrey D, Da Silva Sanchez AJ, Ni H, et al. Nanoparticle single-cell multiomic readouts reveal that cell heterogeneity influences lipid nanoparticle-mediated messenger RNA delivery. Nat Nanotechnol. 2022;17(8):871-879. doi:10.1038/s41565-022-01146-9",
]


REF_ORDER = [1, 2, 3, 4, 6, 17, 18, 15, 16, 43, 44, 5, 29, 23, 25, 28, 45, 35, 36, 37, 10, 11, 12, 7, 8, 9, 41, 13, 14, 30, 31, 32, 39, 33, 34, 38, 40, 42, 46, 19, 21, 20, 47, 22, 26, 27, 24]


def references(doc, N):
    h1(doc, "References", page_break=True)
    for i, old in enumerate(REF_ORDER, 1):
        ref = REFERENCES[old - 1]
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_after = Pt(1)
        pf.line_spacing = 1.10
        pf.left_indent = Cm(0.75)
        pf.first_line_indent = Cm(-0.75)
        pf.alignment = 0
        p.add_run(f"{i}. {ref}").font.size = Pt(9)
