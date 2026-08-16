#!/usr/bin/env python3
"""
Generates dataset.json (200 series entries) + meta.json (verification metadata)
for the Test Predictor series-convergence drill app.
"""
import json
from fractions import Fraction as F

entries = []
meta = {}
_id = [0]

LABELS = ["Geometric series", "p-series", "Comparison", "Limit comparison",
          "Integral", "Ratio", "Absolute convergence", "Alternating",
          "Conditional convergence"]
G, P, C, LC, I, R, AC, A, CC = LABELS

def next_id():
    _id[0] += 1
    return _id[0]

def frac_latex(x):
    """x: Fraction or int -> latex string"""
    if isinstance(x, int):
        x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    return f"\\frac{{{x.numerator}}}{{{x.denominator}}}"

def coeff_latex(x, force_show_one=False):
    if isinstance(x, int):
        x = F(x)
    if x == 1 and not force_show_one:
        return ""
    if x.denominator == 1:
        return str(x.numerator)
    return f"\\frac{{{x.numerator}}}{{{x.denominator}}}"

def pick3(pool, idx):
    """Circularly pick 3 distinct items from pool starting at offset idx."""
    n = len(pool)
    assert n >= 3
    return [pool[(idx + i) % n] for i in range(3)]

def add(latex, answer, distractors, justification, whyNot, meta_entry):
    assert len(distractors) == 3, distractors
    assert answer not in distractors
    assert len(set(distractors)) == 3
    for d in distractors:
        assert d in whyNot and isinstance(whyNot[d], str) and whyNot[d].strip()
    eid = next_id()
    entries.append({
        "id": eid,
        "latex": latex,
        "answer": answer,
        "distractors": distractors,
        "justification": justification,
        "whyNot": whyNot,
    })
    meta[str(eid)] = meta_entry

# ============================================================
# WHYNOT TEXT LIBRARY
# ============================================================

def wn_pseries_wrongform():
    return "There is no plain constant-over-power-of-j form here (extra terms/factors get in the way), so the p-series test doesn't apply directly."

def wn_geometric_wrongform():
    return "The term is not of the exact form c\\,r^j (a genuine constant ratio between consecutive terms is missing), so it isn't a geometric series."

def wn_alternating_wrongform():
    return "The sign pattern is not a literal (-1)^j alternation, so the alternating series test's hypotheses aren't met."

def wn_conditional_wrongform():
    return "There's no trigonometric oscillating factor like sin(nj) or cos(nj) driving the sign here, so this is not the Dirichlet-type situation."

def wn_absolute_noSignVariation():
    return "The terms are already nonnegative (no sign variation to speak of), so there's nothing for the absolute-convergence theorem to add."

def wn_ratio_inconclusive_limit1():
    return "Applying the ratio test gives \\lim |a_{j+1}/a_j| = 1, which is the classic inconclusive case — it settles nothing."

def wn_ratio_inapplicable_signed():
    return "The ratio of consecutive terms doesn't settle down to a single limit (and can hit zero), so the ratio test is inconclusive here."

def wn_integral_not_monotonic():
    return "The comparison function isn't eventually monotonic (the oscillating factor keeps it from decreasing steadily), so the integral test's hypotheses fail."

def wn_integral_no_closed_form():
    return "There's no elementary antiderivative to work with, so the integral test isn't a practical route here."

def wn_comparison_not_immediate():
    return "There's no single obvious constant multiple of a p-series or geometric series that bounds this termwise without extra work, so a direct comparison isn't immediate."

def wn_limitcomparison_no_limit():
    return "The natural candidate ratio oscillates rather than settling on one value, so the limit comparison test's hypothesis (that the limit exists) fails."

def wn_limitcomparison_would_also_work():
    # Only used where genuinely NOT chosen as answer's sibling; kept for safety not used broadly.
    return "A limit comparison here is really just re-deriving the same fact in a roundabout way, not an independent route."

def wn_comparison_already_this_series():
    return "There's nothing else to compare this to except itself, so labelling it 'comparison' doesn't add any independent justification."

def wn_conditional_but_actually_absolute():
    return "This series is in fact absolutely convergent (the envelope over j^p is already summable), so it is not merely conditionally convergent."

def wn_absolute_but_actually_conditional():
    return "The absolute series here diverges, so this is not absolutely convergent — the correct label is conditional convergence, not absolute."

def wn_alternating_label_convention():
    return "The oscillation comes from sin(nj)/cos(nj), not a bare (-1)^j alternation, so in this dataset's convention that's labelled Conditional convergence rather than Alternating."

