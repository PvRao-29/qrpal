#!/usr/bin/env python3
"""QRPal — local practice server for quant research interviews.

    python3 server.py            # then open http://localhost:8765
    PORT=9000 python3 server.py

No dependencies beyond the Python 3.9+ standard library.
"""
import json
import os
import shutil
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote

from engine import core

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("PORT", 8765))
PROBES = os.path.join(ROOT, "probes")
WORK = os.path.join(ROOT, "work")
os.makedirs(PROBES, exist_ok=True)
os.makedirs(WORK, exist_ok=True)
probe_lock = threading.Lock()

# ---------------------------------------------------------------------------- saved progress
# Everything the browser remembers (solved problems, review schedule, drill history, code, timers, theme, layout) is
# a flat key -> JSON value map. The browser keeps a copy for speed; this file is the copy that survives.
PROGRESS = os.path.join(ROOT, "progress")
STATE_FILE = os.path.join(PROGRESS, "state.json")
BACKUPS = os.path.join(PROGRESS, "backups")
state_lock = threading.Lock()
os.makedirs(PROGRESS, exist_ok=True)   # per-user and local only: progress/ is gitignored, never committed


def load_state():
    for path in (STATE_FILE, STATE_FILE + ".bak"):
        try:
            data = json.load(open(path))
            if isinstance(data, dict):
                return data
        except (OSError, ValueError):
            pass
    return {}


state = load_state()


def save_state():
    """Write atomically; before the first write of each day, keep a dated copy (the last 14 are kept)."""
    os.makedirs(BACKUPS, exist_ok=True)
    if os.path.exists(STATE_FILE):
        day = os.path.join(BACKUPS, time.strftime("state-%Y-%m-%d.json"))
        if not os.path.exists(day):
            shutil.copyfile(STATE_FILE, day)
            for old in sorted(f for f in os.listdir(BACKUPS) if f.startswith("state-"))[:-14]:
                os.remove(os.path.join(BACKUPS, old))
        shutil.copyfile(STATE_FILE, STATE_FILE + ".bak")
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f, separators=(",", ":"))
    os.replace(tmp, STATE_FILE)


def update_state(changes):
    """changes: {key: value}; a null value deletes the key."""
    if not isinstance(changes, dict):
        raise ValueError("expected {\"set\": {key: value}}")
    with state_lock:
        for k, v in changes.items():
            if not isinstance(k, str) or len(k) > 500:
                continue
            if v is None:
                state.pop(k, None)
            else:
                state[k] = v
        save_state()
        return len(state)

LEVELS = {
    "nudge": "One-line nudge. No spoilers, no formulas, no code.",
    "concept": "Teach the concept this problem tests (definition, key theorem, intuition) without solving the problem.",
    "hint": "A concrete hint: the idea to try or the step that's wrong. Don't give the derivation or the fix.",
    "debug": "Find why the answer is wrong. Say whether it's the math or the code, and point to the smallest error first.",
    "complexity": "Explain the time and space complexity of the candidate's code and whether it can be improved.",
    "review": "Act like the interviewer: feedback on the reasoning, correctness, edge cases, clarity, and the follow-ups they'd ask next.",
    "approach": "Outline the derivation or algorithm in steps. No final formula, no full solution.",
    "solution": "Show the full derivation and a clean solution, with the intuition and complexity.",
}


def short(x, n=300):
    s = json.dumps(x, default=repr)
    return s if len(s) <= n else s[:n] + f"... ({len(s)} chars)"


