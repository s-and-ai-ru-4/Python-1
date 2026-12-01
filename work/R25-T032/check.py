import json
import platform
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
RESULTS_PATH = Path(__file__).resolve().parent / "results.json"

sys.path.insert(0, str(REPO_ROOT))
import simpleInterest  # noqa: E402


def main() -> int:
    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        str(REPO_ROOT),
        "-p",
        "test_simpleInterest.py",
        "-v",
    ]
    proc = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True)
    if proc.stdout:
        print(proc.stdout, end="")
    if proc.stderr:
        print(proc.stderr, end="", file=sys.stderr)

    fixtures = [
        {"inputs": [0.0, 0, 0.0], "expected": 0.0, "category": "smallest_valid_boundary", "source_line": "lines 1-4"},
        {"inputs": [1000.0, 2, 5.0], "expected": 100.0, "category": "ordinary", "source_line": "line 4"},
    ]
    fixture_results = []
    for fx in fixtures:
        actual = simpleInterest.simpleInterest(*fx["inputs"])
        match = actual == fx["expected"]
        fixture_results.append({**fx, "actual": actual, "match": match})
        if not match:
            raise AssertionError(f"Mismatch for {fx['inputs']}: expected {fx['expected']}, got {actual}")

    results = {
        "task": "R25-T032",
        "target_module": "simpleInterest.py",
        "target_symbol": "simpleInterest",
        "command": " ".join(cmd),
        "returncode": proc.returncode,
        "test_count": 4,
        "tool_versions": {
            "python": platform.python_version(),
            "platform": platform.platform(),
        },
        "fixture_results": fixture_results,
        "status": "passed" if proc.returncode == 0 else "failed",
    }
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
