import json
import platform
import random
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
RESULTS_PATH = Path(__file__).resolve().parent / "results.json"

sys.path.insert(0, str(REPO_ROOT))
import new_pattern  # noqa: E402


def main() -> int:
    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        str(REPO_ROOT),
        "-p",
        "test_new_pattern.py",
        "-v",
    ]
    proc = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True)
    if proc.stdout:
        print(proc.stdout, end="")
    if proc.stderr:
        print(proc.stderr, end="", file=sys.stderr)

    rng = random.Random(42)
    sample_inputs = [rng.randint(0, 30) for _ in range(100)]
    for n in sample_inputs:
        out = new_pattern.pattern(n)
        if n == 0:
            assert out == ""
        else:
            rows = out.split("\n")
            assert len(rows) == n

    results = {
        "task": "R25-T034",
        "target_module": "new_pattern.py",
        "target_symbol": "main",
        "command": " ".join(cmd),
        "returncode": proc.returncode,
        "test_count": 2,
        "seed": 42,
        "bounded_cases_count": len(sample_inputs),
        "tool_versions": {
            "python": platform.python_version(),
            "platform": platform.platform(),
        },
        "status": "passed" if proc.returncode == 0 else "failed",
    }
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
