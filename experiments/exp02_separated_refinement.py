"""exp02_separated_refinement.py -- separated spatial / temporal refinement.

Question: what orders do the schemes achieve, and does the reference object
support the claim?
Three studies, each with the other error source controlled:
  (S) spatial: the semidiscrete oracle rho_h(T) vs the exact PDE solution, no
      time stepping at all (pure spatial discretisation error);
  (T1) temporal, smooth datum: scheme vs the same-grid oracle rho_h(T) on a
      fixed grid (N = 127); the spatial error cancels by construction;
  (T2) temporal, pulse datum: CN and CN+Rannacher vs rho_h(T) on N = 127,
      including the coarse-dt (large r) regime.
Also recorded: the same temporal runs measured against the exact PDE
solution (the wrong reference for a temporal-order claim) -- the error then
stalls at the spatial floor.  This is the contamination the checklist asks
to report rather than delete.
Grid: N interior nodes, h = 1/(N+1); final time T = 0.1 reached exactly by
M steps of dt = T/M.  Norms: discrete L^2 and L^inf over interior nodes.
Output: figures/fig02_separated.png, results.json['exp02_separated'].
"""
import numpy as np

from common import fit_order, fit_standard_error, merge_results, pairwise, registry, savefig, style, colors
import heat

T = 0.1


def study(scheme, N, u0, Ms, ref_fn, h):
    recs = []
    ref = ref_fn(N)
    for M in Ms:
        u, dt = heat.solve_to_T(scheme, u0, N, T, M)
        e2, ei = heat.errors(u, ref, h)
        ex = heat.exact_sine(heat.grid(N)[0], T) if ref_is_sine else None
        rec = {"M": M, "dt": dt, "r": dt / h ** 2, "L2": e2, "Linf": ei}
        if ex is not None:
            rec["L2_vs_exact"], rec["Linf_vs_exact"] = heat.errors(u, ex, h)
        recs.append(rec)
    return recs


def summarise(recs, fit_from=0):
    out = {"records": recs}
    for key in ("L2", "Linf"):
        sub = recs[fit_from:]
        p, resid = fit_order([r_["dt"] for r_ in sub], [r_[key] for r_ in sub])
        out[f"fit_{key}"] = p
        out[f"fitse_{key}"] = fit_standard_error([r_["dt"] for r_ in sub], [r_[key] for r_ in sub])
        out[f"fitresid_{key}"] = resid
        out[f"pairwise_{key}"] = pairwise([r_[key] for r_ in recs])
    return out


out = {}

# ------------------------------------------------------------- (S) spatial
print("exp02 (S): spatial study, oracle vs exact sine (T = 0.1)")
Ns = (31, 63, 127, 255, 511, 1023)
spatial = []
for N in Ns:
    x, h = heat.grid(N)
    o = heat.oracle(heat.sine_datum(N), T, N)
    e2, ei = heat.errors(o, heat.exact_sine(x, T), h)
    spatial.append({"N": N, "h": h, "L2": e2, "Linf": ei})
    print(f"  N={N:5d}  E2={e2:.4e}  Einf={ei:.4e}")
for key in ("L2", "Linf"):
    p, resid = fit_order([r_["h"] for r_ in spatial], [r_[key] for r_ in spatial])
    out[f"spatial_fit_{key}"] = p
    out[f"spatial_fitse_{key}"] = fit_standard_error([r_["h"] for r_ in spatial], [r_[key] for r_ in spatial])
    out[f"spatial_fitresid_{key}"] = resid
    out[f"spatial_pairwise_{key}"] = pairwise([r_[key] for r_ in spatial])
    print(f"  fitted {key} order over 6 levels: {p:.4f}")
out["spatial"] = spatial
floor_127 = next(r_ for r_ in spatial if r_["N"] == 127)["L2"]

# -------------------------------------------------------- (T1) temporal, smooth
print("exp02 (T1): temporal study vs oracle, smooth datum, N = 127")
N = 127
x, h = heat.grid(N)
u0 = heat.sine_datum(N)
ref_is_sine = True
MsF = (3277, 6554, 13108, 26216, 52432)
MsC = (10, 20, 40, 80, 160, 320, 640, 1280, 2560)
ftcs = summarise(study("FTCS", N, u0, MsF, lambda n: heat.oracle(u0, T, n), h))
cn = summarise(study("CN", N, u0, MsC, lambda n: heat.oracle(u0, T, n), h))
for name, s in (("FTCS", ftcs), ("CN", cn)):
    print(f"  {name}: dt from {s['records'][0]['dt']:.3e} to {s['records'][-1]['dt']:.3e}; "
          f"L2 {s['records'][0]['L2']:.3e} -> {s['records'][-1]['L2']:.3e}; "
          f"orders L2 {s['fit_L2']:.4f}, Linf {s['fit_Linf']:.4f}")
    print("    pairwise L2:", " ".join(f"{p:.3f}" for p in s["pairwise_L2"][1:]))
