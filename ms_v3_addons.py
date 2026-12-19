"""v3/v4 additions: threshold interpretation, threshold invariance, required uptake,
saturating escalation and its marginal-gain law, value of information, discrete
arrival and lever arithmetic, decision analysis, and reporting practice."""
from __future__ import annotations

import json
import os

from docx_helpers_v2 import h2, para, table
from ms_numbers import thr_label

_ROOT = os.path.dirname(os.path.abspath(__file__))


def _v4():
    with open(os.path.join(_ROOT, "results_v4", "extra4.json"), encoding="utf-8") as fh:
        return json.load(fh)


def methods_addon(doc, N, X):
    h2(doc, "2.12 A copy number is a concentration")
    para(doc, "A per-cell copy number becomes interpretable the moment a cell volume is "
              "attached to it, because the resulting concentration is the quantity that can be "
              "compared with a dissociation constant, a Michaelis constant, or the abundance of "
              "a wild-type enzyme. For a target cell of 1, 2 or 4 pL, 10\u00b3 copies per cell "
              f"corresponds to {X.conc(1e3, 1):.1f}, {X.conc(1e3, 2):.1f} and "
              f"{X.conc(1e3, 4):.1f} nM, and 10\u2074 copies per cell to {X.conc(1e4, 1):.1f}, "
              f"{X.conc(1e4, 2):.1f} and {X.conc(1e4, 4):.1f} nM. Those are the concentrations "
              "at which a protein stops being a trace species: a lysosomal hydrolase restoring "
              "a fraction of normal flux, an enzyme replacing a deleted gene product, or a "
              "transcription factor acting on a promoter all operate in this range, and none of "
              "them operates at 10\u00b2 copies per cell. Table S12 gives the same conversion "
              "over three decades of copy number.")

    para(doc, "We report two thresholds rather than one, and we do not claim that either is a "
              "therapeutic requirement. No single number can be, because the requirement is a "
              "property of the protein and of the cell that has to receive it, not of the "
              "delivery route. What can be claimed is that the comparison does not rest on the "
              "choice: Section 3.9 shows that the ordering of the five routes is identical "
              f"across a {X.stable_span():.0f}-fold range of thresholds, between {X.stable_band()} "
              "copies per cell, and that outside that range the metric loses resolution rather "
              "than the model changing its answer.")

    h2(doc, "2.13 Saturating uptake as a structural variant")
    para(doc, "The primary model is linear in dose, which cannot remain true at every dose: "
              "receptor-mediated transcytosis has a finite capacity, and a shuttle ligand that "
              "is effective at 0.1 mg/kg need not deliver proportionally more at 1 mg/kg. To "
              "bound what that would cost, we repeated the systemic routes with brain uptake "
              "divided by (1 + D/K_m), where D is the administered dose and K_m the dose at "
              "which uptake is half-saturated. No human value of K_m exists, so it is bracketed "
              "at 15 and 50 mg, which spans the tolerated clinical range, and the result is "
              "reported as a structural variant (Section 3.10 and Table S10) rather than as the "
              "primary analysis. The linear model stays primary for a reason worth stating: with "
              "no measured K_m, a saturating model would import an unmeasured parameter into the "
              "headline numbers, and a variant that shows how far those numbers move is more "
              "informative than an assumed curve.")

    h2(doc, "2.14 Value of a measurement for a go/no-go decision")
    para(doc, "Value of information is computed against an explicit decision rather than "
              "against variance. The decision is to advance a route if the probability that a "
              "target cell exceeds 10\u2074 copies is at least 0.70, and to hold otherwise. The "
              "prior is a 20,000-draw parameter sample drawn from the same priors as the main "
              "analysis, so the prior mean cell coverage and the prior probability of a correct "
              "decision are both read directly from it, and the expected value of perfect "
              "information is the difference between the prior error rate and zero.")
    para(doc, "For each candidate experiment we generated a measurement as the true parameter "
              "perturbed by an assay error, with the error expressed as a coefficient of variation "
              "and the effective standard deviation set to CV/\u221an for n animals or cultures. "
              "The posterior is formed by importance weighting the prior draws with a Gaussian "
              "likelihood in the measured quantity, re-normalised, and the decision is then "
              "re-taken at the posterior mean of the quantity that matters. This is a "
              "mean-plug-in approximation to the exact expected value of sample information, not "
              "the exact quantity: it ignores the residual posterior spread when the decision is "
              "re-taken, and it therefore understates the value of experiments that narrow a "
              "distribution without moving its centre. Because the same approximation is applied "
              "to every candidate, the ranking is more trustworthy than the absolute values, and "
              "the ranking is what the section reports. Four experiments were priced: single-cell "
              "mRNA counting against the arrival rate \u03bb (n = 3, CV 25 per cent), a cell-free "
              "translation assay against k_trans (n = 3, CV 20 per cent), a biodistribution study "
              "of brain uptake (n = 6, CV 30 per cent), and an in vitro endosomal escape assay "
              "(n = 3, CV 25 per cent). All four are quoted at the same decision rule so that the "
              "comparison is like for like. The construction follows the standard treatment of "
              "expected value of sample information, including its treatment of implementation "
              "imperfection [39], with the mean-plug-in simplification noted above.")


