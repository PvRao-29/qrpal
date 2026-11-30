"""C++ problems: build the learner's solution.cpp against the problem's driver.cpp, run it, grade what it returned.

The binary (its harness is engine/cpp/qrpal.hpp) reads the job file engine/harness.py reads and writes one JSON
line per test with the value the code returned. Grading happens here, with engine/compare.py, so that Python and
C++ problems share one definition of "equal".

    build(code, driver_path, checked)                  -> (path of the binary, None) or (None, compiler errors)
    execute(code, pdir, tests, mode, timeout, extra)   -> the same dict shapes as engine.core.execute
"""
import contextlib
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

from engine import compare

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INCLUDE = os.path.join(ROOT, "engine", "cpp")
HEADER = os.path.join(INCLUDE, "qrpal.hpp")
BUILD_DIR = os.path.join(ROOT, ".cache", "cpp")
# engine files that decide what a C++ run returns (engine.core puts them in a problem's cache key)
SOURCES = [HEADER, os.path.abspath(__file__), os.path.join(ROOT, "engine", "compare.py")]

FLAGS = ["-std=c++20", "-O2", "-pthread", "-Werror=return-type"]
# Graded runs also switch on the standard library's own checks: an out-of-range index, an invalid iterator or
# an empty optional stops the program at once instead of returning garbage. (Sanitizers are not used.)
CHECKED = ["-D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_EXTENSIVE", "-D_GLIBCXX_ASSERTIONS"]
COMPILE_TIMEOUT = 60    # seconds
KEEP_BUILDS = 60        # binaries kept in .cache/cpp, most recently used first
SPEC_KEYS = ("kind", "call", "args", "cls", "init", "ops", "n")     # what the binary needs from a test

NO_COMPILER = """No C++ compiler found. This problem is solved in C++ and needs clang++ or g++ (C++20).
  macOS:  xcode-select --install        (the Xcode Command Line Tools)
  Linux:  install g++, e.g. sudo apt install g++
To pick a specific compiler, set CXX=/path/to/compiler before starting the server."""

_compiler = None
_compile_slots = threading.BoundedSemaphore(2)


# ----------------------------------------------------------------------------- compiling

def compiler():
    """(command, version text) of the C++ compiler: $CXX, else clang++, else g++. None if none of them works."""
    global _compiler
    if _compiler is None:
        for name in filter(None, [os.environ.get("CXX"), "clang++", "g++"]):
            argv = shlex.split(name)
            # macOS ships /usr/bin/clang++ and g++ as stubs that open an install dialog when the tools are missing
            if sys.platform == "darwin" and shutil.which(argv[0]) == "/usr/bin/" + argv[0] and \
                    subprocess.run(["xcode-select", "-p"], capture_output=True).returncode != 0:
                continue
            try:
                v = subprocess.run(argv + ["--version"], capture_output=True, text=True, errors="replace", timeout=30)
            except (OSError, subprocess.TimeoutExpired):
                continue
            if v.returncode == 0:
                _compiler = (argv, v.stdout.strip())
                break
    return _compiler


def available():
    return compiler() is not None


def build(code, driver_path, checked=True):
    """Compile `code` (as solution.cpp) with the problem's driver.cpp. Returns (binary, None) or (None, errors).

    Binaries are cached in .cache/cpp/<hash of everything that goes into the build>/run, so running unchanged
    code again skips the compiler."""
    cc = compiler()
    if cc is None:
        return None, NO_COMPILER
    try:
        driver = open(driver_path).read()
    except OSError:
        return None, f"This problem has no driver.cpp ({driver_path})."
    flags = FLAGS + (CHECKED if checked else [])
    parts = [code, driver, open(HEADER).read(), " ".join(cc[0] + flags), cc[1]]
    key = hashlib.sha256("\0".join(parts).encode()).hexdigest()[:32]
    bdir = os.path.join(BUILD_DIR, key)
    binary = os.path.join(bdir, "run")

    def cached():
        try:
            os.utime(bdir)      # mark as recently used
            return os.path.exists(binary)
        except OSError:
            return False

    if cached():
        return binary, None
    os.makedirs(BUILD_DIR, exist_ok=True)
    with _compile_slots:
        if cached():            # another request built the same code while this one waited
            return binary, None
        with tempfile.TemporaryDirectory(dir=BUILD_DIR, prefix="tmp-") as d:
            with open(os.path.join(d, "solution.cpp"), "w") as f:
                f.write(code)
            with open(os.path.join(d, "driver.cpp"), "w") as f:
                f.write(driver)
            status, stderr = _compile(cc[0] + flags + ["-I", INCLUDE, "driver.cpp", "-o", "run"], d)
            if status is None:
                return None, f"Compilation took more than {COMPILE_TIMEOUT} s and was stopped."
            if status != 0 or not os.path.exists(os.path.join(d, "run")):
                return None, _diagnostics(stderr, d)
            os.makedirs(bdir, exist_ok=True)
            os.replace(os.path.join(d, "run"), binary)
    _prune()
    return binary, None


