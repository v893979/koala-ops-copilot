"""Chapter 3: reflection with a real signal (unit tests)."""

import pathlib
import subprocess
import sys
import tempfile


def run_tests(code: str, tests: str) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        pathlib.Path(tmp, "solution.py").write_text(code)
        pathlib.Path(tmp, "test_solution.py").write_text(tests)
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-x", tmp],
            capture_output=True, text=True, timeout=60)
    return proc.returncode == 0, proc.stdout[-1500:]


def solve(task: str, tests: str, model, attempts: int = 3) -> dict:
    feedback = ""
    for attempt in range(1, attempts + 1):
        reply = model(f"Write solution.py for: {task}\n{feedback}\n"
                      'Reply as JSON: {"code": "..."}')
        passed, report = run_tests(reply["code"], tests)
        if passed:
            return {"passed": True, "attempts": attempt,
                    "code": reply["code"]}
        feedback = f"Your last attempt failed these tests:\n{report}"
    return {"passed": False, "attempts": attempts, "code": reply["code"]}
