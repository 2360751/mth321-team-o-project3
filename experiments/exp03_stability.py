"""exp03_stability.py -- testing the stability claims by the criterion each
claim actually carries (Tutorial 12 checklist / stability guide).

(a) FTCS, derived restriction r <= 1/2 (and the exact finite-grid value
    1/(2 sin^2(theta_max/2))): tested just inside (r = 0.49) and outside
    (r = 0.51) with data that excite the most-resolved mode.  The smooth
    sine datum at r = 0.51 is the counter-example showing why the probe
    needs high-mode data.  Guard bypassed explicitly and labelled.
(b) The sharp finite-grid threshold on N = 99: r = 0.50010 (inside) must
    decay and r = 0.5002 (outside) must grow; measured thresholds by
    bisection on growth for several N are compared with the formula.
(c) CN, unconditional estimate (no threshold to cross): tested against the
    claimed bound directly -- ||U^n||_{h,2} non-increasing along the run at
    r = 0.5, 5, 50 -- with accuracy and oscillation reported separately.
    The same test applied to FTCS at r = 0.51 is the run that must FAIL,
    proving the test can contradict a stability claim.
Grid N = 99 (h = 0.01) unless stated; M full steps of size dt = r h^2
(final time t_M = M dt, reported exactly); amplitude = max_j |U_j|.
Output: figures/fig03_stability.png, results.json['exp03_stability'].
"""
import numpy as np

from common import bisect_threshold, merge_results, registry, savefig, style, colors
import heat

N = 99
x, h = heat.grid(N)
out = {"N": N, "h": h}

# ------------------------------------------------------------ (a) r=0.49 / 0.51
print("exp03 (a): FTCS just inside / outside r = 1/2 (N = 99, most-resolved mode)")
th = heat.theta_all(N)
v_top = heat.top_mode(N)
sin0 = heat.sine_datum(N)
steps = (50, 100, 200)
rows_a = []
for r in (0.49, 0.51):
    st = heat.make_stepper("FTCS", N, r * h ** 2, bypass_guard=True)
    rec = {}
    st.run(v_top, max(steps), rec)
    for M in steps:
        amp = float(np.max(np.abs(rec[M])))
        pred = abs(float(heat.G_ftcs(r, th[-1]))) ** M
        rows_a.append({"datum": "top mode", "r": r, "M": M, "amplitude_ratio": amp,
                       "predicted": pred, "G_top": float(heat.G_ftcs(r, th[-1]))})
r = 0.51
st = heat.make_stepper("FTCS", N, r * h ** 2, bypass_guard=True)
rec = {}
st.run(sin0, 200, rec)
for M in steps:
    a1 = heat.sine_coeffs(rec[M], N)[0]
    a1_0 = heat.sine_coeffs(sin0, N)[0]        # the sine datum is exactly mode 1
    rows_a.append({"datum": "sine (smooth)", "r": r, "M": M,
                   "amplitude_ratio": float(abs(a1) / abs(a1_0)),
                   "predicted": float(abs(heat.G_ftcs(r, th[0])) ** M),
                   "G_top": float(heat.G_ftcs(r, th[0]))})
for row in rows_a:
    print(f"  {row['datum']:14s} r={row['r']:.2f} M={row['M']:4d}: amplitude {row['amplitude_ratio']:.6e} "
          f"predicted {row['predicted']:.6e}  (G = {row['G_top']:+.7f})")
out["ftcs_inside_outside"] = rows_a
g51 = float(heat.G_ftcs(0.51, th[-1]))
out["G_top_r051"] = g51
out["G_mode1_r051"] = float(heat.G_ftcs(0.51, th[0]))

# ------------------------------------------------------ (b) sharp finite-grid threshold
print("exp03 (b): sharp finite-grid threshold  r_max = 1/(2 sin^2(theta_max/2))")
sharp_rows = []
for n in (9, 19, 49, 99, 199):
    _, hh = heat.grid(n)
    v = heat.top_mode(n)
    rmax = heat.r_sharp(n)
    M = 4000

    def f(r, n=n, hh=hh, v=v, M=M):
        st = heat.FTCS(n, hh, r * hh ** 2, bypass_guard=True)
        return 1.0 - float(np.max(np.abs(st.run(v, M)))) / float(np.max(np.abs(v)))

    meas = bisect_threshold(f, 0.40, rmax + 0.01)
    sharp_rows.append({"N": n, "formula": rmax, "measured": meas, "difference": meas - rmax,
                       "excess_over_half": rmax - 0.5})
    print(f"  N={n:4d}: formula {rmax:.12f}  measured {meas:.12f}  diff {meas - rmax:+.1e}  "
          f"(excess over 1/2: {rmax - 0.5:.3e})")