def _compile(argv, cwd):
    """(exit status, stderr) of a compiler run, or (None, "") if it timed out. The compiler gets its own process
    group so that a timeout also stops its children (cc1plus, the linker)."""
    p = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                         text=True, errors="replace", start_new_session=True)
    try:
        stderr = p.communicate(timeout=COMPILE_TIMEOUT)[1]
        return p.returncode, stderr
    except subprocess.TimeoutExpired:
        with contextlib.suppress(OSError):
            os.killpg(p.pid, signal.SIGKILL)
        p.communicate()
        return None, ""


_DIAGNOSTIC = re.compile(r"^(?P<file>[^\s:]+):\d+:(?:\d+:)? (?P<kind>fatal error|error|warning):")
_TALLY = re.compile(r"^\d+ (warning|error)s?( and \d+ errors?)? generated\.$")


def _diagnostics(text, tmp):
    """Compiler output as the learner should read it: paths reduced to solution.cpp / driver.cpp / qrpal.hpp,
    errors in their own file first, warnings dropped, a hint when the mistake is not in their file."""
    for prefix in sorted({os.path.realpath(tmp), tmp, os.path.realpath(INCLUDE), INCLUDE}, key=len, reverse=True):
        text = text.replace(prefix + os.sep, "")
    blocks, lead, loose = [], [], []    # [kind, file, lines] per diagnostic; context for the next one; the rest
    for line in text.splitlines():
        line = line[2:] if line.startswith("./") else line
        line = line if len(line) <= 400 else line[:400] + " ..."
        m = _DIAGNOSTIC.match(line)
        if m:
            blocks.append([m["kind"], os.path.basename(m["file"]), lead + [line]])
            lead = []
        elif _TALLY.match(line):
            pass
        elif line.startswith("In file included from") or (line[:1].strip() and (line.endswith(":") or lead)) \
                or (lead and line.lstrip().startswith("from ")):
            lead.append(line)           # where the next diagnostic is: "In file included from driver.cpp:2:",
                                        # gcc's "solution.cpp: In member function ...:"
        elif blocks and not lead:
            blocks[-1][2].append(line)  # source excerpt, caret, notes
        else:
            loose += lead + [line]      # linker errors and anything else without a file:line
            lead = []
    errors = [b for b in blocks if b[0] != "warning"]
    mine = [b for b in errors if b[1] == "solution.cpp"]
    shown = mine + [b for b in errors if b[1] != "solution.cpp"] if errors else blocks
    out = "\n".join([l for b in shown for l in b[2]] + loose + lead).strip()
    hint = ""
    if re.search(r"(redefinition of|conflicting types for) '(int )?main", out):
        hint = "Remove main() from your solution: the tests bring their own."
    elif "Undefined symbols" in out or "undefined reference" in out:
        hint = "A function is declared but never defined: give every function the tests call a body."
    elif errors and not mine:
        hint = ("Your code has no errors of its own, but the tests could not be built against it. Check that every "
                "function, class and method the problem asks for is there, with the same name, parameters and return type.")
    out = (hint + "\n\n" if hint else "") + out
    return out if len(out) <= 4000 else out[:4000] + "\n... (more compiler output not shown)"


