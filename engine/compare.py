"""How a result is compared with the expected value.

canon, tolerance and same are copied from engine/harness.py, which grades a Python solution inside the solution's
own process. A C++ solution is graded after its run by engine/cpp.py, with this copy, so that both languages share
one definition of "equal". Keep the two in step: tools/validate.py fails if they drift apart.
"""
import json
import math


def canon(x, how):
    if how == "unordered" and isinstance(x, list):
        return sorted(x, key=lambda v: json.dumps(v, sort_keys=True, default=repr))
    if how == "unordered_deep" and isinstance(x, list):
        return sorted((canon(v, how) for v in x), key=lambda v: json.dumps(v, sort_keys=True, default=repr))
    return x


def tolerance(t):
    """(rel, abs) tolerance for a test's numbers, or None for exact comparison.
    float=True -> (1e-6, 1e-6); rtol= / atol= set them explicitly (a missing one defaults to 1e-6 / 1e-12)."""
    if "rtol" in t or "atol" in t:
        return (t.get("rtol", 1e-6), t.get("atol", 1e-12))
    return (1e-6, 1e-6) if t.get("float") else None


def same(a, b, tol):
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b if isinstance(a, bool) and isinstance(b, bool) else False
    if tol and isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=tol[0], abs_tol=tol[1])
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k], tol) for k in a)
    return a == b
