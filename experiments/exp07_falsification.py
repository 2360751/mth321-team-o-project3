"""exp07_falsification.py -- can the audits catch a planted defect?  Four
defects of the kinds named in the AI claim audit (sign, order, boundary
closure, final time) are planted in LOCAL copies of the schemes; none of them
is ever imported by ``code/heat.py``.  Seven audits are run on the clean code
(must pass all) and on each defect (Prediction P12: each caught by at least
one audit, and in a way the others are not).

Defects
  D1 sign      FTCS with the stencil sign flipped (u_t = -L u).
  D2 order     CN implemented as backward Euler (theta = 1 instead of 1/2).
  D3 boundary  zero-gradient closure at x = 1 (ghost value U_{N+1} := U_N
               instead of the zero Dirichlet value).
  D4 final time  M = floor(T / dt) steps of a nominal dt, reported as "at T"
               (t_M != T; dt_nominal = 0.003, T = 0.1, t_M = 0.099).
Audits
  A1 hand check (N = 1 factors)        A5 final time: t_M = T and the time
  A2 modal one-step factors               inferred from the sine amplitude
  A3 temporal order vs the oracle        A6 stability: FTCS r = 0.49 top mode,
  A4 boundary operator on constant data     CN norm non-increasing
                                         A7 reference value u(0.5, 0.1)
Output: figures/fig07_falsification.png, results.json['exp07_falsification'].
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from common import fit_order, merge_results, registry, savefig, style, colors
import heat

VARIANTS = ("clean", "D1 sign", "D2 order", "D3 boundary", "D4 final time")


# ------------------------------------------------------------- planted defects
class FTCSFlipped(heat.FTCS):
    """D1: U^{n+1} = (1 + 2r) U - r (neighbours): the sign of L is flipped."""

    def run(self, u0, M, record=None):
        u = np.array(u0, dtype=float)
        for _ in range(M):
            v = (1.0 + 2.0 * self.r) * u
            v[:-1] -= self.r * u[1:]
            v[1:] -= self.r * u[:-1]
            u = v
        return u


class CNAsBE(heat.CrankNicolson):
    """D2: theta = 1 (backward Euler) while everything else says CN."""

    def __init__(self, N, h, dt):
        super().__init__(N, h, dt)
        self.lu = spla.splu((sp.identity(N, format="csc", dtype=float) - dt * heat.lap_matrix(N, h)).tocsc())

    def step(self, u):
        return self.lu.solve(u)


class CNClosure(heat.CrankNicolson):
    """D3: zero-gradient ghost U_{N+1}=U_N, consistently in BOTH CN operators."""

    def __init__(self, N, h, dt):
        self.N, self.h, self.dt = N, h, dt
        self.r = dt / h ** 2
        Lc = heat.lap_matrix(N, h).tolil()
        Lc[N - 1, N - 1] += 1.0 / h ** 2   # (-2 U_N + U_{N+1}) -> -U_N
        Lc = Lc.tocsc()
        eye = sp.identity(N, format="csc", dtype=float)
        self.lu = spla.splu((eye - 0.5 * dt * Lc).tocsc())
        self.rhs_matrix = (eye + 0.5 * dt * Lc).tocsc()

    def step(self, u):
        return self.lu.solve(self.rhs_matrix @ u)


def make(variant, scheme, N, dt):
    _, h = heat.grid(N)
    if scheme == "FTCS":
        cls = FTCSFlipped if variant == "D1 sign" else heat.FTCS
        return cls(N, h, dt)
    cls = {"D2 order": CNAsBE, "D3 boundary": CNClosure}.get(variant, heat.CrankNicolson)
    return cls(N, h, dt)


def solve_to_T(variant, scheme, u0, N, T, M):
    """The final-time route.  D4: nominal dt, M = floor(T/dt) steps, reported
    at T.  Returns (U, t_final, T)."""
    if variant == "D4 final time":
        dt_nom = 0.003
        Mk = int(np.floor(T / dt_nom))
        return make(variant, scheme, N, dt_nom).run(u0, Mk), Mk * dt_nom, T
    dt = T / M                      # the clean route: M full steps, t_M = T exactly
    return make(variant, scheme, N, dt).run(u0, M), M * dt, T


# ------------------------------------------------------------------- audits
def a1_hand_check(v):
    _, h = heat.grid(1)
    f = make(v, "FTCS", 1, 0.01).run(np.array([1.0]), 1)[0] / (1.0 - 8 * 0.01) - 1
    c = make(v, "CN", 1, 0.01).run(np.array([1.0]), 1)[0] / (0.96 / 1.04) - 1
    return abs(f) < 1e-12 and abs(c) < 1e-12, f"FTCS rel dev {f:+.1e}, CN rel dev {c:+.1e}"


def a2_modal(v):
    N, k = 20, 7
    _, h = heat.grid(N)
    th = k * np.pi / (N + 1)
    w = np.sin(np.arange(1, N + 1) * th)
    fF = make(v, "FTCS", N, 0.3 * h ** 2).run(w, 1)[3] / w[3] - float(heat.G_ftcs(0.3, th))
    fC = make(v, "CN", N, 5.0 * h ** 2).run(w, 1)[3] / w[3] - float(heat.G_cn(5.0, th))
    return abs(fF) < 1e-10 and abs(fC) < 1e-9, f"FTCS dev {fF:+.1e}, CN dev {fC:+.1e}"


def a3_order(v):
    res = []
    for sch, N, Ms, want in (("FTCS", 15, (100, 200, 400), 1.0), ("CN", 31, (10, 20, 40), 2.0)):
        x, h = heat.grid(N)
        u0 = heat.sine_datum(N)
        T = 0.1
        ref = heat.oracle(u0, T, N)
        es = [heat.errors(make(v, sch, N, T / M).run(u0, M), ref, h)[0] for M in Ms]
        res.append(fit_order([T / M for M in Ms], es)[0])
    ok = abs(res[0] - 1) < 0.05 and abs(res[1] - 2) < 0.1
    return ok, f"FTCS order {res[0]:.3f} (want 1), CN order {res[1]:.3f} (want 2)"


def a4_boundary(v):
    N = 20
    _, h = heat.grid(N)
    r = 1e-3
    ones = np.ones(N)
    gF = (make(v, "FTCS", N, r * h ** 2).run(ones, 1) - 1.0) / (r * h ** 2)
    gC = (make(v, "CN", N, r * h ** 2).run(ones, 1) - 1.0) / (r * h ** 2)
    ok = all(abs(g[-1] * h ** 2 + 1) < 1e-2 and abs(g[0] * h ** 2 + 1) < 1e-2 for g in (gF, gC))
    return ok, f"(L 1)_N h^2: FTCS {gF[-1] * h ** 2:+.3f}, CN {gC[-1] * h ** 2:+.3f} (want -1)"


def a5_final_time(v):
    """Bookkeeping (t_M = M dt = T to 1e-14) and an inference that does not
    trust the bookkeeping: the first-mode amplitude decays like e^{-mu_1 t},
    so t can be read off from the mid-point value relative to the oracle.
    M = 1000: the clean second-order scheme shifts the inferred time by ~1e-9;
    tolerance 1e-4 is below the 1e-3 shift a drifted t_M = 0.099 produces."""
    N = 99
    x, _ = heat.grid(N)
    u0 = heat.sine_datum(N)
    T = 0.1
    u, tM, _ = solve_to_T(v, "CN", u0, N, T, 1000)
    orc = heat.oracle(u0, T, N)
    mu1 = float(heat.mu_all(N)[0])
    t_inf = T - np.log(u[49] / orc[49]) / mu1
    ok = abs(tM - T) < 1e-14 and abs(t_inf - T) < 1e-4
    return ok, f"t_M = {tM:.6f} vs T = {T}, inferred time {t_inf:.7f}", abs(t_inf - T)


def a6_stability(v):
    N = 99
    _, h = heat.grid(N)
    v0 = heat.top_mode(N)
    amp = float(np.max(np.abs(make(v, "FTCS", N, 0.49 * h ** 2).run(v0, 50))))
    up = heat.pulse_datum(N)
    st = make(v, "CN", N, 5.0 * h ** 2)
    u = up.copy()
    worst = 0.0
    for _ in range(50):
        un = st.run(u, 1)
        worst = max(worst, heat.l2(un, h) / heat.l2(u, h))
        u = un
    return amp <= 1.0 + 1e-12 and worst <= 1 + 1e-12, f"FTCS top-mode amp after 50 steps {amp:.3e}; CN max norm ratio {worst:.12f}"


def a7_reference(v):
    N = 99
    x, _ = heat.grid(N)
    u0 = heat.sine_datum(N)
    exact = heat.exact_sine(x, 0.1)[49]
    errors_found, messages = [], []
    ok = True
    for scheme, M in (("FTCS", 2041), ("CN", 200)):
        try:
            u, _, _ = solve_to_T(v, scheme, u0, N, 0.1, M)
            err = abs(u[49] - exact)
            errors_found.append(err)
            messages.append(f"{scheme} |err| {err:.1e}")
            ok = ok and err < 1e-4
        except Exception as exc:
            ok = False
            messages.append(f"{scheme} run rejected: {type(exc).__name__}")
    value = max(errors_found) if errors_found else None
    return ok, "; ".join(messages) + " (tol 1e-4)", value


AUDITS = [("A1 hand check", a1_hand_check), ("A2 modal factors", a2_modal), ("A3 temporal order", a3_order),
          ("A4 boundary operator", a4_boundary), ("A5 final time", a5_final_time), ("A6 stability", a6_stability),
          ("A7 reference value", a7_reference)]

matrix, detail, value = {}, {}, {}
for v in VARIANTS:
    matrix[v], detail[v], value[v] = {}, {}, {}
    for name, fn in AUDITS:
        try:
            with np.errstate(all="ignore"):
                res = fn(v)
            ok, msg = res[0], res[1]
            value[v][name] = res[2] if len(res) > 2 else None
        except Exception as exc:          # a rejected run is itself an audit signal
            ok, msg, value[v][name] = False, f"run rejected: {type(exc).__name__}: {str(exc)[:70]}", None
        matrix[v][name] = "PASS" if ok else "FLAG"
        detail[v][name] = msg
    flagged = [n for n, s in matrix[v].items() if s == "FLAG"]
    print(f"{v:15s}: {'all pass' if not flagged else 'FLAGGED by ' + ', '.join(flagged)}")
    for n in AUDITS:
        print(f"      {n[0]:20s} {matrix[v][n[0]]:5s} {detail[v][n[0]]}")

caught = {v: any(s == "FLAG" for s in matrix[v].values()) for v in VARIANTS[1:]}
distinct = len({tuple(matrix[v][n] for n in matrix[v]) for v in VARIANTS[1:]}) == len(VARIANTS) - 1
clean_ok = all(s == "PASS" for s in matrix["clean"].values())
out = {"matrix": matrix, "detail": detail, "value": value, "clean_passes_all": clean_ok,
       "each_defect_caught": caught, "defects_flagged_distinctly": distinct,
       "P12_confirmed": all(caught.values()) and distinct and clean_ok}
print(f"clean passes all: {clean_ok}; each defect caught: {all(caught.values())}; "
      f"distinct flag patterns: {distinct} -> P12 {'CONFIRMED' if out['P12_confirmed'] else 'FALSIFIED'}")
merge_results({"exp07_falsification": out})
registry("exp07_falsification",
         question="Do the audits catch a planted sign, order, boundary-closure or final-time defect?",
         changed="one planted defect at a time (local copies; production code untouched)",
         fixed="audit parameters listed in the module docstring",
         grid="N = 1, 15, 20, 31, 99", final_time="T = 0.1 (A3, A5, A7); fixed step counts otherwise",
         reference="closed forms, oracle, exact sine", norm="pointwise; L2", solver_tolerance="SuperLU direct",
         expected="P12: every defect flagged by >= 1 audit; clean code passes all",
         observed="; ".join(f"{v}: {[n for n, s in matrix[v].items() if s == 'FLAG']}" for v in VARIANTS),
         output="figures/fig07_falsification.png; results.json exp07")

# ------------------------------------------------------------------ figure
plt = style()
fig, ax = plt.subplots(1, 2, figsize=(10.2, 3.4), gridspec_kw={"width_ratios": [1.3, 1]})
names = [n for n, _ in AUDITS]
ticks = [v.replace(" ", "\n") for v in VARIANTS]
ax[0].set_xticks(range(len(VARIANTS)))
ax[0].set_xticklabels(ticks, fontsize=7.5)
ax[0].set_yticks(range(len(names)))
ax[0].set_yticklabels(names, fontsize=7.5)
for i, v in enumerate(VARIANTS):
    for j, n in enumerate(names):
        ax[0].add_patch(plt.Rectangle((i - 0.5, j - 0.5), 1, 1,
                                      facecolor="#2a9d8f" if matrix[v][n] == "PASS" else "#e76f51", alpha=0.85))
        ax[0].text(i, j, matrix[v][n], ha="center", va="center", fontsize=6.5, color="white")
ax[0].set_xlim(-0.5, len(VARIANTS) - 0.5)
ax[0].set_ylim(len(names) - 0.5, -0.5)
ax[0].grid(False)
ax[0].set_title("(a) every planted defect is caught by a distinct pattern")

xs = np.arange(len(VARIANTS))
w = 0.38
a5 = [value[v]["A5 final time"] if value[v]["A5 final time"] is not None else np.nan for v in VARIANTS]
a7 = [value[v]["A7 reference value"] if value[v]["A7 reference value"] is not None else np.nan for v in VARIANTS]
a5 = [min(a, 1e2) if np.isfinite(a) and a > 0 else (1e-12 if np.isfinite(a) else np.nan) for a in a5]
a7 = [min(a, 1e2) if np.isfinite(a) and a > 0 else (1e-12 if np.isfinite(a) else np.nan) for a in a7]
ax[1].bar(xs - w / 2, a5, width=w, color="#457b9d", label="A5 |inferred time - T| (tol 1e-4)")
ax[1].bar(xs + w / 2, a7, width=w, color="#e9c46a", label="A7 max |u(0.5,0.1) error| (tol 1e-4)")
for i, (aa, bb) in enumerate(zip(a5, a7)):
    if not np.isfinite(aa) and not np.isfinite(bb):
        ax[1].text(i, 2e-12, "rejected /\nno value", ha="center", va="bottom", fontsize=6)
ax[1].axhline(1e-4, color="k", lw=0.7, ls=":")
ax[1].set_yscale("log")
ax[1].set_ylim(1e-12, 1e2)
ax[1].set_xticks(xs)
ax[1].set_xticklabels(ticks, fontsize=7.5)
ax[1].set_ylabel("measured deviation [1]")
ax[1].set_title("(b) independent time/reference audits expose drift")
ax[1].legend(fontsize=6.5, loc="upper left")
fig.tight_layout()
savefig(fig, "fig07_falsification.png")
