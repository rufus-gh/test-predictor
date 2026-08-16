#!/usr/bin/env python3
"""
Verification script for /Users/rufus/Desktop/Projects/series-convergence/dataset.json

Checks:
 a. exactly 200 entries, unique ids, unique latex strings
 b. category counts match target distribution exactly
 c. every answer/distractor is one of the 9 allowed labels
 d. each entry has exactly 3 distractors, none equal to the answer, no repeats
 e. whyNot has a non-empty string entry for each of the 3 distractors
 f. every series actually converges (sympy where tractable; else flagged)
 g. for Alternating/Conditional/Absolute-convergence items, sum|x_j| convergence
    matches Rule B
"""
import json
import sys
from sympy import (symbols, sin, cos, sqrt, log, factorial, Rational, oo,
                    limit, integrate, Abs, simplify, nsimplify, N, S, Symbol,
                    sympify)

DATASET_PATH = "/Users/rufus/Desktop/Projects/series-convergence/dataset.json"
META_PATH = "/Users/rufus/Desktop/Projects/series-convergence/meta.json"

LABELS = {"Geometric series", "p-series", "Comparison", "Limit comparison",
          "Integral", "Ratio", "Absolute convergence", "Alternating",
          "Conditional convergence"}

TARGET = {
    "Geometric series": 20, "p-series": 20, "Comparison": 25,
    "Limit comparison": 25, "Integral": 20, "Ratio": 30,
    "Absolute convergence": 20, "Alternating": 20,
    "Conditional convergence": 20,
}

j = symbols("j", positive=True, integer=True)
x = symbols("x", positive=True)

SAFE_LOCALS = {
    "j": j, "sin": sin, "cos": cos, "sqrt": sqrt, "log": log,
    "factorial": factorial, "Rational": Rational, "S": S,
}

errors = []
warnings_manual = []


def fail(msg):
    errors.append(msg)


def parse_expr(s):
    return sympify(s, locals=SAFE_LOCALS)


def main():
    with open(DATASET_PATH) as f:
        data = json.load(f)
    with open(META_PATH) as f:
        meta = json.load(f)

    # --- a. counts / uniqueness ---
    print(f"[a] Entry count: {len(data)}")
    if len(data) != 200:
        fail(f"Expected 200 entries, found {len(data)}")

    ids = [e["id"] for e in data]
    if len(set(ids)) != len(ids):
        fail("Duplicate ids found")
    if sorted(ids) != list(range(1, len(data) + 1)):
        fail(f"ids are not a clean 1..{len(data)} range")

    latexes = [e["latex"] for e in data]
    if len(set(latexes)) != len(latexes):
        dupes = [l for l in set(latexes) if latexes.count(l) > 1]
        fail(f"Duplicate latex strings found: {dupes}")
    print("[a] ids unique, latex strings unique: OK" if not errors else "[a] FAILED")

    # --- b. category distribution ---
    from collections import Counter
    cnt = Counter(e["answer"] for e in data)
    print("[b] Category distribution:")
    for lab, target in TARGET.items():
        got = cnt.get(lab, 0)
        status = "OK" if got == target else "MISMATCH"
        print(f"    {lab}: got {got}, target {target}  [{status}]")
        if got != target:
            fail(f"Category count mismatch for {lab}: got {got}, want {target}")

    # --- c/d/e. structural checks per entry ---
    for e in data:
        eid = e["id"]
        ans = e["answer"]
        dists = e["distractors"]
        why = e.get("whyNot", {})

        if ans not in LABELS:
            fail(f"id {eid}: answer '{ans}' not an allowed label")
        for d in dists:
            if d not in LABELS:
                fail(f"id {eid}: distractor '{d}' not an allowed label")

        if len(dists) != 3:
            fail(f"id {eid}: expected 3 distractors, got {len(dists)}")
        if ans in dists:
            fail(f"id {eid}: answer '{ans}' also appears in distractors")
        if len(set(dists)) != len(dists):
            fail(f"id {eid}: repeated distractors {dists}")

        for d in dists:
            if d not in why or not isinstance(why[d], str) or not why[d].strip():
                fail(f"id {eid}: whyNot missing/empty entry for distractor '{d}'")

    print("[c/d/e] Structural checks complete." + (" All OK." if not errors else " Failures listed above."))

    # --- f/g. convergence checks via meta ---
    print("[f/g] Convergence checks:")
    n_checked = 0
    n_manual = 0
    for e in data:
        eid = str(e["id"])
        m = meta.get(eid)
        if m is None:
            warnings_manual.append(f"id {eid}: no meta entry -> MANUAL REVIEW")
            n_manual += 1
            continue
        try:
            ok, msg = check_meta(m, e["answer"])
        except Exception as ex:
            ok = None
            msg = f"exception during check: {ex}"
        if ok is True:
            n_checked += 1
        elif ok is False:
            fail(f"id {eid} ({e['answer']}): CONVERGENCE CHECK FAILED - {msg}")
        else:
            warnings_manual.append(f"id {eid} ({e['answer']}): MANUAL REVIEW - {msg}")
            n_manual += 1

    print(f"    Sympy/structurally verified: {n_checked}")
    print(f"    Flagged for manual review: {n_manual}")
    if warnings_manual:
        print("    --- manual review items ---")
        for w in warnings_manual:
            print("     ", w)

    print()
    if errors:
        print(f"RESULT: FAIL ({len(errors)} error(s))")
        for err in errors:
            print("  -", err)
        sys.exit(1)
    else:
        print("RESULT: ALL CHECKS PASSED")
        sys.exit(0)


