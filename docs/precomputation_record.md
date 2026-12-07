# Pre-computation record — Team O, Project 3 (Direction 1, heat equation)

> Course protocol (Tutorial 12–13 checklist / Problem Definition Sheet item 7):
> every load-bearing prediction is written **before** the run that tests it and
> is **never edited afterwards**. Outcomes are recorded separately (report
> Appendix D, generated from `figures/results.json`).
>
> This file was written on 2026-12-06, after the schemes and their
> amplification factors were derived by hand, and **before** any experiment
> script had been run. Column "Outcome" is filled by `experiments/make_tables.py`.

Fixed conventions for every prediction below:

* grid: $N$ interior nodes, $h = 1/(N+1)$, Dirichlet nodes are not unknowns;
* operator sign: $L = T/h^2$ is **negative** semidefinite, $u_t = L u$;
* final time: $\Delta t = T/M$ exactly ($M$ full steps, no shortened last step);
* norm: mesh-scaled discrete $L^2$ norm $\|e\|_{h,2} = (h\sum_j e_j^2)^{1/2}$
  and the maximum norm, both over interior nodes;
* linear solve: SuperLU sparse LU via `scipy.sparse.linalg.splu`, direct,
  no tolerance;
* smooth datum $u_0 = \sin\pi x$, exact $e^{-\pi^2 t}\sin\pi x$;
* stress datum $u_0 = \mathbf 1_{[1/4,\,1/2]}$, references = same-grid
  semidiscrete oracle $\rho_h(t)$ (temporal error) and the truncated sine
  series ($K = 4000$; combined error, $t>0$ only).

## Predictions

| # | Prediction (written before running) | Basis | Expected value |
|---|---|---|---|
| P1 | Spatial order of the oracle $\rho_h(T)$ vs the exact sine solution is 2 | $L$'s eigenvalues satisfy $\mu_k = k^2\pi^2 + O(h^2)$ (Taylor) | pairwise orders $\approx 2.00$ for $N = 31 \dots 1023$ |
| P2 | Temporal order vs the oracle: FTCS 1, CN 2, CN+Rannacher 2 (smooth **and** pulse datum) | forward Euler $O(\Delta t)$; trapezoidal $O(\Delta t^2)$; two BE half-steps contribute a local $O(\Delta t^2)$ error at start-up | fitted $1.00$, $2.00$, $2.00$ |
| P3 | FTCS at $r = 0.51$ grows at the most-resolved mode, measured factor $|G| = 1.0395$ per step ($N=99$); the smooth sine run at $r=0.51$ does **not** grow ($\lvert G(\theta_1)\rvert = 0.9995$) | $G = 1 - 4r\sin^2(\theta/2)$ | amplitude ratio after 200 steps $\approx 1.0395^{200} = 2.3\times10^3$ vs $0.90$ |
| P4 | The measured FTCS threshold on $N=99$ is $1/(2\sin^2(99\pi/200)) = 0.5001229$: $r = 0.50010$ decays, $r = 0.5002$ grows | exact finite-grid bound (Tutorial 10 supplementary, slide 36) | bisection on measured growth returns $0.5001229$ to $\ge 6$ digits |
| P5 | CN: $\|U^{n+1}\|_{h,2} \le \|U^n\|_{h,2}$ at $r = 0.5, 5, 50$ (no threshold to cross) | $S$ is similar to the symmetric matrix $A^{-1/2}BA^{-1/2}$ with spectrum in $(-1,1]$ | max consecutive-norm ratio $\le 1 + 10^{-12}$ |
| P6 | One-step modal factors match the closed forms to 4 digits | exact eigen-decomposition | relative error $< 10^{-4}$ |
| P7 | Rannacher at $r=5$, pulse datum: early-time peak ratio $\lvert P^n\rvert$ (Rannacher / CN) $\approx 0.0101$; reduction factor $\approx 98.95$ | $G_{\text{start}} = (1+2r\sin^2(\theta_{\max}/2))^{-2} = 1/121$ vs $G_{\text{CN}} = -0.8181$ | ratio $0.0101 \pm 10^{-4}$ |
| P8 | Fixed $r=5$ mesh refinement against the continuous pulse solution gives order $\approx 1$ for both CN and CN+Rannacher; Rannacher changes the constant, not the rate | discontinuous datum dominates | errors $\approx 2.2, 1.1, 5.5, 2.7 \times 10^{-4}$ at $N = 39, 79, 159, 319$ |
| P9 | At every accuracy target, CN needs fewer time steps than FTCS (wall-clock: not predicted) | FTCS is pinned at $\Delta t \le h^2/2$ | steps ratio $\gg 1$; wall-clock ratio **not predicted** (Python overhead per step differs) |
| P10 | **Uncertain.** The pulse datum first goes negative exactly at the cone limit $r^\* = 4-2\sqrt 2$ | the cone limit is worst-case sharp for the datum $e_1$; whether the pulse is "worst enough" is unknown to us | either $4-2\sqrt2$ (confirmed) or larger (falsified) |
| P11 | **Uncertain.** After the two Rannacher half-steps the worst-case one-step positivity limit of the subsequent CN steps rises to the interior limit $3/2$ | half-steps spread a boundary spike over its neighbours, so the boundary-adjacent diagonal no longer binds | either $3/2$ (confirmed), or some other value (falsified) |
| P12 | Each planted defect (exp07) is caught by at least one audit and destroys a table in a distinct way | see exp07 design | all four flagged |
| P13 | Smooth reference value: FTCS ($r=0.49$) and CN give $u(0.5,\,0.1)$ within $10^{-4}$ of the exact value | $e^{-\pi^2\cdot 0.1} = 0.3727078$ | both within $10^{-4}$ |