out["sharp_thresholds"] = sharp_rows
zoom = []
for r in (0.50010, 0.5002):
    st = heat.make_stepper("FTCS", N, r * h ** 2, bypass_guard=True)
    rec = {}
    st.run(v_top, 2000, rec)
    g = float(heat.G_ftcs(r, th[-1]))
    zoom.append({"r": r, "M": 2000, "amplitude_ratio": float(np.max(np.abs(rec[2000]))),
                 "predicted": abs(g) ** 2000, "G_top": g,
                 "inside_sharp_bound": r < heat.r_sharp(N)})
    print(f"  r={r:.5f} ({'inside' if r < heat.r_sharp(N) else 'outside'} sharp bound "
          f"{heat.r_sharp(N):.7f}): amplitude after 2000 steps {zoom[-1]['amplitude_ratio']:.6f} "
          f"(predicted {zoom[-1]['predicted']:.6f})")
out["sharp_zoom_N99"] = zoom
out["r_sharp_N99"] = heat.r_sharp(N)

# ------------------------------------------------------- (c) CN unconditional bound
print("exp03 (c): CN -- test the claimed bound directly (norm non-increasing)")


def norm_history(scheme, r, datum, T, bypass=False, max_steps=None):
    dt = r * h ** 2
    M = int(round(T / dt))              # T/dt is an integer for the chosen (r, T)
    if max_steps is not None:           # unstable runs are cut before overflow
        M = min(M, max_steps)
    st = heat.make_stepper(scheme, N, dt, bypass_guard=bypass)
    u = datum.copy()
    n0 = heat.l2(u, h)
    hist = [n0]
    mins = [float(u.min())]
    for _ in range(M):
        u = st.run(u, 1)                 # works for FTCS and CN alike
        hist.append(heat.l2(u, h))
        mins.append(float(u.min()))
    return np.array(hist), np.array(mins), u, M, dt


T = 0.5
up = heat.pulse_datum(N)
mu1 = float(heat.mu_all(N)[0])
rows_c = []
histories = {}
for r in (0.5, 5.0, 50.0):
    hist, mins, uT, M, dt = norm_history("CN", r, up, T)
    ratios = hist[1:] / hist[:-1]
    tn = dt * np.arange(len(hist))
    bound_ratio = float(np.max(hist / (np.exp(-mu1 * tn) * hist[0])))
    rec1 = {}
    st = heat.make_stepper("CN", N, dt)
    st.run(up, 1, rec1)
    u1 = rec1[1]
    e_ex = heat.errors(uT, heat.exact_pulse(x, T), h)[0]
    e_or = heat.errors(uT, heat.oracle(up, T, N), h)[0]
    row = {"r": r, "M": M, "dt": dt, "max_consecutive_norm_ratio": float(ratios.max()),
           "final_norm_ratio": float(hist[-1] / hist[0]),
           "max_ratio_to_decay_bound": bound_ratio,
           "min_U_step1": float(u1.min()), "max_U_step1": float(u1.max()),
           "sign_alternations_step1": int(np.sum(u1[:-1] * u1[1:] < 0)),
           "steps_with_minU_below_-1e-3": int(np.sum(mins < -1e-3)),
           "L2_error_vs_exact_T": e_ex, "L2_error_vs_oracle_T": e_or}
    rows_c.append(row)
    histories[r] = hist
    print(f"  r={r:5.1f}: M={M:6d}  max ||U^(n+1)||/||U^n|| = {ratios.max():.12f}  "
          f"max ||U^n||/(e^(-mu1 t) ||U0||) = {bound_ratio:.6f}  min U^1 = {u1.min():+.3e}  "
          f"alternations at step 1 = {row['sign_alternations_step1']:3d}  "
          f"L2 err at T=0.5: vs exact {e_ex:.3e}, vs oracle {e_or:.3e}")
out["cn_bound"] = rows_c
out["mu1_N99"] = mu1

# the run that must fail: FTCS at r = 0.51 on the same data and the same test
hist, mins, uT, M, dt = norm_history("FTCS", 0.51, up, T, bypass=True, max_steps=100)
ratios = hist[1:] / hist[:-1]
k = int(np.argmax(ratios > 1.0)) + 1
out["failing_run_FTCS_r051"] = {
    "max_consecutive_norm_ratio": float(ratios.max()), "first_step_with_growth": k,
    "steps_run": int(len(hist) - 1),
    "predicted_ratio": g51, "norm_ratio_at_step_100": float(hist[100] / hist[0]),
    "hist": hist[:60].tolist()}
print(f"  same test on FTCS at r = 0.51 (bypassed): first increase at step {k}, "
      f"max consecutive ratio {ratios.max():.6f} (predicted {g51:.6f}); "
      f"||U^100||/||U0|| = {hist[100]/hist[0]:.3e}")

