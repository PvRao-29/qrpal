"""Problem discovery, test generation, running code, and complexity fitting."""
import hashlib
import json
import math
import os
import runpy
import subprocess
import sys
import tempfile
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBLEMS_DIR = os.path.join(ROOT, "problems")
CACHE_DIR = os.path.join(ROOT, ".cache")
HARNESS = os.path.join(ROOT, "engine", "harness.py")
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from engine import cpp      # C++ problems: build, run, grade (needs ROOT on the path, hence here)

EXT = {"python": "py", "cpp": "cpp"}        # a problem's language -> the extension of its starter.* and solution.*
_lock = threading.Lock()
_problem_cache = {}
_run_slots = threading.BoundedSemaphore(2)   # at most two solution processes at a time, however fast Run is clicked


# ----------------------------------------------------------------------------- discovery

def parse_frontmatter(text):
    meta, body = {}, text
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            for line in text[3:end].strip().splitlines():
                if ":" in line and not line.strip().startswith("#"):
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"').strip("'")
            body = text[end + 4:].lstrip("\n")
    return meta, body


def _tags(meta):
    return [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]


def _language(meta):
    """`language:` in a problem's frontmatter: "python" (the default) or "cpp"."""
    return "cpp" if meta.get("language", "python").lower() in ("cpp", "c++") else "python"


def problem_language(pdir):
    return _language(parse_frontmatter(open(os.path.join(pdir, "problem.md")).read())[0])


def topic_dir(topic):
    d = os.path.realpath(os.path.join(PROBLEMS_DIR, topic))
    if os.path.dirname(d) != os.path.realpath(PROBLEMS_DIR) or not os.path.isfile(os.path.join(d, "topic.json")):
        raise KeyError(f"no topic {topic}")
    return d


def load_lesson(topic):
    """The topic's from-zero lesson (lesson.md), or "" if it has none."""
    path = os.path.join(topic_dir(topic), "lesson.md")
    return open(path).read() if os.path.isfile(path) else ""


def read_drills(tdir):
    """Concept drill cards for one topic folder: [{"id", "level", "q", "a", "tags"}], or [] if it has none."""
    path = os.path.join(tdir, "drills.json")
    if not os.path.isfile(path):
        return []
    cards = json.load(open(path))
    return [{"id": str(c["id"]), "level": int(c.get("level", 2)), "q": c["q"], "a": c["a"],
             "tags": list(c.get("tags", []))} for c in cards]


def load_drills():
    """Every drill card in syllabus order, each labelled with its topic."""
    out = []
    for t in list_topics():
        for c in read_drills(os.path.join(PROBLEMS_DIR, t["slug"])):
            out.append(c | {"topic": t["slug"], "topic_name": t["name"]})
    return out


def missing_files(pdir):
    """The files a problem folder still lacks (an empty list means it is complete and can be served)."""
    meta, _ = parse_frontmatter(open(os.path.join(pdir, "problem.md")).read())
    ext = "cpp" if _language(meta) == "cpp" else "py"
    need = ["tests.py", f"starter.{ext}", f"solution.{ext}"] + (["driver.cpp"] if ext == "cpp" else [])
    return [f for f in need if not os.path.isfile(os.path.join(pdir, f))]


def incomplete_problems():
    """Problem folders with a problem.md that are not ready (half-written): [(topic/slug, [missing files])]."""
    out = []
    for slug in sorted(os.listdir(PROBLEMS_DIR)):
        tdir = os.path.join(PROBLEMS_DIR, slug)
        if not os.path.isdir(tdir):
            continue
        for p in sorted(os.listdir(tdir)):
            pdir = os.path.join(tdir, p)
            if os.path.isfile(os.path.join(pdir, "problem.md")):
                miss = missing_files(pdir)
                if miss:
                    out.append((f"{slug}/{p}", miss))
    return out


def _order(meta):
    try:
        return int(meta.get("order", 99))
    except ValueError:
        return 99


