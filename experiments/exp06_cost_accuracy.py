"""exp06_cost_accuracy.py -- matched-accuracy cost for FTCS, CN and CN+Rannacher.

Construction (declared before running, Prediction P9): for a target tolerance
``tol`` on ||U(T)-u(T)||_{h,2}:
  * CN / CN-Rannacher: choose the first N on a fixed ladder with spatial error
    <= tol/2, then use doubling+bisection to find an M with temporal error
    <= tol/2.  This is the declared search point, not a proof that no earlier
    non-monotone crossing exists.  The triangle inequality certifies the target;
    combined error is measured independently (cancellation is not claimed).
  * FTCS: r <= 1/2 pins M(N)=ceil(2T/h^2); choose the first ladder N whose
    measured combined error meets the target.

Cost follows Visualization Guide Rule 7: five repeats of ``stepper.run`` ONLY.
Grid/matrix construction, SuperLU factorisation, reference/oracle construction,
error evaluation, figure generation and I/O are excluded and held outside the
timed region.  Setup time is measured separately for disclosure.  We report the
median and best solve time plus every repeat, and steps as a machine-independent
companion measure.  Smooth sine: T=0.1, exact solution.  Pulse: T=0.5, series
K=4000.  Output: figures/fig06_cost.png, results.json['exp06_cost'].
"""
import os
import platform
import time

import numpy as np

from common import merge_results, registry, savefig, style, colors
import heat

LADDER = [31, 63, 95, 127, 191, 255, 383, 511, 767, 1023, 1535, 2047]
TARGETS = {"sine": [1e-3, 1e-4, 1e-5, 1e-6], "pulse": [1e-3, 1e-4, 1e-5]}
T_OF = {"sine": 0.1, "pulse": 0.5}
REPEATS = 5
out = {
    "ladder": LADDER,
    "repeats": REPEATS,
    "cost_measure": "median of 5 stepper.run wall-clock times [s], with step count",
    "timed_scope": "time stepping only; setup/factorisation/reference/error/I/O excluded",
    "M_selection": "first acceptable point returned by doubling+bisection; no global-minimum proof",
    "timing_machine": {
        "platform": platform.platform(),
        "processor": platform.processor() or os.environ.get("PROCESSOR_IDENTIFIER", "unknown"),
        "python": platform.python_version(), "numpy": np.__version__,
    },
}
rows = []


def exact_of(datum, x, t):
    return heat.exact_sine(x, t) if datum == "sine" else heat.exact_pulse(x, t)


def initial_datum(datum, N):
    return heat.sine_datum(N) if datum == "sine" else heat.pulse_datum(N)


def e_time(scheme, u0, N, T, M, ref, h):
    uT, _ = heat.solve_to_T(scheme, u0, N, T, M)
    return heat.errors(uT, ref, h)[0]


def measure_cost(scheme, u0, N, T, M):
    """Measure setup separately, then time only the run, five times."""
    dt = T / M
    setup = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        heat.make_stepper(scheme, N, dt)
        setup.append(time.perf_counter() - t0)
    st = heat.make_stepper(scheme, N, dt)       # outside the timed region
    runs = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        st.run(u0, M)
        runs.append(time.perf_counter() - t0)
    return {
        "wall_s": float(np.median(runs)), "wall_median_s": float(np.median(runs)),
        "wall_best_s": float(min(runs)), "wall_all_s": runs,
        "setup_median_s": float(np.median(setup)), "setup_all_s": setup,
    }


