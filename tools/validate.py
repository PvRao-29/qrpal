#!/usr/bin/env python3
"""Validate problems: generates expected outputs from each reference solution, then checks
that the reference passes its own tests, the starter compiles, and the scaling benchmark runs.
C++ problems (language: cpp) go through the same checks; their starter must compile with driver.cpp.

    python3 tools/validate.py                      # everything
    python3 tools/validate.py regression           # one topic
    python3 tools/validate.py regression/ols-fit   # one problem
    python3 tools/validate.py --no-bench           # skip complexity benchmarks
    python3 tools/validate.py --verify-report      # which problems have an independent oracle (verify.py)

Independent verification. The expected values are recorded from solution.py, so a wrong reference would grade
itself as right. Two things guard against that: values pinned in tests.py with expected=, and verify.py, an
oracle written by a *different method* (enumeration, exact fractions, a DP, a seeded simulation, a plain model of
a data structure). verify.py defines the same functions or classes the tests call; every test, hidden ones
included, is run through it and must agree with the reference. Optional in verify.py:
    covers(test) -> bool     skip tests the oracle is too slow for (brute force on big inputs)
    TOLERANCE = {...}        rtol / atol for comparing with the oracle (a simulation needs a loose one)
    check(ref) -> [str]      property checks on the reference module (invariants); each string is a failure
"""
import os, re, sys, json, ast, textwrap, runpy, math, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import core
from engine.compare import equal, tolerance

args = [a for a in sys.argv[1:] if not a.startswith("--")]
bench = "--no-bench" not in sys.argv
report = "--verify-report" in sys.argv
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


def norm(x):
    """What the harness does to a returned value before it is compared: tuples become lists, and so on."""
    if isinstance(x, (list, tuple)):
        return [norm(v) for v in x]
    if isinstance(x, (set, frozenset)):
        return sorted((norm(v) for v in x), key=lambda v: json.dumps(v, sort_keys=True, default=repr))
    if isinstance(x, dict):
        return {str(k): norm(v) for k, v in x.items()}
    if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
        return repr(x)
    return x


def pinned_by_model(pdir):
    """True if tests.py pins expected= on every test and never loads the reference: the answers then come from
    tests.py alone (a plain Python model, exact arithmetic, or values worked out by hand), and the reference is
    checked against all of them. The C++ problems are built this way; it counts as an independent oracle."""
    src = open(os.path.join(pdir, "tests.py")).read()
    if re.search(r"import solution|from solution|solution\.(py|cpp)['\"]|run_path", src):
        return False
    raw = core.load_tests_module(pdir)["tests"]()
    return bool(raw) and all("expected" in t for t in raw)


def verify(pdir, tests):
    """Run every test through verify.py and compare with the recorded expected values.
    Returns (n checked, n tests, [issues]) or None if the problem has no verify.py."""
    path = os.path.join(pdir, "verify.py")
    if not os.path.isfile(path):
        return None
    try:
        oracle = runpy.run_path(path, run_name="verify")
    except Exception as e:
        return 0, len(tests), [f"verify.py raises on import: {type(e).__name__}: {e}"]
    covers, tol_override, issues, n = oracle.get("covers", lambda t: True), oracle.get("TOLERANCE"), [], 0
    for t in tests:
        if t.get("grade") or not covers(t):
            continue
        name = t.get("call") or t.get("cls")
        if name not in oracle:
            issues.append(f"verify.py has no '{name}'")
            break
        try:
            if t["kind"] == "function":
                got = norm(oracle[name](*json.loads(json.dumps(t["args"]))))
            else:
                obj = oracle[name](*json.loads(json.dumps(t["init"])))
                got = [norm(getattr(obj, m)(*a)) for m, a in json.loads(json.dumps(t["ops"]))]
        except Exception as e:
            issues.append(f"oracle raised on '{t['name']}': {type(e).__name__}: {e}")
            continue
        n += 1
        tol = tolerance(tol_override) if tol_override else tolerance(t)
        if not equal(got, t["expected"], t.get("compare"), tol):
            issues.append(f"oracle disagrees on '{t['name']}': reference {json.dumps(t['expected'], default=repr)[:200]}, "
                          f"oracle {json.dumps(got, default=repr)[:200]}")
    if "check" in oracle and os.path.isfile(os.path.join(pdir, "solution.py")):
        try:
            ref = runpy.run_path(os.path.join(pdir, "solution.py"), run_name="solution")
            issues += [f"property check failed: {m}" for m in oracle["check"](ref)]
        except Exception as e:
            issues.append(f"property checks raised: {type(e).__name__}: {e}")
    return n, len(tests), issues


if report:
    have, missing = [], []
    for topic, slug in targets:
        pd = core.problem_dir(topic, slug)
        (have if os.path.isfile(os.path.join(pd, "verify.py")) or pinned_by_model(pd) else missing).append(f"{topic}/{slug}")
    by_topic = {}
    for k in missing:
        by_topic.setdefault(k.split("/")[0], []).append(k.split("/")[1])
    print(f"{len(have)} of {len(targets)} problems have an independent oracle (verify.py, or a model in tests.py pinning every test).")
    for t, ps in by_topic.items():
        print(f"  {t}: missing {len(ps)}: {', '.join(ps)}")
    sys.exit(0)

