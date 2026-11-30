"""How a result is compared with the expected value: the one definition of "equal" for every problem.

The learner's process (engine/harness.py for Python, the qrpal.hpp binary for C++) only records what the code
returned; it never sees the expected values. Grading happens afterwards, in the server's process, with grade().

    grade(r, t, mode)   sets r["status"] ("pass" / "fail", or "recorded" in record mode) and, for a class test,
                        r["first_bad"], the index of the first op whose result differs
"""
import json
import math


def _key(v):
    """A total order on JSON values that sorts numbers by value (not by their text), so that an unordered list of
    floats lines up element by element with the expected one before tolerances are applied."""
    if v is None:
        return (0, 0.0)
    if isinstance(v, bool):
        return (1, float(v))
    if isinstance(v, (int, float)):
        return (2, float(v))
    if isinstance(v, str):
        return (3, v)
    if isinstance(v, list):
        return (4, tuple(_key(x) for x in v))
    return (5, json.dumps(v, sort_keys=True, default=repr))


def canon(x, how):
    if how == "unordered" and isinstance(x, list):
        return sorted(x, key=_key)
    if how == "unordered_deep" and isinstance(x, list):
        return sorted((canon(v, how) for v in x), key=_key)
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


def equal(got, expected, how, tol):
    """got == expected under the test's comparison mode and tolerance. For an unordered answer, sorting can still
    pair elements wrongly when two of them are within tolerance of each other (pairs with nearly equal first
    components), so a failed sorted comparison falls back to matching each expected element with an unused
    equal one."""
    a, b = canon(got, how), canon(expected, how)
    if same(a, b, tol):
        return True
    if how in ("unordered", "unordered_deep") and tol and isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        used = [False] * len(a)
        for y in b:
            j = next((j for j, x in enumerate(a) if not used[j] and same(x, y, tol)), None)
            if j is None:
                return False
            used[j] = True
        return True
    return False


def grade(r, t, mode):
    """Grade one recorded result r against test t (mode "test"), or mark it recorded (mode "record")."""
    is_class = t["kind"] == "class"
    if is_class:
        r["first_bad"] = None
    if mode == "record":
        r["status"] = "recorded"
        return
    how, tol, got, expected = t.get("compare"), tolerance(t), r.get("got"), t["expected"]
    if not is_class:
        ok = equal(got, expected, how, tol)
    else:   # one result per op: find the first that differs
        got = got if isinstance(got, list) else []
        n = len(expected) if isinstance(expected, list) else 0
        r["first_bad"] = next((j for j in range(max(len(got), n)) if j >= len(got) or j >= n
                               or not equal(got[j], expected[j], how, tol)), None)
        ok = r["first_bad"] is None
    r["status"] = "pass" if ok else "fail"
