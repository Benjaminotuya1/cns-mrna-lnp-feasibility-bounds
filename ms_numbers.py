"""Number formatting layer: every numeral that appears in the v2 manuscript is
produced here, from results_v2/summary.json.  Nothing is typed by hand.

Convention: integers get thousands separators; probabilities are percentages
with one decimal; fold-changes two significant decimals.
"""
from __future__ import annotations

import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(ROOT, "results_v2")


def _fmt_int(x):
    return f"{x:,.0f}"


def _fmt_num(x):
    if x >= 1000:
        return f"{x:,.0f}"
    if x >= 100:
        return f"{x:.0f}"
    if x >= 10:
        return f"{x:.1f}"
    if x >= 1:
        return f"{x:.2f}"
    if x >= 0.01:
        return f"{x:.3f}"
    return f"{x:.2e}"


def _fmt_pct(x):
    if x == 0:
        return "0"
    if x < 0.01:
        return "<0.01"
    if x < 10:
        return f"{x:.1f}"
    return f"{x:.1f}"


def _fmt_fold(x):
    if x >= 100:
        return f"{x:.0f}"
    if x >= 10:
        return f"{x:.1f}"
    return f"{x:.2f}"

_SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def _sci(x):
    import math
    e = int(math.floor(math.log10(x)))
    m = x / (10 ** e)
    return f"{m:.1f} × 10{str(e).translate(_SUP)}"


def _range(lo, hi):
    if hi >= 100:
        a, b = f"{lo:,.0f}", f"{hi:,.0f}"
    elif hi >= 10 and lo >= 10:
        a, b = f"{lo:,.0f}", f"{hi:,.0f}"
    elif hi >= 10:
        a, b = f"{lo:.1f}", f"{hi:.1f}"
    else:
        a, b = f"{lo:.2f}", f"{hi:.2f}"
    return f"{a}–{b}"


class Nums:
    def __init__(self, path=None):
        with open(path or os.path.join(RESULTS, "summary.json"), encoding="utf-8") as fh:
            self.d = json.load(fh)
        self.routes = ["Standard IV", "BBB-shuttle IV", "Intranasal", "FUS-BBB + IV", "ICV/IT"]
        self.short = {"Standard IV": "Std IV", "BBB-shuttle IV": "BBB-shuttle",
                      "Intranasal": "Intranasal", "FUS-BBB + IV": "FUS-BBB",
                      "ICV/IT": "ICV/IT"}

    # -- accessors ---------------------------------------------------------
    def s(self, scen, route):
        return self.d["scenarios"][f"{scen}::{route}"]

    def human(self, route):
        return self.s("human_wb_mg", route)

    def mouse(self, route):
        return self.s("mouse_wb", route)

    def focal_h(self, route):
        return self.s("human_focal", route)

    def neurons(self, route):
        return self.s("human_wb_ne", route)

    def cliff(self, route):
        return self.d["cliff"][route]["fold"]

    # -- formatted cells ---------------------------------------------------
    def med(self, route, scen="human_wb_mg"):
        return _fmt_num(self.s(scen, route)["median_Pmax"])

    def iqr(self, route, scen="human_wb_mg"):
        r = self.s(scen, route)
        return f"{_fmt_num(r['q25'])}–{_fmt_num(r['q75'])}"

    def p4(self, route, scen="human_wb_mg"):
        return _fmt_pct(self.s(scen, route)["p_ge_1e4"])

    def p3(self, route, scen="human_wb_mg"):
        return _fmt_pct(self.s(scen, route)["p_ge_1e3"])

    def gap(self, route, scen="human_wb_mg"):
        return _fmt_fold(self.s(scen, route)["gap_to_1e4"])

    def lber(self, route):
        r = self.human(route)
        v = r["lber_median"]
        return f"{v:.2f}" if v < 10 else _fmt_int(v)

    def lber_iqr(self, route):
        r = self.human(route)
        return _range(r["lber_iqr"][0], r["lber_iqr"][1])

    def req_dose(self, route):
        return _fmt_num(self.human(route)["req_dose_mg"])

    def hep(self, route):
        return _fmt_num(self.human(route)["hepatic_load_mg"])

    def mtd(self, route):
        v = self.human(route)["mtd_ratio"]
        if v >= 0.1:
            return _fmt_fold(v)
        if v >= 0.01:
            return f"{v:.3f}"
        return f"{v:.4f}"

    def fold(self, route):
        return _fmt_fold(self.cliff(route))

    def dur(self, route, th):
        return _fmt_int(self.human(route)[f"median_dur_{th}"])

    def het(self, scen, route, th, sigma="1.0"):
        return _fmt_pct(self.d["heterogeneity"][f"{scen}::{route}"][f"pct_{th}_sigma{sigma}"])

    def iso(self, which):
        lo, hi = self.d["iso_contour_product"][which]
        return _sci(lo), _sci(hi)

    def rep(self, route, regimen, key):
        return self.d["repeat_dosing"][route][regimen][key]

    def rep_trough(self, route, regimen):
        return _fmt_int(self.rep(route, regimen, "trough_median"))

    def rep_frac(self, route, regimen, th="1e4"):
        return _fmt_pct(self.rep(route, regimen, f"median_frac_time_{th}"))

    def cons(self, key):
        return _fmt_fold(self.d["consistency_fold_effects"][key])

    def icv_alt(self, which, key="median_Pmax"):
        v = self.d["icv_retention_sensitivity"][which]["whole"][key]
        return _fmt_num(v)

    def sens(self, route, inp, which="wide"):
        return self.d["sensitivity"][route][which][inp]["S1"]

    def st(self, route, inp):
        return _fmt_fold(self.d["sensitivity"][route]["saltelli_ST"][inp])

    def s1(self, route, inp):
        return _fmt_fold(self.d["sensitivity"][route]["wide"][inp]["S1"])

    def s1_narrow(self, route, inp):
        return _fmt_fold(self.d["sensitivity"][route]["narrow"][inp]["S1"])

    def elast(self, lever, key):
        return _fmt_fold(self.d["elasticity"][lever][key])

    def width(self, route, inp):
        return f"{self.d['sensitivity'][route]['wide'][inp]['log10_width']:.2f}"

    def var(self, route, which="wide"):
        return f"{self.d['sensitivity'][route][which]['var_log10_Pmax']:.3f}"