def wn_conditional_label_convention():
    return "The sign here alternates as a literal (-1)^j, not a trigonometric factor, so in this dataset's convention that's labelled Alternating rather than Conditional convergence."

def wn_ratio_not_clean_bound():
    return "Bounding this termwise would mean re-deriving the same factorial/exponential growth estimate that the ratio test already handles directly, so a direct comparison isn't a clean route."

def wn_ratio_no_clean_asymptotic():
    return "There's no polynomial-order benchmark that matches this term's growth, so a limit comparison doesn't have a natural target."

def wn_comparison_signed_original():
    return "The original terms change sign, so the (nonnegative-terms) comparison test doesn't apply directly to this series as written."

def wn_limitcomparison_signed_original():
    return "The original terms change sign, so there's no well-defined positive limit of a ratio to compare against — the limit comparison test needs eventually one-signed terms."

def wn_pseries_extra_log():
    return "The extra logarithmic factor means this isn't exactly c/j^p for any single p, so the p-series test doesn't directly apply."

def wn_comparison_log_not_clean():
    return "Bounding out the logarithmic factor cleanly would need an extra growth-rate lemma first, so an immediate termwise comparison isn't available."

def wn_limitcomparison_log_inconclusive():
    return "Comparing to any fixed power 1/j^q either forces the ratio to 0 or to infinity, never a finite positive number, so the limit comparison test is inconclusive."

WN = {
    G: wn_geometric_wrongform,
    P: wn_pseries_wrongform,
    A: wn_alternating_wrongform,
    CC: wn_conditional_wrongform,
    AC: wn_absolute_noSignVariation,
}

# ============================================================
# 1. GEOMETRIC SERIES (20)
# ============================================================
geo_params = [
    (3, F(1,2), 0), (5, F(1,3), 1), (2, F(2,5), 0), (7, F(1,4), 1),
    (4, F(3,4), 2), (1, F(5,6), 0), (6, F(2,3), 1), (F(1,2), F(1,2), 0),
    (F(3,2), F(1,3), 1), (9, F(1,5), 0), (2, F(4,5), 2), (5, F(2,7), 1),
    (8, F(1,6), 0), (F(5,2), F(3,5), 1), (3, F(1,7), 0), (10, F(1,8), 1),
    (4, F(5,9), 2), (6, F(3,8), 0), (7, F(2,9), 1), (F(7,2), F(1,4), 0),
]
geo_pool_full = [P, A, CC, AC]
for idx, (c, r, start) in enumerate(geo_params):
    c = F(c); num, den = r.numerator, r.denominator
    clat = coeff_latex(c)
    latex = f"\\sum_{{j={start}}}^{{\\infty}} {clat}\\left(\\frac{{{num}}}{{{den}}}\\right)^j"
    distractors = pick3(geo_pool_full, idx)
    whyNot = {d: WN[d]() for d in distractors}
    justification = f"This is exactly a geometric series with ratio r = {num}/{den}, and |r| = {num}/{den} < 1, so it converges to {clat or '1'}/(1-{num}/{den})."
    add(latex, G, distractors, justification, whyNot,
        {"kind": "geometric", "start": start, "c": str(c), "r": str(r)})

# ============================================================
# 2. P-SERIES (20)
# ============================================================
p_params = [
    (1,F(2),1), (3,F(3),1), (2,F(4),1), (5,F(3,2),1), (4,F(5,2),1),
    (1,F(5),2), (6,F(7,2),1), (2,F(9,4),2), (7,F(3),2), (3,F(7,3),1),
    (F(1,2),F(2),1), (F(3,2),F(5,3),1), (9,F(4),2), (2,F(11,4),1), (5,F(2),2),
    (8,F(3),1), (F(5,2),F(13,4),2), (4,F(9,5),1), (6,F(2),1), (3,F(11,5),2),
]
p_pool_full = [G, R, A, CC, AC]
for idx, (c, p, start) in enumerate(p_params):
    c = F(c)
    plat = frac_latex(p)
    if c.denominator == 1:
        numer = str(c.numerator)
        denomj = f"j^{{{plat}}}"
    else:
        numer = str(c.numerator)
        denomj = f"{c.denominator} j^{{{plat}}}"
    latex = f"\\sum_{{j={start}}}^{{\\infty}} \\frac{{{numer}}}{{{denomj}}}"
    distractors = pick3(p_pool_full, idx)
    whyNot = {}
    for d in distractors:
        if d == R:
            whyNot[d] = wn_ratio_inconclusive_limit1()
        else:
            whyNot[d] = WN[d]()
    justification = f"This is exactly a p-series c/j^p with p = {plat} > 1, so it converges by the p-series test."
    add(latex, P, distractors, justification, whyNot,
        {"kind": "pseries", "start": start, "c": str(c), "p": str(p)})