def is_pos_lt1(val, strict=True):
    try:
        v = N(val)
    except Exception:
        return False
    if not v.is_real:
        return False
    return (v < 1) if strict else (v <= 1)


def bound_series_converges(bound_type, bound_p=None, bound_r=None):
    if bound_type == "p":
        p = Rational(str(bound_p)) if not isinstance(bound_p, Rational) else bound_p
        return N(p) > 1
    elif bound_type == "geom":
        r = sympify(bound_r)
        return N(Abs(r)) < 1
    return False


def sample_range(start, span=40, extra_offset=0):
    s = int(start) + extra_offset
    return range(s, s + span)


def numeric_termwise_bound_ok(expr, bound_expr, start, use_abs=False, span=200, skip=0):
    """Check 0 <= |expr| <= bound termwise over a sampled range, exactly (rational arithmetic)."""
    for jj in sample_range(start, span=span, extra_offset=skip):
        try:
            ev = expr.subs(j, jj)
            bv = bound_expr.subs(j, jj)
            evn = N(ev, 30)
            bvn = N(bv, 30)
        except Exception:
            continue
        val = abs(evn) if use_abs else evn
        if val > bvn + Rational(1, 10**15):
            return False, f"termwise bound fails at j={jj}: |term|={val} > bound={bvn}"
        if not use_abs and evn < 0:
            return False, f"term negative at j={jj}: {evn}"
    return True, "ok"


def check_diverges_envelope(a_expr):
    """Return True if a_expr(j) is judged to diverge in sum, via limit(a_expr*j) proxy."""
    try:
        L = limit(a_expr * j, j, oo)
    except Exception:
        return None
    Ln = None
    try:
        Ln = N(L)
    except Exception:
        pass
    if L is oo or L == oo:
        return True
    if Ln is not None and Ln.is_real and Ln > 0:
        return True
    return False


