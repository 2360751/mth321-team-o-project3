"""exp05_positivity.py -- when does one step keep non-negative data
non-negative?  Closed-form limits (derived in the report, Section 5) versus
measured thresholds, for several data.  This tests predictions P10 and P11 of
the pre-computation record, both of which were written as UNCERTAIN.

Closed forms (half-line analysis of the CN step matrix S = (I - rT/2)^{-1}(I + rT/2) = 2A^{-1} - I,
A = I - rT/2, Green's function of A on the half-line j >= 1 (Dirichlet at j = 0)):
column 1:  g_j = (A^{-1} e_1)_j = g_1 rho^{j-1},  g_1 = (1-rho)^2,  rho + 1/rho = 2(1+r)/r,
interior diagonal: (A^{-1})_ii = 1/sqrt(1+2r)  (line + image).

    rho(r) = r / (1 + r + sqrt(1 + 2r)),
    spike  e_1       :  min S e_1 = S_11 = 2 (1-rho)^2 - 1     -> zero at r = 4 - 2 sqrt 2,
    spike  e_i (far) :  min S e_i = S_ii = 2/sqrt(1+2r) - 1   -> zero at r = 3/2,
    step 1_[0,1/2]   :  U^1_1     = 2 g_1/(1-rho) - 1 = 1 - 2 rho -> zero at r = 4,
    CN half step     :  r -> r/2 in the spike formula        -> zero at r = 8 - 4 sqrt 2,
    BE half step     :  A^{-1} is an M-matrix inverse: positive for all r,
    two BE half steps (Rannacher start-up) w = A^{-2} e_1:  w_j = w_1 j rho^{j-1},
        w_1 = (1-rho)^3/(1+rho)  (positive for all r);  then the first CN step:
        (S w)_1 = w_1 [ 2 (1-rho)^2 / (1-rho^2)^2 - 1 ]   -> zero at rho = sqrt2 - 1, r = 1 + sqrt2.

Finite-grid corrections are datum dependent: the boundary-spike cone threshold
has a far-image correction O(rho^{2(N+1)}), whereas an interior spike depends on
its distance to both boundaries and a truncated step also has an O(rho^m)
right-edge correction.  The closed forms above are HALF-LINE limits, not exact
finite-grid identities for every datum.
Pulse datum 1_[1/4,1/2] (compatible): threshold NOT predicted (P10); measured in
exp04 and compared here with the cone limit.
Grid: N = 49 for the bisections (dense step matrices) and same-grid production
stepper checks; N = 99 for the full runs.  Output: figures/fig05_positivity.png,
results.json['exp05'].
"""
import numpy as np
from scipy.optimize import brentq

from common import bisect_threshold, load_results, merge_results, registry, savefig, style, colors
import heat

SQ2 = np.sqrt(2.0)
CONE = 4.0 - 2.0 * SQ2
INTERIOR = 1.5
STEP = 4.0
CN_HALF = 8.0 - 4.0 * SQ2


def rho(r):
    """rho + 1/rho = 2(1+r)/r, the smaller root."""
    r = np.asarray(r, float)
    return r / (1.0 + r + np.sqrt(1.0 + 2.0 * r))


def s11(r):
    return 2.0 * (1.0 - rho(r)) ** 2 - 1.0


def sii(r):
    return 2.0 / np.sqrt(1.0 + 2.0 * r) - 1.0


def step_value(r):
    return 1.0 - 2.0 * rho(r)


def rannacher_then_cn_value(r):
    """(S w)_1 for w = A^{-2} e_1 (two BE half steps, then one CN step)."""
    rc = float(rho(r))
    w1 = (1 - rc) ** 3 / (1 + rc)
    return w1 * (2.0 * (1 - rc) ** 2 / (1 - rc ** 2) ** 2 - 1.0)


RANNACHER_THEN_CN = brentq(lambda r: rannacher_then_cn_value(r), 1.0, 3.0, xtol=1e-15)
assert abs(RANNACHER_THEN_CN - (1.0 + SQ2)) < 1e-12
out = {"closed_forms": {"cone_limit_spike": CONE, "interior_spike": INTERIOR, "step": STEP,
                        "cn_half_step": CN_HALF, "rannacher_then_cn": RANNACHER_THEN_CN,
                        "rannacher_then_cn_equation": "rho = sqrt2 - 1, i.e. r = 1 + sqrt2",
                        "be_half_step": "positive for all r (M-matrix)"}}
