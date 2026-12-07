"""Cross-file regression checks for the published numerical evidence.

Run after experiments/make_tables.py:  python tests/test_consistency.py
These checks cover defects that the hand-computable smoke tests cannot see:
table formulas, exact final times, matched-cost ratio direction, finite-vs-
half-line positivity scope, actual smoke verdicts, and selected narrative values.
"""
import json
import math
import os
import runpy
import sys
import types

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "code"))
import heat

FAILURES = []


def check(condition, message):
    if condition:
        print("  [PASS]", message)
    else:
        print("  [FAIL]", message)
        FAILURES.append(message)


def reject_constant(value):
    raise ValueError("non-finite JSON constant: " + value)


def load(relative):
    with open(os.path.join(ROOT, relative), encoding="utf-8") as fh:
        return json.load(fh, parse_constant=reject_constant)


D = load("figures/results.json")
SMOKE = load("figures/smoke_results.json")
MAIN = open(os.path.join(ROOT, "report", "main.tex"), encoding="utf-8").read()
NARRATIVE = {}
for relative in ("slides/Team_O.tex", "video/presentation_script_3speakers.md",
                 "Q&A_prep.md", "VIVA_slide_by_slide.md", "docs/ai_log.md",
                 "docs/ics_yumo_li.md"):
    with open(os.path.join(ROOT, relative), encoding="utf-8") as fh:
        NARRATIVE[relative] = fh.read()
TABLES = {name: open(os.path.join(ROOT, "report", "tables", name), encoding="utf-8").read()
          for name in os.listdir(os.path.join(ROOT, "report", "tables")) if name.endswith(".tex")}

print("== strict JSON and actual test output ==")
check(SMOKE["all_pass"] and all(q["pass"] for q in SMOKE["checks"]),
      "every smoke-table verdict comes from a passing measured check")
check(all(key in D for key in ("exp01_modal_audit", "exp02_separated", "exp03_stability",
                               "exp04_clinic", "exp05_positivity", "exp06_cost",
                               "exp07_falsification", "experiments", "_meta")),
      "one fresh results file contains all seven experiments and metadata")
check(isinstance(D["_meta"].get("git_source_dirty"), bool),
      "result metadata separately records whether source/evidence inputs were dirty")
with open(os.path.join(ROOT, "run_all.py"), encoding="utf-8") as fh:
    root_driver = fh.read()
check("sys.exit(main())" in root_driver,
      "repository-root driver contains explicit exit-status propagation")
# Simulate a failed driver without running the experiments: the root shim must
# raise SystemExit(1), rather than discarding main()'s failure return value.
missing = object()
previous_driver = sys.modules.get("run_all", missing)
sys.modules["run_all"] = types.SimpleNamespace(main=lambda: 1)
try:
    try:
        runpy.run_path(os.path.join(ROOT, "run_all.py"), run_name="__main__")
    except SystemExit as exc:
        root_exit = exc.code
    else:
        root_exit = None
finally:
    if previous_driver is missing:
        sys.modules.pop("run_all", None)
    else:
        sys.modules["run_all"] = previous_driver
check(root_exit == 1,
      "simulated failure through repository-root driver returns exit status 1")

print("== pulse temporal tables ==")
for key in ("temporal_pulse_CN", "temporal_pulse_CN_Rannacher"):
    table = TABLES[f"tab05_{key}.tex"]
    for record in D["exp02_separated"][key]["records"]:
        expected = f"{record['M']} & {record['r']:.3g} &"
        check(expected in table, f"{key}: M={record['M']} uses r=dt/h^2={record['r']:.3g}")

print("== r-sweep exact final time and twenty-step diagnostics ==")
for row in D["exp04_clinic"]["rsweep"]:
    check(row["early_steps"] == 20, f"r={row['r']:g}: early diagnostic covers exactly 20 steps")
    check(abs(row["M"] * row["dt_final"] - 0.5) < 1e-14 and row["T_final"] == 0.5,
          f"r={row['r']:g}: accuracy run ends at T=0.5 exactly")
# Independent recomputation of the previously contaminated r=3 row.
row3 = next(row for row in D["exp04_clinic"]["rsweep"] if row["r"] == 3.0)
N = 99
x, h = heat.grid(N)
u0 = heat.pulse_datum(N)
for scheme, key in (("CN", "CN"), ("CN-Rannacher", "R")):
    uT, _ = heat.solve_to_T(scheme, u0, N, 0.5, row3["M"])
    measured = heat.errors(uT, heat.oracle(u0, 0.5, N), h)[0]
    check(math.isclose(measured, row3[f"{key}_L2_vs_oracle_T"], rel_tol=1e-11, abs_tol=1e-14),
          f"r=3 {key}: table error is measured at T=0.5, not 0.5001")