# ---------------------------------------------------------------------------
_EXTRA = os.path.join(ROOT, "results_v3", "extra.json")

_SUPS = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def thr_label(thr):
    """10^3 -> 10³, 3e4 -> 3 × 10⁴."""
    import math
    e = int(round(math.log10(thr)))
    m = thr / (10 ** e)
    sup = str(e).translate(_SUPS)
    if abs(m - 1.0) < 1e-9:
        return f"10{sup}"
    return f"{m:g} × 10{sup}"


def _fmt_pct_val(v):
    if v <= 0:
        return "0"
    if v < 0.01:
        return "<0.01"
    if v < 1:
        return f"{v:.2f}"
    return f"{v:.1f}"


def _fmt_id(v):
    """A fraction of injected dose, as a percentage."""
    pct = 100.0 * v
    if pct >= 10:
        return f"{pct:.0f}%"
    if pct >= 1:
        return f"{pct:.1f}%"
    return f"{pct:.2f}%"


class Extra:
    """v3 add-on results: threshold sweep, required uptake, VOI, saturation."""

    def __init__(self, path=None):
        with open(path or _EXTRA, encoding="utf-8") as fh:
            self.d = json.load(fh)
        self.routes = ["Standard IV", "BBB-shuttle IV", "Intranasal",
                       "FUS-BBB + IV", "ICV/IT"]
        self.short = {"Standard IV": "Std IV", "BBB-shuttle IV": "BBB-shuttle",
                      "Intranasal": "nasal", "FUS-BBB + IV": "FUS-BBB",
                      "ICV/IT": "ICV/IT"}

    # thresholds ------------------------------------------------------------
    def p(self, route, thr, mouse=False):
        block = self.d["mouse"] if mouse else self.d["human"]
        return _fmt_pct_val(block[route]["p_ge"][f"{thr:g}"])

    def order(self, thr):
        return " > ".join(self.short[r] for r in
                          self.d["ranking_by_threshold"][f"{thr:g}"])

    def stable_band(self):
        band = self.d["ranking_stable_band"]
        return f"{band[0]:,.0f} and {band[-1]:,.0f}"

    def stable_span(self):
        band = self.d["ranking_stable_band"]
        return band[-1] / band[0]

    # required uptake -------------------------------------------------------
    def fb(self, route, q=50):
        v = self.d["human"][route][f"fb_req_{q}"]
        return _fmt_id(v)

    def fb_fold(self, route, q=50):
        return _fmt_fold(self.d["human"][route][f"fb_req_{q}_fold"])

    def fb_prior(self, route):
        return _fmt_id(self.d["human"][route]["fb_prior_median"])

    # value of information --------------------------------------------------
    def voi(self, route, inp):
        return f"{100 * self.d['voi_reduction'][route][inp]:.0f}"

    def voi_max(self, route):
        k = max(self.d["voi_reduction"][route], key=self.d["voi_reduction"][route].get)
        return k.replace("_", " "), f"{100 * self.d['voi_reduction'][route][k]:.0f}"

    # saturation ------------------------------------------------------------
    def sat_num(self, route, dose, mode, key):
        return float(self.d["saturation"]["rows"][route][f"{dose:g}"][mode][key])

    def sat(self, route, dose, mode, key):
        return _fmt_num(self.sat_num(route, dose, mode, key))

    def sat_pct(self, route, dose, mode):
        return _fmt_pct_val(self.sat_num(route, dose, mode, "p_ge_1e4"))

    # concentration ---------------------------------------------------------
    def conc(self, thr, vol):
        return self.d["concentration_nM"][f"{thr:g}"][f"V{vol:g}pL"]