def list_topics():
    """Every folder in problems/ with a topic.json, in syllabus order, with its complete problems. Folders that are
    still being written (no tests or reference yet) and topics with an unreadable topic.json are left out."""
    out = []
    for slug in sorted(os.listdir(PROBLEMS_DIR)):
        tdir = os.path.join(PROBLEMS_DIR, slug)
        tfile = os.path.join(tdir, "topic.json")
        if not os.path.isfile(tfile):
            continue
        try:
            info = json.load(open(tfile))
        except ValueError:
            continue
        probs = []
        for p in sorted(os.listdir(tdir)):
            pdir = os.path.join(tdir, p)
            if os.path.isfile(os.path.join(pdir, "problem.md")) and not missing_files(pdir):
                meta, _ = parse_frontmatter(open(os.path.join(pdir, "problem.md")).read())
                probs.append({"slug": p, "title": meta.get("title", p), "difficulty": meta.get("difficulty", "Medium"),
                              "order": _order(meta), "tags": _tags(meta), "language": _language(meta)})
        probs.sort(key=lambda x: (x["order"], x["title"]))
        try:
            n_drills = len(read_drills(tdir))
        except (ValueError, KeyError, TypeError):
            n_drills = 0
        out.append({"slug": slug, "name": info.get("name", slug), "order": info.get("order", 99),
                    "tagline": info.get("tagline", ""), "notes": info.get("notes", ""),
                    "refs": info.get("refs", []), "problems": probs,
                    "has_lesson": os.path.isfile(os.path.join(tdir, "lesson.md")), "drills": n_drills})
    out.sort(key=lambda t: (t["order"], t["name"].lower()))
    return out


def problem_dir(topic, slug):
    d = os.path.realpath(os.path.join(PROBLEMS_DIR, topic, slug))
    if not d.startswith(os.path.realpath(PROBLEMS_DIR) + os.sep) or not os.path.isfile(os.path.join(d, "problem.md")):
        raise KeyError(f"no problem {topic}/{slug}")
    return d


def _file_hash(*paths):
    h = hashlib.sha256()
    for p in paths:
        h.update(p.encode())
        if os.path.exists(p):
            h.update(open(p, "rb").read())
    return h.hexdigest()[:16]


def load_tests_module(pdir):
    return runpy.run_path(os.path.join(pdir, "tests.py"), run_name="tests")


def _read_json(path):
    """A cache file's contents, or None if it is missing or unreadable (e.g. half-written by another process)."""
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _write_json(path, data):
    """Write atomically, so a concurrent reader (the server while validate runs) never sees a partial file."""
    tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
    with open(tmp, "w") as f:
        json.dump(data, f)
    os.replace(tmp, path)


def load_notes(topic, slug):
    """The concept notes (derivation, pitfalls, follow-ups) for a problem, or "" if it has none."""
    path = os.path.join(problem_dir(topic, slug), "notes.md")
    return open(path).read() if os.path.isfile(path) else ""


def load_problem(topic, slug, force=False):
    """Returns the full problem dict, including tests with expected values (generated + cached)."""
    pdir = problem_dir(topic, slug)
    meta, body = parse_frontmatter(open(os.path.join(pdir, "problem.md")).read())
    lang = _language(meta)
    ext = EXT[lang]
    files = [os.path.join(pdir, f) for f in ("problem.md", f"starter.{ext}", f"solution.{ext}", "tests.py", "notes.md")]
    if lang == "cpp":       # what runs a C++ problem: its driver and the C++ harness instead of harness.py
        files += [os.path.join(pdir, "driver.cpp"), os.path.join(ROOT, "engine", "spec.py")] + cpp.SOURCES
    else:
        files += [HARNESS, os.path.join(ROOT, "engine", "spec.py")]
    key = _file_hash(*files)
    ck = f"{topic}/{slug}"
    with _lock:
        if not force and ck in _problem_cache and _problem_cache[ck]["_key"] == key:
            return _problem_cache[ck]
    os.makedirs(CACHE_DIR, exist_ok=True)
    cache_file = os.path.join(CACHE_DIR, f"{topic}__{slug}.json")
    data = None if force else _read_json(cache_file)
    if data is not None:
        if data.get("_key") == key:
            data.setdefault("language", lang)       # caches written before problems had a language
            with _lock:
                _problem_cache[ck] = data
            return data

    mod = load_tests_module(pdir)
    tests = mod["tests"]()
    timeout = float(meta.get("timeout", 20))
    need = [i for i, t in enumerate(tests) if "expected" not in t]
    if need:
        solution = open(os.path.join(pdir, f"solution.{ext}")).read()
        r = execute(solution, [tests[i] for i in need], "record", timeout=max(timeout * 3, 60), lang=lang, pdir=pdir)
        if r.get("compile_error"):
            raise RuntimeError(f"{ck}: reference solution failed to {'compile' if lang == 'cpp' else 'import'}:\n{r['compile_error']}")
        for i, res in zip(need, r["results"]):
            if res["status"] != "recorded":
                raise RuntimeError(f"{ck}: reference solution failed on test '{tests[i]['name']}':\n{res.get('error')}")
            tests[i]["expected"] = res["got"]
    for i, t in enumerate(tests):
        t["i"] = i
    data = {
        "_key": key, "topic": topic, "slug": slug, "language": lang,
        "title": meta.get("title", slug), "difficulty": meta.get("difficulty", "Medium"),
        "refs": meta.get("refs", ""), "minutes": int(meta.get("minutes", 20)), "timeout": timeout,
        "tags": _tags(meta), "has_notes": os.path.isfile(os.path.join(pdir, "notes.md")),
        "description": body, "starter": open(os.path.join(pdir, f"starter.{ext}")).read(),
        "tests": tests, "has_scale": "scale" in mod,
        "scale_label": (mod.get("SCALE") or {}).get("label", "n"),
    }
    _write_json(cache_file, data)
    with _lock:
        _problem_cache[ck] = data
    return data