def results_addon(doc, N, X):
    h2(doc, "3.9 The ordering survives the choice of threshold")
    para(doc, "Every probability in this paper is conditional on a threshold, so the "
              "question is not which threshold is right but whether the answer depends on it. "
              "Table 5 repeats the whole calculation across four decades, from 100 to "
              "1,000,000 copies per cell, using the same draws as Table 2.")

    para(doc, f"At 10\u2074 copies per cell the ordering is FUS-BBB, BBB-shuttle, ICV/IT, "
              f"standard IV, intranasal, with probabilities of {X.p('FUS-BBB + IV', 1e4)}, "
              f"{X.p('BBB-shuttle IV', 1e4)}, {X.p('ICV/IT', 1e4)}, "
              f"{X.p('Standard IV', 1e4)} and {X.p('Intranasal', 1e4)} per cent. Lower the "
              f"threshold to 10\u00b3 and the same five numbers become "
              f"{X.p('FUS-BBB + IV', 1e3)}, {X.p('BBB-shuttle IV', 1e3)}, "
              f"{X.p('ICV/IT', 1e3)}, {X.p('Standard IV', 1e3)} and "
              f"{X.p('Intranasal', 1e3)} per cent, with no change of order. Lower it further to "
              f"300 copies and three of the five routes exceed 92 per cent, at which point the "
              "metric has stopped discriminating between them.")

    para(doc, f"The upper end is more interesting than the lower one. Raise the threshold to "
              f"10\u2075 copies per cell and the shuttle falls to {X.p('BBB-shuttle IV', 1e5)} "
              f"per cent while ICV/IT holds {X.p('ICV/IT', 1e5)} per cent, so the two swap "
              f"places; at 10\u2076 only FUS-BBB and ICV/IT remain above zero, at "
              f"{X.p('FUS-BBB + IV', 1e6)} and {X.p('ICV/IT', 1e6)} per cent. The reason is "
              "retention rather than dose: at thresholds reached by a small "
              "minority of draws, what decides membership is the upper tail of the uptake prior, "
              "and the ICV/IT prior extends to 15 %ID while the shuttle prior stops at 2 %ID. "
              "This is the paper's own argument applied to its own output: a ranking is a "
              "property of the priors, and it is stable only where the probabilities are "
              "intermediate.")

    para(doc, f"For all five routes the ordering is identical at every threshold between "
              f"{X.stable_band()} copies per cell, a {X.stable_span():.0f}-fold span, and "
              "intranasal is last at every threshold tested, including the lowest. What changes "
              "outside that window is resolution: below a few hundred copies almost every draw "
              "passes and above 10\u2075 almost none does, and a probability near 0 or near 100 "
              "per cent cannot rank anything.")

    para(doc, f"The mouse calculation makes the same point in a way that matters for "
              f"experimental design. In mouse brain all five routes exceed 97 per cent at "
              f"10\u00b3 copies per cell, and they separate only at 10\u2074 and above, where the "
              f"range runs from {X.p('Standard IV', 1e4, mouse=True)} per cent for standard IV "
              f"to {X.p('ICV/IT', 1e4, mouse=True)} per cent for ICV/IT. A rodent study that "
              "reports 'expression' without stating a threshold, or without stating which cells "
              "were counted, cannot discriminate between these routes even in principle, "
              "because at the low end of the expression range every route succeeds.")


def _last_step(X):
    b47 = X.sat_num("BBB-shuttle IV", 47.0, "Km15", "brain_mg")
    b70 = X.sat_num("BBB-shuttle IV", 70.0, "Km15", "brain_mg")
    l47 = X.sat_num("BBB-shuttle IV", 47.0, "Km15", "liver_mg")
    l70 = X.sat_num("BBB-shuttle IV", 70.0, "Km15", "liver_mg")
    return b70 - b47, l70 - l47


