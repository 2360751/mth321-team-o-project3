# AI transparency log — Team O, Project 3

> Source material for the report's AI Transparency Log. For each significant
> AI-assisted claim this log records the use and assumptions, AI contribution,
> reasonable risk/falsifier, independent check, decision and limitations.
> Numerical references are to repository files rather than to unverifiable
> recollections. The four required challenge prompts are retained verbatim.

## A1. Tools used

| tool | date | use |
|---|---|---|
| AI assistant with code execution | Nov–Dec 2026 | scheme scaffolding, experiment drivers, derivation cross-checks, LaTeX preparation, language polish and the audit corrections recorded below |
| routine autocomplete | Nov–Dec 2026 | spelling and formatting only |

## A2. Significant claim audits

### 1. One-step amplification factors and the sign convention

**Claim / use and assumptions.** For the interior-node Dirichlet operator
\(L=T/h^2\), symmetric negative semidefinite and \(U'=LU\),
\(G_{\rm FTCS}=1-4r\sin^2(\theta/2)\) and
\(G_{\rm CN}=(1-2r\sin^2(\theta/2))/(1+2r\sin^2(\theta/2))\). The modes are the
exact sine eigenvectors of this constant-coefficient finite grid.

**AI contribution.** AI drafted `code/heat.py` and the modal audit.

**Reasonable risk / falsifier.** A sign flip in the stencil or implicit matrix
can produce a plausible run that converges to the wrong PDE. A hand case or a
measured one-step modal factor different from the closed form would expose it.

**Independent check and evidence.** Hand-computed \(N=1\) factors (FTCS
\(0.92\), CN \(12/13\), Rannacher \((1+4\Delta t)^{-2}\)) are in
`tests/test_smoke.py`. `experiments/exp01_modal_audit.py` compares measured
modes and dense matrices; `figures/results.json` currently records worst
relative error \(1.96\times10^{-14}\) and worst modal leakage
\(3.96\times10^{-12}\). The planted sign defect D1 provides a negative control.

**Decision.** Keep the sign convention, the finite-grid FTCS guard and the
modal audit; reject the flipped-stencil variant.

**Limitations.** These identities apply to the stated one-dimensional,
constant-coefficient Dirichlet discretisation. Round-off agreement does not
prove accuracy for variable coefficients, other boundary conditions, nonlinear
problems or long-time fidelity.

### 2. Separated refinements and the reference object

**Claim / use and assumptions.** Temporal order is measured against the
same-grid semidiscrete oracle \(\rho_h(t)\); spatial order is measured against
the exact PDE solution. The oracle isolates temporal error only when \(N\) and
the initial grid data are fixed and \(\Delta t=T/M\).

**AI contribution.** AI implemented the sine-basis oracle, refinement loops
and initial table generator.

**Reasonable risk / falsifier.** Spatial and temporal errors can cancel and
produce a spurious minimum against the exact solution. An incorrect table
formula can also print an \(r\) unrelated to the run that generated the error.

**Independent check and evidence.** `figures/results.json`,
`exp02_separated.contamination`, records fitted slopes \(0.23\) and \(0.12\)
against the exact solution, whereas the oracle fits give \(1.000041\) (FTCS)
and \(2.000122\) (CN). At \(M=40\), cancellation makes the measured CN
exact-solution error \(1.39\times10^{-7}\) about 95 times smaller than its
temporal error \(1.32\times10^{-5}\) against the oracle; it is not a
temporal-order result. For both pulse
variants the common resolved regression interval is \(320\le M\le1280\).
`tests/test_consistency.py` checks every printed pulse \(r\) against the stored
record's \((T/M)/h^2\).

**Decision.** Use the oracle for every temporal-order claim, report the
cancellation rather than exploit it, and distinguish the common regression
interval from the separate pairwise-onset diagnostic. Correct the pulse \(r\)
column as registered in A4.

**Limitations.** Fitted orders are local to the tested ladders; coarse pulse
runs are pre-asymptotic. The pulse's combined spatial rate and its temporal
rate against the oracle are different claims. A truncated series is a reference
only for \(t>0\), and its truncation check does not remove spatial error.

### 3. Positivity thresholds and the Rannacher start-up

**Claim / use and assumptions.** Half-line one-step limits include boundary
spike \(4-2\sqrt2\), interior spike \(3/2\), incompatible step \(4\), CN half
step \(8-4\sqrt2\), and two backward-Euler half steps followed by CN at
\(1+\sqrt2\). These are asymptotic references for specified idealised data,
not universal finite-grid or long-time positivity guarantees.

**AI contribution.** AI drafted the Green-function derivation and bisections;
the first start-up derivation used a full-line tail without the Dirichlet
image.

**Reasonable risk / falsifier.** Omitting the image gives a plausible but wrong
threshold. Comparing a dense matrix on one grid with a stepper on another can
also disguise an implementation error as a finite-size correction.

**Independent check and evidence.** The corrected tail is
\(w_j=w_1j\rho^{j-1}\), \(w_1=(1-\rho)^3/(1+\rho)\), giving
\(r=1+\sqrt2\). `experiments/exp05_positivity.py` now compares dense matrices
and production steppers on the **same \(N=49\) grid**. In
`figures/results.json`, their maximum absolute difference is
\(1.11\times10^{-16}\), while the separate half-line/dense difference reaches
\(2.06\times10^{-4}\), dominated by the truncated step at large \(r\). The
finite \(N=49\) Rannacher-then-CN bisection is \(2.414214\). P10/P11 and their
falsification remain in `docs/precomputation_record.md`.

**Decision.** Modify the derivation and its scope; reject the full-line tail
and the old mixed-grid round-off claim. Keep both falsified predictions visible.

**Limitations.** The analysis is one-step and datum-specific. The pulse
threshold depends on \(N\) and on whether step 1 or a 20-step horizon is used.
No general grid-asymptotic pulse law, uniform finite-grid correction order or
arbitrary-time positivity result is claimed.

### 4. Cost–accuracy construction and wall-clock

**Claim / use and assumptions.** For CN/Rannacher, \(N\) is the first ladder
rung with spatial error at most target/2 and \(M\) is the first acceptable
point returned by temporal doubling+bisection with error at most target/2.
The triangle inequality certifies the combined target, which is also measured.
FTCS has \(M=\lceil2T/h^2\rceil\) under its stability restriction.

**AI contribution.** AI drafted the search and an earlier best-of-five timing
route whose scope included setup/factorisation rather than isolating stepping.

**Reasonable risk / falsifier.** Non-monotone temporal error can hide an
earlier crossing; a lucky minimum can understate typical cost; setup can be
hidden or counted inconsistently; and a search point can be misdescribed as a
global minimum.

**Independent check and evidence.** `figures/results.json`, `exp06_cost`,
stores achieved errors, all five solve repeats, their median and best, and
separate setup repeats/median. `tests/test_consistency.py` checks target
attainment, ratio direction and timing metadata. Timing now wraps only
`stepper.run`: grid/matrix setup, LU factorisation, oracle/reference
construction, error evaluation, I/O and plotting are excluded; setup is
recorded separately. `M_selection` explicitly says that no global-minimum
proof is made.

**Decision.** Retain the declared conservative search, report the **median of
five solve-only runs** as the headline timing, retain best/raw repeats and setup
as supplementary data, and report step counts separately.

**Limitations.** The selected \(M\) is not proved globally minimal. Solve-only
time is not total cost; wall-clock ratios are single-machine,
interpreter-dependent observations and were not predicted in P9. The tight
pulse target requires 2,359,296 FTCS steps, limiting reproduction cost.

## A3. The four challenge prompts (required)

1. **“Show me a run that would make your stability claim false.”**  
   **Response.** On \(N=99\), FTCS at \(r=0.51\) with the pure top mode has
   \(G=-1.03949669\), grows from the **first step**, and reaches amplitude
   \(2.32\times10^3\) after 200 steps; the guard must be explicitly bypassed
   and the run labelled unstable. The separate **pulse norm history** first
   increases at step 53 and has \(\|U^{100}\|_{h,2}/\|U^0\|_{h,2}=1.31264\).
   Step 53 must not be attributed to the pure top-mode probe. Evidence:
   `experiments/exp03_stability.py` and `figures/results.json`,
   `ftcs_inside_outside` and `failing_run_FTCS_r051`.  
   **Limitations.** These are fixed-grid, fixed-\(r\) finite-horizon tests.
   CN norm non-increase does not imply positivity or accuracy, and the stronger
   exponential decay bound is not valid for every tested large step.

2. **“How do you know the Rannacher start-up is not just hiding the oscillation until later?”**  
   **Response.** For the \(N=99\) pulse at \(r=5\), the signed top-mode
   projection is recorded through step 60. The peak ratio Rannacher/plain CN is
   \(0.010106\), a factor \(98.95\) suppression. With tolerance
   \(1.5200067\times10^{-7}\) relative to \(|P^0|\), \(|P^n|\) first falls
   below it at step 46 and remains below through step 60. Late-time errors are
   reported separately against the series and oracle. Evidence:
   `experiments/exp04_clinic.py` and `figures/results.json`, `early` and
   `late`.  
   **Limitations.** A 60-step history and a chosen tolerance cannot prove
   elimination or an asymptotic decay rate for all later times. Suppressing one
   modal projection does not prove positivity or suppress every other mode.

3. **“Your pulse datum is discontinuous — what exactly is your reference?”**  
   **Response.** Combined pulse error uses the truncated sine series with
   \(K=4000\), checked against \(K=8000\); at \(t=\Delta t\), the recorded
   maximum-grid differences for \(K=20\) and \(K=60\) are approximately
   \(6.15\times10^{-3}\) and \(1.28\times10^{-10}\). Temporal error uses the
   same-grid semidiscrete oracle instead. Evidence: `code/heat.py`
   (`exact_pulse`, `oracle`) and `experiments/exp04_clinic.py`, parts
   (b)–(d).  
   **Limitations.** The series is used only for \(t>0\); at \(t=0\) the step
   has discontinuities and no pointwise-convergent series reference is claimed.
   Grid-norm truncation checks are not a uniform continuum proof, and combined
   error still contains the pulse's spatial error.

4. **“If a line of your code were wrong, which audit would catch it?”**  
   **Response.** Four defects are planted only in local variants: D1 sign, D2
   CN replaced by backward Euler, D3 zero-gradient closure at \(x=1\), and D4
   drifted final time. D3 now applies the closure consistently in both CN
   operators. The clean code passes seven audits; each defect is caught with a
   distinct pattern, and the current D3 variant is flagged by six audits.
   Evidence: `experiments/exp07_falsification.py`, `figures/results.json`,
   `exp07_falsification`, and `tests/test_consistency.py`.  
   **Limitations.** Four planted defects are negative controls, not exhaustive
   proof of correctness. Several audits share the same discrete model, and an
   unplanted error outside their coverage could remain undetected.

## A4. Audit discoveries and concrete corrections

| Error or misleading claim discovered in this audit | Correction and repository evidence | Remaining limitation |
|---|---|---|
| The pure top-mode run was described as first growing at step 53. | State that the pure top mode grows from step 1; step 53 belongs only to the separate pulse norm history. Evidence: `experiments/exp03_stability.py`, `figures/results.json`. | The two runs have different initial data and diagnostics and must not be merged into one narrative. |
| The first Rannacher positivity derivation omitted the Dirichlet image by using a full-line Green function. | Use \(w_j=w_1j\rho^{j-1}\), obtain \(1+\sqrt2\), and preserve P11 as falsified. Evidence: `experiments/exp05_positivity.py`, `docs/precomputation_record.md`. | The closed form is a half-line asymptotic limit. |
| Dense matrices at \(N=49\) were compared with production steppers labelled \(N=99\), and half-line formulas were described as agreeing to round-off with finite grids. | Compare dense matrices and steppers on the same \(N=49\) grid; report dense/stepper difference \(1.11\times10^{-16}\) separately from half-line/dense difference \(2.06\times10^{-4}\). Evidence: `experiments/exp05_positivity.py`, `report/tables/tab14_closedcheck.tex`, `tests/test_consistency.py`. | Finite corrections depend on both boundaries and, for a truncated step, its right edge; no uniform correction law is claimed. |
| In the nominal \(r=3\) pulse sweep, 166 full steps of \(dt=3h^2\) ended at \(t=0.5001\), but the error was presented as being at \(T=0.5\). | Separate exactly 20 early steps at nominal \(r\) from an accuracy run with \(dt=T/M\); store `T_final`, `dt_final` and `r_final`, and independently recompute the \(r=3\) row in `tests/test_consistency.py`. | The actual final-run ratio \(r_{\rm final}\) can differ slightly from nominal \(r\), notably at \(r=3\). |
| The pulse temporal-table generator printed \(r=M(0.1)/127^2\), which is neither \((T/M)/h^2\) nor based on \(h=1/128\). | Print the stored per-record `r=(T/M)/h^2` and add a regression for every row of both pulse tables. Evidence: `experiments/exp02_separated_refinement.py`, `experiments/make_tables.py`, `tests/test_consistency.py`. | This checks table consistency, not the asymptotic validity of coarse-step fits. |
| D3 changed only the CN right-hand-side closure while its LU matrix retained the Dirichlet operator, so the planted defect mixed two operators. | Construct one modified \(L_c\) and use it consistently in both \(I-dtL_c/2\) and \(I+dtL_c/2\). Evidence: `experiments/exp07_falsification.py` (`CNClosure`). The current measured D3 flag count is six, not five. | The defect suite still covers only four selected failure modes. |
| Timing used best-of-five and a broader solve route, obscuring typical stepping cost and setup/factorisation scope. | Use the median of five `stepper.run`-only times; exclude grid/matrix setup, LU, references, error evaluation, I/O and plotting; store setup separately together with all repeats and best time. Evidence: `experiments/exp06_cost_accuracy.py`, `figures/results.json`. | Solve-only median remains machine-dependent and is not total algorithmic cost. |
| The cost search wording could be read as proving a globally minimal \(M\). | Label the result as the first acceptable point from the declared ladder and doubling+bisection construction; add `M_selection` metadata and target/ratio regressions. | An earlier non-monotone crossing is not excluded. |
| The hand expectation for the \(N=1\) Rannacher first interval was initially written \((1+2\Delta t)^{-2}\). | Correct the **hand expectation** to \((1+4\Delta t)^{-2}\); the code was right. Evidence: dated amendment in `docs/precomputation_record.md` and `tests/test_smoke.py`. | A single hand case does not replace the modal and boundary audits. |

## A5. Independent verification and decisions (summary)

| claim | independent evidence | decision |
|---|---|---|
| modal factors | hand \(N=1\) cases, dense step matrices, D1 negative control | keep convention |
| temporal orders | oracle refits, contamination exposure, per-row \(r\) checks | oracle only; resolved pulse interval stated |
| positivity limits | corrected derivation, same-grid dense/stepper checks, finite-grid bisections | half-line limits only; P10/P11 falsified |
| cost table | achieved errors, raw/median/setup timings, ratio checks | declared search point; no global-minimum claim |
| audits | four consistent local defects, clean code passes all seven | retain suite and state coverage limits |

## A6. Intellectual ownership

AI drafted code, derivations and LaTeX and assisted with this audit. Final
responsibility remains with the three members: each must independently explain
the mathematics, inspect the evidence, reproduce or review the relevant checks,
and correct their individual statement before signing. The individual drafts
must not be treated as proof of personal work or git authorship. No AI use is
permitted in the viva.

Reproduction and cross-file checks:

```bash
python -m pip install -r requirements.txt
python code/run_all.py
```
