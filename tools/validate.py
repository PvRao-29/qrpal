#!/usr/bin/env python3
"""Validate problems: generates expected outputs from each reference solution, then checks
that the reference passes its own tests, the starter compiles, and the scaling benchmark runs.
C++ problems (language: cpp) go through the same checks; their starter must compile with driver.cpp.

    python3 tools/validate.py                      # everything
    python3 tools/validate.py regression           # one topic
    python3 tools/validate.py regression/ols-fit   # one problem
    python3 tools/validate.py --no-bench           # skip complexity benchmarks
"""
import os, sys, json, ast, textwrap
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import core

args = [a for a in sys.argv[1:] if not a.startswith("--")]
bench = "--no-bench" not in sys.argv
targets = []
for t in core.list_topics():
    for p in t["problems"]:
        key = f"{t['slug']}/{p['slug']}"
        if not args or any(key == a or t["slug"] == a for a in args):
            targets.append((t["slug"], p["slug"]))
if not targets:
    sys.exit(f"nothing matched {args}")

def indent(text):          # compiler output under an issue line
    return textwrap.indent(text.strip(), "       ")


def has_float(x):
    if isinstance(x, float):
        return True
    if isinstance(x, list):
        return any(has_float(v) for v in x)
    if isinstance(x, dict):
        return any(has_float(v) for v in x.values())
    return False


bad = 0
for key, miss in core.incomplete_problems():
    if not args or any(key == a or key.split("/")[0] == a for a in args):
        print(f"FAIL {key}: incomplete problem folder, missing {', '.join(miss)} (the app hides it until it is complete)")
        bad += 1
for topic, slug in targets:
    key = f"{topic}/{slug}"
    issues, notes = [], []
    try:
        p = core.load_problem(topic, slug, force=True)
    except Exception as e:
        print(f"FAIL {key}\n     {e}"); bad += 1; continue
    pdir = core.problem_dir(topic, slug)
    for f in ("title", "difficulty", "tags"):
        if not p.get(f) or p.get(f) == slug:
            issues.append(f"problem.md frontmatter missing '{f}'")
    if not p["has_notes"]:
        notes.append("no notes.md (concept notes)")
    if p["difficulty"] not in ("Easy", "Medium", "Hard"):
        issues.append("difficulty must be Easy, Medium or Hard")
    cpp = p["language"] == "cpp"
    ext = core.EXT[p["language"]]
    run = dict(lang=p["language"], pdir=pdir)
    if cpp and "qrpal" in p["starter"]:
        issues.append("starter.cpp must be standard C++ only: qrpal.hpp belongs in driver.cpp")
    try:
        if not cpp:     # a C++ starter is checked further down, by compiling it with the driver
            ast.parse(p["starter"])
    except SyntaxError as e:
        issues.append(f"starter.py does not parse: {e}")
    tests = p["tests"]
    names = [t["name"] for t in tests]
    if len(set(names)) != len(names):
        issues.append("duplicate test names")
    if sum(1 for t in tests if not t["hidden"] and t["tag"] != "Stretch") < 2:
        issues.append("need at least 2 visible tests")
    if not any(t["hidden"] for t in tests):
        issues.append("no hidden tests: without hidden parameter sets the visible answers can be hard-coded")
    exact = [t["name"] for t in tests if has_float(t["expected"]) and not (t.get("float") or "rtol" in t or "atol" in t)]
    if exact:
        issues.append(f"float answers compared exactly (add float=True or rtol=): {exact}")
    entries = {t.get("call") or t.get("cls") for t in tests}
    for e in entries:
        if e and e not in p["starter"]:
            issues.append(f"starter.{ext} doesn't define '{e}'")
    sol = open(os.path.join(pdir, f"solution.{ext}")).read()
    r = core.execute(sol, tests, "test", timeout=max(p["timeout"] * 3, 60), **run)
    failed = [t["name"] for t, res in zip(tests, r.get("results", [])) if res.get("status") != "pass"]
    if cpp and r.get("compile_error"):
        issues.append("solution.cpp does not compile with driver.cpp:\n" + indent(r["compile_error"]))
    elif r.get("compile_error") or failed:
        issues.append(f"reference fails its own tests: {failed or r.get('compile_error')}")
    slow = [(t["name"], res.get("ms")) for t, res in zip(tests, r.get("results", [])) if (res.get("ms") or 0) > p["timeout"] * 1000 / 3]
    if slow:
        notes.append(f"slow reference tests (vs {p['timeout']:g}s limit): {slow}")
    starter = core.execute(p["starter"], tests[:1], "test", timeout=20, **run)
    if cpp and starter.get("compile_error"):
        issues.append("starter.cpp does not compile with driver.cpp:\n" + indent(starter["compile_error"]))
    elif starter.get("compile_error"):
        issues.append("starter.py raises on import:\n" + starter["compile_error"])
    elif cpp and "not implemented" not in (starter["results"][0].get("error") or ""):
        notes.append('starter.cpp should fail by throwing std::logic_error("not implemented"); its first test: '
                     + str(starter["results"][0].get("error") or starter["results"][0]["status"]))
    cx = ""
    if bench and p["has_scale"]:
        c = core.complexity(topic, slug, sol)
        if c.get("error") or c.get("compile_error") or c["ref"].get("error"):
            issues.append(f"benchmark failed: {c.get('error') or c.get('compile_error') or c['ref'].get('error')}")
        else:
            pts = c["ref"]["points"]
            t, s = c["ref"]["time"] or {}, c["ref"]["space"] or {}
            cx = f"  ref time {t.get('label')} space {s.get('label')} ({len(pts)} sizes)"
            if len(pts) < 4:
                notes.append(f"benchmark only measured {len(pts)} sizes; use smaller/more sizes")
    status = "FAIL" if issues else "ok  "
    bad += bool(issues)
    print(f"{status} {key}: {len(tests)} tests ({sum(t['hidden'] for t in tests)} hidden){cx}")
    for i in issues: print(f"     ✗ {i}")
    for n in notes: print(f"     · {n}")