def results_saturation(doc, N, X):
    h2(doc, "3.10 Escalation buys liver, not brain, once uptake saturates")
    db, dl = _last_step(X)
    para(doc, "The primary model is linear in dose, which cannot hold indefinitely: "
              "receptor-mediated transcytosis saturates. We therefore recomputed the systemic "
              "routes with brain uptake divided by (1 + D/K_m), where D is the administered "
              "dose and K_m a half-saturation dose, and bracketed K_m at 15 and 50 mg because no "
              "human value exists (Section 2.13, Table S10).")

    para(doc, "Under linear uptake a ten-fold escalation from 7 to 70 mg raises delivered brain "
              f"mass ten-fold, from {X.sat('BBB-shuttle IV', 7.0, 'linear', 'brain_mg')} to "
              f"{X.sat('BBB-shuttle IV', 70.0, 'linear', 'brain_mg')} mg, and takes whole-brain "
              f"coverage from {X.sat_pct('BBB-shuttle IV', 7.0, 'linear')} to "
              f"{X.sat_pct('BBB-shuttle IV', 70.0, 'linear')} per cent. With a half-saturation "
              f"dose of 15 mg the same escalation buys "
              f"{X.sat_num('BBB-shuttle IV', 70.0, 'Km15', 'brain_mg') / X.sat_num('BBB-shuttle IV', 7.0, 'Km15', 'brain_mg'):.1f}-fold "
              f"more brain mass, from {X.sat('BBB-shuttle IV', 7.0, 'Km15', 'brain_mg')} to "
              f"{X.sat('BBB-shuttle IV', 70.0, 'Km15', 'brain_mg')} mg, and coverage from "
              f"{X.sat_pct('BBB-shuttle IV', 7.0, 'Km15')} to "
              f"{X.sat_pct('BBB-shuttle IV', 70.0, 'Km15')} per cent, while hepatic load rises "
              f"from {X.sat('BBB-shuttle IV', 7.0, 'Km15', 'liver_mg')} to "
              f"{X.sat('BBB-shuttle IV', 70.0, 'Km15', 'liver_mg')} mg either way. The last step "
              f"of that escalation, from 47 to 70 mg, adds {db:.3f} mg of brain for {dl:.1f} mg "
              "of additional liver.")

    para(doc, "If transcytosis half-saturates anywhere inside "
              "the tolerated dose range, dose is a lever on hepatic exposure and only weakly a "
              "lever on brain exposure, and a programme that responds to insufficient brain "
              "delivery by raising the dose is spending safety for a fraction of the intended "
              "gain. That conclusion does not depend on the exact value of K_m: it holds for "
              "both brackets, and it holds more strongly for the lower one.")

    V4 = _v4()
    r1 = V4["marginal"]["route_reduction"]
    para(doc, "The sweep can be compressed into one derivative, and doing so makes the cost of "
              "escalation explicit. With brain uptake saturating as f_eff = f_brain/(1 + D/K_m) "
              "and hepatic exposure remaining linear, the brain mass bought per additional "
              "milligram of hepatic load is")
    para(doc, "dM_brain / dM_liver = (f_brain/f_liver) \u00b7 (1 + D/K_m)\u207b\u00b2,",
         align="center", space_after=6)
    para(doc, "so the marginal efficiency of escalation falls with the square of the distance from "
              "half-saturation, not linearly. At D = K_m a further doubling of dose buys a "
              "quarter of the low-dose brain mass per unit liver load; at 2K_m it buys a ninth "
              "(Figure 6A). Applied to the brackets, the multiplier at 70 mg is "
              f"{r1['Km_15']['at_70mg']:.3f} for K_m = 15 mg and {r1['Km_50']['at_70mg']:.3f} "
              "for K_m = 50 mg, so between "
              f"{100 * (1 - r1['Km_50']['at_70mg']):.0f} and "
              f"{100 * (1 - r1['Km_15']['at_70mg']):.0f} per cent of each further milligram of "
              "liver burden buys no additional brain exposure. The exponent is the part worth "
              "remembering: a linear model understates the penalty at high dose by the factor "
              "(1 + D/K_m)\u00b2, which is a factor of 33 at the top of this range when "
              "K_m = 15 mg.")


def _required_uptake(doc, X):
    h2(doc, "3.11 How far each prior would have to move")
    para(doc, "Inverting the same arithmetic gives the uptake fraction that would be needed for "
              "a given coverage, which is the number a programme would have to demonstrate "
              "(Table S9). For half of the target cells to exceed 10\u2074 copies per cell, "
              f"standard IV would need {X.fb('Standard IV')} of the dose in parenchyma, "
              f"{X.fb_fold('Standard IV')} times its prior median; BBB-shuttle needs "
              f"{X.fb('BBB-shuttle IV')} ({X.fb_fold('BBB-shuttle IV')} times its median); "
              f"FUS-BBB {X.fb('FUS-BBB + IV')} ({X.fb_fold('FUS-BBB + IV')} times); ICV/IT "
              f"{X.fb('ICV/IT')} ({X.fb_fold('ICV/IT')} times). Intranasal would need "
              f"{X.fb('Intranasal')}, which is {X.fb_fold('Intranasal')} times its prior median.")

    para(doc, f"For ninety per cent coverage the requirements move out of reach for two routes "
              f"and into arithmetic impossibility for a third: standard IV would need "
              f"{X.fb('Standard IV', 90)}, BBB-shuttle {X.fb('BBB-shuttle IV', 90)}, FUS-BBB "
              f"{X.fb('FUS-BBB + IV', 90)}, ICV/IT {X.fb('ICV/IT', 90)} and intranasal "
              f"{X.fb('Intranasal', 90)} of the dose. A requirement of 100 per cent "
              "is not a matter of degree: it asks that the whole administered dose reach "
              "parenchyma and nothing be lost to the nasal cavity, the mucosa, swallowing or "
              "the systemic circulation. No formulation can satisfy it, and no rodent result can "
              "rescue it, which is why the intranasal conclusion in this paper does not depend "
              "on any of its priors.")


