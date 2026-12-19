"""Build the v2 cover letter DOCX."""
from __future__ import annotations

import os

from docx.shared import Pt

from docx_helpers_v2 import new_document, para
from ms_numbers import Nums

ROOT = os.path.dirname(os.path.abspath(__file__))
SUB = os.path.join(ROOT, os.environ.get("MS_SUB", "Submission_AAPS_Journal"))
OUT = os.path.join(SUB, f"02_Cover_Letter_{os.environ.get('MS_TAG', 'v2')}.docx")


def build():
    N = Nums()
    doc = new_document(line_spacing=1.06)
    doc._eqdir = os.path.join(ROOT, "equations_v2")

    for line in [
        "Benjamin Goodluck Otuya",
        "Laboratory of Computational and Systems Physiology, Dalian University of Technology, China",
        "ORCID 0009-0005-9583-6728",
        "otuyabenjamin2000@gmail.com",
    ]:
        para(doc, line, align="left", space_after=1)

    para(doc, "19 December 2026", align="left", space_after=9)
    para(doc, "The Editors\nJournal of Pharmacokinetics and Pharmacodynamics",
         align="left", space_after=9)

    para(doc, "Dear Editors,", align="left", space_after=10)

    para(doc, "I am submitting the enclosed manuscript, \u201cMass per cell, not geometry, "
              "governs brain exposure to mRNA-LNP therapeutics: a single-convention mass-balance "
              "model across five delivery routes in mouse and human\u201d, for consideration as "
              "an original research article. It is a modelling and simulation study with no "
              "experimental data, and it is intended for readers who have to decide whether a "
              "CNS mRNA programme is dose-feasible before committing to it.")

    para(doc, "The paper makes one methodological argument and follows it through. Comparisons "
              "of CNS delivery routes routinely mix two different quantities \u2014 the mass of "
              "mRNA that reaches the brain, and the concentration of that mass inside the volume "
              "a route actually accesses. When the same geometric factor is used once as a "
              "dilution and once as a concentration, local exposure is inflated by the square of "
              "that factor, and because the factor is route-specific the error reorders the "
              "routes. Under a single mass-conserving convention, whole-brain per-cell exposure "
              "turns out to depend only on delivered mass per cell, with anatomy entering exactly "
              "once, as 1/\u03c6. Three consequences are developed quantitatively: the "
              "mouse-to-human difference for systemic routes is about eleven-fold rather than "
              "the three-thousand-fold a brain-mass scaling implies; hepatic cost per unit brain "
              "delivery separates the routes by three orders of magnitude; and the variance "
              "decomposition usually offered in support of one route over another is dominated by "
              "prior width and does not survive narrowed priors.")

    para(doc, "Four additions are new relative to the earlier draft and answer the obvious "
              "objections. Because every probability is conditional on a copy-number threshold, "
              "the whole calculation is repeated across four decades of threshold: the ordering "
              "of the routes is unchanged between 300 and 30,000 copies per cell, and the paper "
              "says where and why it changes outside that window. Because saturating transcytosis "
              "would make escalation self-defeating, the model is also re-run with a "
              "half-saturation dose bracketed at 15 and 50 mg, and the loss of brain delivery per "
              "milligram is reported against the unchanged hepatic cost. Inverting the same "
              "arithmetic then gives the uptake each route would need to demonstrate, which turns "
              "the comparison into a list of measurements rather than a verdict.")
    para(doc, "The fourth addition is the one I would most like the reviewers to test. Because "
              "mRNA arrival is discrete, the fraction of target cells above a copy-number "
              "threshold follows a closed form, Pr[Poisson(\u03bb) \u2265 \u03b8/G], which shows "
              "that delivery and protein yield are interchangeable levers only at one molecule "
              "per cell; at 10,000 copies per cell the requirement is about 23 molecules, which "
              "makes the choice of lever explicit rather than rhetorical. The same section prices "
              "the experiments that would settle the comparison, using expected value of sample "
              "information against a stated go/no-go rule. Single-cell mRNA counting prevents "
              "27 points of wrong decisions, a translation assay 12, a biodistribution study 10, "
              "and an endosomal escape assay 1. That ranking will not please everyone, which is "
              "the point of publishing it: it is a testable claim about what to measure next, and "
              "the code that produces it is included.")

    para(doc, "I believe the work fits the journal's readership because the model is deliberately "
              "small, fully specified, and reported with its priors. Every number is written "
              "programmatically from the results file, the full reproduction package is publicly "
              "available at github.com/Benjaminotuya1/cns-mrna-lnp-feasibility-bounds, and the "
              "earlier, incorrect version of the calculation is retained and audited in the supplement "
              "rather than quietly deleted, so reviewers can check the arithmetic line by line. "
              "The submission comprises the manuscript (abstract 247 words; six figures, five "
              "tables), the online supplement with fifteen supplementary tables (S1\u2013S15), a "
              "title page, and a graphical abstract.")

    para(doc, "The manuscript is original, has not been published previously and is not under "
              "consideration elsewhere. I am the sole author and have no competing interests to "
              "declare. No funding supported the work. AI-assisted tools were used for code "
              "drafting and language editing; I verified every equation, parameter, numerical "
              "output and reference and take full responsibility for the content. I would be glad "
              "to suggest reviewers with expertise in PBPK modelling, LNP pharmacokinetics and "
              "CNS drug delivery if that would be helpful.")

    para(doc, "Thank you for considering the submission.", space_after=9)
    para(doc, "Yours sincerely,", align="left", space_after=18)
    para(doc, "Benjamin Goodluck Otuya", align="left", space_after=1)

    doc.save(OUT)
    print("written", OUT)


if __name__ == "__main__":
    build()