# ---- topic content: lesson.md and drills.json
for t in core.list_topics():
    if args and not any(a == t["slug"] or a.startswith(t["slug"] + "/") for a in args):
        continue
    tdir, issues, notes = core.topic_dir(t["slug"]), [], []
    if not t["has_lesson"]:
        notes.append("no lesson.md")
    if not os.path.isfile(os.path.join(tdir, "drills.json")):
        notes.append("no drills.json")
    else:
        try:
            cards = core.read_drills(tdir)
            ids = [c["id"] for c in cards]
            if len(set(ids)) != len(ids):
                issues.append("drills.json has duplicate ids")
            for c in cards:
                if c["level"] not in (1, 2, 3):
                    issues.append(f"drill '{c['id']}': level must be 1, 2 or 3")
                if not str(c["q"]).strip() or not str(c["a"]).strip():
                    issues.append(f"drill '{c['id']}': empty question or answer")
        except Exception as e:
            issues.append(f"drills.json is invalid: {type(e).__name__}: {e}")
    bad += bool(issues)
    print(f"{'FAIL' if issues else 'ok  '} {t['slug']} (topic): lesson {'yes' if t['has_lesson'] else 'no'}, {t['drills']} drills")
    for i in issues: print(f"     ✗ {i}")
    for n in notes: print(f"     · {n}")
# ---- engine: C++ results are graded with engine/compare.py, which must match the functions in engine/harness.py
def defs(path):
    tree = ast.parse(open(os.path.join(ROOT, "engine", path)).read())
    return {n.name: ast.dump(n) for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ("canon", "tolerance", "same")}
if defs("compare.py") != defs("harness.py"):
    bad += 1
    print("FAIL engine: canon / tolerance / same differ between engine/compare.py and engine/harness.py; copy them across")
print("\nall valid" if not bad else f"\n{bad} with issues")
sys.exit(1 if bad else 0)
