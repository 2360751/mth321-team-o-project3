"""exp04_clinic.py -- the Crank--Nicolson "failure clinic" on the stress datum
(Tutorial 11 worksheet) and a systematic r-sweep of the same diagnostics.

Datum u0 = 1_[1/4,1/2], N = 99 (h = 0.01), references: same-grid oracle (temporal
error) and the truncated sine series with K stated (combined error, t > 0).
(a) Early history at r = 5 (dt = 5e-4), first 60 steps: profile min/max/norm and
    the signed projection P^n of U^n on the most-resolved mode, for CN and for
    CN with the Rannacher start-up.  Predictions (P7): |P^{n+1}/P^n| near
    |G_CN(theta_max)| = 0.8181 for plain CN; early-time peak ratio (Rannacher
    / plain, excluding the shared t = 0 state) ~ 0.0101.
(b) Late time T = 0.5 at r = 5: combined error against the series and temporal
    error against the oracle (worksheet: 8.76e-5 and 2.4e-8).
(c) Series truncation actually measured for the K values used.
(d) Fixed r = 5 mesh refinement against the series (expected order ~1: the
    discontinuous datum dominates) and dt-refinement at fixed h = 1/100 against
    the oracle (expected order 2).
(e) r-sweep 0.5..1000 on N = 99: one-step undershoot, sign alternations,
    undershoot within the first 20 steps, errors at T = 0.5; the thresholds in
    r at which the pulse first goes negative (below -1e-10) are bisected.
Output: figures/fig04_clinic.png, results.json['exp04_clinic'].
"""
import numpy as np

from common import (bisect_threshold, fit_standard_error, merge_results, registry,
                    savefig, style, colors, pairwise)
import heat

N = 99
x, h = heat.grid(N)
up = heat.pulse_datum(N)
th = heat.theta_all(N)
out = {"N": N, "h": h}
TOL = 1e-10          # "negative" means below -TOL (round-off guard)

# ------------------------------------------------------------ (a) early history
print("exp04 (a): early history at r = 5 (N = 99), first 60 steps")
r = 5.0
dt = r * h ** 2
NE = 60
Gtop = float(heat.G_cn(r, th[-1]))
Gstart = float(heat.G_be(r, th[-1], 0.5) ** 2)


def early(scheme):
    st = heat.make_stepper(scheme, N, dt)
    rec = {}
    st.run(up, NE, rec)
    P = np.array([heat.modal_projection(rec[n], N, k=N) for n in range(NE + 1)])
    mn = np.array([float(rec[n].min()) for n in range(NE + 1)])
    mx = np.array([float(rec[n].max()) for n in range(NE + 1)])
    nm = np.array([heat.l2(rec[n], h) for n in range(NE + 1)])
    return rec, P, mn, mx, nm


recC, Pc, mnC, mxC, nmC = early("CN")
recR, Pr, mnR, mxR, nmR = early("CN-Rannacher")


def evolution_residual(scheme, rec):
    """Maximum time-discrete residual, not an elliptic residual.

    CN: (U^{n+1}-U^n)/dt - L(U^{n+1}+U^n)/2.  The Rannacher first
    interval is checked as two backward-Euler half steps, then CN.
    """
    def lap(u):
        return heat.stencil(u) / h ** 2

    residuals = []
    if scheme == "CN-Rannacher":
        st = heat.make_stepper(scheme, N, dt)
        half = st.lu.solve(up)
        residuals.append(np.max(np.abs((half - up) / (dt / 2) - lap(half))))
        residuals.append(np.max(np.abs((rec[1] - half) / (dt / 2) - lap(rec[1]))))
        start = 1
    else:
        start = 0
    for n in range(start, NE):
        residuals.append(np.max(np.abs(
            (rec[n + 1] - rec[n]) / dt - 0.5 * (lap(rec[n + 1]) + lap(rec[n])))))
    return float(max(residuals))


