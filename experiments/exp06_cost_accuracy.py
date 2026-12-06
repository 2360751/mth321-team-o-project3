"""exp06_cost_accuracy.py -- what does a given accuracy cost, in steps and in
wall-clock time, for FTCS versus CN (and CN with the Rannacher start-up)?

Construction (declared before running, Prediction P9): for a target tolerance
``tol`` on the combined error ||U(T) - u(T)||_{h,2}:
  * CN / CN-Rannacher: N* = smallest N of a fixed ladder with spatial error
    E_space(N) = ||rho_h(T) - u(T)|| <= tol/2, then M* = smallest M with
    temporal error E_time(N*, M) = ||U^M - rho_h(T)|| <= tol/2 (doubling, then
    bisection).  The triangle inequality guarantees ||U^M - u(T)|| <= tol; the
    combined error is then measured (it may be smaller: the two errors have
    opposite signs here -- that cancellation is NOT claimed as accuracy).
  * FTCS: r <= 1/2 pins M(N) = ceil(2 T / h^2); N* = smallest N of the ladder
    with the measured combined error <= tol (no freedom in M).
Cost = wall-clock of solve_to_T (including the LU factorisation for CN), best
of 5 repeats, same machine, same Python loop.  The wall-clock ratio was NOT
predicted (P9): the step-count ratio was.
Data: smooth sine datum, T = 0.1 (exact solution closed form); pulse datum,
T = 0.5 (reference: sine series, K = 4000).
Output: figures/fig06_cost.png, results.json['exp06_cost'].
"""
import time

import numpy as np

from common import merge_results, registry, savefig, style, colors
import heat

LADDER = [31, 63, 95, 127, 191, 255, 383, 511, 767, 1023, 1535, 2047]
TARGETS = {"sine": [1e-3, 1e-4, 1e-5, 1e-6], "pulse": [1e-3, 1e-4, 1e-5]}
T_OF = {"sine": 0.1, "pulse": 0.5}
out = {"ladder": LADDER, "repeats": 5}
rows = []


def exact_of(datum, x, t):
    return heat.exact_sine(x, t) if datum == "sine" else heat.exact_pulse(x, t)


def e_time(scheme, u0, N, T, M, ref, h):
    uT, _ = heat.solve_to_T(scheme, u0, N, T, M)
    return heat.errors(uT, ref, h)[0]


for datum in ("sine", "pulse"):
    T = T_OF[datum]
    print(f"exp06: datum = {datum}, T = {T}")
    # spatial errors along the ladder (oracle vs exact)
    e_space = {}
    for N in LADDER:
        x, h = heat.grid(N)
        u0 = heat.sine_datum(N) if datum == "sine" else heat.pulse_datum(N)
        e_space[N] = heat.errors(heat.oracle(u0, T, N), exact_of(datum, x, T), h)[0]
    out[f"{datum}_spatial_floor"] = [{"N": N, "E_space": e_space[N]} for N in LADDER]
    for tol in TARGETS[datum]:
        row = {"datum": datum, "T": T, "tol": tol}
        # ---------------- FTCS: M pinned by r <= 1/2
        best = None
        for N in LADDER:
            x, h = heat.grid(N)
            u0 = heat.sine_datum(N) if datum == "sine" else heat.pulse_datum(N)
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
            u0 = heat.sine_datum(N) if datum == "sine" else heat.pulse_datum(N)
            times = []
            for _ in range(5):
                t0 = time.perf_counter()
                heat.solve_to_T("FTCS", u0, N, T, M)
                times.append(time.perf_counter() - t0)
            row["FTCS"] = {"status": "ok", "N": N, "M": M, "dt": dt, "r": dt / h ** 2,
                           "E_combined": e, "E_space": e_space[N],
                           "E_time": heat.errors(heat.solve_to_T("FTCS", u0, N, T, M)[0], heat.oracle(u0, T, N), h)[0],
                           "wall_best_s": min(times), "wall_all_s": times}
        # ---------------- CN and CN-Rannacher: triangle-inequality construction
        for scheme, key in (("CN", "CN"), ("CN-Rannacher", "R")):
            Ns = next((N for N in LADDER if e_space[N] <= tol / 2), None)
            if Ns is None:
                row[key] = {"status": "spatial floor above tol/2 on the whole ladder"}
                continue
            x, h = heat.grid(Ns)
            u0 = heat.sine_datum(Ns) if datum == "sine" else heat.pulse_datum(Ns)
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
            times = []
            for _ in range(5):
                t0 = time.perf_counter()
                heat.solve_to_T(scheme, u0, Ns, T, Ms)
                times.append(time.perf_counter() - t0)
            row[key] = {"status": "ok", "N": Ns, "M": Ms, "dt": dt, "r": dt / h ** 2,
                        "E_combined": e_c, "E_space": e_space[Ns], "E_time": e_t,
                        "triangle_bound": e_space[Ns] + e_t, "meets_target": bool(e_c <= tol),
                        "wall_best_s": min(times), "wall_all_s": times}
        # ratios
        for key in ("CN", "R"):
            if row["FTCS"]["status"] == "ok" and row[key]["status"] == "ok":
                row[f"steps_ratio_FTCS_over_{key}"] = row["FTCS"]["M"] / row[key]["M"]
                row[f"wall_ratio_FTCS_over_{key}"] = row["FTCS"]["wall_best_s"] / row[key]["wall_best_s"]
        rows.append(row)
        f = row["FTCS"]
        print(f"  tol {tol:.0e}: FTCS N={f.get('N')} M={f.get('M')} E={f.get('E_combined', float('nan')):.2e} "
              f"wall {f.get('wall_best_s', float('nan')):.3f}s")
        for key in ("CN", "R"):
            c = row[key]
            print(f"            {key:1s} N={c.get('N')} M={c.get('M')} r={c.get('r', float('nan')):.3g} "
                  f"E={c.get('E_combined', float('nan')):.2e} (space {c.get('E_space', float('nan')):.2e} + time "
                  f"{c.get('E_time', float('nan')):.2e}) wall {c.get('wall_best_s', float('nan')):.3f}s "
                  f"steps ratio {row.get(f'steps_ratio_FTCS_over_{key}', float('nan')):.1f} "
                  f"wall ratio {row.get(f'wall_ratio_FTCS_over_{key}', float('nan')):.2f}")

