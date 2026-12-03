#!/usr/bin/env python3
"""Run all chapterwise companion lab unit tests across Chapters 1-7."""
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
chapters = sorted((root / "chapters").glob("chapter-*"))
failed = False

for ch in chapters:
    print(f"=== Running {ch.name} ===")
    res = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
        cwd=ch,
        capture_output=True,
        text=True,
    )
    out = (res.stdout + res.stderr).strip()
    summary = [l for l in out.splitlines() if l.startswith("Ran ") or l.startswith("OK") or "FAIL" in l or "ERROR" in l]
    print("  " + " | ".join(summary[-2:]) if summary else out[-200:])
    if res.returncode != 0:
        print(out)
        failed = True

sys.exit(1 if failed else 0)