out["temporal_FTCS"] = ftcs
out["temporal_CN"] = cn
cont = {}
for name, s in (("FTCS", ftcs), ("CN", cn)):
    recs = s["records"]
    kmin = int(np.argmin([r_["L2_vs_exact"] for r_ in recs]))
    cont[name] = {
        "min_L2_vs_exact": recs[kmin]["L2_vs_exact"], "M_at_min": recs[kmin]["M"],
        "L2_vs_oracle_at_min_M": recs[kmin]["L2"],
        "L2_vs_exact_finest": recs[-1]["L2_vs_exact"],
        "L2_vs_oracle_finest": recs[-1]["L2"],
        "fit_L2_vs_exact": fit_order([r_["dt"] for r_ in recs],
                                     [r_["L2_vs_exact"] for r_ in recs])[0]}
    print(f"  {name} vs exact: min {cont[name]['min_L2_vs_exact']:.3e} at M={recs[kmin]['M']} "
          f"(vs oracle there {recs[kmin]['L2']:.2e}; spatial floor {floor_127:.3e}); "
          f"fit against dt: {cont[name]['fit_L2_vs_exact']:.3f}")
out["contamination"] = cont
out["spatial_floor_N127"] = floor_127

# --------------------------------------------------------- (T2) temporal, pulse
print("exp02 (T2): temporal study vs oracle, pulse datum, N = 127")
ref_is_sine = False
up = heat.pulse_datum(N)
MsP = (5, 10, 20, 40, 80, 160, 320, 640, 1280)
cnp = summarise(study("CN", N, up, MsP, lambda n: heat.oracle(up, T, n), h))
ranp = summarise(study("CN-Rannacher", N, up, MsP, lambda n: heat.oracle(up, T, n), h))
for name, s in (("CN", cnp), ("CN-Rannacher", ranp)):
    recs = s["records"]
    pf, resid = fit_order([r_["dt"] for r_ in recs[5:]], [r_["L2"] for r_ in recs[5:]])
    s["fit_L2_resolved_M320_1280"] = pf
    s["fitse_L2_resolved_M320_1280"] = fit_standard_error(
        [r_["dt"] for r_ in recs[5:]], [r_["L2"] for r_ in recs[5:]])
    print(f"  {name}: L2 " + " ".join(f"{r_['L2']:.3e}" for r_ in recs))
    print(f"    r: " + " ".join(f"{r_['r']:.1f}" for r_ in recs))
    print(f"    pairwise L2: " + " ".join(f"{p:.3f}" for p in s["pairwise_L2"][1:]))
    print(f"    fit all 9 levels {s['fit_L2']:.3f}; fit resolved (M>=320) {pf:.3f}")
    first2 = next((recs[i + 1]["M"] for i in range(len(recs) - 1)
                   if all(abs(s["pairwise_L2"][j] - 2.0) < 0.1 for j in range(i + 1, len(recs)))), None)
    s["first_M_with_all_later_pairwise_within_0p1_of_2"] = first2
    s["first_r_with_all_later_pairwise_within_0p1_of_2"] = (
        recs[[r_["M"] for r_ in recs].index(first2)]["r"] if first2 else None)
    print(f"    first M from which every later pairwise order is within 0.1 of 2: {first2}")
out["temporal_pulse_CN"] = cnp
out["temporal_pulse_CN_Rannacher"] = ranp
ref_is_sine = True

merge_results({"exp02_separated": out})
registry("exp02_separated",
         question="What spatial/temporal orders are achieved, and does the reference support the claim?",
         changed="h (S); dt at fixed N=127 (T1, T2)", fixed="T = 0.1; datum; scheme",
         grid="N = 31..1023 (S); N = 127 (T)", final_time="T = 0.1, dt = T/M exactly",
         reference="exact sine (S); same-grid semidiscrete oracle (T); also the exact PDE solution (contamination)",
         norm="discrete L2 and L-inf", solver_tolerance="SuperLU direct (no tolerance)",
         expected="spatial 2; temporal FTCS 1, CN 2, CN+Rannacher 2 (resolved range)",
         observed=(f"spatial {out['spatial_fit_L2']:.3f}; FTCS {ftcs['fit_L2']:.3f}; CN {cn['fit_L2']:.3f}; "
                   f"pulse CN resolved {cnp['fit_L2_resolved_M320_1280']:.3f} with pre-asymptotic orders "
                   f"{min(cnp['pairwise_L2'][1:]):.2f}..{max(cnp['pairwise_L2'][1:]):.2f}; "
                   f"pulse CN+Rannacher {ranp['fit_L2_resolved_M320_1280']:.3f}"),
         output="figures/fig02_separated.png; results.json exp02")

# ------------------------------------------------------------------ figure
plt = style()
fig, ax = plt.subplots(1, 3, figsize=(10.2, 3.2))
c = colors(4)

