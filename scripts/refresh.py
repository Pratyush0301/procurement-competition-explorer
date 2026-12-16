"""Bring the site's data up to date: pull new notices, rebuild the tables and the bundle.

    python scripts/refresh.py               # up to yesterday, tenders open today
    python scripts/refresh.py --as-of 2027-01-10
    python scripts/refresh.py --dry-run     # show the steps only

The model is not retrained and the final test is not re-run. Finished monthly files are skipped,
so only new days are downloaded.
"""

import argparse
import os
import subprocess
import sys
from datetime import date

from tedrisk.config import ROOT

STEPS = [
    "m2_pull.py",
    "m3_pull_contracts.py",
    "m2_build.py",
    "m3_link.py",
    "m7_build_store.py",
]

parser = argparse.ArgumentParser()
parser.add_argument("--as-of", default=date.today().isoformat())
parser.add_argument("--dry-run", action="store_true")
args = parser.parse_args()
env = {**os.environ, "TEDRISK_AS_OF": date.fromisoformat(args.as_of).isoformat()}
env["PYTHONPATH"] = str(ROOT / "src")
env["PYTHONIOENCODING"] = "utf-8"
for step in [*STEPS, "m9_bundle.py"]:
    print(f"== {step} (as of {env['TEDRISK_AS_OF']})", flush=True)
    if not args.dry_run:
        subprocess.run(
            [sys.executable, str(ROOT / "scripts" / step)], cwd=ROOT, env=env, check=True
        )
