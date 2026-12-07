"""tests/test_smoke.py -- hand-computable checks and pre-registered expectations.

Run:  python tests/test_smoke.py
Every expected value below was computed by hand on grids small enough to do
so (N = 1 and N = 2).  These are the checks that locate the sign, indexing,
boundary and final-time risks named in the AI claim audit (report Appendix B).

Hand computations
  N = 1, h = 1/2:   L = [-2]/h^2 = [-8].
     FTCS: U' = -8U  ->  U^{n+1} = (1 - 8 dt) U^n;  with dt = 0.01: factor 0.92.
     CN:   (1 + 4 dt) U^{n+1} = (1 - 4 dt) U^n;      factor 0.96/1.04 = 12/13.
     Rannacher: two half-steps of BE(dt/2): each U <- U/(1 + (dt/2)*8), so the
     first interval multiplies by (1 + 4 dt)^-2; then CN.
  N = 2, h = 1/3:   T = [[-2, 1], [1, -2]],  L = 9 T.
     eigenvalues of T: -3 (mode (1,1)) and -1 (mode (1,-1)) -> -27, -9.
     T [1,1] = [-1,-1];  T [1,-1] = [-3, 3].
  FTCS one step on e_1 = (1,0,...) with ratio r: (1-2r, r, 0, ...).
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))

import numpy as np

import heat
from heat import (CNRannacher, CrankNicolson, FTCS, G_cn, G_ftcs, errors,
                  exact_sine, grid, oracle, r_sharp, solve_to_T, stencil)

FAIL = []
RECORDS = []


def check(name, got, want, tol=1e-13):
    ok = abs(got - want) <= tol
    FAIL.append(0 if ok else 1)
    RECORDS.append({"name": name, "got": float(got), "expected": float(want),
                    "tolerance": float(tol), "pass": bool(ok)})
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}: got {got:.15g}, "
          f"expected {want:.15g} (tol {tol:g})")


def guard_rejects(N, r):
    """True if the FTCS guard raises for this (N, r)."""
    try:
        FTCS(N, 1.0 / (N + 1), r / (N + 1) ** 2)
    except ValueError:
        return True
    return False


def fit_order(ds, es):
    return float(np.polyfit(np.log(ds), np.log(es), 1)[0])


print("== hand check 1: N = 1 grid (single unknown) ==")
x, h = grid(1)
check("x_1", x[0], 0.5)
check("(L U) for U = 1 is -8", stencil(np.array([1.0]))[0] / h ** 2, -8.0)
dt = 0.01
u1 = FTCS(1, h, dt).run(np.array([1.0]), 1)[0]
check("FTCS one step factor", u1, 1.0 - 8 * dt)
u1 = CrankNicolson(1, h, dt).run(np.array([1.0]), 1)[0]
check("CN one step factor", u1, 0.96 / 1.04)
u1 = CNRannacher(1, h, dt).run(np.array([1.0]), 1)[0]
check("Rannacher first interval (N=1: theta = pi/2, 2 r s^2 = 4 dt)", u1,
      1.0 / (1.0 + 4 * dt) ** 2)
u2 = CNRannacher(1, h, dt).run(np.array([1.0]), 2)[0]
check("Rannacher second interval = CN", u2, (0.96 / 1.04) / (1.0 + 4 * dt) ** 2)
u0 = CNRannacher(1, h, dt).run(np.array([3.0]), 0)[0]
check("M = 0 returns the initial state", u0, 3.0)

print("\n== hand check 2: N = 2 grid (stencil and eigenvalues) ==")
_, h2 = grid(2)
check("T [1,1] -> [-1,-1] (first entry)", stencil(np.array([1.0, 1.0]))[0], -1.0)
check("T [1,1] -> [-1,-1] (second entry)", stencil(np.array([1.0, 1.0]))[1], -1.0)
check("T [1,-1] -> [-3,3] (first entry)", stencil(np.array([1.0, -1.0]))[0], -3.0)
check("T [1,-1] -> [-3,3] (second entry)", stencil(np.array([1.0, -1.0]))[1], 3.0)
L = heat.lap_matrix(2, h2).toarray()
ev = np.sort(np.linalg.eigvalsh(L))
check("eigenvalue -27", ev[0], -27.0)
check("eigenvalue -9", ev[1], -9.0)
check("mu_1 from formula", heat.mu_all(2)[0], 9.0, tol=1e-12)
check("mu_2 from formula", heat.mu_all(2)[1], 27.0, tol=1e-12)
check("L v_1 = -mu_1 v_1 (residual)",
      np.max(np.abs(L @ np.array([1.0, 1.0]) + 9.0 * np.array([1.0, 1.0]))), 0.0)
check("L v_2 = -mu_2 v_2 (residual)",
      np.max(np.abs(L @ np.array([1.0, -1.0]) + 27.0 * np.array([1.0, -1.0]))), 0.0, tol=1e-12)
u_start = np.array([0.3, -0.2])
u_next = CrankNicolson(2, h2, 0.01).run(u_start, 1)
res_cn = ((u_next - u_start) / 0.01
          - 0.5 * (L @ u_start + L @ u_next))
check("CN time-discrete evolution residual", float(np.max(np.abs(res_cn))), 0.0, tol=1e-12)

print("\n== hand check 3: boundary enforcement and indexing ==")
r = 0.3
N = 6
_, h6 = grid(N)
u = FTCS(N, h6, r * h6 ** 2).run(np.eye(N)[0], 1)
want = np.zeros(N)
want[0], want[1] = 1.0 - 2 * r, r
check("FTCS(e_1) = (1-2r, r, 0, ...)", float(np.max(np.abs(u - want))), 0.0)
u = FTCS(N, h6, r * h6 ** 2).run(np.eye(N)[N - 1], 1)
want = np.zeros(N)
want[-1], want[-2] = 1.0 - 2 * r, r
check("FTCS(e_N) = (..., r, 1-2r)", float(np.max(np.abs(u - want))), 0.0)
check("vector length is N (boundary values are not unknowns)", float(len(u)), float(N))
check("row 1 of T 1 is -1: zero Dirichlet neighbour, not a wrapped one",
      stencil(np.ones(N))[0], -1.0)
check("row N of T 1 is -1", stencil(np.ones(N))[-1], -1.0)

print("\n== hand check 4: final-time handling ==")
T = 0.1
for M in (7, 10, 328):
    uT, dtM = solve_to_T("CN", np.sin(np.pi * grid(5)[0]), 5, T, M)
    check(f"t_M = M dt equals T exactly (M={M})", M * dtM, T, tol=1e-15)
uT, dtM = solve_to_T("CN-Rannacher", np.sin(np.pi * grid(5)[0]), 5, T, 1)
check("Rannacher with M = 1 covers exactly one interval (dt = T)", dtM, T)

print("\n== hand check 5: one-step amplification on single modes ==")
N = 20
_, hN = grid(N)
k = 7
th = k * np.pi / (N + 1)
v = np.sin(np.arange(1, N + 1) * th)
for r in (0.3, 0.49):
    fac = FTCS(N, hN, r * hN ** 2).run(v, 1)[3] / v[3]
    check(f"FTCS factor, mode {k}, r={r}", fac, float(G_ftcs(r, th)), tol=1e-13)
for r in (0.5, 5.0, 50.0):
    fac = CrankNicolson(N, hN, r * hN ** 2).run(v, 1)[3] / v[3]
    check(f"CN factor, mode {k}, r={r}", fac, float(G_cn(r, th)), tol=1e-11)
fac = CNRannacher(N, hN, 5.0 * hN ** 2).run(v, 1)[3] / v[3]
check("Rannacher first interval = (1 + 2 r s^2)^-2", fac,
      1.0 / (1.0 + 2 * 5.0 * np.sin(th / 2) ** 2) ** 2, tol=1e-10)

print("\n== hand check 6: sharp FTCS threshold and the guard ==")
for n in (4, 9, 99):
    check(f"r_sharp(N={n}) = 1/(2 cos^2(pi/(2(N+1))))", r_sharp(n),
          1.0 / (2 * np.cos(np.pi / (2 * (n + 1))) ** 2), tol=1e-15)
check("r_sharp - 1/2 ~ pi^2/(8 N^2) -> 0 (N = 10^6)", r_sharp(10 ** 6) - 0.5,
      np.pi ** 2 / (8 * 1e12), tol=1e-16)
check("r = 0.51 is rejected by the guard", float(guard_rejects(99, 0.51)), 1.0)
check("r = 0.5001 is accepted on N = 99 (inside the sharp bound)",
      float(guard_rejects(99, 0.5001)), 0.0)
check("r = 0.51 is accepted with the documented bypass", float(
    (lambda: (FTCS(99, 0.01, 0.51e-4, bypass_guard=True), False)[1])()), 0.0)

print("\n== pre-registered expectations (coarse versions of the report tables) ==")
T = 0.1
x99, h99 = grid(99)
uFT, _ = solve_to_T("FTCS", np.sin(np.pi * x99), 99, T, 2041)   # r ~ 0.49
uCN, _ = solve_to_T("CN", np.sin(np.pi * x99), 99, T, 200)      # r = 5
exact = exact_sine(x99, T)
check("P13 FTCS (r~0.49) u(0.5,0.1) within 1e-4 of the exact value",
      uFT[49], exact[49], tol=1e-4)
check("P13 CN (r=5) u(0.5,0.1) within 1e-4 of the exact value",
      uCN[49], exact[49], tol=1e-4)
check("exact u(0.5,0.1)", exact[49], 0.3727078389, tol=1e-9)
# oracle equals the exact semidiscrete evolution on a single mode
a = heat.sine_coeffs(np.sin(np.pi * x99), 99)
check("sine datum is exactly the first grid mode (|a_2|)", abs(a[1]), 0.0, tol=1e-13)
o = oracle(np.sin(np.pi * x99), T, 99)
check("oracle of the first mode = e^{-mu_1 T} v_1", o[49],
      np.exp(-heat.mu_all(99)[0] * T) * np.sin(np.pi * 0.5), tol=1e-14)
# P1: spatial order ~ 2 (two levels)
es = []
for n in (31, 63):
    x, hh = grid(n)
    es.append(errors(oracle(heat.sine_datum(n), T, n), exact_sine(x, T), hh)[0])
check("P1 spatial order (N=31->63) ~ 2", fit_order([1 / 32, 1 / 64], es), 2.0, tol=0.05)
# P2: temporal orders ~ 1 (FTCS), 2 (CN)
n = 31
x, hh = grid(n)
u0 = heat.sine_datum(n)
ref = oracle(u0, T, n)
Ms = [205, 410, 820]
eF = [errors(solve_to_T("FTCS", u0, n, T, M)[0], ref, hh)[0] for M in Ms]
check("P2 FTCS temporal order ~ 1", fit_order([T / M for M in Ms], eF), 1.0, tol=0.02)
Ms = [5, 10, 20, 40]
eC = [errors(solve_to_T("CN", u0, n, T, M)[0], ref, hh)[0] for M in Ms]
check("P2 CN temporal order ~ 2", fit_order([T / M for M in Ms], eC), 2.0, tol=0.02)
# pulse datum: both schemes are second order only once dt resolves the stiff
# modes (r = T/(M h^2) small enough); coarse M lie in a pre-asymptotic regime
up = heat.pulse_datum(n)
refp = oracle(up, T, n)
Ms = [160, 320, 640]
eRp = [errors(solve_to_T("CN-Rannacher", up, n, T, M)[0], refp, hh)[0] for M in Ms]
check("P2 CN+Rannacher temporal order ~ 2 (pulse datum, resolved range M >= 160)",
      fit_order([T / M for M in Ms], eRp), 2.0, tol=0.02)
eCp = [errors(solve_to_T("CN", up, n, T, M)[0], refp, hh)[0] for M in Ms]
check("P2 CN temporal order ~ 2 (pulse datum, resolved range M >= 160)",
      fit_order([T / M for M in Ms], eCp), 2.0, tol=0.02)

all_pass = not any(FAIL)
out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "smoke_results.json"), "w", encoding="utf-8") as fh:
    json.dump({"all_pass": all_pass, "checks": RECORDS}, fh, indent=2, allow_nan=False)
print("\n" + ("ALL CHECKS PASS" if all_pass else f"{sum(FAIL)} CHECK(S) FAILED"))
sys.exit(0 if all_pass else 1)