residual_CN = evolution_residual("CN", recC)
residual_R = evolution_residual("CN-Rannacher", recR)
ratios = np.abs(Pc[2:12]) / np.abs(Pc[1:11])
peak_plain = float(np.max(np.abs(Pc[1:])))
peak_ran = float(np.max(np.abs(Pr[1:])))
supp_tol = 1e-6 * float(np.abs(Pr[0]))          # stated suppression tolerance
n_supp = int(np.argmax(np.abs(Pr) < supp_tol))   # first step below the tolerance
stay = bool(np.all(np.abs(Pr[n_supp:]) < supp_tol))
out["early"] = {
    "r": r, "dt": dt, "steps": NE, "G_top": Gtop, "G_start": Gstart,
    "P0_CN": float(Pc[0]), "P0_Rannacher": float(Pr[0]),
    "P1_over_P0_CN": float(Pc[1] / Pc[0]), "P1_over_P0_Rannacher": float(Pr[1] / Pr[0]),
    "Pn1_over_Pn_CN_n1_to_10": ratios.tolist(),
    "Pn1_over_Pn_CN_n2_to_11": (np.abs(Pc[3:13]) / np.abs(Pc[2:12])).tolist(),
    "peak_CN": peak_plain, "peak_Rannacher": peak_ran,
    "peak_ratio": peak_ran / peak_plain, "reduction_factor": peak_plain / peak_ran,
    "predicted_peak_ratio": Gstart / abs(Gtop),
    "suppression_tolerance": supp_tol, "first_step_below_tolerance": n_supp,
    "stays_below": stay,
    "minU_CN_first20": float(mnC[:21].min()), "minU_Rannacher_first20": float(mnR[:21].min()),
    "maxU_CN_first20": float(mxC[:21].max()), "maxU_Rannacher_first20": float(mxR[:21].max()),
    "initial_maxU": float(up.max()),
    "upper_overshoot_CN_first20": float(max(0.0, mxC[:21].max() - up.max())),
    "upper_overshoot_Rannacher_first20": float(max(0.0, mxR[:21].max() - up.max())),
    "max_time_discrete_residual_CN": residual_CN,
    "max_time_discrete_residual_Rannacher": residual_R,
    "norm_ratio_max_CN": float(np.max(nmC[1:] / nmC[:-1])),
    "norm_ratio_max_Rannacher": float(np.max(nmR[1:] / nmR[:-1])),
}
e = out["early"]
print(f"  |P1/P0|: CN {abs(e['P1_over_P0_CN']):.6f} (predicted {abs(Gtop):.6f}), "
      f"Rannacher {abs(e['P1_over_P0_Rannacher']):.6f} (predicted {Gstart:.6f})")
print(f"  |P^(n+1)/P^n| CN, n = 2..11: " + " ".join(f"{v:.4f}" for v in e["Pn1_over_Pn_CN_n2_to_11"]))
print(f"  peak |P^n|, n >= 1: CN {peak_plain:.4e}, Rannacher {peak_ran:.4e}; "
      f"ratio {e['peak_ratio']:.6f} (predicted {e['predicted_peak_ratio']:.6f}, "
      f"reduction {e['reduction_factor']:.2f})")
print(f"  Rannacher: |P^n| first below {supp_tol:.2e} at n = {n_supp}, stays below: {stay}")
print(f"  min U over first 20 steps: CN {e['minU_CN_first20']:+.3e}, "
      f"Rannacher {e['minU_Rannacher_first20']:+.3e};  max U: {e['maxU_CN_first20']:.6f}, "
      f"{e['maxU_Rannacher_first20']:.6f}")