def public_problem(p):
    tests = []
    for t in p["tests"]:
        d = {k: t[k] for k in ("i", "name", "tag", "hidden", "kind")}
        if not t["hidden"]:
            d.update({k: t[k] for k in ("call", "args", "cls", "init", "ops", "expected", "float", "rtol", "atol", "compare") if k in t})
        tests.append(d)
    return {k: v for k, v in p.items() if k not in ("tests", "_key")} | {"tests": tests}


# ----------------------------------------------------------------------------- running

def execute(code, tests, mode, timeout=20, extra=None, lang="python", pdir=None):
    """Run `code` on `tests` in a subprocess. A C++ problem (lang="cpp") also needs its folder, for driver.cpp."""
    if lang == "cpp":
        return cpp.execute(code, pdir, tests, mode, timeout, extra, slots=_run_slots)
    job = {"mode": mode, "tests": tests} | (extra or {})
    with tempfile.TemporaryDirectory() as d:
        sol, jp, out = (os.path.join(d, x) for x in ("solution.py", "job.json", "out.jsonl"))
        open(sol, "w").write(code)
        json.dump(job, open(jp, "w"))
        timed_out, stderr = False, ""
        with _run_slots:
            t0 = time.time()
            try:
                proc = subprocess.run([sys.executable, "-I", HARNESS, sol, jp, out], cwd=d,
                                      capture_output=True, text=True, timeout=timeout)
                stderr = proc.stderr[-3000:]
            except subprocess.TimeoutExpired:
                timed_out = True
        lines = []
        if os.path.exists(out):
            for l in open(out):
                try:
                    lines.append(json.loads(l))
                except ValueError:
                    pass
    if lines and "compile_error" in lines[0]:
        return {"compile_error": lines[0]["compile_error"], "stdout": lines[0].get("stdout", "")}
    if mode == "bench":
        return {"points": lines, "timed_out": timed_out, "elapsed": round(time.time() - t0, 2)}
    results = []
    for k in range(len(tests)):
        if k < len(lines):
            results.append(lines[k])
        else:
            results.append({"status": "tle" if timed_out else "error",
                            "error": f"Time limit exceeded ({timeout:g}s for the whole run)" if timed_out
                            else (stderr or "Process crashed (out of memory?)")})
    return {"results": results, "timed_out": timed_out, "elapsed": round(time.time() - t0, 2)}


def _trim(r, t):
    """Shape a result for the UI (truncate huge op lists around the first mismatch)."""
    r = dict(r)
    r.update(i=t["i"], name=t["name"], tag=t["tag"], hidden=t["hidden"], kind=t["kind"], expected=t["expected"])
    if t["kind"] == "class":
        r.update(cls=t["cls"], init=t["init"], ops=t["ops"])
        if len(t["ops"]) > 60:
            fb = r.get("first_bad") or 0
            lo = max(0, fb - 5)
            r["ops"], r["expected"] = t["ops"][lo:lo + 25], t["expected"][lo:lo + 25]
            if isinstance(r.get("got"), list):
                r["got"] = r["got"][lo:lo + 25]
            r["window"] = [lo, len(t["ops"])]
        if len(json.dumps(r["init"])) > 3000:
            r["init"] = "(large input)"
    else:
        r["call"] = t["call"]
        if len(json.dumps(t["args"])) > 3000:
            r["args"] = "(large input)"
        else:
            r["args"] = t["args"]
        for k in ("expected", "got"):
            if k in r and len(json.dumps(r[k], default=repr)) > 3000:
                r[k] = json.dumps(r[k], default=repr)[:3000] + " …(truncated)"
    return r


def run_user(topic, slug, code, mode):
    p = load_problem(topic, slug)
    tests = [t for t in p["tests"] if mode == "submit" or (not t["hidden"] and t["tag"] != "Stretch")]
    r = execute(code, tests, "test", timeout=p["timeout"], lang=p["language"], pdir=problem_dir(topic, slug))
    if "results" in r:
        r["results"] = [_trim(res, t) for res, t in zip(r["results"], tests)]
    r["mode"] = mode
    return r


