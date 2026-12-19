"""Build the separate front-matter Word files: title page, abstract, highlights,
graphical abstract."""
from __future__ import annotations

import os

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.abspath(__file__))
SUB = os.path.join(ROOT, "Submission_JPKPD")
MS = os.path.join(SUB, "01_Manuscript_CNS_mRNA_LNP_v3.docx")

TITLE = ("Mass per cell, not geometry, governs brain exposure to mRNA-LNP therapeutics: "
         "a single-convention mass-balance model across five delivery routes in mouse and human")
AFFIL = ("Laboratory of Computational and Systems Physiology (visiting research scholar), "
         "School of Bioengineering, Dalian University of Technology, Dalian, China")
KEYWORDS = ("lipid nanoparticle; mRNA; blood\u2013brain barrier; mass balance; physiologically "
            "based pharmacokinetics; global sensitivity analysis; translational pharmacology")
ORCID = "0009-0005-9583-6728"
EMAIL = "otuyabenjamin2000@gmail.com"


def new_doc():
    d = docx.Document()
    sec = d.sections[0]
    sec.top_margin = Cm(2.4)
    sec.bottom_margin = Cm(2.4)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.5)
    st = d.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(11)
    st.paragraph_format.line_spacing = 1.15
    st.paragraph_format.space_after = Pt(6)
    return d


def head(d, text):
    p = d.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(12)
    r.font.color.rgb = RGBColor(0x11, 0x28, 0x3D)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    return p


def body(d, text, bold=False, size=11, align="justify", after=6, italic=False):
    p = d.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.size = Pt(size)
    p.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
                   "left": WD_ALIGN_PARAGRAPH.LEFT,
                   "center": WD_ALIGN_PARAGRAPH.CENTER}[align]
    p.paragraph_format.space_after = Pt(after)
    return p


# ---------------------------------------------------------------- source text
src = docx.Document(MS)
paras = [p.text.strip() for p in src.paragraphs]
i = next(k for k, t in enumerate(paras) if t == "Abstract")
ABSTRACT = paras[i + 1]
WORDS = len(ABSTRACT.split())
_wc_line = next((t for t in paras if t.startswith("Word count:")), "")
MAIN_WORDS = _wc_line.split("main text ")[1].split(" ")[0] if "main text " in _wc_line else "10,800"

# ---------------------------------------------------------------- title page
d = new_doc()
body(d, TITLE, bold=True, size=15, align="left", after=14)
body(d, "Benjamin Goodluck Otuya\u00b9", size=12, align="left", after=2)
body(d, "\u00b9 " + AFFIL, size=10, align="left", after=2)
body(d, "ORCID: " + ORCID, size=10, align="left", after=2)
body(d, "Correspondence: " + EMAIL, size=10, align="left", after=12)

head(d, "Article information")
for k, v in [
    ("Article type", "Original research (modelling and simulation)"),
    ("Running title", "Mass balance of CNS mRNA-LNP delivery"),
    ("Keywords", KEYWORDS),
    ("Word count", f"abstract {WORDS}; main text {MAIN_WORDS} (excluding tables, figure legends "
                   "and references)"),
    ("Display items", "6 figures, 5 tables in the main text; 15 supplementary tables"),
    ("Target journal", "Journal of Pharmacokinetics and Pharmacodynamics"),
]:
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(f"{k}: ")
    r.bold = True
    p.add_run(v)

head(d, "Declarations")
for k, v in [
    ("Funding", "This research received no specific grant from any funding agency."),
    ("Competing interests", "The author declares no competing interests."),
    ("Ethics approval", "Not applicable: the study uses only published parameter values and "
                        "simulated data."),
    ("Consent to participate", "Not applicable."),
    ("Data and code availability", "All parameter tables, simulation code and figure scripts "
                                   "are publicly available at "
                                   "https://github.com/Benjaminotuya1/cns-mrna-lnp-feasibility-bounds; "
                                   "the model is deterministic given its seeds."),
    ("Author contributions", "B.G.O. conceived the study, built the model, ran the analyses and "
                             "wrote the manuscript."),
    ("Use of artificial intelligence", "AI-assisted tools were used to draft and edit code "
                                       "and language. The author verified every equation, "
                                       "parameter, numerical output and citation, and takes "
                                       "full responsibility for the content."),
]:
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(f"{k}: ")
    r.bold = True
    p.add_run(v)

d.save(os.path.join(SUB, "00a_Title_Page.docx"))

# ---------------------------------------------------------------- abstract
d = new_doc()
body(d, TITLE, bold=True, size=12, align="left", after=10)
head(d, "Abstract")
body(d, ABSTRACT, after=10)
head(d, "Keywords")
body(d, KEYWORDS, after=6)
d.save(os.path.join(SUB, "00b_Abstract.docx"))

# ---------------------------------------------------------------- highlights
HIGHLIGHTS = [
    "One mass convention makes five CNS mRNA-LNP routes directly comparable.",
    "Median human microglial exposure spans 152 to 21,430 copies per cell.",
    "Coverage needs ~23 mRNA molecules/cell; delivery beats yield above \u03bb = 1.",
    "Past half-saturation, extra dose buys liver exposure, not brain exposure.",
    "For go/no-go, single-cell counts beat biodistribution: 27 vs 10 error pts.",
]
for h in HIGHLIGHTS:
    assert len(h) <= 85, (len(h), h)

d = new_doc()
head(d, "Highlights")
for h in HIGHLIGHTS:
    p = d.add_paragraph(style="List Bullet")
    p.add_run(h)
    p.paragraph_format.space_after = Pt(6)
d.save(os.path.join(SUB, "00c_Highlights.docx"))

# ---------------------------------------------------------------- graphical abstract
d = new_doc()
head(d, "Graphical abstract")
p = d.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(os.path.join(ROOT, "figures_v4", "Graphical_Abstract.png"), width=Cm(16))
cap = body(d, "One convention, two outputs. Mass delivered per target cell sets both the protein "
              "copy number and, through a compound-Poisson arrival model, the fraction of cells "
              "that cross a threshold. Bars give median human microglial exposure for the five "
              "routes; labels give the share of cells above 10,000 copies per cell.", size=9,
           align="justify")
cap.runs[0].italic = True
d.save(os.path.join(SUB, "00d_Graphical_Abstract.docx"))

print("abstract words:", WORDS)
for f in ("00a_Title_Page.docx", "00b_Abstract.docx", "00c_Highlights.docx",
          "00d_Graphical_Abstract.docx"):
    print("wrote", f)