# ============================================================
# 3. COMPARISON (25)
# ============================================================
comp_pool_full = [G, P, AC, A, CC]

def comparison_pool(idx):
    return pick3(comp_pool_full, idx)

idx_c = 0
# A: (A_num + sin j)/j^p
for A_num, p in [(2,2),(2,3),(2,4),(3,2),(3,3),(3,4)]:
    start = 1
    latex = f"\\sum_{{j=1}}^{{\\infty}} \\frac{{{A_num}+\\sin j}}{{j^{{{p}}}}}"
    distractors = comparison_pool(idx_c); idx_c += 1
    whyNot = {d: WN[d]() for d in distractors}
    justification = f"Since {A_num}+\\sin j is always between {A_num-1} and {A_num+1}, the term is bounded by {A_num+1}/j^{p} termwise, and \\sum 1/j^{p} converges (p={p}>1), so by direct comparison the series converges."
    add(latex, C, distractors, justification, whyNot,
        {"kind":"comparison","start":start,"expr":f"({A_num}+sin(j))/j**{p}",
         "bound_type":"p","bound_c":A_num+1,"bound_p":p})
# B: (A_num + cos j)/j^p
for A_num, p in [(2,2),(2,3),(2,4),(3,2),(3,3),(3,4)]:
    start = 1
    latex = f"\\sum_{{j=1}}^{{\\infty}} \\frac{{{A_num}+\\cos j}}{{j^{{{p}}}}}"
    distractors = comparison_pool(idx_c); idx_c += 1
    whyNot = {d: WN[d]() for d in distractors}
    justification = f"Since {A_num}+\\cos j is always between {A_num-1} and {A_num+1}, the term is bounded by {A_num+1}/j^{p} termwise, and \\sum 1/j^{p} converges (p={p}>1), so by direct comparison the series converges."
    add(latex, C, distractors, justification, whyNot,
        {"kind":"comparison","start":start,"expr":f"({A_num}+cos(j))/j**{p}",
         "bound_type":"p","bound_c":A_num+1,"bound_p":p})
# C: 1/(j^2+c*j)
for c in [1,2,3,4,5]:
    start = 1
    latex = f"\\sum_{{j=1}}^{{\\infty}} \\frac{{1}}{{j^2+{c}j}}"
    distractors = comparison_pool(idx_c); idx_c += 1
    whyNot = {d: WN[d]() for d in distractors}
    justification = f"Since j^2+{c}j \\ge j^2 for j\\ge1, we get 0 < 1/(j^2+{c}j) \\le 1/j^2 termwise, and \\sum 1/j^2 converges, so by direct comparison the series converges."
    add(latex, C, distractors, justification, whyNot,
        {"kind":"comparison","start":start,"expr":f"1/(j**2+{c}*j)",
         "bound_type":"p","bound_c":1,"bound_p":2})
# D: 1/(j!+c)
for c in [0,1,2,3]:
    start = 1
    denom = "j!" if c == 0 else f"j!+{c}"
    latex = f"\\sum_{{j=1}}^{{\\infty}} \\frac{{1}}{{{denom}}}"
    distractors = comparison_pool(idx_c); idx_c += 1
    whyNot = {d: WN[d]() for d in distractors}
    justification = f"Since j! \\ge 2^{{j-1}} for all j\\ge1, we get 0 < 1/(j!+{c}) \\le 1/j! \\le 2\\cdot(1/2)^j termwise, and this bounding geometric series converges, so by direct comparison the series converges."
    add(latex, C, distractors, justification, whyNot,
        {"kind":"comparison","start":start,"expr":f"1/(factorial(j)+{c})",
         "bound_type":"geom","bound_c":2,"bound_r":"1/2"})
# E: 1/(base^j + coef*j)
for base, coef in [(2,1),(3,1),(2,2),(3,2)]:
    start = 1
    coefstr = "j" if coef == 1 else f"{coef}j"
    latex = f"\\sum_{{j=1}}^{{\\infty}} \\frac{{1}}{{{base}^j+{coefstr}}}"
    distractors = comparison_pool(idx_c); idx_c += 1
    whyNot = {d: WN[d]() for d in distractors}
    justification = f"Since {base}^j+{coefstr} \\ge {base}^j for j\\ge1, we get 0 < 1/({base}^j+{coefstr}) \\le (1/{base})^j termwise, and this bounding geometric series (ratio 1/{base}<1) converges, so by direct comparison the series converges."
    add(latex, C, distractors, justification, whyNot,
        {"kind":"comparison","start":start,"expr":f"1/({base}**j+{coef}*j)",
         "bound_type":"geom","bound_c":1,"bound_r":f"1/{base}"})

