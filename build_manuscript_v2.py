"""Assemble the v2 manuscript DOCX (two passes: the second injects real word counts).

Every numeral comes from results_v2/summary.json through ms_numbers.Nums, so the
text cannot drift from the model output.
"""
from __future__ import annotations

import os
import re

from docx import Document

from docx_helpers_v2 import new_document
from ms_numbers import Nums
import ms_part1
import ms_part2

ROOT = os.path.dirname(os.path.abspath(__file__))
SUB = os.path.join(ROOT, os.environ.get("MS_SUB", "Submission_AAPS_Journal"))
EQDIR = os.path.join(ROOT, "equations_v2")
OUT = os.path.join(SUB, f"01_Manuscript_CNS_mRNA_LNP_{os.environ.get('MS_TAG', 'v2')}.docx")


def build(N, path):
    doc = new_document()
    doc._eqdir = EQDIR
    ms_part1.front_matter(doc, N)
    ms_part1.introduction(doc, N)
    ms_part1.methods(doc, N)
    ms_part2.results(doc, N)
    ms_part2.discussion(doc, N)
    ms_part2.conclusion(doc, N)
    ms_part2.tables(doc, N)
    ms_part2.figure_legends(doc, N)
    ms_part2.back_matter(doc, N)
    ms_part2.references(doc, N)
    doc.save(path)


def word_counts(path):
    doc = Document(path)
    paras = [p.text.strip() for p in doc.paragraphs]
    def idx(txt):
        for i, t in enumerate(paras):
            if t == txt:
                return i
        return None
    i_abs, i_sig = idx("Abstract"), idx("Significance statement")
    i_intro, i_tab = idx("1 Introduction"), idx("Tables")
    if i_sig is None:
        i_sig = i_intro
    n_abs = sum(len(p.split()) for p in paras[i_abs + 1:i_sig])
    n_main = sum(len(p.split()) for p in paras[i_intro + 1:i_tab])
    return n_abs, n_main


def main():
    N = Nums()
    build(N, OUT)
    n_abs, n_main = word_counts(OUT)
    ms_part1.STATS.update(abstract=n_abs, main=n_main)
    build(N, OUT)
    print(f"written {OUT}  abstract={n_abs} words, main={n_main} words")


if __name__ == "__main__":
    main()