# ------------------------------------------------------------ (b) late time
print("exp04 (b): late time T = 0.5 at r = 5")
T = 0.5
M = int(round(T / dt))
assert abs(M * dt - T) < 1e-14
uC, _ = heat.solve_to_T("CN", up, N, T, M)
uR, _ = heat.solve_to_T("CN-Rannacher", up, N, T, M)
orc = heat.oracle(up, T, N)
ex = heat.exact_pulse(x, T)
out["late"] = {
    "T": T, "M": M, "dt": dt,
    "CN_L2_vs_exact": heat.errors(uC, ex, h)[0], "CN_L2_vs_oracle": heat.errors(uC, orc, h)[0],
    "R_L2_vs_exact": heat.errors(uR, ex, h)[0], "R_L2_vs_oracle": heat.errors(uR, orc, h)[0],
    "oracle_L2_vs_exact": heat.errors(orc, ex, h)[0],
    "minU_CN": float(uC.min()), "minU_Rannacher": float(uR.min()),
}
l = out["late"]
print(f"  CN: L2 vs series {l['CN_L2_vs_exact']:.3e}, vs oracle {l['CN_L2_vs_oracle']:.3e}; "
      f"Rannacher: {l['R_L2_vs_exact']:.3e}, {l['R_L2_vs_oracle']:.3e}; "
      f"oracle vs series (spatial floor) {l['oracle_L2_vs_exact']:.3e}")

# ------------------------------------------------------------ (c) truncation
print("exp04 (c): sine-series truncation actually measured (L-inf on the grid, vs K = 8000)")
trunc = []
for t in (dt, dt / 10.0, 0.05, T):
    ref = heat.exact_pulse(x, t, K=8000)
    row = {"t": t}
    for K in (20, 60, 200, 1000, 4000):
        row[f"K{K}"] = heat.linf(heat.exact_pulse(x, t, K=K) - ref)
    trunc.append(row)
    print(f"  t = {t:.1e}: " + ", ".join(f"K={K}: {row[f'K{K}']:.2e}" for K in (20, 60, 200, 1000, 4000)))
out["truncation"] = trunc

# ------------------------------------------------------------ (d) fixed r = 5 refinement
print("exp04 (d): fixed r = 5 mesh refinement against the series (T = 0.5), and dt at fixed h = 1/100")
fixed = []
for n in (39, 79, 159, 319):
    xn, hn = heat.grid(n)
    u0 = heat.pulse_datum(n)
    dtn = 5.0 * hn ** 2
    Mn = int(round(T / dtn))
    uT, _ = heat.solve_to_T("CN", u0, n, T, Mn)
    uTR, _ = heat.solve_to_T("CN-Rannacher", u0, n, T, Mn)
    eC = heat.errors(uT, heat.exact_pulse(xn, T), hn)
    eR = heat.errors(uTR, heat.exact_pulse(xn, T), hn)
    fixed.append({"N": n, "h": hn, "M": Mn, "CN_L2": eC[0], "CN_Linf": eC[1],
                  "R_L2": eR[0], "R_Linf": eR[1]})
    print(f"  N={n:4d} M={Mn:6d}: CN {eC[0]:.3e}  Rannacher {eR[0]:.3e}  (vs series)")
from common import fit_order
hs = [f["h"] for f in fixed]
out["fixed_r5_refinement"] = fixed
out["fixed_r5_order_CN"] = fit_order(hs, [f["CN_L2"] for f in fixed])
out["fixed_r5_order_R"] = fit_order(hs, [f["R_L2"] for f in fixed])
out["fixed_r5_se_CN"] = fit_standard_error(hs, [f["CN_L2"] for f in fixed])
out["fixed_r5_se_R"] = fit_standard_error(hs, [f["R_L2"] for f in fixed])
out["fixed_r5_pairwise_CN"] = pairwise([f["CN_L2"] for f in fixed])
out["fixed_r5_pairwise_R"] = pairwise([f["R_L2"] for f in fixed])
print(f"  fitted orders: CN {out['fixed_r5_order_CN'][0]:.3f}, Rannacher {out['fixed_r5_order_R'][0]:.3f}")
dtref = []
for rr in (5.0, 2.5, 1.25):
    Mr = int(round(T / (rr * h ** 2)))
    for scheme, key in (("CN", "CN"), ("CN-Rannacher", "R")):
        uT, dtR = heat.solve_to_T(scheme, up, N, T, Mr)
        dtref.append({"r": rr, "M": Mr, "dt": dtR, "scheme": key,
                      "L2_vs_oracle": heat.errors(uT, heat.oracle(up, T, N), h)[0]})
        print(f"  h = 1/100, r = {rr}, {key}: M = {Mr}, L2 vs oracle {dtref[-1]['L2_vs_oracle']:.3e}")