# ----------------------------------------------------------------------------- complexity

CLASSES = [
    ("O(1)", lambda n: 1.0),
    ("O(log n)", lambda n: math.log2(max(n, 2))),
    ("O(n)", lambda n: float(n)),
    ("O(n log n)", lambda n: n * math.log2(max(n, 2))),
    ("O(n²)", lambda n: float(n) ** 2),
    ("O(n³)", lambda n: float(n) ** 3),
    ("O(2ⁿ)", lambda n: 2.0 ** n),
]


SPACE_CLASSES = {"O(1)", "O(log n)", "O(n)", "O(n²)"}  # memory is too noisy to tell n from n log n


def fit(points, key, floor):
    """Pick the complexity class whose shape best matches the measurements (least squares in log space)."""
    pts = [(p["n"], p[key]) for p in points if p.get("status") == "ok" and p.get(key) is not None]
    if len(pts) < 3:
        return None
    if all(v <= floor for _, v in pts):
        return {"label": "O(1)", "note": "too small to measure"}
    pts = [(n, max(v, floor)) for n, v in pts]
    scored = []
    for label, f in CLASSES:
        if label == "O(2ⁿ)" and max(n for n, _ in pts) > 40:
            continue
        if key == "mem" and label not in SPACE_CLASSES:
            continue
        logs = [math.log(v) - math.log(f(n)) for n, v in pts]
        c = sum(logs) / len(logs)
        err = sum((x - c) ** 2 for x in logs) / len(logs)
        scored.append((label, err, math.exp(c)))
    # measurements are noisy: prefer the simplest class that fits almost as well as the best one
    min_err = min(e for _, e, _ in scored)
    best = next(s for s in scored if s[1] <= min_err * 1.6 + 0.004)
    # growth exponent between first and last point, as a sanity number
    (n0, v0), (n1, v1) = pts[0], pts[-1]
    slope = math.log(v1 / v0) / math.log(n1 / n0) if n1 != n0 and v0 > 0 else None
    return {"label": best[0], "err": round(best[1], 4), "c": best[2], "slope": round(slope, 2) if slope is not None else None}


def complexity(topic, slug, code):
    pdir = problem_dir(topic, slug)
    lang = problem_language(pdir)
    solution = os.path.join(pdir, "solution." + EXT[lang])
    mod = load_tests_module(pdir)
    if "scale" not in mod:
        return {"error": "This problem has no scaling benchmark yet."}
    cfg = mod.get("SCALE") or {}
    sizes = cfg.get("sizes", [500, 1000, 2000, 4000, 8000, 16000, 32000])
    specs = []
    for n in sizes:
        s = mod["scale"](n)
        s["n"] = n
        specs.append(s)
    extra = {"budget": cfg.get("budget", 20), "max_single": cfg.get("max_single", 1.5)}

    ref_key = _file_hash(solution, os.path.join(pdir, "tests.py"),
                         *([os.path.join(pdir, "driver.cpp")] + cpp.SOURCES if lang == "cpp" else [HARNESS]))
    ref_file = os.path.join(CACHE_DIR, f"{topic}__{slug}__bench.json")
    ref = None
    d = _read_json(ref_file)
    if d is not None and d.get("_key") == ref_key:
        ref = d
    if ref is None:
        ref = execute(open(solution).read(), specs, "bench", timeout=60, extra=extra, lang=lang, pdir=pdir)
        if "points" in ref:     # a reference that could not be built (no C++ compiler yet) is not worth remembering
            ref["_key"] = ref_key
            os.makedirs(CACHE_DIR, exist_ok=True)
            _write_json(ref_file, ref)

    mine = execute(code, specs, "bench", timeout=extra["budget"] + 15, extra=extra, lang=lang, pdir=pdir)
    if mine.get("compile_error"):
        return {"compile_error": mine["compile_error"]}
    out = {"label": cfg.get("label", "n"), "per_op": cfg.get("per_op", False), "sizes": sizes}
    for name, r in (("mine", mine), ("ref", ref)):
        pts = r.get("points", [])
        errors = [p.get("error") for p in pts if p.get("status") == "error"]
        out[name] = {"points": [p for p in pts if p.get("status") == "ok"],
                     "time": fit(pts, "time", 2e-6), "space": fit(pts, "mem", 256),
                     "error": errors[0] if errors else None, "timed_out": r.get("timed_out")}
    return out