assert idx_c == 25

# ============================================================
# 4. LIMIT COMPARISON (25)
# ============================================================
lc_items = [
    ("3j^2 - j + 4", "j^4+5j+1", "3*j**2 - j + 4", "j**4+5*j+1"),
    ("2j^2 - 3j + 7", "j^5+2j+1", "2*j**2 - 3*j + 7", "j**5+2*j+1"),
    ("4j - 1", "j^3+6j+2", "4*j - 1", "j**3+6*j+2"),
    ("j^2 - j + 1", "j^4+j+3", "j**2 - j + 1", "j**4+j+3"),
    ("5j - 3", "j^4+j^2+1", "5*j - 3", "j**4+j**2+1"),
    ("j^2 + 3j - 2", "2j^5+1", "j**2 + 3*j - 2", "2*j**5+1"),
    ("7j - 4", "3j^3+j+2", "7*j - 4", "3*j**3+j+2"),
    ("3j^2 + 2", "j^4+4j-1", "3*j**2 + 2", "j**4+4*j-1"),
    ("\\sqrt{j+1}", "j^3+3", "sqrt(j+1)", "j**3+3"),
    ("\\sqrt{j}", "j^2+5", "sqrt(j)", "j**2+5"),
    ("\\sqrt{2j+1}", "j^3+j+1", "sqrt(2*j+1)", "j**3+j+1"),
    ("\\sqrt{j^2+1}", "j^4+2", "sqrt(j**2+1)", "j**4+2"),
    ("j^{2/3} - 1", "j^3+2", "j**Rational(2,3) - 1", "j**3+2"),
    ("j^{1/2} - 1", "j^3+1", "j**Rational(1,2) - 1", "j**3+1"),
    ("6j - 5", "j^4-j+10", "6*j - 5", "j**4-j+10"),
    ("3j - 2", "j^3+4", "3*j - 2", "j**3+4"),
    ("j^2 - 2j + 5", "j^4+3", "j**2 - 2*j + 5", "j**4+3"),
    ("4j^2 - j + 1", "2j^4+j+7", "4*j**2 - j + 1", "2*j**4+j+7"),
    ("j^{3/2}", "j^3+j+1", "j**Rational(3,2)", "j**3+j+1"),
    ("2j^{3/2} - 1", "j^4+2", "2*j**Rational(3,2) - 1", "j**4+2"),
    ("j + 5", "j^3+j^2+2", "j + 5", "j**3+j**2+2"),
    ("3j - 1", "j^3+5", "3*j - 1", "j**3+5"),
    ("j^2 + 1", "j^4+3j+2", "j**2 + 1", "j**4+3*j+2"),
    ("\\sqrt{j} + 3", "j^3+1", "sqrt(j) + 3", "j**3+1"),
    ("2j + 3", "j^3+2j^2+1", "2*j + 3", "j**3+2*j**2+1"),
]
assert len(lc_items) == 25
lc_pool_full = [G, P, R, AC, A, CC]
for idx, (numlat, denlat, numexpr, denexpr) in enumerate(lc_items):
    start = 1
    latex = f"\\sum_{{j=1}}^{{\\infty}} \\frac{{{numlat}}}{{{denlat}}}"
    distractors = pick3(lc_pool_full, idx)
    whyNot = {}
    for d in distractors:
        if d == R:
            whyNot[d] = wn_ratio_inconclusive_limit1()
        else:
            whyNot[d] = WN[d]()
    justification = "No single obvious constant bounds this termwise, but the numerator and denominator have clear polynomial order, so comparing the asymptotic ratio to a suitable p-series (limit comparison) shows convergence."
    add(latex, LC, distractors, justification, whyNot,
        {"kind":"limitcomparison","start":start,"expr":f"({numexpr})/({denexpr})"})

