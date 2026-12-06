"""exp01_modal_audit.py -- one-step modal audit (the cheapest strong check).

Question: does each implemented scheme multiply a single Dirichlet sine mode
by exactly the closed-form amplification factor?
Changed factor: scheme (FTCS / CN / Rannacher first interval), r, mode k.
Fixed: N = 99 (h = 0.01), one full step of size dt = r h^2, zero Dirichlet
data.  Reference: exact eigen-decomposition of L (no time stepping).
Measured: U^1[j*]/U^0[j*] at the node j* of largest |v_k|, plus the
coefficient leak into the other modes.  Expected: relative error < 1e-4.
Output: figures/fig01_amplification.png, figures/results.json['exp01'].
"""
import numpy as np

from common import registry, merge_results, savefig, style, colors  # sets sys.path
import heat

N = 99
x, h = heat.grid(N)
theta = heat.theta_all(N)
out = {"N": N, "h": h, "rows": []}


def measure(scheme, r, k, rannacher=False, bypass=False):
    v = np.sin(np.arange(1, N + 1) * theta[k - 1])
    dt = r * h ** 2
    st = heat.make_stepper("CN-Rannacher" if rannacher else scheme, N, dt,
                           bypass_guard=bypass)
    u1 = st.run(v, 1)
    jstar = int(np.argmax(np.abs(v)))
    meas = float(u1[jstar] / v[jstar])
    s2 = np.sin(theta[k - 1] / 2) ** 2
    if rannacher:                      # Rannacher first interval: two BE half steps
        pred = float(1.0 / (1 + 2 * r * s2) ** 2)
    elif scheme == "FTCS":
        pred = float(heat.G_ftcs(r, theta[k - 1]))
    else:
        x_ = 2 * r * s2
        pred = float((1 - x_) / (1 + x_))
    a0 = heat.sine_coeffs(v, N)
    a1 = heat.sine_coeffs(u1, N)
    leak = float(np.max(np.abs(a1 - meas * a0)) / np.abs(meas * a0).max())
    return {"scheme": "CN-Rannacher" if rannacher else scheme, "r": r, "k": k,
            "theta": float(theta[k - 1]), "predicted": pred, "measured": meas,
            "rel_err": abs(meas - pred) / abs(pred), "leak": leak}


print("exp01: one-step modal audit on N = 99")
print(f"{'scheme':12s} {'r':>6s} {'k':>3s} {'predicted':>16s} {'measured':>16s} {'rel err':>9s} {'leak':>9s}")
rows = []
for scheme, rs in (("FTCS", (0.49, 0.51)), ("CN", (0.5, 5.0)), ("CN", (20.0,))):
    for r in rs:
        for k in (1, 50, N):
            row = measure(scheme, r, k, bypass=(r > 0.5))
            rows.append(row)
for k in (1, 50, N):
    rows.append(measure("CN", 5.0, k, rannacher=True))
for row in rows:
    print(f"{row['scheme']:12s} {row['r']:6.2f} {row['k']:3d} "
          f"{row['predicted']:16.10f} {row['measured']:16.10f} "
          f"{row['rel_err']:9.1e} {row['leak']:9.1e}")

worst = max(r["rel_err"] for r in rows)
worst_leak = max(r["leak"] for r in rows)
print(f"worst relative error = {worst:.2e} (agreement criterion: < 1e-4)")
print(f"worst coefficient leak = {worst_leak:.2e}")

# Rannacher start-up factors at r = 5, most-resolved mode (clinic numbers)
r = 5.0
s2 = np.sin(theta[-1] / 2) ** 2
g_half = 1.0 / (1 + 2 * r * s2)           # one BE half step
g_start = g_half ** 2                      # the two half steps
g_cn = (1 - 2 * r * s2) / (1 + 2 * r * s2)
v = heat.top_mode(N)
st = heat.make_stepper("CN-Rannacher", N, r * h ** 2)
half = st.lu.solve(v)[49] / v[49]
rec = {}
st.run(v, 3, rec)
P = [heat.modal_projection(rec[n], N) for n in (0, 1, 2, 3)]
start = {"r": r, "theta_max": float(theta[-1]), "G_half_predicted": g_half,
         "G_half_measured": float(half), "G_start_predicted": g_start,
         "G_start_measured": P[1] / P[0], "G_cn_predicted": g_cn,
         "G_cn_measured_P2_over_P1": P[2] / P[1], "G_cn_measured_P3_over_P2": P[3] / P[2],
         "limit_pi_prediction": -9.0 / 11.0}