merge_results({"exp03_stability": out})
registry("exp03_stability",
         question="Can the stability claims be contradicted by a run?  (FTCS restriction; CN unconditional bound)",
         changed="r; datum; scheme", fixed="N = 99; dt = r h^2; M full steps",
         grid="N = 9..199 (b); N = 99 (a, c)", final_time="M dt: 200/2000/4000 steps (a, b); T = 0.5 (c)",
         reference="closed-form amplification factors; decay bound exp(-mu_1 t)",
         norm="amplitude max|U|; mesh-scaled L2 norm history; min U; sign alternations",
         solver_tolerance="SuperLU direct (no tolerance)",
         expected="FTCS: growth at r=0.51 (|G|=1.0395), decay at 0.49 and 0.50010, growth at 0.5002; "
                  "measured sharp threshold = formula; CN: max consecutive norm ratio <= 1 + 1e-12",
         observed=(f"FTCS r=0.51 ratio {rows_a[5]['amplitude_ratio']:.2e} vs predicted {rows_a[5]['predicted']:.2e}; "
                   f"sharp thresholds measured to {max(abs(s['difference']) for s in sharp_rows):.1e}; "
                   f"CN max norm ratio {max(s['max_consecutive_norm_ratio'] for s in rows_c):.12f}; "
                   f"FTCS r=0.51 failing run first growth at step {k}"),
         output="figures/fig03_stability.png; results.json exp03")

# ------------------------------------------------------------------ figure
plt = style()
fig, ax = plt.subplots(1, 3, figsize=(10.2, 3.2))
c = colors(5)
n_top = np.arange(0, 201)
ax[0].semilogy(n_top[::10], abs(heat.G_ftcs(0.49, th[-1])) ** n_top[::10], "-", color=c[0], lw=1.0)
ax[0].semilogy(n_top[::10], abs(heat.G_ftcs(0.51, th[-1])) ** n_top[::10], "--", color=c[1], lw=1.0)
ax[0].semilogy(n_top[::10], abs(heat.G_ftcs(0.51, th[0])) ** n_top[::10], ":", color=c[2], lw=1.2)
mk = {0.49: "o", 0.51: "s"}
for row in rows_a:
    if row["datum"] == "top mode" and row["r"] == 0.49:
        label = "top mode, r = 0.49" if row["M"] == steps[0] else None
        ax[0].plot(row["M"], row["amplitude_ratio"], "o", color=c[0], ms=5, label=label)
    elif row["datum"] == "top mode":
        label = "top mode, r = 0.51" if row["M"] == steps[0] else None
        ax[0].plot(row["M"], row["amplitude_ratio"], "s", color=c[1], ms=5, label=label)
    else:
        label = "sine datum, r = 0.51" if row["M"] == steps[0] else None
        ax[0].plot(row["M"], row["amplitude_ratio"], "^", color=c[2], ms=5, label=label)
ax[0].set_xlabel("step n [1]")
ax[0].set_ylabel(r"amplitude after $n$ steps")
ax[0].set_title(r"(a) only the high-mode probe exposes FTCS growth")
ax[0].legend(loc="center left", fontsize=7)
ax[0].set_ylim(1e-5, 1e5)

n2 = np.arange(0, 2001)
for i, z in enumerate(zoom):
    st = heat.make_stepper("FTCS", N, z["r"] * h ** 2, bypass_guard=True)
    rec = {}
    st.run(v_top, 2000, rec)
    amps = [float(np.max(np.abs(rec[n]))) for n in range(0, 2001, 100)]
    ax[1].plot(range(0, 2001, 100), amps, "o" if i == 0 else "s", ms=3.2, color=c[i], ls="none")
    ax[1].semilogy(n2[::50], abs(z["G_top"]) ** n2[::50], "-", color=c[i], lw=1.0,
                   label=f"r = {z['r']:.5f} ({'decays' if i == 0 else 'grows'}; |G| = {abs(z['G_top']):.7f})")
ax[1].set_xlabel("step n [1]")
ax[1].set_ylabel("top-mode amplitude [1]")
ax[1].set_title(f"(b) threshold brackets $r_{{\\max}}$ = {heat.r_sharp(N):.7f}")
ax[1].legend(loc="upper left", fontsize=7)

for i, r in enumerate((0.5, 5.0, 50.0)):
    hist = np.array(histories[r])
    tn = r * h ** 2 * np.arange(len(hist))
    ax[2].semilogy(tn, hist / hist[0], "-", color=c[i], lw=1.1,
                   label=f"CN, r = {r:g} (M = {len(hist) - 1} steps)")
tn = np.linspace(0, 0.05, 400)
ax[2].semilogy(tn, np.exp(-mu1 * tn), "k--", lw=0.9, label=r"bound $e^{-\mu_1 t}$")
fh = np.array(out["failing_run_FTCS_r051"]["hist"])
ax[2].semilogy(0.51 * h ** 2 * np.arange(len(fh)), fh / fh[0], "-", color="crimson", lw=1.1,
               label="FTCS, r = 0.51 (must fail)")
ax[2].set_xlim(0, 0.05)
ax[2].set_ylim(1e-12, 1e6)
ax[2].set_xlabel("time $t$ [1]")
ax[2].set_ylabel(r"$\|U^n\|_{h,2}\,/\,\|U^0\|_{h,2}$ [1]")
ax[2].set_title("(c) CN norms non-increase; the stronger bound can fail")
ax[2].legend(loc="lower left", fontsize=6.5)
fig.tight_layout()
savefig(fig, "fig03_stability.png")