# ============================================================
# 5. INTEGRAL (20)
# ============================================================
integral_items = [
    ("\\frac{1}{j(\\ln j)^2}", "1/(j*log(j)**2)"),
    ("\\frac{1}{j(\\ln j)^3}", "1/(j*log(j)**3)"),
    ("\\frac{2}{j(\\ln j)^2}", "2/(j*log(j)**2)"),
    ("\\frac{3}{j(\\ln j)^{3/2}}", "3/(j*log(j)**Rational(3,2))"),
    ("\\frac{1}{j(\\ln j)^{5/2}}", "1/(j*log(j)**Rational(5,2))"),
    ("\\frac{\\ln j}{j^2}", "log(j)/j**2"),
    ("\\frac{\\ln j}{j^3}", "log(j)/j**3"),
    ("\\frac{2\\ln j}{j^2}", "2*log(j)/j**2"),
    ("\\frac{\\ln j}{j^{3/2}}", "log(j)/j**Rational(3,2)"),
    ("\\frac{(\\ln j)^2}{j^2}", "log(j)**2/j**2"),
    ("\\frac{(\\ln j)^2}{j^3}", "log(j)**2/j**3"),
    ("\\frac{5}{j(\\ln j)^4}", "5/(j*log(j)**4)"),
    ("\\frac{\\ln j}{j^{5/2}}", "log(j)/j**Rational(5,2)"),
    ("\\frac{3\\ln j}{j^3}", "3*log(j)/j**3"),
    ("\\frac{1}{j(\\ln j)^{7/2}}", "1/(j*log(j)**Rational(7,2))"),
    ("\\frac{(\\ln j)^2}{j^{5/2}}", "log(j)**2/j**Rational(5,2)"),
    ("\\frac{4}{j(\\ln j)^3}", "4/(j*log(j)**3)"),
    ("\\frac{\\ln j}{j^4}", "log(j)/j**4"),
    ("\\frac{2(\\ln j)^2}{j^3}", "2*log(j)**2/j**3"),
    ("\\frac{6}{j(\\ln j)^{11/4}}", "6/(j*log(j)**Rational(11,4))"),
]
assert len(integral_items) == 20
integral_pool_full = [G, P, R, C, LC, AC, A, CC]
for idx, (lat, expr) in enumerate(integral_items):
    start = 2
    latex = f"\\sum_{{j=2}}^{{\\infty}} {lat}"
    distractors = pick3(integral_pool_full, idx * 3)
    whyNot = {}
    for d in distractors:
        if d == R:
            whyNot[d] = wn_ratio_inconclusive_limit1()
        elif d == C:
            whyNot[d] = wn_comparison_log_not_clean()
        elif d == LC:
            whyNot[d] = wn_limitcomparison_log_inconclusive()
        elif d == P:
            whyNot[d] = wn_pseries_extra_log()
        else:
            whyNot[d] = WN[d]()
    justification = "The corresponding function f(x) is positive, continuous and eventually decreasing, and the improper integral \\int f(x)\\,dx converges, so by the integral test the series converges."
    add(latex, I, distractors, justification, whyNot,
        {"kind":"integral","start":start,"expr":expr})

# ============================================================
# 6. RATIO (30)
# ============================================================
ratio_pool_full = [G, P, C, LC, AC, A, CC]

def ratio_pool(idx):
    return pick3(ratio_pool_full, idx)

def ratio_whyNot(distractors):
    whyNot = {}
    for d in distractors:
        if d in (C,):
            whyNot[d] = wn_ratio_not_clean_bound()
        elif d == LC:
            whyNot[d] = wn_ratio_no_clean_asymptotic()
        else:
            whyNot[d] = WN[d]()
    return whyNot

idx_r = 0
# a) j^k * r^j
jk_r_list = [
    (1,F(1,2)), (2,F(1,2)), (3,F(1,2)), (1,F(1,3)), (2,F(1,3)),
    (1,F(2,5)), (2,F(2,5)), (1,F(3,4)), (2,F(3,4)), (1,F(1,4)),
    (3,F(1,4)), (1,F(2,3)), (2,F(2,3)), (1,F(3,5)), (2,F(4,5)),
]
for k, r in jk_r_list:
    start = 1
    num, den = r.numerator, r.denominator
    jpow = "j" if k == 1 else f"j^{k}"
    latex = f"\\sum_{{j=1}}^{{\\infty}} {jpow}\\left(\\frac{{{num}}}{{{den}}}\\right)^j"
    distractors = ratio_pool(idx_r); idx_r += 1
    whyNot = ratio_whyNot(distractors)
    justification = f"With a_j = j^{k}({num}/{den})^j, the ratio |a_{{j+1}}/a_j| \\to {num}/{den} < 1, so by the ratio test the series converges."
    add(latex, R, distractors, justification, whyNot,
        {"kind":"ratio","start":start,"expr":f"j**{k}*({r})**j"})
# b) c^j / j!
for c in [2,3,4,5,6,7,8,9,10]:
    start = 1
    latex = f"\\sum_{{j=1}}^{{\\infty}} \\frac{{{c}^j}}{{j!}}"
    distractors = ratio_pool(idx_r); idx_r += 1
    whyNot = ratio_whyNot(distractors)
    justification = f"With a_j = {c}^j/j!, the ratio a_{{j+1}}/a_j = {c}/(j+1) \\to 0 < 1, so by the ratio test the series converges."
    add(latex, R, distractors, justification, whyNot,
        {"kind":"ratio","start":start,"expr":f"{c}**j/factorial(j)"})
