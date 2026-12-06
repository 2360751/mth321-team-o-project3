"""run_all.py -- one command reproduces every figure, table and number.

    python code/run_all.py        (from the repository root; or python run_all.py)

Each experiment is a separate process so a failure cannot leave a stale
in-memory state; every script writes its own block into figures/results.json
and its own figure into figures/.  After the experiments, make_tables.py
regenerates all LaTeX tables in report/tables/ from that JSON, and the smoke
test checks the hand-computable cases.  A clean checkout therefore reproduces
the same deliverables with no manual steps.

Runtime: about 8 minutes on the development machine (exp06 includes a
FTCS run of 2.36 million steps at N=1535 for the tightest pulse target).
Requirements: numpy, scipy, matplotlib (see requirements.txt).
"""
import os
import subprocess
import sys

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


def main():
    env = dict(os.environ)
    env["PYTHONPATH"] = os.path.join(ROOT, "code") + os.pathsep + env.get("PYTHONPATH", "")
    failures = []
    for script in EXPERIMENTS + ["make_tables.py"]:
        path = os.path.join(ROOT, "experiments", script)
        print(f"\n########## experiments/{script} ##########", flush=True)
        res = subprocess.run([sys.executable, path], cwd=ROOT, env=env)
        if res.returncode != 0:
            failures.append(script)
    print("\n########## tests/test_smoke.py ##########", flush=True)
    res = subprocess.run([sys.executable, os.path.join(ROOT, "tests", "test_smoke.py")],
                         cwd=ROOT, env=env)
    if res.returncode != 0:
        failures.append("tests/test_smoke.py")
    if failures:
        print("FAILURES:", failures)
        sys.exit(1)
    print("\nAll experiments, tables and hand checks completed successfully.")
    print("Figures: figures/fig0*.png; numbers: figures/results.json; tables: report/tables/")


if __name__ == "__main__":
    main()