def results_discrete(doc, N, X):
    import math

    routes = ("Standard IV", "BBB-shuttle IV", "Intranasal", "FUS-BBB + IV", "ICV/IT")
    lam = {r: N.s("human_wb_mg", r)["median_Mmax"] for r in routes}
    mean = {r: N.s("human_wb_mg", r)["median_Pmax"] for r in routes}
    hit = {r: 1.0 - math.exp(-lam[r]) for r in routes}
    per_hit = {r: mean[r] / hit[r] for r in routes}

    h2(doc, "3.12 Which cells receive anything at all")
    para(doc, "Every number so far is a mean over target cells, and a mean is the wrong summary "
              "once the mean itself approaches one molecule. If mRNA arrival is Poisson with mean "
              "\u03bb molecules per cell at peak, the fraction of cells that receive at least one "
              "is 1 \u2212 e^(\u2212\u03bb), and the per-cell protein distribution is a mixture with "
              "a spike at zero. Taking \u03bb from the peak mRNA medians of Table 2 (Table S13): "
              "standard IV has "
              f"\u03bb = {lam['Standard IV']:.2f}, so {100 * hit['Standard IV']:.0f} per cent of "
              f"microglia receive at least one molecule and the mean among those hit cells is "
              f"{per_hit['Standard IV']:.0f} copies of protein rather than {mean['Standard IV']:.0f}; "
              f"intranasal has \u03bb = {lam['Intranasal']:.2f}, so only "
              f"{100 * hit['Intranasal']:.0f} per cent are hit and the mean among them is "
              f"{per_hit['Intranasal']:.0f} copies. The three high-uptake routes have "
              f"\u03bb \u2265 {min(lam['BBB-shuttle IV'], lam['FUS-BBB + IV'], lam['ICV/IT']):.0f}, "
              "where 1 \u2212 e^(\u2212\u03bb) differs from one by less than a part in 10\u2078, so "
              "for them the continuous treatment is exact for every practical purpose. The "
              "compound-Poisson picture is not a convenience: single-cell multiomic readouts of "
              "LNP-treated populations show that transfection efficiency varies across cells of "
              "one culture, and that which cells are hit depends on cell state as much as on "
              "particle dose [43]. A model that reports only the population mean therefore "
              "averages away the quantity that a single-cell assay measures.")

    para(doc, "Two consequences are worth stating. The ranking does not move: adding a spike at "
              "zero scales each route's expressing fraction by its own hit fraction, and the two "
              f"routes where that fraction matters are already last. But the intranasal result is "
              f"weaker than its mean suggests \u2014 roughly {100 * (1 - hit['Intranasal']):.0f} per "
              "cent of target cells receive no mRNA at all at the median dose, an independent "
              "reason a diffuse cortical indication is out of reach for that route \u2014 while the "
              "standard IV number shows why the mean is misleading in the other direction: a report "
              f"quoting {mean['Standard IV']:.0f} copies per cell is describing "
              f"{100 * hit['Standard IV']:.0f} per cent of cells near {per_hit['Standard IV']:.0f} "
              "and the rest at nothing. Means are the right currency for a ranking and the wrong "
              "currency for a potency claim, and the difference between the two is a single "
              "exponential.")

    V4 = _v4()
    cov = V4["coverage"]
    G = cov["G_median"]
    t4 = cov["theta_10000"]

    para(doc, "The same arithmetic answers a harder question than whether a cell received "
              "anything: how many cells clear a threshold. Each mRNA molecule yields G copies of "
              "protein at peak, where G is set by the intracellular half-lives and the "
              f"translation rate and not by delivery; at the median parameters G = {G:.0f} and it "
              "varies by less than two per cent across the five routes. A cell therefore clears "
              "\u03b8 copies when it receives at least k = \u03b8/G molecules, and the fraction "
              "that does is")
    para(doc, "F(\u03b8) = Pr[Poisson(\u03bb) \u2265 \u03b8/G],", align="center", space_after=6)
    para(doc, "which reduces to 1 \u2212 e^(\u2212\u03bb) as \u03b8 \u2192 0 and is the closed "
              "form behind Table S13. At the median parameter vector it gives "              f"{100 * t4['BBB-shuttle IV']['f']:.1f} per cent of microglia above 10\u2074 for "
              f"BBB-shuttle, {100 * t4['ICV/IT']['f']:.1f} per cent for ICV/IT, and no "
              "appreciable fraction for standard IV or intranasal (Table S14, Figure 6B). Those "
              "are not the "
              "numbers in Table 2, and the difference is informative: averaging over the priors "
              "gives 52.9 per cent for the shuttle route, because the average admits draws with "
              "smaller \u03bb and smaller G, and the gap between 68.5 and 52.9 is the price of "
              "not knowing where in the prior a formulation sits.")

    para(doc, "The formula also settles a question that mean-based reasoning cannot answer, "
              "namely whether to spend effort on delivery or on potency. Raising the arrival rate "
              "to the point where every cell clears the threshold requires a factor k/\u03bb; "
              "raising the protein yield per molecule until a single molecule suffices requires a "
              "factor k, independent of the route and of the mean. The second is smaller exactly "
              "when \u03bb < 1, so one molecule per cell is the break-even, and the two levers "
              "cost the same multiple there whatever the threshold. At 10\u2074 the requirement "
              f"is k \u2248 {t4['Standard IV']['k']} molecules, so standard IV would need a "
              f"{t4['Standard IV']['fold_delivery_needed']:.1f}-fold increase in delivery or a "
              f"{t4['Standard IV']['fold_potency_needed']:.1f}-fold increase in yield, and "
              f"intranasal a {t4['Intranasal']['fold_delivery_needed']:.0f}-fold or a "
              f"{t4['Intranasal']['fold_potency_needed']:.1f}-fold one, while BBB-shuttle and "
              f"FUS-BBB are already past break-even at "
              f"{t4['BBB-shuttle IV']['fold_delivery_needed']:.2f} and "
              f"{t4['FUS-BBB + IV']['fold_delivery_needed']:.2f}. The useful part of that "
              "comparison is what it rules out: for the two failing routes neither lever exists "
              "at the required multiple, since a twenty-three-fold increase in translation rate "
              "is not an engineering option and a seventy-fold increase in brain uptake is not "
              "either. Delivery and potency are not alternative strategies here; both are "
              "unavailable, which is the same verdict Table S9 reaches from the other direction.")