print(f"Rannacher r=5, top mode: half-step factor {half:.6f} (pred {g_half:.6f}); "
      f"start factor {P[1]/P[0]:.6f} (pred {g_start:.6f}); then CN {P[2]/P[1]:.6f} (pred {g_cn:.6f})")

out.update(rows=rows, worst_rel_err=worst, worst_leak=worst_leak, rannacher=start)
merge_results({"exp01_modal_audit": out})
registry("exp01_modal_audit",
         question="Does each scheme multiply one Dirichlet sine mode by its closed-form amplification factor?",
         changed="scheme, r, mode k", fixed="N = 99, one step, zero Dirichlet data",
         grid="N = 99 interior nodes, h = 0.01", final_time="dt = r h^2 (one step)",
         reference="exact eigen-decomposition of L", norm="pointwise ratio at a node; coefficient leak",
         solver_tolerance="SuperLU direct (no tolerance)",
         expected="relative error < 1e-4", observed=f"worst relative error {worst:.1e}",
         output="figures/fig01_amplification.png; results.json exp01")

# ------------------------------------------------------------------ figure
plt = style()
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.9))
th_plot = np.linspace(0, np.pi, 400)
c = colors(4)
ax[0].plot(th_plot, heat.G_ftcs(0.49, th_plot), color=c[0], lw=1.2, label="FTCS, r = 0.49")
ax[0].plot(th_plot, heat.G_ftcs(0.51, th_plot), color=c[1], lw=1.2, ls="--", label="FTCS, r = 0.51")
ax[0].plot(th_plot, heat.G_cn(0.5, th_plot), color=c[2], lw=1.2, label="CN, r = 0.5")
ax[0].plot(th_plot, heat.G_cn(5.0, th_plot), color=c[3], lw=1.2, ls="--", label="CN, r = 5")
mk = {1: "o", 50: "s", N: "^"}
for row in rows:
    if row["scheme"] == "CN-Rannacher":
        continue
    col = c[0] if (row["scheme"] == "FTCS" and row["r"] < 0.5) else \
          c[1] if row["scheme"] == "FTCS" else \
          c[2] if row["r"] < 1 else c[3]
    ax[0].plot(row["theta"], row["measured"], marker=mk[row["k"]], ms=6,
               mfc="none", mec=col if row["scheme"] == "FTCS" or row["r"] < 1 else c[3],
               mew=1.3, ls="none")
ax[0].axhline(-1, color="0.4", lw=0.7, ls=":")
ax[0].axhline(1, color="0.4", lw=0.7, ls=":")
ax[0].set_xlabel(r"grid mode angle $\theta$")
ax[0].set_ylabel(r"one-step factor $G(\theta)$")
ax[0].set_title(r"(a) closed forms (lines) vs measured (markers: $k=1,50,99$)")
ax[0].legend(loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=6.5)
labels = [f"{r['scheme']}\nr={r['r']:g}, k={r['k']}" for r in rows]
vals = [max(r["rel_err"], 1e-17) for r in rows]
cols = [c[0] if r["scheme"] == "FTCS" else c[2] if r["scheme"] == "CN" else c[3] for r in rows]
ax[1].bar(range(len(rows)), vals, color=cols)
ax[1].set_yscale("log")
ax[1].axhline(1e-4, color="crimson", lw=1.0, ls="--")
ax[1].text(len(rows) - 0.5, 2.2e-4, "agreement criterion 1e-4", ha="right", fontsize=7, color="crimson")
ax[1].set_xticks(range(len(rows)))
ax[1].set_xticklabels([f"{r['scheme'][:3]}\n{r['r']:g}\nk{r['k']}" for r in rows], fontsize=5.4)
ax[1].set_ylabel("|measured - predicted| / |predicted|")
ax[1].set_title("(b) relative error of every audit row (round-off level)")
ax[1].set_ylim(1e-17, 1e-3)
savefig(fig, "fig01_amplification.png")