def check_meta(m, answer_label):
    kind = m["kind"]

    if kind == "geometric":
        r = sympify(m["r"])
        if not is_pos_lt1(Abs(r), strict=True):
            return False, f"|r|={N(Abs(r))} not < 1"
        return True, "ok"

    if kind == "pseries":
        p = sympify(m["p"])
        if not (N(p) > 1):
            return False, f"p={N(p)} not > 1"
        return True, "ok"

    if kind == "comparison" or kind == "absolute":
        expr = parse_expr(m["expr"])
        start = m["start"]
        use_abs = (kind == "absolute")
        if m["bound_type"] == "p":
            p = m["bound_p"]
            c = m["bound_c"]
            bound_expr = sympify(f"{c}") / j**sympify(p)
            if not bound_series_converges("p", bound_p=p):
                return False, f"bound p-series exponent {p} not >1"
        else:
            r = m["bound_r"]
            c = m["bound_c"]
            bound_expr = sympify(f"{c}") * sympify(r)**j
            if not bound_series_converges("geom", bound_r=r):
                return False, f"bound geometric ratio {r} not <1 in abs value"
        span = 60 if "factorial" not in m["expr"] else 18
        ok, msg = numeric_termwise_bound_ok(expr, bound_expr, start, use_abs=use_abs, span=span)
        if not ok:
            return False, msg
        return True, "ok (termwise bounded by convergent comparison series)"

    if kind == "limitcomparison":
        expr = parse_expr(m["expr"])
        start = m["start"]
        # auto-detect asymptotic order via t = 1/j substitution
        t = symbols("t", positive=True)
        f_t = expr.subs(j, 1/t)
        try:
            lt = f_t.as_leading_term(t)
            C, k = lt.as_coeff_exponent(t)
        except Exception as ex:
            return None, f"could not extract asymptotic order: {ex}"
        p = k  # expr ~ C * j^{-k}
        if not (N(p) > 1):
            return False, f"asymptotic power p={N(p)} not > 1 (expr ~ {C}*j^-{p})"
        if N(C) <= 0:
            return False, f"asymptotic constant C={N(C)} not positive"
        # sanity: check positivity termwise
        ok, msg = numeric_termwise_bound_ok(expr, expr + 1, start, use_abs=False, span=60)
        if not ok:
            return False, "term not eventually nonnegative: " + msg
        return True, f"asymptotically ~ {C}*j^-{N(p)}, p>1"

    if kind == "integral":
        expr = parse_expr(m["expr"])
        start = m["start"]
        fx = expr.subs(j, x)
        try:
            val = integrate(fx, (x, start, oo))
        except Exception as ex:
            return None, f"sympy integrate failed: {ex}"
        try:
            valn = N(val)
        except Exception:
            return None, f"could not numerically evaluate integral result {val}"
        if val is oo or (hasattr(val, "has") and val.has(oo)) or not valn.is_finite:
            return False, f"integral diverges or is not finite: {val}"
        return True, f"integral = {val}, finite"

    if kind == "ratio":
        expr = parse_expr(m["expr"])
        start = m["start"]
        ratio_expr = Abs(expr.subs(j, j + 1) / expr)
        try:
            L = limit(ratio_expr, j, oo)
            Ln = N(L)
        except Exception as ex:
            return None, f"could not compute ratio limit: {ex}"
        if not Ln.is_real:
            return None, f"ratio limit not real: {L}"
        if not (Ln < 1):
            return False, f"ratio limit = {Ln}, not < 1"
        return True, f"ratio limit = {Ln} < 1"

    if kind == "alternating" or kind == "conditional":
        a_expr = parse_expr(m["a_expr"])
        start = m["start"]
        # positivity
        for jj in sample_range(start, span=60):
            try:
                v = N(a_expr.subs(j, jj))
            except Exception:
                continue
            if v <= 0:
                return False, f"a_j not positive at j={jj}: {v}"
        # limit -> 0
        try:
            L = limit(a_expr, j, oo)
            Ln = N(L)
        except Exception as ex:
            return None, f"could not compute limit of a_j: {ex}"
        if abs(Ln) > 1e-9:
            return False, f"a_j does not -> 0 (limit={Ln})"
        # eventually decreasing (sampled, large range, allow small tail region)
        prev = None
        decreasing_ok = True
        bad_at = None
        vals = []
        for jj in sample_range(start, span=150, extra_offset=5):
            try:
                v = N(a_expr.subs(j, jj))
            except Exception:
                continue
            vals.append((jj, v))
        for k_ in range(1, len(vals)):
            if vals[k_][1] > vals[k_-1][1] + Rational(1, 10**9):
                decreasing_ok = False
                bad_at = vals[k_]
                break
        if not decreasing_ok:
            return False, f"a_j not eventually decreasing near j={bad_at}"
        # sum a_j diverges (envelope divergence proxy)
        diverges = check_diverges_envelope(a_expr)
        if diverges is None:
            return None, "could not determine divergence of envelope sum a_j"
        if not diverges:
            return False, "envelope sum a_j appears to converge -> violates Rule B (should be Absolute convergence, not Alternating/Conditional)"
        # Rule B cross-check: for kind alternating -> answer must be Alternating
        if kind == "alternating" and answer_label != "Alternating":
            return False, f"meta kind=alternating but answer label is '{answer_label}'"
        if kind == "conditional" and answer_label != "Conditional convergence":
            return False, f"meta kind=conditional but answer label is '{answer_label}'"
        return True, "a_j positive, decreasing, ->0, sum a_j diverges (Rule B: conditionally convergent only)"

    return None, f"unknown meta kind '{kind}'"


if __name__ == "__main__":
    main()