def results_decision(doc, N, X):
    V4 = _v4()
    E = V4["evsi"]
    ex = {e["experiment"].split(",")[0]: e for e in E["experiments"]}

    def pts(frag):
        for k, v in ex.items():
            if frag in k:
                return v["evsi_pts"]
        raise KeyError(frag)

    h2(doc, "3.13 Which measurement would change the decision")
    para(doc, "Every analysis so far describes the spread of outcomes. A programme does not buy a "
              "spread, it buys a decision, and the two questions have different answers. We "
              "therefore wrote the decision down: advance a route if the probability that a "
              "target cell exceeds 10\u2074 copies is at least 0.70, hold otherwise. Under the "
              "priors that decision is close to a coin toss \u2014 the prior mean cell coverage "
              f"is {E['prior_prob_mean']:.2f}, below the 0.70 advance threshold, so the prior "
              f"decision is to hold and is wrong {100 * (1 - E['value_prior']):.0f} per cent of "
              "the time \u2014 which is what makes the next measurement worth something.")

    para(doc, "For each candidate experiment we simulated the measurement it would produce, given "
              "an assay precision and a sample size, updated the prior by importance weighting "
              "over the 20,000-draw sample, re-applied the decision rule, and "
              f"counted how often the decision was right (Section 2.14, Table S15). The currency "
              "is the number of wrong Go/No-Go calls prevented. Perfect information about every "
              f"parameter would prevent {E['evppi_pts']:.1f} points of error, which is the whole "
              "of it; no single measurement comes close to that, and the gap is the answer "
              "to the question of how much any one study can settle.")

    para(doc, "The ranking is not the one the variance decomposition suggests. Counting the "
              "arrival distribution directly, by single-cell mRNA counting in three animals, "
              f"prevents {pts('single-cell'):.1f} points of error; a cell-free translation assay "
              f"{pts('cell-free'):.1f}; a six-animal biodistribution study of brain uptake "
              f"{pts('biodistribution'):.1f}; and an in vitro escape assay "
              f"{pts('escape'):.1f}. The order follows what the decision depends on rather than "
              "what carries variance. Escape efficiency holds roughly a tenth of the variance in "
              "Table 4 and is nearly worthless to measure, because its uncertainty is absorbed by "
              "the other factors in the product and its prior is already narrow; the arrival "
              "distribution, which is the product of uptake, cell share and escape, is what the "
              "decision actually turns on and what a single-cell count measures directly "
              "(Figure 6C).")

    para(doc, "Two caveats belong in the same paragraph as the result. The value of a measurement "
              "depends on the decision rule and on the prior: a programme that advances at 0.5 "
              "rather than 0.7 would buy less information with the same study, and a programme "
              "starting from a tighter prior would buy less again. And the calculation assumes "
              "the measurement is unbiased, which for a biodistribution study at these doses is a "
              "strong assumption. What survives both caveats is the ordering: measuring the "
              "composite that the decision depends on beats measuring any one of its factors, and "
              "that ordering is a property of the arithmetic, not of the assay.")