out["fixed_h_dt_refinement"] = dtref
for key in ("CN", "R"):
    sub = [d for d in dtref if d["scheme"] == key]
    out[f"fixed_h_order_{key}"] = fit_order([d["dt"] for d in sub], [d["L2_vs_oracle"] for d in sub])
    out[f"fixed_h_se_{key}"] = fit_standard_error([d["dt"] for d in sub], [d["L2_vs_oracle"] for d in sub])
out["fixed_h_order"] = out["fixed_h_order_CN"]       # backwards-compatible alias

# ------------------------------------------------------------ (e) r-sweep
print("exp04 (e): r-sweep on N = 99, pulse datum")
sweep = []
history = {}
for rr in (0.5, 1.0, 2.0, 3.0, 5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 500.0, 1000.0):
    dts = rr * h ** 2
    Ms = int(round(T / dts))
    # Two distinct measurements: (i) exactly 20 early steps at the requested
    # r, possibly beyond T; (ii) a separate run with dt=T/M so the accuracy
    # comparison is always at T=0.5 exactly (the old r=3 row stopped at 0.5001).
    row = {"r": rr, "dt": dts, "M": Ms, "early_steps": 20,
           "T_final": T, "dt_final": T / Ms, "r_final": (T / Ms) / h ** 2}
    for key, sch in (("CN", "CN"), ("R", "CN-Rannacher")):
        st = heat.make_stepper(sch, N, dts)
        rec = {}
        st.run(up, 20, rec)
        u1 = rec[1]
        mns = np.array([float(rec[n].min()) for n in range(1, 21)])
        uT, dt_final = heat.solve_to_T(sch, up, N, T, Ms)
        row[f"{key}_min_step1"] = float(u1.min())
        row[f"{key}_alternations_step1"] = int(np.sum(u1[:-1] * u1[1:] < 0))
        row[f"{key}_min_first20"] = float(mns.min())
        row[f"{key}_step_of_min_first20"] = int(np.argmin(mns)) + 1
        row[f"{key}_minU_T"] = float(uT.min())
        row[f"{key}_L2_vs_oracle_T"] = heat.errors(uT, heat.oracle(up, T, N), h)[0]
        row[f"{key}_L2_vs_exact_T"] = heat.errors(uT, ex, h)[0]
        if key == "CN" and rr in (5.0, 50.0, 500.0):
            history[rr] = {n: rec[n] for n in (1, 2, 3, 5, 10, 20)}
    sweep.append(row)
    print(f"  r={rr:7.1f} M={Ms:5d}: CN step1 min {row['CN_min_step1']:+.3e} alt {row['CN_alternations_step1']:3d} "
          f"first20 min {row['CN_min_first20']:+.3e} (step {row['CN_step_of_min_first20']:2d}) "
          f"err oracle {row['CN_L2_vs_oracle_T']:.2e} | Rannacher step1 min {row['R_min_step1']:+.3e} "
          f"alt {row['R_alternations_step1']:3d} first20 min {row['R_min_first20']:+.3e} "
          f"err oracle {row['R_L2_vs_oracle_T']:.2e}")
out["rsweep"] = sweep


def neg(sch, u0, n, rr, horizon):
    """Largest-in-magnitude negative value over the first ``horizon`` steps
    (min of U); decreasing enough in r for the bisection on the sign."""
    st = heat.make_stepper(sch, n, rr / (n + 1) ** 2)
    rec = {}
    st.run(u0, horizon, rec)
    return min(float(rec[k].min()) for k in range(1, horizon + 1)) + TOL