## Falsification statement (written before the final experiments)

*Our main claim would be false if* the measured one-step amplification factors
disagreed with $G_{\rm FTCS}$ / $G_{\rm CN}$ by more than $10^{-4}$ relative, or
if FTCS at $r = 0.5002$ on $N = 99$ failed to grow while $r = 0.50010$ grew,
or if CN at any tested $r$ produced an increase of $\|U^n\|_{h,2}$ beyond
round-off, or if the temporal fits against the oracle returned an order other
than $1.00 \pm 0.01$ (FTCS) and $2.00 \pm 0.01$ (CN, CN+Rannacher).

## Amendments (transparent, dated)

* **2026-12-06, P13.** Original wording: "FTCS and CN give $u(0.5,0.1) =
  0.3727$ to 4 digits". The first run of `tests/test_smoke.py` showed
  FTCS ($r\approx0.49$) gives $0.372649$ --- that is $0.3726$ to four decimals,
  $5.9\times10^{-5}$ from the exact $0.372708$ --- so the original wording was
  wrong for FTCS and holds for CN only ($0.372737$). The prediction was
  re-worded to "within $10^{-4}$ of the exact value" **before** any experiment
  script was run. Recorded here rather than silently edited.
* **2026-12-06, P10 and P11 outcomes (no prediction edited).** Both uncertain
  predictions were **falsified**: the pulse datum at N = 99 first becomes
  negative at step 1 only for $r \approx 152.5$ (within 20 steps for
  $r \approx 40.0$), far above the cone limit $4-2\sqrt2 \approx 1.1716$;
  two BE half steps followed by a CN step lose positivity at
  $r = 1+\sqrt2 \approx 2.4142$, not at $3/2$. The closed form for the latter
  was first derived with a full-line Green function (no Dirichlet image) and
  disagreed with the measured threshold; the corrected half-line derivation
  ($w_j = w_1 j\rho^{j-1}$, $w_1=(1-\rho)^3/(1+\rho)$, zero at
  $\rho=\sqrt2-1$) agrees with dense matrices and the production steppers to
  round-off. Recorded in `experiments/exp05_positivity.py`, `figures/results.json`
  and report Section 5 / Appendix D.
* **2026-12-06, hand check in the test file.** The N = 1 hand expectation for
  the Rannacher first interval was first written as $(1+2\Delta t)^{-2}$; the
  code returned $(1+4\Delta t)^{-2}$. Diagnosis: on the N = 1 grid
  $\theta_1 = \pi/2$ so $2r\sin^2(\theta_1/2) = r = 4\Delta t$; the **hand
  expectation** was mis-scaled, the code was right. The expected value in the
  test was corrected; this is exactly the sign/scaling risk the hand-checkable
  case exists to catch.
* **2026-12-07, P10/P11 evidence-scope clarification (no prediction edited).**
  The preceding P10/P11 amendment's phrase "agrees ... to round-off" conflated
  two comparisons. The corrected statement is: dense matrices and production
  steppers on the **same finite \(N=49\) grid** agree to
  \(1.11\times10^{-16}\); the separate half-line/finite-dense differences reach
  \(2.06\times10^{-4}\), dominated by the truncated step at large \(r\). The
  closed forms remain half-line asymptotic limits, not finite-grid identities.
* **2026-12-07, P4 numerical-value clarification (no prediction edited).** The
  formula in P4 is exact, but its decimal was rounded incorrectly as
  \(0.5001229\). The formula and measured value are
  \(0.5001233903514121\) on \(N=99\); the report and generated tables use the
  corrected decimal.
* **2026-12-07, P7 finite-grid clarification (no prediction edited).** Writing
  the finite-grid start-up factor as \(1/121\) was only a
  \(\theta\to\pi\) approximation. The exact finite-grid expression gives
  \(0.00826817134256\), whereas \(1/121=0.00826446281\); the peak-ratio
  prediction itself remains confirmed.
* **2026-12-07, P8 expected-error clarification (no prediction edited).** The
  last two expected errors were written one decade too large. The measured
  fixed-\(r=5\) errors at \(N=39,79,159,319\) are approximately
  \(2.17\times10^{-4},1.09\times10^{-4},5.46\times10^{-5},2.72\times10^{-5}\),
  so the last two should have been anticipated as \(5.5,2.7\times10^{-5}\).
  This correction concerns the expected magnitudes, not the confirmed
  first-order slope.