def discussion_insert(doc, N, X):
    para(doc, "The studies this model rests on differ in how they report "
              "brain delivery, because the differences are not cosmetic. One reports whole-organ "
              "delivery as a percentage of the injected dose, 0.135 per cent for a lipidoid "
              "formulation dosed at 5 mg/kg, and in the same experiment a tissue concentration "
              "of 300 ng per gram [8]. Those two are consistent only after dividing by a 0.45 g "
              "brain, and only the first can be compared across species. A second reports organ "
              "distribution as a percentage of total fluorescence and resolves the brain at 15.3 per "
              "cent of recovered fluorescence, a figure dominated by the vascular pool in a "
              "0.45 g organ that receives roughly a sixth of cardiac output; efficacy is "
              "reported as the fraction of neurons positive, 4.6 per cent "
              "of neurons [9]. A third reports a fold change in transgene mRNA against untreated "
              "animals [16]. None of the three can be converted into another without an assumed "
              "tissue mass, and with a mouse-to-human mass ratio of 3,111 that assumption is "
              "decisive rather than incidental. This is not a criticism of the individual "
              "papers, which answer the questions they were designed to answer. It is a statement "
              "that a field comparing routes needs one axis, and that the axis is mass per cell. "
              "A systematic audit of reporting practice across the literature would be a study of "
              "its own; these three are simply the studies that set the priors in Table 1, and "
              "they disagree in units before they disagree in conclusions.")

    para(doc, "The value of a model like this one lies in being wrong in public. Three of its "
              "claims are load-bearing, and each corresponds to a measurement that could "
              "overturn it. First, if the therapeutic threshold for the protein of interest is "
              f"10\u2075 copies per cell rather than 10\u2074, then BBB-shuttle delivery falls to "
              f"{X.p('BBB-shuttle IV', 1e5)} per cent of draws while FUS-BBB holds "
              f"{X.p('FUS-BBB + IV', 1e5)} per cent, and any conclusion that a systemically "
              "dosed shuttle is sufficient at tolerable exposure fails. Second, if intranasal "
              "delivery is claimed to be adequate, the claimant has to explain how "
              f"{X.fb('Intranasal', 90)} of a nasal dose enters parenchyma; that is arithmetic, "
              "not modelling. Third, if transcytosis half-saturates below the tolerated dose, "
              "then dose escalation is self-defeating in the sense quantified in Section 3.10, "
              "and a programme's dose-response data will show it as a sublinear rise in brain "
              "exposure against liver exposure. Each of these is decidable with one experiment, "
              "which is the standard a feasibility model should be held to.")

    name, pct = X.voi_max("Standard IV")
    para(doc, "The sensitivity table also functions as a measurement plan, and its message is "
              "less encouraging than a single dominant parameter would be. No single input "
              f"removes more than {pct} per cent of the spread in log\u2081\u2080 peak expression "
              f"for standard IV; the largest contributors are the {name} and the translation "
              "rate, and the two are measured by entirely different means, one by quantitative "
              "biodistribution and the other by cell-free translation or ribosome profiling. A "
              "programme therefore needs both before it can say whether a route works, and a "
              "study that reports only one of them has resolved at most a fifth of the question "
              "(Table S11).")


def table5(doc, N, X):
    rows = []
    for thr in (1e2, 3e2, 1e3, 3e3, 1e4, 3e4, 1e5, 1e6):
        rows.append([thr_label(thr)] + [X.p(r, thr) for r in
                                        ("Standard IV", "BBB-shuttle IV", "Intranasal",
                                         "FUS-BBB + IV", "ICV/IT")])
    table(doc,
          "**Table 5.** Probability that the population-mean peak exceeds a threshold, across "
          "four decades of threshold (human whole brain, microglia as target).",
          ["Threshold, copies/cell", "Standard IV", "BBB-shuttle IV", "Intranasal",
           "FUS-BBB + IV", "ICV/IT"],
          rows, [4.2, 2.6, 2.9, 2.4, 2.6, 2.2], page_break=True,
          note="Entries are the percentage of 100,000 Monte Carlo draws above the threshold, "
               "using the same draws as Table 2, so the 10\u2074 row reproduces it. The ordering "
               f"of the five routes is the same at every threshold between {X.stable_band()} copies "
               "per cell; below that the probability saturates near 100 per cent and above "
               "3 \u00d7 10\u2074 the ordering between BBB-shuttle and ICV/IT reverses because "
               "the surviving draws are set by the upper tail of the uptake prior rather than by "
               "dose.")