def write_probe(body):
    p = core.load_problem(body["topic"], body["slug"])
    level = body.get("level", "hint")
    blind = bool(body.get("blind"))
    res = body.get("last_run") or {}
    lines = [f"# Probe: {p['title']} ({body['topic']})", "",
             f"- problem: problems/{body['topic']}/{body['slug']}/problem.md",
             f"- time on clock: {body.get('elapsed', '?')}",
             *(["- **blind mode**: the candidate does not see the title, topic or tags. Don't name the topic or the "
                "technique below the approach level: recognising it is the skill being trained."] if blind else []),
             *([f"- grading: research (scored on hidden data by a grader in tests.py)"] if p.get("kind") == "research" else []),
             *([f"- grading: performance (must be {p['perf']:g}x faster than baseline.cpp, after passing every test)"] if p.get("perf") else []),
             f"- help level: **{level}** — {LEVELS.get(level, '')}", "",
             "## Candidate's note", body.get("note") or "(none)", "",
             "## Candidate's code", "```" + p["language"], body.get("code", ""), "```", "", "## Last run"]
    if not res:
        lines.append("(not run yet)")
    elif res.get("compile_error"):
        lines += ["compile error:", "```", res["compile_error"].strip(), "```"]
    else:
        lines.append(f"mode: {res.get('mode')}, {sum(r.get('status') == 'pass' for r in res.get('results', []))}/{len(res.get('results', []))} passed")
        for r in res.get("results", []):
            line = f"- [{str(r.get('status')).upper()}] {r.get('name')} ({r.get('tag')})"
            if r.get("grade"):          # research test: the grader's verdict and checks
                g = r["grade"]
                line += f"\n    grader: {g.get('summary', '')}"
                for c in g.get("checks", []):
                    v = f" = {c['value']}" if c.get("value") is not None else ""
                    need = f" (need {c['need']})" if c.get("need") is not None else ""
                    line += f"\n      [{'ok' if c['ok'] else 'FAIL'}] {c['name']}{v}{need}"
                if r.get("ref_grade"):
                    line += f"\n    reference pipeline: {r['ref_grade'].get('summary', '')}"
                lines.append(line)
                continue
            if r.get("perf"):           # performance row: measured against baseline.cpp
                pf = r["perf"]
                line += (f"\n    candidate {pf['mine_ms']:.3f} ms, baseline {pf['base_ms']:.3f} ms, speedup {pf['speedup']:.2f}x, "
                         f"target {pf['target']:g}x")
                lines.append(line)
                continue
            if r.get("status") != "pass":
                if r.get("kind") == "function":
                    line += f"\n    input: {r.get('call')}({short(r.get('args'), 200)[1:-1] if isinstance(r.get('args'), list) else r.get('args')})"
                if r.get("first_bad") is not None:
                    line += f"\n    first wrong op index: {r['first_bad']}"
                line += f"\n    expected: {short(r.get('expected'))}\n    got: {short(r.get('got'))}"
                if r.get("error"):
                    line += "\n    error: " + r["error"].strip().splitlines()[-1]
            lines.append(line)
    cx = body.get("complexity")
    if cx and cx.get("mine"):
        lines += ["", "## Measured complexity",
                  f"- candidate: time {((cx['mine'].get('time') or {}).get('label'))}, space {((cx['mine'].get('space') or {}).get('label'))}",
                  f"- reference: time {((cx['ref'].get('time') or {}).get('label'))}, space {((cx['ref'].get('space') or {}).get('label'))}"]
    text = "\n".join(lines) + "\n"
    with probe_lock:
        n = len([f for f in os.listdir(PROBES) if f.endswith(".md")]) + 1
        path = os.path.join(PROBES, f"probe_{n:03d}.md")
        open(path, "w").write(text)
        with open(os.path.join(PROBES, "probe.log"), "a") as f:
            f.write(f"PROBE {n} [{body['topic']}/{body['slug']}] level={level} -> {os.path.relpath(path, ROOT)}\n")
    prompt = ("I'm practicing a quant research interview problem. Please help at this level: "
              f"{level} — {LEVELS.get(level, '')}\n\n## Problem\n{p['description']}\n\n" + text)
    return n, prompt


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body, default=repr).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def guard(self, fn):
        try:
            return fn()
        except KeyError as e:
            return self.send(404, {"error": str(e)})
        except Exception as e:
            traceback.print_exc()
            return self.send(500, {"error": f"{type(e).__name__}: {e}"})

    def do_GET(self):
        path = unquote(self.path.split("?")[0])
        if path in ("/", "/index.html"):
            return self.send(200, open(os.path.join(ROOT, "app", "index.html"), "rb").read(), "text/html; charset=utf-8")
        if path == "/api/state":
            with state_lock:
                return self.send(200, dict(state))
        if path == "/api/topics":
            return self.guard(lambda: self.send(200, core.list_topics()))
        if path.startswith("/api/problem/"):
            parts = path.split("/")[3:]
            if len(parts) == 2:
                return self.guard(lambda: self.send(200, core.public_problem(core.load_problem(*parts))))
        if path == "/api/concepts":
            return self.guard(lambda: self.send(200, core.load_concepts()))
        if path == "/api/drills":
            return self.guard(lambda: self.send(200, core.load_drills()))
        if path.startswith("/api/lesson/"):
            parts = path.split("/")[3:]
            if len(parts) == 1:
                return self.guard(lambda: self.send(200, {"lesson": core.load_lesson(parts[0])}))
        if path.startswith("/api/data/"):          # a research problem's training data, as a CSV download
            parts = path.split("/")[3:]
            if len(parts) == 4 and parts[2].isdigit():
                def go():
                    text = core.data_file(parts[0], parts[1], int(parts[2]), parts[3]).encode()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/csv; charset=utf-8")
                    self.send_header("Content-Disposition", f'attachment; filename="{parts[1]}-{parts[3]}"')
                    self.send_header("Content-Length", str(len(text)))
                    self.end_headers()
                    self.wfile.write(text)
                return self.guard(go)
        if path.startswith("/api/notes/"):
            parts = path.split("/")[3:]
            if len(parts) == 2:
                return self.guard(lambda: self.send(200, {"notes": core.load_notes(*parts)}))
        self.send(404, {"error": "not found"})

    def do_POST(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except ValueError:
            return self.send(400, {"error": "bad json"})
        if self.path == "/api/state":
            return self.guard(lambda: self.send(200, {"ok": True, "keys": update_state(body.get("set"))}))
        topic, slug = body.get("topic", ""), body.get("slug", "")

        def save():  # only called after problem_dir() has checked that topic/slug is a real problem
            d = os.path.join(WORK, topic)
            os.makedirs(d, exist_ok=True)
            ext = core.EXT[core.problem_language(core.problem_dir(topic, slug))]     # .py, or .cpp for a C++ problem
            open(os.path.join(d, f"{slug}.{ext}"), "w").write(body.get("code", ""))

        if self.path == "/api/run":
            def go():
                core.problem_dir(topic, slug)
                save()
                return self.send(200, core.run_user(topic, slug, body.get("code", ""), body.get("mode", "run")))
            return self.guard(go)
        if self.path == "/api/complexity":
            def go():
                core.problem_dir(topic, slug)
                save()
                return self.send(200, core.complexity(topic, slug, body.get("code", "")))
            return self.guard(go)
        if self.path == "/api/asm":
            def go():
                core.problem_dir(topic, slug)
                save()
                return self.send(200, core.assembly(topic, slug, body.get("code", "")))
            return self.guard(go)
        if self.path == "/api/probe":
            def go():
                core.problem_dir(topic, slug)
                save()
                n, prompt = write_probe(body)
                return self.send(200, {"probe": n, "prompt": prompt})
            return self.guard(go)
        self.send(404, {"error": "not found"})


if __name__ == "__main__":
    if sys.version_info < (3, 9):
        sys.exit("Python 3.9+ required")
    open(os.path.join(PROBES, "probe.log"), "a").close()
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"QRPal running at http://localhost:{PORT}  (Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
