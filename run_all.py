"""
Paper #18 — Anatomy of a Cross-Margin Contagion:
Minute-by-Minute Forensics of the October 10, 2025 Crypto Liquidation Cascade.

run_all.py: Reproducible master pipeline.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / "scripts"


def main() -> None:
    steps = [
        SCRIPTS / "01_fetch_all_data.py",
        SCRIPTS / "02_econometrics.py",
        SCRIPTS / "03_make_figures.py",
    ]
    for script in steps:
        print(f"\n>>> Running {script.name} ...")
        res = subprocess.run([sys.executable, str(script)], cwd=str(ROOT), check=True)
        if res.returncode != 0:
            raise SystemExit(res.returncode)
    print("\nPaper #18 full pipeline completed successfully.")


if __name__ == "__main__":
    main()