print("== positivity scope ==")
pos = D["exp05_positivity"]
check(pos["max_dense_stepper_abs_diff"] < 1e-10,
      "dense matrices and production steppers agree on the SAME N=49 grid")
check("half-line" in pos["closed_form_scope"],
      "closed forms are explicitly labelled as half-line limits")
check("no uniform" in TABLES["tab14_closedcheck.tex"],
      "no uniform finite-grid correction order is claimed")

print("== matched-cost data and ratio direction ==")
cost = D["exp06_cost"]
for row in cost["rows"]:
    for key in ("FTCS", "CN", "R"):
        item = row[key]
        if item["status"] == "ok":
            check(item["E_combined"] <= row["tol"] * (1 + 1e-12),
                  f"{row['datum']} target {row['tol']:.0e}, {key}: achieved error meets target")
    for key in ("CN", "R"):
        if row["FTCS"]["status"] == row[key]["status"] == "ok":
            expected = row["FTCS"]["wall_s"] / row[key]["wall_s"]
            check(math.isclose(expected, row[f"wall_ratio_FTCS_over_{key}"], rel_tol=1e-12),
                  f"{row['datum']} {row['tol']:.0e} {key}: wall ratio is FTCS/current scheme")
check("FTCS steps / scheme" in TABLES["tab16_cost.tex"] and
      "FTCS wall / scheme" in TABLES["tab16_cost.tex"],
      "cost-table headings agree with the stored ratio direction")
check("time stepping only" in cost["timed_scope"] and "wall_median_s" in cost["rows"][0]["FTCS"],
      "wall-clock is solve-only and includes median/repeat data")

print("== falsification and selected narrative regressions ==")
fals = D["exp07_falsification"]
check(fals["P12_confirmed"] and fals["clean_passes_all"] and all(fals["each_defect_caught"].values()),
      "clean code passes and every planted defect is caught")
d3_count = sum(v == "FLAG" for v in fals["matrix"]["D3 boundary"].values())
check(f"D3 by {d3_count}" in MAIN, f"report gives the measured D3 flag count ({d3_count})")
for obsolete in ("D3 by five", "nine FTCS/CN cases", "predicted $1/121$ to six digits",
                 "five times smaller than its own spatial floor"):
    check(obsolete not in MAIN, f"obsolete/incorrect narrative removed: {obsolete}")
steps = [r["steps_ratio_FTCS_over_CN"] for r in cost["rows"]]
check(f"${min(steps):.0f}$--${max(steps):.0f}" in MAIN,
      f"abstract cost range matches data ({min(steps):.0f}--{max(steps):.0f})")
check("five grids" in MAIN and "nine grids" not in TABLES["tab19_predictions.tex"],
      "sharp-threshold grid count is five everywhere")
for relative in ("video/presentation_script_3speakers.md", "Q&A_prep.md"):
    text = NARRATIVE[relative]
    check("five orders larger" not in text and "about ninety-five times smaller" in text,
          f"{relative}: cancellation ratio is about 95x, not five orders")
check("1.120577" not in NARRATIVE["docs/ics_yumo_li.md"] and
      "0.0086974" not in NARRATIVE["docs/ics_yumo_li.md"],
      "Yumo ICS does not retain superseded wall-clock measurements")
check("首步非正性" not in NARRATIVE["VIVA_slide_by_slide.md"],
      "viva notes do not reverse the Rannacher first-step sign")
check("does not converge pointwise" not in MAIN and "midpoint $1/2$" in MAIN,
      "report states the Fourier-series jump behaviour accurately")
r500 = next(row for row in D["exp04_clinic"]["rsweep"] if row["r"] == 500.0)
check(r500["R_min_first20"] < 0 < r500["R_min_step1"],
      "r=500 Rannacher data show a positive first step but later undershoot")
for relative, text in NARRATIVE.items():
    if relative.endswith("ai_log.md") or relative.endswith("ics_yumo_li.md"):
        continue
    negative_value = "-6.207" in text or "negative 6.207" in text
    check(negative_value and "4.084" in text,
          f"{relative}: r=500 Rannacher sign and magnitude match the data")

all_pass = not FAILURES
print("\n" + ("ALL CONSISTENCY CHECKS PASS" if all_pass else f"{len(FAILURES)} CONSISTENCY CHECK(S) FAILED"))
sys.exit(0 if all_pass else 1)
