import io
import json
import platform
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
RESULTS_PATH = Path(__file__).resolve().parent / "results.json"

sys.path.insert(0, str(REPO_ROOT))
import get_likes_on_FB  # noqa: E402


def main() -> int:
    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        str(REPO_ROOT),
        "-p",
        "test_get_likes_on_FB.py",
        "-v",
    ]
    proc = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True)
    if proc.stdout:
        print(proc.stdout, end="")
    if proc.stderr:
        print(proc.stderr, end="", file=sys.stderr)

    payload = {"data": [{"created_time": "2026-12-01T09:00:00+0000"}]}
    expected = [{"id": 1, "time": "09:00:00", "date": "12-01", "year": "2026", "shares": 0, "likes": 0}]
    actual = get_likes_on_FB.get_likes_on_fb("user1", fetcher=lambda _u: io.StringIO(json.dumps(payload)))
    assert actual == expected

    results = {
        "task": "R25-T035",
        "target_module": "get_likes_on_FB.py",
        "target_symbol": "get_likes_on_fb",
        "command": " ".join(cmd),
        "returncode": proc.returncode,
        "test_count": 3,
        "tool_versions": {
            "python": platform.python_version(),
            "platform": platform.platform(),
        },
        "fixture_results": [{"input": "user1", "expected": expected, "actual": actual, "match": actual == expected}],
        "status": "passed" if proc.returncode == 0 else "failed",
    }
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
