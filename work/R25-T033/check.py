import itertools
import json
import platform
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[2]
RESULTS_PATH = Path(__file__).resolve().parent / "results.json"

sys.path.insert(0, str(REPO_ROOT))
import RandomNumberGame  # noqa: E402


def main() -> int:
    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        str(REPO_ROOT),
        "-p",
        "test_RandomNumberGame.py",
        "-v",
    ]
    proc = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True)
    if proc.stdout:
        print(proc.stdout, end="")
    if proc.stderr:
        print(proc.stderr, end="", file=sys.stderr)

    comparisons = []
    for n in range(20):
        names = [f"Player{i}" for i in range(n)]
        expected = list(itertools.islice(iter(names), n))
        with patch("builtins.input", side_effect=names):
            actual = RandomNumberGame.get_players(n)
        match = actual == expected
        comparisons.append({"n": n, "expected": expected, "actual": actual, "match": match})
        if not match:
            raise AssertionError(f"Mismatch for n={n}: expected {expected}, got {actual}")

    results = {
        "task": "R25-T033",
        "target_module": "RandomNumberGame.py",
        "target_symbol": "get_players",
        "command": " ".join(cmd),
        "returncode": proc.returncode,
        "test_count": 3,
        "tool_versions": {
            "python": platform.python_version(),
            "platform": platform.platform(),
        },
        "comparisons_count": len(comparisons),
        "comparisons": comparisons[:5],
        "status": "passed" if proc.returncode == 0 else "failed",
    }
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