def _prune():
    """Keep the KEEP_BUILDS most recently used binaries; drop the rest and temp dirs left by a killed compile."""
    try:
        dirs = [(e.stat().st_mtime, e.path, e.name.startswith("tmp-")) for e in os.scandir(BUILD_DIR) if e.is_dir()]
    except OSError:
        return
    builds = sorted((d for d in dirs if not d[2]), reverse=True)
    stale = [d for d in dirs if d[2] and time.time() - d[0] > 600]
    for _, path, _ in builds[KEEP_BUILDS:] + stale:
        shutil.rmtree(path, ignore_errors=True)


# ----------------------------------------------------------------------------- running and grading

def execute(code, pdir, tests, mode, timeout=20, extra=None, slots=None):
    """Build and run `code` on `tests` (mode "test", "record" or "bench"), like engine.core.execute does for Python.

    `slots` is the semaphore that limits how many solution processes run at once. Compile time is not part of
    "elapsed" or of the time limit; it is reported as "compile_s" (0 when the binary came from the cache)."""
    t0 = time.time()
    # graded runs use the checked build; the benchmark measures the plain optimised one
    binary, errors = build(code, os.path.join(pdir, "driver.cpp"), checked=mode != "bench")
    compile_s = round(time.time() - t0, 2)
    if errors:
        return {"compile_error": errors, "stdout": ""}
    job = {"mode": mode, "tests": [{k: t[k] for k in SPEC_KEYS if k in t} for t in tests]} | (extra or {})
    timed_out, status, lines = False, None, []
    with tempfile.TemporaryDirectory() as d:
        jp, out, err = (os.path.join(d, x) for x in ("job.json", "out.jsonl", "stderr.txt"))
        with open(jp, "w") as f:
            json.dump(job, f)
        # stdin is empty and stderr goes to a file: a stray read cannot hang and a print loop cannot fill our memory.
        # (What the code prints to stdout is captured per test by the binary itself.)
        with slots or contextlib.nullcontext(), open(err, "wb") as ef:
            t0 = time.time()
            try:
                status = subprocess.run([binary, jp, out], cwd=d, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                        stderr=ef, timeout=timeout).returncode
            except subprocess.TimeoutExpired:
                timed_out = True
            elapsed = round(time.time() - t0, 2)
        if os.path.exists(out):
            for l in open(out, encoding="utf-8", errors="replace"):
                try:
                    lines.append(json.loads(l))
                except ValueError:
                    pass
        with open(err, "rb") as f:
            f.seek(max(0, os.path.getsize(err) - 3000))
            stderr = f.read().decode("utf-8", "replace").strip()
    crashed = set()
    for l in lines:
        if l.pop("crash", False):       # written by the binary's crash handler: the process stopped in this test
            crashed.add(l.get("i"))
            if stderr:                  # its summary goes last, like a traceback's
                l["error"] = stderr + "\n" + l["error"]
    if mode == "bench":
        return {"points": lines, "timed_out": timed_out, "elapsed": elapsed, "compile_s": compile_s}

    by_index = {}
    for l in lines:     # one line per test; if a crash report raced a finished test, the report wins
        if l.get("i") not in by_index or l.get("status") == "error":
            by_index[l.get("i")] = l
    results, stopped = [], False
    for k, t in enumerate(tests):
        r = by_index.get(k)
        if r is None:   # the process ended (or was killed) before it reported this test
            if stopped:
                error = "Not run: the process stopped during an earlier test."
            elif timed_out:
                error = f"Time limit exceeded ({timeout:g}s for the whole run)"
            else:
                error = _stop_reason(status, stderr)
            r, stopped = {"i": k, "status": "tle" if timed_out else "error", "error": error}, True
        elif "status" not in r:
            compare.grade(r, t, mode)
        stopped = stopped or k in crashed
        results.append(r)
    return {"results": results, "timed_out": timed_out, "elapsed": elapsed, "compile_s": compile_s}