thr = []
for n in (49, 99, 199):
    u0 = heat.pulse_datum(n)
    row = {"N": n}
    for sch, key in (("CN", "CN"), ("CN-Rannacher", "R")):
        for horizon, hk in ((1, "step1"), (20, "first20")):
            f = lambda rr, sch=sch, u0=u0, n=n, horizon=horizon: neg(sch, u0, n, rr, horizon)
            lo, hi = 0.5, 2000.0
            if f(hi) >= 0:               # never negative within the bracket
                row[f"{key}_threshold_{hk}"] = None
            else:
                row[f"{key}_threshold_{hk}"] = bisect_threshold(f, lo, hi)
    thr.append(row)
    print(f"  N={n:3d}: thresholds r at which the pulse first goes negative -- CN: step 1 "
          f"{row['CN_threshold_step1']}, first 20 steps {row['CN_threshold_first20']}; Rannacher: "
          f"{row['R_threshold_step1']}, {row['R_threshold_first20']}")
out["pulse_thresholds"] = thr
out["tolerance"] = TOL

merge_results({"exp04_clinic": out})
pn = [s for s in sweep]
registry("exp04_clinic",
         question="What does CN do to a discontinuous datum, at which r does it produce negative values, and what does the Rannacher start-up change?",
         changed="r (0.5..1000); N at fixed r=5; dt at fixed h; scheme CN vs CN+Rannacher",
         fixed="pulse datum 1_[1/4,1/2]; zero Dirichlet data; N = 99 (a,b,c,e)",
         grid="N = 99; N = 39,79,159,319 (d)",
         final_time="early: 60 steps at r=5, 20 steps in the r-sweep; accuracy: T=0.5 exactly, dt=T/M",
         reference="same-grid oracle rho_h; sine series K = 4000 (truncation measured in (c), vs K = 8000)",
         norm="discrete L2; max/min U; signed top-mode projection P^n",
         solver_tolerance="SuperLU direct (no tolerance)",
         expected="|P1/P0| = 0.8181 (CN) and 1/121 (Rannacher); peak ratio ~0.0101; "
                  "late error vs series 8.76e-5, vs oracle 2.4e-8; fixed-r order ~1, fixed-h order 2; "
                  "undershoot appears above some r (pulse threshold measured, not predicted exactly)",
         observed=(f"|P1/P0| {abs(e['P1_over_P0_CN']):.4f}/{abs(e['P1_over_P0_Rannacher']):.4f}; peak ratio {e['peak_ratio']:.6f}; "
                   f"late {l['CN_L2_vs_exact']:.2e}/{l['CN_L2_vs_oracle']:.2e}; fixed-r order {out['fixed_r5_order_CN'][0]:.2f}, "
                   f"fixed-h order {out['fixed_h_order'][0]:.3f}; pulse first negative: CN step 1 at r = {thr[1]['CN_threshold_step1']:.3f}, "
                   f"first 20 steps at r = {thr[1]['CN_threshold_first20']:.3f} (N = 99)"),
         output="figures/fig04_clinic.png; results.json exp04")

# ------------------------------------------------------------------ figure
plt = style()
fig, ax = plt.subplots(2, 2, figsize=(10.2, 6.6))
c = colors(6)
sel = (x > 0.2) & (x < 0.56)
for i, n in enumerate((0, 1, 2, 3)):
    ax[0, 0].plot(x[sel], recC[n][sel], "-", color=c[i], lw=1.0, label=f"n = {n}")
ax[0, 0].plot(x[sel], recR[1][sel], "--", color=c[1], lw=1.2, label="n = 1, Rannacher")
ax[0, 0].plot(x[sel], recR[2][sel], "--", color=c[2], lw=1.2, label="n = 2, Rannacher")
ax[0, 0].set_xlabel("position $x$ [1]")
ax[0, 0].set_ylabel(r"$U^n_j$ [1]")
ax[0, 0].set_title("(a) CN creates an early under/overshoot; Rannacher damps it")
ax[0, 0].legend(fontsize=6.5, ncol=2)