bad = 0
n_verified = 0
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
    exact = [t["name"] for t in tests if not t.get("grade") and has_float(t["expected"]) and not (t.get("float") or "rtol" in t or "atol" in t)]
    if exact:
        issues.append(f"float answers compared exactly (add float=True or rtol=): {exact}")
    entries = {t.get("call") or t.get("cls") for t in tests}
    for e in entries:
        if e and e not in p["starter"]:
            issues.append(f"starter.{ext} doesn't define '{e}'")
    sol = open(os.path.join(pdir, f"solution.{ext}")).read()
    r = core.execute(sol, tests, "test", timeout=max(p["timeout"] * 3, 60), **run)
    results = r.get("results", [])
    failed = [t["name"] for t, res in zip(tests, results) if res.get("status") not in ("pass", "graded")]
    if not r.get("compile_error") and (len(results) != len(tests) or [res.get("i") for res in results] != list(range(len(tests)))):
        issues.append(f"the run returned {len(results)} results for {len(tests)} tests")
    mod = core.load_tests_module(pdir)
    for t, res in zip(tests, results):      # research tests: the reference must pass its own graders
        if t.get("grade") and res.get("status") == "graded":
            g = core.grade(mod, t, res.get("got"))
            if not g["ok"]:
                failed.append(t["name"])
                notes.append(f"reference fails grader on '{t['name']}': {g['summary']} "
                             + "; ".join(f"{c['name']}={c['value']} (need {c['need']})" for c in g["checks"] if not c["ok"]))
    if p.get("perf") and not r.get("compile_error") and not failed:
        try:
            sp = core.measure_speedup(sol, pdir)
            if sp.get("error"):
                issues.append(f"speed benchmark failed: {sp['error']}")
            elif sp["speedup"] < p["perf"] * 1.15:
                issues.append(f"reference is only {sp['speedup']:.2f}x the baseline; the target {p['perf']:g}x needs a 15% margin")
            else:
                notes.append(f"reference speedup {sp['speedup']:.2f}x (target {p['perf']:g}x)")
            base = core.execute(open(os.path.join(pdir, "baseline.cpp")).read(), tests, "test", timeout=max(p["timeout"] * 3, 60), **run)
            bfail = [t["name"] for t, res in zip(tests, base.get("results", [])) if res.get("status") != "pass"]
            if base.get("compile_error") or bfail:
                issues.append(f"baseline.cpp must be correct (only slow): {base.get('compile_error') or bfail}")
        except Exception as e:
            issues.append(f"speed benchmark failed: {type(e).__name__}: {e}")
    v = verify(pdir, tests)
    if v is None and pinned_by_model(pdir):
        v = (len(tests), len(tests), [], "pinned")
    if v is None:
        notes.append("no verify.py: the expected values beyond the pinned ones come from the reference alone")
    else:
        n_verified += 1
        issues += v[2]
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
    vtxt = (f", all {v[1]} pinned by the model in tests.py" if len(v) > 3 else f", {v[0]}/{v[1]} verified independently") if v else ""
    print(f"{status} {key}: {len(tests)} tests ({sum(t['hidden'] for t in tests)} hidden){vtxt}{cx}")
    for i in issues: print(f"     ✗ {i}")
    for n in notes: print(f"     · {n}")
# ---- concepts: every tag belongs to a concept (problems/concepts.json), every named concept exists
concepts = core.load_concepts()
tag_owner = {g: c["id"] for c in concepts for g in c["tags"]}
ids = {c["id"] for c in concepts}
topic_slugs = {t["slug"] for t in core.list_topics()}
c_issues = [f"concept '{c['id']}' has unknown home topic '{c['home']}'" for c in concepts if c["home"] not in topic_slugs]
unmapped = {}
for t in core.list_topics():
    if args and not any(a == t["slug"] or a.startswith(t["slug"] + "/") for a in args):
        continue
    for p in t["problems"]:
        for g in p["tags"]:
            if g not in tag_owner:
                unmapped.setdefault(g, []).append(f"{t['slug']}/{p['slug']}")
        c_issues += [f"{t['slug']}/{p['slug']}: unknown concept '{c}' in concepts:" for c in p["concepts"] if c not in ids]
if c_issues:
    bad += 1
    print("FAIL concepts")
    for i in c_issues: print(f"     ✗ {i}")
for g, ps in sorted(unmapped.items()):
    print(f"     · tag '{g}' ({', '.join(ps[:3])}) is in no concept: add it to problems/concepts.json")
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
print(f"\n{n_verified} of {len(targets)} problems checked against an independent oracle (verify.py, or a model in tests.py pinning every test)")
print("\nall valid" if not bad else f"\n{bad} with issues")
sys.exit(1 if bad else 0)