for datum in ("sine", "pulse"):
    T = T_OF[datum]
    print(f"exp06: datum = {datum}, T = {T}")
    e_space = {}
    for N in LADDER:
        x, h = heat.grid(N)
        u0 = initial_datum(datum, N)
        e_space[N] = heat.errors(heat.oracle(u0, T, N), exact_of(datum, x, T), h)[0]
    out[f"{datum}_spatial_floor"] = [{"N": N, "E_space": e_space[N]} for N in LADDER]

    for tol in TARGETS[datum]:
        row = {"datum": datum, "T": T, "tol": tol}
        # ---------------- FTCS: M pinned by r <= 1/2
        best = None
        for N in LADDER:
            x, h = heat.grid(N)
            u0 = initial_datum(datum, N)
            M = int(np.ceil(2.0 * T / h ** 2))
            uT, dt = heat.solve_to_T("FTCS", u0, N, T, M)
            e = heat.errors(uT, exact_of(datum, x, T), h)[0]
            if e <= tol:
                best = (N, M, dt, e)
                break
        if best is None:
            row["FTCS"] = {"status": "not reached on the ladder"}
        else:
            N, M, dt, e = best
            x, h = heat.grid(N)
            u0 = initial_datum(datum, N)
            row["FTCS"] = {
                "status": "ok", "N": N, "M": M, "dt": dt, "r": dt / h ** 2,
                "E_combined": e, "E_space": e_space[N],
                "E_time": heat.errors(heat.solve_to_T("FTCS", u0, N, T, M)[0],
                                      heat.oracle(u0, T, N), h)[0],
                **measure_cost("FTCS", u0, N, T, M),
            }

        # ---------------- CN and CN-Rannacher: triangle-budget construction
        for scheme, key in (("CN", "CN"), ("CN-Rannacher", "R")):
            Ns = next((N for N in LADDER if e_space[N] <= tol / 2), None)
            if Ns is None:
                row[key] = {"status": "spatial floor above tol/2 on the whole ladder"}
                continue
            x, h = heat.grid(Ns)
            u0 = initial_datum(datum, Ns)
            ref = heat.oracle(u0, T, Ns)
            budget = tol / 2
            Mk = 1
            while e_time(scheme, u0, Ns, T, Mk, ref, h) > budget:
                Mk *= 2
                if Mk > 2 ** 22:
                    raise RuntimeError("temporal error never reaches the budget")
            lo, hi = Mk // 2, Mk
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if e_time(scheme, u0, Ns, T, mid, ref, h) <= budget:
                    hi = mid
                else:
                    lo = mid
            Ms = hi
            uT, dt = heat.solve_to_T(scheme, u0, Ns, T, Ms)
            e_c = heat.errors(uT, exact_of(datum, x, T), h)[0]
            e_t = heat.errors(uT, ref, h)[0]
            row[key] = {
                "status": "ok", "N": Ns, "M": Ms, "dt": dt, "r": dt / h ** 2,
                "E_combined": e_c, "E_space": e_space[Ns], "E_time": e_t,
                "triangle_bound": e_space[Ns] + e_t, "meets_target": bool(e_c <= tol),
                **measure_cost(scheme, u0, Ns, T, Ms),
            }

        for key in ("CN", "R"):
            if row["FTCS"]["status"] == "ok" and row[key]["status"] == "ok":
                # Ratio names and table headings both mean FTCS / current scheme.
                row[f"steps_ratio_FTCS_over_{key}"] = row["FTCS"]["M"] / row[key]["M"]
                row[f"wall_ratio_FTCS_over_{key}"] = row["FTCS"]["wall_s"] / row[key]["wall_s"]
        rows.append(row)
        f = row["FTCS"]
        print(f"  tol {tol:.0e}: FTCS N={f.get('N')} M={f.get('M')} "
              f"E={f.get('E_combined', float('nan')):.2e} solve {f.get('wall_s', float('nan')):.3f}s")
        for key in ("CN", "R"):
            c = row[key]
            print(f"            {key:1s} N={c.get('N')} M={c.get('M')} r={c.get('r', float('nan')):.3g} "
                  f"E={c.get('E_combined', float('nan')):.2e} solve {c.get('wall_s', float('nan')):.4f}s "
                  f"steps FTCS/{key} {row.get(f'steps_ratio_FTCS_over_{key}', float('nan')):.1f} "
                  f"wall FTCS/{key} {row.get(f'wall_ratio_FTCS_over_{key}', float('nan')):.2f}")

out["rows"] = rows
out["P9_steps_confirmed"] = bool(all(r.get("steps_ratio_FTCS_over_CN", 1) > 1 for r in rows))
merge_results({"exp06_cost": out})
registry("exp06_cost_accuracy",
         question="What does a required accuracy cost in steps and solve-only wall-clock, FTCS vs CN (vs CN+Rannacher)?",
         changed="target tolerance; scheme; N and M chosen by the declared construction",
         fixed="ladder N=31..2047; datum; T=0.1 (sine)/0.5 (pulse); 5 solve-only repeats; setup excluded",
         grid="ladder, N selected per target", final_time="T exactly, dt=T/M",
         reference="oracle (temporal) + exact sine / series K=4000 (combined)",
         norm="discrete L2", solver_tolerance="SuperLU direct; factorisation outside timed run",
         expected="FTCS needs more steps than CN at every target (P9); wall-clock NOT predicted",
         observed="; ".join(f"{r['datum']} {r['tol']:.0e}: steps x{r.get('steps_ratio_FTCS_over_CN', float('nan')):.0f}, "
                           f"solve x{r.get('wall_ratio_FTCS_over_CN', float('nan')):.2f}" for r in rows),
         output="figures/fig06_cost.png; results.json exp06")

# Rule 7 figure: x = measured cost, y = achieved error, one curve per scheme.
plt = style()
fig, ax = plt.subplots(1, 2, figsize=(10.2, 3.5))
c = colors(3)
for j, datum in enumerate(("sine", "pulse")):
    rs = [r for r in rows if r["datum"] == datum]
    for i, key in enumerate(("FTCS", "CN", "R")):
        marker = "o-" if j == 0 else "s--"
        label = f"{key} ({datum})" if j == 0 else None
        ax[0].loglog([r[key]["M"] for r in rs], [r[key]["E_combined"] for r in rs],
                     marker, color=c[i], ms=4, label=label)
        ax[1].loglog([r[key]["wall_s"] for r in rs], [r[key]["E_combined"] for r in rs],
                     marker, color=c[i], ms=4, label=label)
for a in ax:
    for tol in (1e-3, 1e-4, 1e-5, 1e-6):
        a.axhline(tol, color="0.82", lw=0.45, zorder=0)
ax[0].set_xlabel("cost: time steps $M$ [1]")
ax[0].set_ylabel("achieved $L^2$ error [1]")
ax[0].set_title("(a) CN reaches matched targets with fewer steps")
ax[0].legend(fontsize=7, loc="upper right")
ax[1].set_xlabel("cost: solve-only wall-clock [s]")
ax[1].set_ylabel("achieved $L^2$ error [1]")
ax[1].set_title("(b) solve-only cost on the stated machine")
ax[1].legend(fontsize=7, loc="upper right")
fig.text(0.5, 0.01, "solid: sine, $T=0.1$; dashed: pulse, $T=0.5$; horizontal guides: matched targets",
         ha="center", fontsize=7.5)
fig.tight_layout(rect=(0, 0.045, 1, 1))
savefig(fig, "fig06_cost.png")