def supp_addon(doc, N, X):
    _s9 = h2(doc, "S9  Parenchymal uptake required for a given coverage")
    _s9.paragraph_format.page_break_before = True
    rows = []
    for r in ("Standard IV", "BBB-shuttle IV", "Intranasal", "FUS-BBB + IV", "ICV/IT"):
        rows.append([r, X.fb_prior(r), X.fb(r, 50), "×" + X.fb_fold(r, 50),
                     X.fb(r, 90), "×" + X.fb_fold(r, 90)])
    table(doc,
          "**Table S9.** Parenchymal uptake (%ID) needed for half or ninety per cent of target "
          "cells to exceed 10\u2074 copies per cell, at each route's median dose.",
          ["Route", "Prior median", "f_brain for 50%", "Fold of prior",
           "f_brain for 90%", "Fold of prior"],
          rows, [3.6, 2.4, 3.0, 2.4, 3.0, 2.4],
          note="Computed by inverting the linear relation between peak expression and f_brain "
               "draw by draw, then taking the median and the tenth percentile of the implied "
               "uptake. A requirement above 100 %ID cannot be met by any formulation.")

    h2(doc, "S10  Saturating uptake")
    rows = []
    for dose in (7.0, 20.0, 35.0, 47.0, 70.0):
        rows.append([f"{dose:g}",
                     X.sat("BBB-shuttle IV", dose, "linear", "brain_mg"),
                     X.sat("BBB-shuttle IV", dose, "Km15", "brain_mg"),
                     X.sat("BBB-shuttle IV", dose, "Km50", "brain_mg"),
                     X.sat_pct("BBB-shuttle IV", dose, "linear"),
                     X.sat_pct("BBB-shuttle IV", dose, "Km15"),
                     X.sat("BBB-shuttle IV", dose, "Km15", "liver_mg")])
    table(doc,
          "**Table S10.** Effect of saturable transcytosis on BBB-shuttle delivery at fixed "
          "doses (human whole brain, microglia).",
          ["Dose, mg", "Brain mass, mg (linear)", "Brain mass, mg (K_m 15 mg)",
           "Brain mass, mg (K_m 50 mg)", "P \u2265 10\u2074, % (linear)",
           "P \u2265 10\u2074, % (K_m 15 mg)", "Liver load, mg"],
          rows, [1.9, 3.0, 3.0, 3.0, 2.6, 2.6, 2.2],
          note="Uptake was multiplied by 1/(1 + D/K_m) at each dose; all other priors were drawn "
               "as in the primary analysis with 20,000 draws per cell. Liver load is unchanged "
               "by the variant, which is the point: the ratio of brain to liver delivery falls "
               "as dose rises.")

    h2(doc, "S11  Value of information and the concentration equivalent of a copy number")
    rows = []
    for r in ("Standard IV", "BBB-shuttle IV", "ICV/IT"):
        for inp in ("dose", "f_brain", "k_trans"):
            rows.append([r, inp.replace("_", " "), X.voi(r, inp) + " %"])
    table(doc,
          "**Table S11.** Share of the spread in log\u2081\u2080 peak expression removed if one "
          "input were measured exactly.",
          ["Route", "Input", "SD removed"],
          rows, [4.4, 5.0, 3.4],
          note="Calculated as 1 \u2212 \u221a(1 \u2212 S\u2081) from the analytic indices in "
               "Table 4, so it inherits their assumption of independent log-uniform priors. No "
               "single input removes more than a fifth of the spread, which is the quantitative "
               "form of the statement that this problem needs several measurements and not one.")

    h2(doc, "S12  Copy number as a concentration")
    rows = []
    for thr in (1e3, 1e4, 1e5):
        rows.append([thr_label(thr)] +
                    [f"{X.conc(thr, v):.1f}" for v in (1, 2, 4)])
    table(doc,
          "**Table S12.** Copy number converted to molar concentration for three assumed target-"
          "cell volumes.",
          ["Copies per cell", "1 pL", "2 pL", "4 pL"],
          rows, [4.4, 3.0, 3.0, 3.0],
          note="Concentration in nM, calculated as copies per cell divided by cell volume and "
               "Avogadro's number. The conversion is arithmetic; the cell volume is an "
               "assumption, and for a cell of 1\u20134 pL the therapeutic band of 10\u00b3 to "
               "10\u2074 copies per cell corresponds to roughly 0.4 to 17 nM.")

    import math
    h2(doc, "S13  Discrete arrival of mRNA molecules")
    rows = []
    for r in ("Standard IV", "BBB-shuttle IV", "Intranasal", "FUS-BBB + IV", "ICV/IT"):
        lam = N.s("human_wb_mg", r)["median_Mmax"]
        hit = 1.0 - math.exp(-lam)
        rows.append([r, f"{lam:.2f}", f"{100 * hit:.0f}",
                     f"{N.s('human_wb_mg', r)['median_Pmax'] / hit:,.0f}"])
    table(doc,
          "**Table S13.** Discrete mRNA arrival: fraction of target cells that receive at least "
          "one molecule, and the protein mean among those cells.",
          ["Route", "Peak mRNA per cell (\u03bb)", "Cells hit, %",
           "Protein per hit cell, copies"],
          rows, [4.0, 4.4, 3.0, 4.4], page_break=True,
          note="\u03bb is the median peak mRNA copy number per target cell from Table 2, and the hit "
               "fraction is 1 \u2212 e^(\u2212\u03bb) under a Poisson arrival model. The last column "
               "divides the whole-population mean by the hit fraction, so it is a mean among "
               "transduced cells and not a median; a median would be lower wherever \u03bb is close "
               "to one.")

    V4 = _v4()
    h2(doc, "S14  Threshold coverage and the cheaper lever")
    t4 = V4["coverage"]["theta_10000"]

    def pct(v):
        p = 100 * v
        if p < 0.001:
            return "<0.001"
        if p > 99.99:
            return ">99.99"
        return f"{p:.2f}" if p < 1 else f"{p:.1f}"

    rows = []
    for r in ("Standard IV", "BBB-shuttle IV", "Intranasal", "FUS-BBB + IV", "ICV/IT"):
        d = t4[r]
        rows.append([r, f"{d['lam']:.2f}", f"{d['k']:.0f}", pct(d["f"]),
                     f"{d['fold_delivery_needed']:.2f}",
                     f"{d['fold_potency_needed']:.1f}"])
    table(doc,
          "**Table S14.** Closed-form threshold coverage and the multiples of delivery or of "
          "protein yield needed to reach complete coverage.",
          ["Route", "\u03bb, mRNA per cell", "k = \u03b8/G",
           "Cells \u2265 10\u2074, %", "Fold delivery needed", "Fold yield needed"],
          rows, [4.0, 3.2, 2.2, 3.2, 3.6, 3.2],
          note="Coverage is Pr[Poisson(\u03bb) \u2265 k] evaluated at the median parameter vector, "
               "with k = ceil(\u03b8/G) and G the peak protein per peak mRNA for that route "
               f"({V4['coverage']['G_median']:.0f} copies at the median). Fold delivery is k/\u03bb; "
               "fold yield is G_\u03b8/G = k, since one molecule per cell suffices when the yield is "
               "raised by that factor. Delivery is the cheaper lever when \u03bb > 1 and yield is "
               "cheaper when \u03bb < 1; the two are equal at \u03bb = 1. Values below 1 mean the "
               "route already clears the threshold with the median parameter set.")

    h2(doc, "S15  Value of each candidate measurement")
    NAMES = {        "biodistribution": ("Biodistribution of brain uptake", "brain uptake fraction "
                            "(n = 6, CV 30%)"),
        "escape assay": ("Endosomal escape assay", "escape efficiency (n = 3, CV 25%)"),
        "cell-free translation": ("Cell-free translation assay", "translation rate "
                                  "(n = 3, CV 20%)"),
        "single-cell mRNA counts": ("Single-cell mRNA counting", "mRNA per cell, \u03bb "
                                    "(n = 3, CV 25%)"),
    }
    rows = []
    for e in V4["evsi"]["experiments"]:
        short = e["experiment"].split(",")[0]
        name, design = NAMES[short]
        rows.append([name, design,
                     f"{100 * (e['value'] - V4['evsi']['value_prior']):.1f}"])
    table(doc,
          "**Table S15.** Expected value of sample information for four candidate measurements, "
          "against the rule \u201cadvance if P(peak \u2265 10\u2074) \u2265 0.70\u201d.",
          ["Measurement", "Design", "Wrong decisions prevented, points"],
          rows, [5.4, 5.4, 4.2],
          note="Points are percentage points of decision accuracy relative to the prior, under "
               f"which mean cell coverage is {100 * V4['evsi']['prior_prob_mean']:.0f} per cent "
               f"(below the 70 per cent advance threshold, so the prior decision is to hold and is "
               f"correct {100 * V4['evsi']['value_prior']:.0f} per cent of the time). Perfect "
               f"information on all parameters would prevent {V4['evsi']['evppi_pts']:.1f} points. "
               "Values are mean-plug-in approximations formed by importance weighting; they are "
               "not exact expected values of sample information.")