out["rows"] = rows
ok_steps = all(r.get("steps_ratio_FTCS_over_CN", 1) > 1 for r in rows)
out["P9_steps_confirmed"] = bool(ok_steps)
merge_results({"exp06_cost": out})
registry("exp06_cost_accuracy",
         question="What does a required accuracy cost in time steps and in wall-clock, FTCS vs CN (vs CN+Rannacher)?",
         changed="target tolerance; scheme; N and M chosen by the declared construction",
         fixed="ladder N = 31..2047; datum; T = 0.1 (sine) / 0.5 (pulse); best of 5 wall-clock repeats",
         grid="ladder, N* selected per target",
         final_time="T exactly, dt = T/M",
         reference="oracle (temporal) + exact sine / series K = 4000 (combined)",
         norm="discrete L2",
         solver_tolerance="SuperLU direct (no tolerance)",
         expected="FTCS needs more steps than CN at every target (P9); wall-clock NOT predicted",
         observed="; ".join(f"{r['datum']} {r['tol']:.0e}: steps x{r.get('steps_ratio_FTCS_over_CN', float('nan')):.0f}, "
                           f"wall x{r.get('wall_ratio_FTCS_over_CN', float('nan')):.2f}" for r in rows),
         output="figures/fig06_cost.png; results.json exp06")

# ------------------------------------------------------------------ figure
plt = style()
fig, ax = plt.subplots(1, 3, figsize=(10.4, 3.3))
c = colors(3)
for j, datum in enumerate(("sine", "pulse")):
    rs = [r for r in rows if r["datum"] == datum]
    tols = [r["tol"] for r in rs]
    for i, key in enumerate(("FTCS", "CN", "R")):
        ms = [r[key].get("M", np.nan) for r in rs]
        ws = [r[key].get("wall_best_s", np.nan) for r in rs]
        ax[0].loglog(tols, ms, "o-" if j == 0 else "s--", color=c[i], ms=4,
                     label=f"{key} ({datum})" if j == 0 else None)
        ax[1].loglog(tols, ws, "o-" if j == 0 else "s--", color=c[i], ms=4)
    for i, key in enumerate(("CN", "R")):
        sr = [r.get(f"steps_ratio_FTCS_over_{key}", np.nan) for r in rs]
        ax[2].semilogx(tols, sr, "o-" if j == 0 else "s--", color=c[i + 1], ms=4,
                       label=f"FTCS steps / {key} steps ({datum})")
ax[0].set_xlabel("target tolerance")
ax[0].set_ylabel("time steps M")
ax[0].set_title("(a) steps needed; solid sine (T=0.1), dashed pulse (T=0.5)")
ax[0].legend(fontsize=6.5)
ax[1].set_xlabel("target tolerance")
ax[1].set_ylabel("wall-clock, best of 5 [s]")
ax[1].set_title("(b) wall-clock (not predicted)")
ax[2].axhline(1.0, color="k", lw=0.6)
ax[2].set_xlabel("target tolerance")
ax[2].set_ylabel("step ratio")
ax[2].set_title("(c) step ratio FTCS / implicit scheme")
ax[2].legend(fontsize=6.5)
fig.tight_layout()
savefig(fig, "fig06_cost.png")