# (a) spatial
hs = np.array([r_["h"] for r_ in spatial])
ax[0].loglog(hs, [r_["L2"] for r_ in spatial], "o-", color=c[0], ms=4, lw=1.1,
             label=rf"oracle vs exact, $L^2$ (fit {out['spatial_fit_L2']:.3f})")
ax[0].loglog(hs, [r_["Linf"] for r_ in spatial], "s--", color=c[1], ms=4, lw=1.1,
             label=rf"$L^\infty$ (fit {out['spatial_fit_Linf']:.3f})")
ax[0].loglog(hs, 0.8 * hs ** 2, ":", color="0.35", lw=1.0, label=r"$O(h^2)$")
ax[0].set_xlabel(r"mesh size $h$ [1]")
ax[0].set_ylabel(r"error at $T=0.1$ [1]")
ax[0].set_title(f"(a) spatial order $={out['spatial_fit_L2']:.2f}\\pm{out['spatial_fitse_L2']:.1e}$")
ax[0].legend(loc="upper left")
ax[0].set_ylim(1e-8, 1e-2)

# (b) temporal smooth
for s, mk, col, lab in ((ftcs, "o", c[0], "FTCS vs oracle"), (cn, "s", c[2], "CN vs oracle")):
    dts = [r_["dt"] for r_ in s["records"]]
    ax[1].loglog(dts, [r_["L2"] for r_ in s["records"]], mk + "-", color=col, ms=4, lw=1.1,
                 label=rf"{lab} (fit {s['fit_L2']:.3f})")
    ax[1].loglog(dts, [r_["L2_vs_exact"] for r_ in s["records"]], mk + ":", color=col, ms=3.5,
                 mfc="none", lw=0.9, label=f"{lab.split(' ')[0]} vs exact PDE")
ax[1].axhline(floor_127, color="0.4", lw=0.8, ls="--")
ax[1].text(1.4e-5, floor_127 * 1.25, f"spatial floor at N = 127 ({floor_127:.2e})", fontsize=6.6, color="0.25")
d0 = np.array([1.5e-3, 1.5e-2])
ax[1].loglog(d0, 3.0 * d0 ** 2, ":", color="0.35", lw=1.0)
ax[1].text(4e-3, 4.5e-6, r"$O(\Delta t^2)$", fontsize=7.5, color="0.3")
d1 = np.array([1e-4, 1e-3])
ax[1].loglog(d1, 0.5 * d1, ":", color="0.35", lw=1.0)
ax[1].text(1.2e-4, 8e-5, r"$O(\Delta t)$", fontsize=7.5, color="0.3")
ax[1].set_xlabel(r"time step $\Delta t$ [1]")
ax[1].set_ylabel(r"error at $T=0.1$ [1]")
ax[1].set_title("(b) the oracle recovers orders 1 and 2")
ax[1].legend(loc="upper left", fontsize=6.2, ncol=1)
ax[1].set_ylim(1e-14, 1e-2)

# (c) temporal pulse
for s, mk, col, lab in ((cnp, "s", c[2], "CN"), (ranp, "D", c[3], "CN + Rannacher")):
    dts = [r_["dt"] for r_ in s["records"]]
    ax[2].loglog(dts, [r_["L2"] for r_ in s["records"]], mk + "-", color=col, ms=4, lw=1.1, label=lab)
d2 = np.array([1e-4, 1e-2])
ax[2].loglog(d2, 4.0 * d2 ** 2, ":", color="0.35", lw=1.0)
ax[2].text(2.5e-4, 3.0e-7, r"$O(\Delta t^2)$", fontsize=7.5, color="0.3")
recs = cnp["records"]
for i, r_ in enumerate(recs[:4]):
    pw = cnp["pairwise_L2"][i + 1]
    if pw is not None and i < 3:
        ax[2].annotate(f"{pw:.2f}", ((r_["dt"] + recs[i + 1]["dt"]) / 2,
                                     np.sqrt(r_["L2"] * recs[i + 1]["L2"])),
                       textcoords="offset points", xytext=(14, 6), fontsize=6.8, color=c[2])
ax[2].set_xlabel(r"time step $\Delta t$ [1]")
ax[2].set_ylabel(r"error vs oracle at $T=0.1$ [1]")
ax[2].set_title("(c) second order appears only after stiff modes resolve")
ax[2].legend(loc="lower right")
top = ax[2].twiny()
rts = np.array([200, 50, 10, 2.5])
top.set_xscale("log")
top.set_xlim(ax[2].get_xlim())
top.set_xticks(T / (rts * h ** 2))
top.set_xticklabels([f"{v:g}" for v in rts])
top.set_xlabel(r"$r$ [1]", fontsize=8)
top.tick_params(labelsize=7.5)
top.grid(False)
top.spines["top"].set_visible(True)
ax[2].text(0.03, 0.05, "pairwise orders (CN): pre-asymptotic", transform=ax[2].transAxes,
           fontsize=6.6, color=c[2])
fig.tight_layout()
savefig(fig, "fig02_separated.png")