# c) factorial ratio family
fac_items = [
    ("\\frac{(j!)^2}{(2j)!}", "factorial(j)**2/factorial(2*j)",
     "With a_j = (j!)^2/(2j)!, the ratio a_{j+1}/a_j = (j+1)^2/((2j+1)(2j+2)) \\to 1/4 < 1, so by the ratio test the series converges."),
    ("\\frac{2(j!)^2}{(2j)!}", "2*factorial(j)**2/factorial(2*j)",
     "With a_j = 2(j!)^2/(2j)!, the ratio still tends to 1/4 < 1, so by the ratio test the series converges."),
    ("\\frac{(2j)!}{(j!)^2\\,5^j}", "factorial(2*j)/(factorial(j)**2*5**j)",
     "With a_j = (2j)!/((j!)^2 5^j), the ratio a_{j+1}/a_j = (2j+1)(2j+2)/((j+1)^2\\cdot5) \\to 4/5 < 1, so by the ratio test the series converges."),
    ("\\frac{(2j)!}{(j!)^2\\,6^j}", "factorial(2*j)/(factorial(j)**2*6**j)",
     "With a_j = (2j)!/((j!)^2 6^j), the ratio tends to 4/6 = 2/3 < 1, so by the ratio test the series converges."),
    ("\\frac{(2j)!}{(j!)^2\\,8^j}", "factorial(2*j)/(factorial(j)**2*8**j)",
     "With a_j = (2j)!/((j!)^2 8^j), the ratio tends to 4/8 = 1/2 < 1, so by the ratio test the series converges."),
    ("\\frac{j!}{(2j)!}", "factorial(j)/factorial(2*j)",
     "With a_j = j!/(2j)!, the ratio a_{j+1}/a_j = (j+1)/((2j+1)(2j+2)) \\to 0 < 1, so by the ratio test the series converges."),
]
for lat, expr, just in fac_items:
    start = 1
    latex = f"\\sum_{{j=1}}^{{\\infty}} {lat}"
    distractors = ratio_pool(idx_r); idx_r += 1
    whyNot = ratio_whyNot(distractors)
    add(latex, R, distractors, just, whyNot,
        {"kind":"ratio","start":start,"expr":expr})

assert idx_r == 30

# ============================================================
# 7. ABSOLUTE CONVERGENCE (20)
# ============================================================
abs_items = [
    ("\\sin(j^2)", "sin(j**2)", "p", 1, 2, None),
    ("\\cos(j^2)", "cos(j**2)", "p", 1, 3, None),
    ("\\sin(j^3)", "sin(j**3)", "p", 1, 2, None),
    ("\\cos(j^3)", "cos(j**3)", "p", 1, 4, None),
    ("\\sin(3j)", "sin(3*j)", "p", 1, 2, None),
    ("\\cos(5j)", "cos(5*j)", "p", 1, 3, None),
    ("\\sin(2j)", "sin(2*j)", "p", 1, F(5,2), None),
    ("\\cos j", "cos(j)", "p", 1, 2, None),
    ("\\sin j", "sin(j)", "p", 1, 3, None),
    ("\\cos(2j)", "cos(2*j)", "p", 1, 4, None),
    ("\\sin(j^2)", "sin(j**2)", "geom", 1, None, 2),
    ("\\cos(j^3)", "cos(j**3)", "geom", 1, None, 3),
    ("\\sin(4j)", "sin(4*j)", "p", 1, 2, None),
    ("\\cos(3j)", "cos(3*j)", "p", 1, 3, None),
    ("\\sin j", "sin(j)", "geom", 1, None, 2),
    ("\\cos j", "cos(j)", "geom", 1, None, 3),
    ("\\sin(2j)\\cos j", "sin(2*j)*cos(j)", "p", 1, 2, None),
    ("\\cos(j^2)", "cos(j**2)", "p", 1, F(7,2), None),
    ("\\sin(5j)", "sin(5*j)", "p", 1, 3, None),
    ("\\cos(4j)", "cos(4*j)", "p", 1, 2, None),
]
assert len(abs_items) == 20
abs_extra_pool = [C, LC, R, I, A, G, P]
for idx, (numlat, trigexpr, btype, start, p, base) in enumerate(abs_items):
    if btype == "p":
        plat = frac_latex(F(p))
        latex = f"\\sum_{{j=1}}^{{\\infty}} \\frac{{{numlat}}}{{j^{{{plat}}}}}"
        expr = f"({trigexpr})/j**{F(p)}"
        boundmeta = {"bound_type":"p","bound_c":1,"bound_p":str(F(p))}
        justification = f"Since |{numlat}| \\le 1, the term is bounded by 1/j^{{{plat}}} termwise, and \\sum 1/j^{{{plat}}} converges, so the series is absolutely convergent, hence convergent."
    else:
        latex = f"\\sum_{{j=1}}^{{\\infty}} \\frac{{{numlat}}}{{{base}^j}}"
        expr = f"({trigexpr})/{base}**j"
        boundmeta = {"bound_type":"geom","bound_c":1,"bound_r":f"1/{base}"}
        justification = f"Since |{numlat}| \\le 1, the term is bounded by (1/{base})^j termwise, and this geometric series converges, so the series is absolutely convergent, hence convergent."
    others = []
    k = idx
    while len(others) < 2:
        cand = abs_extra_pool[k % len(abs_extra_pool)]
        if cand not in others:
            others.append(cand)
        k += 3
    distractors = [CC] + others
    whyNot = {}
    for d in distractors:
        if d == CC:
            whyNot[d] = wn_conditional_but_actually_absolute()
        elif d == C:
            whyNot[d] = wn_comparison_signed_original()
        elif d == LC:
            whyNot[d] = wn_limitcomparison_signed_original()
        elif d == R:
            whyNot[d] = wn_ratio_inapplicable_signed()
        elif d == I:
            whyNot[d] = wn_integral_not_monotonic()
        else:
            whyNot[d] = WN[d]()
    m = {"kind":"absolute","start":start,"expr":expr}
    m.update(boundmeta)
    add(latex, AC, distractors, justification, whyNot, m)