nn = np.arange(0, NE + 1)
ax[0, 1].semilogy(nn, np.abs(Pc), "o-", ms=3, color=c[1], lw=1.0, label="CN")
ax[0, 1].semilogy(nn, np.abs(Pr), "s-", ms=3, color=c[3], lw=1.0, label="CN + Rannacher")
ax[0, 1].semilogy(nn[1:], np.abs(Pc[1]) * abs(Gtop) ** (nn[1:] - 1), "k:", lw=0.9,
                  label=r"$|G_{CN}(\theta_{\max})|^{n-1}$")
ax[0, 1].axhline(supp_tol, color="grey", lw=0.7, ls="--")
ax[0, 1].text(30, supp_tol * 1.5, "suppression tolerance", fontsize=6.5, color="grey")
ax[0, 1].set_xlabel("step $n$ [1]")
ax[0, 1].set_ylabel(r"$|P^n|$ [1]")
ax[0, 1].set_title(f"(b) start-up suppresses the peak by $\\times{e['reduction_factor']:.1f}$")
ax[0, 1].legend(fontsize=6.5)

rs = np.array([s["r"] for s in sweep])
for i, (key, lab) in enumerate((("CN", "CN"), ("R", "CN + Rannacher"))):
    ax[1, 0].loglog(rs, [-min(s[f"{key}_min_first20"], -TOL) for s in sweep], "o-", ms=3.5, color=c[1 + 2 * i], label=f"{lab}: min U over first 20 steps")
    ax[1, 0].loglog(rs, [-min(s[f"{key}_min_step1"], -TOL) for s in sweep], "--", lw=0.9, color=c[1 + 2 * i], label=f"{lab}: step 1")
ax[1, 0].axvline(thr[1]["CN_threshold_first20"], color=c[1], lw=0.8, ls=":")
ax[1, 0].text(thr[1]["CN_threshold_first20"] * 1.1, 2e-4, f"threshold r = {thr[1]['CN_threshold_first20']:.2f}", fontsize=6.5, color=c[1])
ax[1, 0].set_xlabel(r"$r=\Delta t/h^2$ [1]")
ax[1, 0].set_ylabel(r"undershoot $-\min_j U_j$ [1]")
ax[1, 0].set_title("(c) undershoot is datum- and step-dependent")
ax[1, 0].legend(fontsize=6.5)

hh = np.array(hs)
h1 = ax[1, 1].loglog(hh, [f["CN_L2"] for f in fixed], "o-", ms=3.5, color=c[1],
                     label=f"series, CN: order {out['fixed_r5_order_CN'][0]:.2f}")
h2 = ax[1, 1].loglog(hh, [f["R_L2"] for f in fixed], "s-", ms=3.5, color=c[3],
                     label=f"series, Rannacher: order {out['fixed_r5_order_R'][0]:.2f}")
ax[1, 1].set_xlabel("$h$ [1], fixed $r=5$")
ax[1, 1].set_ylabel(r"$\|e\|_{h,2}$ at $T=0.5$ [1]")
top = ax[1, 1].twiny()
handles = list(h1 + h2)
for key, marker, col in (("CN", "^", c[5]), ("R", "d", c[4])):
    sub = [d for d in dtref if d["scheme"] == key]
    handles += top.loglog([d["dt"] for d in sub], [d["L2_vs_oracle"] for d in sub],
                          marker + "--", ms=4, color=col,
                          label=f"oracle, {key}: order {out[f'fixed_h_order_{key}'][0]:.2f}")
top.set_xlabel("$\\Delta t$ [1], fixed $h=0.01$")
top.grid(False)
top.spines["top"].set_visible(True)
ax[1, 1].set_title("(d) the reference determines the measured order")
ax[1, 1].legend(handles=handles, fontsize=5.8, loc="lower left")
fig.tight_layout()
savefig(fig, "fig04_clinic.png")