def _stop_reason(status, stderr):
    """How a process that left no crash report ended, after whatever it printed to stderr."""
    reason = f"The program exited before this test finished (exit code {status})."
    if status is not None and status < 0:
        with contextlib.suppress(ValueError):
            reason = f"The program was killed before this test finished ({signal.Signals(-status).name})."
    elif not stderr:
        reason += " Does the code call exit()?"
    return (stderr + "\n" if stderr else "") + reason


# ----------------------------------------------------------------------------- assembly

ASM_FLAGS = ["-std=c++20", "-O2", "-S", "-fno-asynchronous-unwind-tables", "-fno-exceptions", "-w"]
_LABEL = re.compile(r"^([A-Za-z_$][\w$.@]*):")
_LOCAL = re.compile(r"^(\.?L|ltmp|lCPI|lJTI|_?OUTLINED_FUNCTION|GCC_except)")


def _demangle(names):
    """Demangled forms of mangled names, via c++filt when it is installed (else the names unchanged)."""
    tool = shutil.which("c++filt") or shutil.which("llvm-cxxfilt")
    if not tool or not names:
        return {n: n for n in names}
    try:
        out = subprocess.run([tool], input="\n".join(names), capture_output=True, text=True, timeout=10).stdout.splitlines()
    except (OSError, subprocess.TimeoutExpired):
        return {n: n for n in names}
    fixed = []
    for n, d in zip(names, out):
        if d == n and n.startswith("__Z"):      # macOS symbols carry one extra leading underscore
            d = subprocess.run([tool], input=n[1:], capture_output=True, text=True, timeout=10).stdout.strip() or n
        fixed.append(d)
    return dict(zip(names, fixed)) if len(fixed) == len(names) else {n: n for n in names}


def assembly(code):
    """The optimised assembly of the learner's own functions (solution.cpp compiled on its own, -O2), one block per
    function, without assembler directives. Library code (std::) is left out. Exceptions are switched off so
    that unwinding tables don't drown the loops; a solution that needs them is reported as such."""
    cc = compiler()
    if cc is None:
        return {"error": NO_COMPILER}
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "solution.cpp"), "w") as f:
            f.write(code)
        status, stderr = _compile(cc[0] + ASM_FLAGS + ["solution.cpp", "-o", "solution.s"], d)
        if status is None:
            return {"error": "Compilation took too long."}
        if status != 0:
            if "exceptions" in stderr:      # code that throws: compile again with exceptions on
                status, stderr = _compile(cc[0] + [f for f in ASM_FLAGS if f != "-fno-exceptions"] + ["solution.cpp", "-o", "solution.s"], d)
            if status != 0:
                return {"compile_error": _diagnostics(stderr, d)}
        text = open(os.path.join(d, "solution.s")).read()
    blocks, curname = [], None
    for line in text.splitlines():
        m = _LABEL.match(line)
        if m and not _LOCAL.match(m[1]):
            curname = m[1]
            blocks.append([curname, []])
            continue
        if curname is None:
            continue
        s = line.strip()
        if not s or s.startswith((".", ";", "#", "@", "//")) and not s.startswith((".L", ".LBB")):
            continue
        if _LABEL.match(s) or not s.startswith("."):
            blocks[-1][1].append(line.split(" ; ")[0].split(" # ")[0].rstrip() if not _LABEL.match(s) else s.split()[0])
    names = _demangle([b[0] for b in blocks])
    funcs = []
    for raw, lines in blocks:
        name = names.get(raw, raw)
        head = name.split("(")[0]
        if not lines or "std::" in head or head.lstrip("_").startswith(("GLOBAL", "cxx_global")) or raw.startswith("___cxx"):
            continue
        if len(lines) > 600:
            lines = lines[:600] + [f"    ... ({len(lines) - 600} more lines)"]
        funcs.append({"name": name, "symbol": raw, "asm": "\n".join(lines),
                      "instructions": sum(1 for l in lines if l.startswith((" ", "\t")))})
    return {"functions": funcs, "compiler": cc[1].splitlines()[0], "flags": " ".join(f for f in ASM_FLAGS if f != "-S")}