print("exp05: closed forms")
for k, v in out["closed_forms"].items():
    print(f"  {k:28s} {v}")


def step_datum(N):
    """Incompatible step: 1 on x <= 1/2 (jump at the Dirichlet end x = 0)."""
    x, _ = heat.grid(N)
    return (x <= 0.5 + 1e-12).astype(float)


def spike(N):
    return np.eye(N)[0]


def interior(N):
    return np.eye(N)[N // 2]


def min_after(kind, N, r, datum):
    """Minimum of the state after the named start, dense matrices."""
    if kind == "CN":
        return float((heat.step_matrix("CN", N, r) @ datum).min())
    if kind == "CN-half":
        return float((heat.step_matrix("CN", N, r / 2.0) @ datum).min())
    if kind == "BE-half":
        return float((heat.step_matrix("BE-half", N, r) @ datum).min())
    if kind == "BE-half x2":
        B = heat.step_matrix("BE-half", N, r)
        return float((B @ (B @ datum)).min())
    if kind == "Rannacher then CN":
        B = heat.step_matrix("BE-half", N, r)
        S = heat.step_matrix("CN", N, r)
        return float((S @ (B @ (B @ datum))).min())
    if kind == "cone":                    # entry-wise: is S(r) itself non-negative?
        return float(heat.step_matrix("CN", N, r).min())
    if kind == "cone FTCS":
        return float(heat.step_matrix("FTCS", N, r).min())
    raise KeyError(kind)


def threshold(kind, N, datum, hi=1e4):
    f = lambda r: min_after(kind, N, r, datum)
    if f(hi) >= 0:
        return None
    return bisect_threshold(f, 1e-6, hi)


# ------------------------------------------------------ (a) cone limit vs closed form
print("exp05 (a): cone limit (entry-wise non-negativity of S) vs 4 - 2 sqrt 2, finite-size correction")
cone_rows = []
for N in (5, 9, 19, 49):
    meas = threshold("cone", N, None)
    cone_rows.append({"N": N, "measured": meas, "closed": CONE, "diff": meas - CONE,
                      "rho_power": float(rho(CONE) ** (2 * (N + 1))),
                      "ftcs_measured": threshold("cone FTCS", N, None)})
    print(f"  N={N:3d}: measured {meas:.15f}, closed {CONE:.15f}, diff {meas - CONE:+.3e} "
          f"(rho^(2(N+1)) = {cone_rows[-1]['rho_power']:.3e}); FTCS cone limit {cone_rows[-1]['ftcs_measured']:.12f}")
out["cone_limit"] = cone_rows
out["ftcs_cone_limit_closed"] = 0.5

# ------------------------------------------------------ (b) spike / step thresholds
print("exp05 (b): one-step positivity thresholds, N = 49 (dense) -- measured vs closed form")
rows = []
for kind, datum, closed, label in (
        ("CN", "spike", CONE, "spike e_1"),
        ("CN-half", "spike", CN_HALF, "CN half step, e_1"),
        ("BE-half", "spike", None, "BE half step, e_1"),
        ("BE-half x2", "spike", None, "two BE half steps, e_1"),
        ("Rannacher then CN", "spike", RANNACHER_THEN_CN, "two BE half steps then CN, e_1"),
        ("CN", "interior", INTERIOR, "spike e_i (interior)"),
        ("CN", "step", STEP, "step 1_[0,1/2] (incompatible)")):
    for N in (5, 9, 19, 49):
        d = {"spike": spike(N), "interior": interior(N), "step": step_datum(N)}[datum]
        meas = threshold(kind, N, d)
        rows.append({"kind": kind, "datum": datum, "label": label, "N": N,
                     "measured": meas, "closed": closed,
                     "diff": None if (meas is None or closed is None) else meas - closed,
                     "value_at_r2": min_after(kind, N, 2.0, d),
                     "value_at_r5": min_after(kind, N, 5.0, d)})
for row in rows:
    m = "none (positive for all r)" if row["measured"] is None else f"{row['measured']:.15f}"
    d = "" if row["diff"] is None else f"  diff {row['diff']:+.3e}"
    print(f"  {row['label']:38s} N={row['N']:3d}: measured {m}  closed {row['closed']}{d}")
out["thresholds"] = rows
r49 = {row["label"]: row for row in rows if row["N"] == 49}
out["P11"] = {"predicted": INTERIOR, "measured": r49["two BE half steps then CN, e_1"]["measured"],
              "closed_form": RANNACHER_THEN_CN,
              "confirmed": abs(r49["two BE half steps then CN, e_1"]["measured"] - INTERIOR) < 1e-6}
print(f"  P11 (predicted 3/2 = {INTERIOR}): measured {out['P11']['measured']:.6f}; "
      f"closed form {RANNACHER_THEN_CN:.6f} -> {'CONFIRMED' if out['P11']['confirmed'] else 'FALSIFIED'}")

# ------------------------------------------------------ (c) closed-form values vs dense/stepper
print("exp05 (c): half-line closed forms vs dense matrices and team steppers on the SAME grid (N = 49)")
vals = []
for r in (0.5, 1.0, CONE, 2.0, 5.0, 20.0):
    N = 49
    S = heat.step_matrix("CN", N, r)
    B = heat.step_matrix("BE-half", N, r)
    row = {"r": r,
           "S11_dense": float((S @ spike(N))[0]), "S11_closed": float(s11(r)),
           "Sii_dense": float((S @ interior(N))[N // 2]), "Sii_closed": float(sii(r)),
           "step_dense": float((S @ step_datum(N))[0]), "step_closed": float(step_value(r)),
           "ran_then_cn_dense": float((S @ (B @ (B @ spike(N))))[0]),
           "ran_then_cn_closed": float(rannacher_then_cn_value(r)),
           "w1_dense": float((B @ (B @ spike(N)))[0]),
           "w1_closed": float((1 - rho(r)) ** 3 / (1 + rho(r)))}
    # team steppers on the SAME N = 49 grid: dense-vs-stepper agreement is
    # then a round-off check.  The half-line column is a separate asymptotic
    # reference and is not asserted to equal every finite-grid value.
    _, h = heat.grid(N)
    row["S11_stepper_N49"] = float(heat.make_stepper("CN", N, r * h ** 2).run(spike(N), 1)[0])
    row["step_stepper_N49"] = float(heat.make_stepper("CN", N, r * h ** 2).run(step_datum(N), 1)[0])
    st = heat.make_stepper("CN-Rannacher", N, r * h ** 2)
    rec = {}
    st.run(spike(N), 2, rec)
    row["ran_then_cn_stepper_N49"] = float(rec[2][0])
    vals.append(row)
    print(f"  r={r:.6f}: S11 dense {row['S11_dense']:+.6e} closed {row['S11_closed']:+.6e} stepper {row['S11_stepper_N49']:+.6e} | "
          f"Sii {row['Sii_dense']:+.6e}/{row['Sii_closed']:+.6e} | step {row['step_dense']:+.6e}/{row['step_closed']:+.6e} "
          f"stepper {row['step_stepper_N49']:+.6e} | Rannacher->CN {row['ran_then_cn_dense']:+.6e}/{row['ran_then_cn_closed']:+.6e} "
          f"stepper {row['ran_then_cn_stepper_N49']:+.6e} | w_1 {row['w1_dense']:.6f}/{row['w1_closed']:.6f}")
out["closed_vs_measured"] = vals
out["closed_form_scope"] = "half-line asymptotic identities; finite-grid values measured separately"
out["max_dense_stepper_abs_diff"] = max(
    abs(row[d] - row[s]) for row in vals
    for d, s in (("S11_dense", "S11_stepper_N49"),
                 ("step_dense", "step_stepper_N49"),
                 ("ran_then_cn_dense", "ran_then_cn_stepper_N49")))
out["max_halfline_dense_abs_diff"] = max(
    abs(row[d] - row[c]) for row in vals
    for d, c in (("S11_dense", "S11_closed"), ("Sii_dense", "Sii_closed"),
                 ("step_dense", "step_closed"), ("w1_dense", "w1_closed"),
                 ("ran_then_cn_dense", "ran_then_cn_closed")))

# ------------------------------------------------------ (d) data dependence: P10
print("exp04 thresholds (pulse) vs the cone limit -- P10")
res4 = load_results().get("exp04_clinic", {})
pt = res4.get("pulse_thresholds", [])
out["P10"] = {"predicted": CONE, "pulse_thresholds_N49_99_199": pt,
              "confirmed": bool(pt) and abs(pt[1]["CN_threshold_step1"] - CONE) < 1e-3}
for row in pt:
    print(f"  pulse, N={row['N']:3d}: CN first negative at step 1 for r > {row['CN_threshold_step1']:.3f}, "
          f"within 20 steps for r > {row['CN_threshold_first20']:.3f}; cone limit {CONE:.4f}")
print(f"  P10 -> {'CONFIRMED' if out['P10']['confirmed'] else 'FALSIFIED'}: the pulse threshold is data- and grid-dependent "
      f"and lies far above the worst-case cone limit")

# ------------------------------------------------------ (e) full runs below / above the limit
print("exp05 (e): whole runs (N = 99, pulse and step datum): min U over the run, at r = 1.17 (just below) and r = 2")
runs = []
_, h = heat.grid(99)
for datum_name, datum in (("pulse", heat.pulse_datum(99)), ("step", step_datum(99))):
    for r in (1.17, 2.0):
        for sch in ("CN", "CN-Rannacher"):
            rec = {}
            st = heat.make_stepper(sch, 99, r * h ** 2)
            st.run(datum, 30, rec)
            mns = [float(rec[n].min()) for n in range(1, 31)]
            runs.append({"datum": datum_name, "r": r, "scheme": sch, "min_step1": mns[0],
                         "min_first30": min(mns), "step_of_min": int(np.argmin(mns)) + 1})
            print(f"  {datum_name:5s} r={r:.2f} {sch:13s}: min U step 1 {mns[0]:+.3e}, first 30 steps {min(mns):+.3e} (step {runs[-1]['step_of_min']})")
out["runs"] = runs

merge_results({"exp05_positivity": out})
registry("exp05_positivity",
         question="For which r does one step keep non-negative data non-negative, and does the answer depend on the data?",
         changed="r; datum (spike, interior spike, incompatible step, pulse); start-up (CN, CN half, BE half, Rannacher then CN)",
         fixed="zero Dirichlet data; dense one-step matrices",
         grid="N = 5, 9, 19, 49 (bisection); N = 49 (same-grid stepper checks); N = 99 (runs)",
         final_time="one step (or: two BE half steps + one CN step); runs: 30 steps",
         reference="closed forms from the half-line Green function (report Section 5)",
         norm="minimum entry of the one-step image; min U over the run",
         solver_tolerance="dense numpy solve (no tolerance); SuperLU in the steppers",
         expected="spike 4-2sqrt2 = 1.1716; interior 3/2; step 4; CN half 8-4sqrt2 = 2.3431; BE half: always positive; "
                  "P10 (pulse = cone limit) and P11 (Rannacher then CN = 3/2) UNCERTAIN",
         observed=(f"spike {r49['spike e_1']['measured']:.10f}; interior {r49['spike e_i (interior)']['measured']:.10f}; "
                   f"step {r49['step 1_[0,1/2] (incompatible)']['measured']:.10f}; CN half {r49['CN half step, e_1']['measured']:.10f}; "
                   f"Rannacher then CN {r49['two BE half steps then CN, e_1']['measured']:.6f} (P11 "
                   f"{'confirmed' if out['P11']['confirmed'] else 'falsified'}); pulse (N=99) step 1 "
                   f"{pt[1]['CN_threshold_step1'] if pt else float('nan'):.2f} (P10 {'confirmed' if out['P10']['confirmed'] else 'falsified'})"),
         output="figures/fig05_positivity.png; results.json exp05")

# ------------------------------------------------------------------ figure
plt = style()
fig, ax = plt.subplots(2, 2, figsize=(10.2, 6.6))
c = colors(6)
rr = np.logspace(-3, 2.3, 500)
ax[0, 0].semilogx(rr, s11(rr), "-", color=c[1], lw=1.2, label=r"spike $e_1$: $S_{11}=2(1-\rho)^2-1$")
ax[0, 0].semilogx(rr, sii(rr), "-", color=c[3], lw=1.2, label=r"interior spike: $S_{ii}=2/\sqrt{1+2r}-1$")
ax[0, 0].semilogx(rr, 2 * (1 - rho(rr / 2)) ** 2 - 1, "--", color=c[2], lw=1.0, label="CN half step, spike (r/2)")
ax[0, 0].semilogx(rr, [rannacher_then_cn_value(v) for v in rr], ":", color=c[4], lw=1.4,
                  label="Rannacher start-up, then CN, spike")
for v, col in ((CONE, c[1]), (INTERIOR, c[3]), (CN_HALF, c[2]), (RANNACHER_THEN_CN, c[4])):
    ax[0, 0].axvline(v, color=col, lw=0.7, ls="-.", alpha=0.8)
    ax[0, 0].text(v * 1.05, -0.95, f"{v:.3f}", fontsize=6.5, color=col, rotation=90, va="bottom")
for i, N in enumerate((5, 9, 19, 49)):
    for row in rows:
        if row["N"] == N and row["measured"] is not None and row["datum"] in ("spike", "interior"):
            ax[0, 0].plot(row["measured"], min_after(row["kind"], N, row["measured"], spike(N) if row["datum"] == "spike" else interior(N)),
                          "x", color="k", ms=6, mew=1.2)
ax[0, 0].axhline(0, color="k", lw=0.6)
ax[0, 0].set_ylim(-1.02, 0.6)
ax[0, 0].set_xlim(1e-3, 200)
ax[0, 0].set_xlabel(r"$r=\Delta t/h^2$ [1]")
ax[0, 0].set_ylabel("minimum one-step image [1]")
ax[0, 0].set_title("(a) the boundary spike sets the smallest positivity limit")
ax[0, 0].legend(fontsize=6.5, loc="upper right")

rr2 = np.logspace(-2, 1.7, 500)
ax[0, 1].semilogx(rr2, step_value(rr2), "-", color=c[0], lw=1.2, label=r"step datum: $U^1_1 = 1 - 2\rho$")
N = 49
xs = np.logspace(-2, 1.7, 40)
ax[0, 1].semilogx(xs, [min_after("CN", N, v, step_datum(N)) for v in xs], "o", ms=3, color="k", label="dense step matrix, N = 49")
ax[0, 1].axvline(STEP, color=c[0], lw=0.8, ls=":")
ax[0, 1].text(STEP * 1.05, -0.9, "r = 4", fontsize=7, color=c[0])
ax[0, 1].axhline(0, color="k", lw=0.6)
ax[0, 1].set_ylim(-1.02, 0.75)
ax[0, 1].set_xlabel(r"$r=\Delta t/h^2$ [1]")
ax[0, 1].set_ylabel("$U^1_1$ [1]")
ax[0, 1].set_title("(b) the incompatible step loses positivity near $r=4$")
ax[0, 1].legend(fontsize=6.5, loc="lower right")

labels = ["cone\n(entry-wise)", "spike $e_1$", "interior\nspike", "step", "CN half\nstep", "Rannacher\nthen CN"]
closedv = [0.5, CONE, INTERIOR, STEP, CN_HALF, RANNACHER_THEN_CN]
measv = [cone_rows[-1]["ftcs_measured"], r49["spike e_1"]["measured"], r49["spike e_i (interior)"]["measured"],
         r49["step 1_[0,1/2] (incompatible)"]["measured"], r49["CN half step, e_1"]["measured"],
         r49["two BE half steps then CN, e_1"]["measured"]]
xp = np.arange(len(labels))
ax[1, 0].bar(xp - 0.2, closedv, width=0.38, color=c[2], label="closed form")
ax[1, 0].bar(xp + 0.2, measv, width=0.38, color=c[0], label="measured (bisected, N = 49)")
for i, (a, b) in enumerate(zip(closedv, measv)):
    ax[1, 0].text(i, max(a, b) + 0.08, f"diff {b - a:+.0e}", ha="center", fontsize=6.2)
ax[1, 0].set_xticks(xp)
ax[1, 0].set_xticklabels(labels, fontsize=6.5)
ax[1, 0].set_ylabel("threshold $r$ [1]")
ax[1, 0].set_title("(c) finite-grid bisections approach the half-line limits")
ax[1, 0].legend(fontsize=6.5)

dat = ["spike", "step", "pulse (N=49)", "pulse (N=99)", "pulse (N=199)"]
vals_ = [CONE, STEP] + [row["CN_threshold_step1"] for row in pt] if pt else [CONE, STEP]
vals20 = [CONE, STEP] + [row["CN_threshold_first20"] for row in pt] if pt else [CONE, STEP]
xp = np.arange(len(dat))
ax[1, 1].bar(xp - 0.2, vals_, width=0.38, color=c[1], label="first negative at step 1")
ax[1, 1].bar(xp + 0.2, vals20, width=0.38, color=c[3], label="first negative within 20 steps")
ax[1, 1].axhline(CONE, color="k", lw=0.7, ls=":", label="cone limit 1.1716")
ax[1, 1].set_yscale("log")
ax[1, 1].set_xticks(xp)
ax[1, 1].set_xticklabels(dat, fontsize=6.5)
ax[1, 1].set_ylabel("threshold $r$ [1]")
ax[1, 1].set_title("(d) positivity thresholds depend on datum and grid")
ax[1, 1].legend(fontsize=6.5)
fig.tight_layout()
savefig(fig, "fig05_positivity.png")
