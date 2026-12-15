"""Run the workbench family checks and addon build through the devkit door script route."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRATCH = ROOT / "artifacts" / "t-workbench-0003"
TMP = SCRATCH / "work"
TMP.mkdir(parents=True, exist_ok=True)
ENV = dict(os.environ)
ENV["TMPDIR"] = str(TMP)
ENV["PYTHONDONTWRITEBYTECODE"] = "1"


def run(label, command):
    print("== %s: %s" % (label, " ".join(command)), flush=True)
    result = subprocess.run(command, cwd=ROOT, env=ENV, text=True, capture_output=True)
    if result.stdout:
        print(result.stdout, end="", flush=True)
    if result.stderr:
        print(result.stderr, end="", flush=True)
    print("== %s: exit %s" % (label, result.returncode), flush=True)
    return result.returncode == 0


def main():
    commands = [
        ("page content gate", [sys.executable, "tools/page_content_gate.py", "--pins", str(SCRATCH / "workbench.pins.json")]),
        ("unit tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]),
        ("ui parity", [sys.executable, "tools/ui_parity.py", "--check"]),
        ("ui prose check", [sys.executable, "tools/ui_prose.py", "--check"]),
        ("ui prose selftest", [sys.executable, "tools/ui_prose.py", "--selftest"]),
        ("addon build", [sys.executable, "tools/build_addon.py", "--out", str(SCRATCH / "dist")]),
    ]
    ok = True
    for label, command in commands:
        if not run(label, command):
            ok = False
    print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