# ============================================================
# 8. ALTERNATING (20)
# ============================================================
alt_items = [
    ("\\frac{1}{j}", "1/j", 1, "j"),
    ("\\frac{1}{\\sqrt{j}}", "1/sqrt(j)", 1, "j"),
    ("\\frac{1}{j^{1/3}}", "1/j**Rational(1,3)", 1, "j+1"),
    ("\\frac{\\ln j}{j}", "log(j)/j", 2, "j"),
    ("\\frac{1}{\\ln(j+1)}", "1/log(j+1)", 1, "j+1"),
    ("\\frac{1}{j+3}", "1/(j+3)", 1, "j"),
    ("\\frac{j}{j^2+1}", "j/(j**2+1)", 1, "j+1"),
    ("\\frac{1}{2j-1}", "1/(2*j-1)", 1, "j"),
    ("\\frac{1}{j^{2/3}}", "1/j**Rational(2,3)", 1, "j+1"),
    ("\\frac{1}{j+\\ln j}", "1/(j+log(j))", 1, "j"),
    ("\\frac{1}{\\sqrt{j+2}}", "1/sqrt(j+2)", 1, "j+1"),
    ("\\frac{1}{j^{3/4}}", "1/j**Rational(3,4)", 1, "j"),
    ("\\frac{\\ln(j+1)}{j+1}", "log(j+1)/(j+1)", 1, "j+1"),
    ("\\frac{1}{3j-2}", "1/(3*j-2)", 1, "j"),
    ("\\frac{1}{j^{4/5}}", "1/j**Rational(4,5)", 1, "j+1"),
    ("\\frac{\\sqrt{j}}{j+1}", "sqrt(j)/(j+1)", 1, "j"),
    ("\\frac{1}{4j+1}", "1/(4*j+1)", 1, "j+1"),
    ("\\frac{1}{j^{5/6}}", "1/j**Rational(5,6)", 1, "j"),
    ("\\frac{\\ln j}{\\sqrt{j}}", "log(j)/sqrt(j)", 2, "j+1"),
    ("\\frac{1}{2j+3}", "1/(2*j+3)", 1, "j"),
]
assert len(alt_items) == 20
alt_extra_pool = [R, C, LC, I, G, P]
for idx, (alat, aexpr, start, sign_j) in enumerate(alt_items):
    latex = f"\\sum_{{j={start}}}^{{\\infty}} (-1)^{{{sign_j}}} {alat}"
    third = alt_extra_pool[idx % len(alt_extra_pool)]
    distractors = [AC, CC, third]
    whyNot = {AC: wn_absolute_but_actually_conditional(), CC: wn_alternating_label_convention()}
    if third == R:
        whyNot[R] = wn_ratio_inconclusive_limit1()
    elif third == C:
        whyNot[C] = wn_comparison_signed_original()
    elif third == LC:
        whyNot[LC] = wn_limitcomparison_signed_original()
    elif third == I:
        whyNot[I] = "The integral test is stated for nonnegative series; it doesn't apply directly to this signed, oscillating series."
    else:
        whyNot[third] = WN[third]()
    justification = f"a_j = {alat} is eventually positive, decreasing, and \\to 0, while \\sum a_j diverges, so by the alternating series test the series converges (conditionally)."
    add(latex, A, distractors, justification, whyNot,
        {"kind":"alternating","start":start,"a_expr":aexpr})

