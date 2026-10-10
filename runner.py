"""Runs student code in a separate Python process with a time limit,
and compares its output with the expected output."""
import os
import subprocess
import sys
import tempfile
import threading

TIME_LIMIT = float(os.environ.get("RUN_TIME_LIMIT", "5"))      # seconds per run
MAX_OUTPUT = 64 * 1024                                           # characters kept
MAX_PARALLEL = int(os.environ.get("RUN_MAX_PARALLEL", "4"))     # runs at the same time
BOOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sandbox_boot.py")


def _find_python():
    """The Python used to run student code. Under a web server such as uWSGI
    (PythonAnywhere), sys.executable can be the server program, not Python."""
    import shutil
    if os.environ.get("PYCLASS_PYTHON"):
        return os.environ["PYCLASS_PYTHON"]
    exe = sys.executable or ""
    if os.path.basename(exe).lower().startswith("python") or os.path.basename(exe).lower() == "py.exe":
        return exe
    v = sys.version_info
    for name in (f"python{v.major}.{v.minor}", f"python{v.major}", "python"):
        found = shutil.which(name) or (os.path.exists(f"/usr/bin/{name}") and f"/usr/bin/{name}")
        if found:
            return found
    return exe


PYTHON = _find_python()

_slots = threading.BoundedSemaphore(MAX_PARALLEL)


def _limits():  # POSIX only: CPU, memory and file-size limits for the child
    import resource
    cpu = int(TIME_LIMIT) + 1
    resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
    mem = 512 * 1024 * 1024
    try:
        resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
    except (ValueError, OSError):
        pass
    resource.setrlimit(resource.RLIMIT_FSIZE, (5 * 1024 * 1024, 5 * 1024 * 1024))
    os.setsid()


def run_code(code, stdin="", grade_mode=False):
    """Returns dict(stdout, stderr, timed_out, exit_code)."""
    with _slots, tempfile.TemporaryDirectory(prefix="pyclass_") as work:
        path = os.path.join(work, "main.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(code)
        env = {"PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1",
               "PATH": os.environ.get("PATH", ""), "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
               "HOME": work, "TMP": work, "TEMP": work}
        cmd = [PYTHON, "-I", "-X", "utf8", BOOT, path, "grade" if grade_mode else "run"]
        kwargs = dict(input=stdin, capture_output=True, text=True, encoding="utf-8",
                      errors="replace", cwd=work, env=env, timeout=TIME_LIMIT)
        if os.name == "posix":
            kwargs["preexec_fn"] = _limits
        else:
            kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        try:
            p = subprocess.run(cmd, **kwargs)
            out, err, code_, timed_out = p.stdout, p.stderr, p.returncode, False
        except subprocess.TimeoutExpired as e:
            out = e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
            err = "Time limit exceeded ({:g} seconds). Is there an infinite loop?".format(TIME_LIMIT)
            code_, timed_out = -1, True
        if code_ not in (0, -1) and not err and os.name == "posix" and code_ < 0:
            err = "Program was stopped (it used too much time or memory)."
        return {"stdout": out[:MAX_OUTPUT], "stderr": err[:MAX_OUTPUT],
                "timed_out": timed_out, "exit_code": code_}


def _num(tok):
    try:
        return float(tok)
    except ValueError:
        return None


def outputs_match(got, expected):
    """Line-by-line comparison that ignores trailing spaces / blank lines at the end,
    and treats numbers as equal when their values are equal (so 30.0 matches 30.00)."""
    g = [l.rstrip() for l in got.replace("\r\n", "\n").rstrip().split("\n")]
    e = [l.rstrip() for l in expected.replace("\r\n", "\n").rstrip().split("\n")]
    if len(g) != len(e):
        return False
    for gl, el in zip(g, e):
        if gl == el:
            continue
        gt, et = gl.split(), el.split()
        if len(gt) != len(et):
            return False
        for a, b in zip(gt, et):
            if a == b:
                continue
            x, y = _num(a), _num(b)
            if x is None or y is None or abs(x - y) > 1e-6 * max(1.0, abs(y)):
                return False
    return True


def grade(code, problem):
    """Runs all tests. Returns (passed, total, details) where details is a list
    of per-test dicts; hidden tests do not reveal their input/expected output."""
    details = []
    passed = 0
    samples = problem.get("samples", 1)
    for i, t in enumerate(problem["tests"]):
        r = run_code(code, t["in"], grade_mode=True)
        ok = (not r["timed_out"]) and r["exit_code"] == 0 and outputs_match(r["stdout"], t["out"])
        if ok:
            passed += 1
        d = {"n": i + 1, "ok": ok, "sample": i < samples}
        if i < samples:
            d.update({"input": t["in"], "expected": t["out"], "got": r["stdout"], "error": r["stderr"]})
        else:
            # For hidden tests only say what kind of problem happened
            if r["timed_out"]:
                d["error"] = "Time limit exceeded"
            elif r["exit_code"] != 0:
                last = (r["stderr"].strip().splitlines() or ["Error"])[-1]
                d["error"] = last
            elif not ok:
                d["error"] = "Wrong answer"
        details.append(d)
        if r["timed_out"] and i >= samples:
            # avoid waiting on every remaining test for an infinite loop
            for j in range(i + 1, len(problem["tests"])):
                details.append({"n": j + 1, "ok": False, "sample": j < samples, "error": "Skipped (time limit)"})
            break
    return passed, len(problem["tests"]), details
