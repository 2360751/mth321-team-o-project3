"""Reproduce every reported figure, table and machine-readable result.

    python code/run_all.py        (from the repository root; or python run_all.py)

Safety against stale evidence: hand checks run first; the previous results JSON
and seven final PNGs are then removed; every experiment must succeed; only then
are tables generated and cross-file consistency checks run.  A failed step exits
immediately and never combines an old JSON block with a new run.

Runtime is dominated by exp06 (a 2.36-million-step FTCS run at N=1535).
Requirements: numpy, scipy, matplotlib (see requirements.txt).  No random numbers
are used.  The numerical results carry the current git commit and environment.
"""
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPERIMENTS = [
    "exp01_modal_audit.py",
    "exp02_separated_refinement.py",
    "exp03_stability.py",
    "exp04_clinic.py",
    "exp05_positivity.py",
    "exp06_cost_accuracy.py",
    "exp07_falsification.py",
]


def run(relative, env):
    print(f"\n########## {relative} ##########", flush=True)
    subprocess.run([sys.executable, os.path.join(ROOT, relative)], cwd=ROOT,
                   env=env, check=True)


def main():
    started = time.perf_counter()
    env = dict(os.environ)
    env["PYTHONPATH"] = os.path.join(ROOT, "code") + os.pathsep + env.get("PYTHONPATH", "")
    env["TEAMO_RUN_ALL"] = "1"
    env["TEAMO_RUN_STARTED_UTC"] = datetime.now(timezone.utc).isoformat()
    try:
        run("tests/test_smoke.py", env)
        # Remove only generated project outputs, never source files.  This makes
        # an incomplete run visibly incomplete instead of silently reusable.
        for relative in ["figures/results.json", "figures/smoke_results.json"] + [
                f"figures/fig{i:02d}_{name}.png" for i, name in [
                    (1, "amplification"), (2, "separated"), (3, "stability"),
                    (4, "clinic"), (5, "positivity"), (6, "cost"),
                    (7, "falsification")]]:
            path = os.path.join(ROOT, relative)
            if os.path.exists(path):
                os.remove(path)
        # Recreate the smoke JSON after clearing generated outputs; make_tables
        # reads its actual measured values and PASS/FAIL status.
        run("tests/test_smoke.py", env)
        for script in EXPERIMENTS:
            run("experiments/" + script, env)
        run("experiments/make_tables.py", env)
        run("tests/test_consistency.py", env)
    except subprocess.CalledProcessError as exc:
        print(f"\nREPRODUCTION FAILED at {exc.cmd}; old results were not substituted.")
        return 1
    print(f"\nAll experiments, tables, hand checks and consistency checks passed "
          f"in {time.perf_counter() - started:.1f} s.")
    print("Figures: figures/fig0*.png; numbers: figures/results.json; tables: report/tables/")
    print("Compile the report and slides separately as documented in README.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