# ============================================================
# 9. CONDITIONAL CONVERGENCE (20)
# ============================================================
cond_items = [
    ("\\sin j", 1, "sin", "j"),
    ("\\cos j", "\\sqrt{j}", None),
]
cond_specs = [
    ("sin", 1, "j", "1/j"),
    ("cos", 1, "\\sqrt{j}", "1/sqrt(j)"),
    ("sin", 2, "j", "1/j"),
    ("cos", 3, "\\sqrt{j}", "1/sqrt(j)"),
    ("sin", 3, "j^{2/3}", "1/j**Rational(2,3)"),
    ("cos", 2, "j^{3/4}", "1/j**Rational(3,4)"),
    ("sin", 4, "\\sqrt{j}", "1/sqrt(j)"),
    ("cos", 5, "j", "1/j"),
    ("sin", 5, "j^{4/5}", "1/j**Rational(4,5)"),
    ("cos", 4, "j^{2/3}", "1/j**Rational(2,3)"),
    ("sin", 1, "\\ln j", "1/log(j)"),
    ("cos", 1, "\\ln(j+1)", "1/log(j+1)"),
    ("sin", 6, "j", "1/j"),
    ("cos", 6, "\\sqrt{j}", "1/sqrt(j)"),
    ("sin", 7, "j^{3/4}", "1/j**Rational(3,4)"),
    ("cos", 7, "j", "1/j"),
    ("sin", 1, "j^{1/3}", "1/j**Rational(1,3)"),
    ("cos", 2, "j^{2/3}", "1/j**Rational(2,3)"),
    ("sin", 3, "\\sqrt{j}", "1/sqrt(j)"),
    ("cos", 3, "j^{4/5}", "1/j**Rational(4,5)"),
]
assert len(cond_specs) == 20
cond_extra_pool = [C, LC, R, I, G, P]
for idx, (trig, n, denlat, aexpr) in enumerate(cond_specs):
    start = 2 if "ln" in denlat.replace("\\", "") else 1
    trigsym = "\\sin" if trig == "sin" else "\\cos"
    nlat = "" if n == 1 else str(n)
    latex = f"\\sum_{{j={start}}}^{{\\infty}} \\frac{{{trigsym}({nlat}j)}}{{{denlat}}}"
    trig_expr = f"sin({n}*j)" if trig == "sin" else f"cos({n}*j)"
    if n == 1:
        trig_expr = "sin(j)" if trig == "sin" else "cos(j)"
    third = cond_extra_pool[idx % len(cond_extra_pool)]
    distractors = [A, AC, third]
    whyNot = {A: wn_conditional_label_convention(), AC: wn_absolute_but_actually_conditional()}
    if third == R:
        whyNot[R] = wn_ratio_inapplicable_signed()
    elif third == C:
        whyNot[C] = wn_comparison_signed_original()
    elif third == LC:
        whyNot[LC] = wn_limitcomparison_signed_original()
    elif third == I:
        whyNot[I] = "The integral test is stated for nonnegative, monotonic series; it doesn't apply to this signed, oscillating series."
    else:
        whyNot[third] = WN[third]()
    justification = f"a_j = 1/{denlat.replace(chr(92)+'sqrt', 'sqrt') if False else denlat} is positive, decreasing, and \\to 0 while \\sum a_j diverges; the partial sums of {trigsym}({nlat}j) stay bounded, so by Dirichlet's test the series converges (conditionally)."
    add(latex, CC, distractors, justification, whyNot,
        {"kind":"conditional","start":start,"a_expr":aexpr,"trig":trig,"n":n})

# ============================================================
# Final checks + write
# ============================================================
print("Total entries:", len(entries))
from collections import Counter
cnt = Counter(e["answer"] for e in entries)
for lab in LABELS:
    print(f"  {lab}: {cnt[lab]}")

with open("/Users/rufus/Desktop/Projects/series-convergence/dataset.json", "w") as f:
    json.dump(entries, f, indent=2, ensure_ascii=False)

with open("/Users/rufus/Desktop/Projects/series-convergence/meta.json", "w") as f:
    json.dump(meta, f, indent=2, ensure_ascii=False)

print("Wrote dataset.json and meta.json")
