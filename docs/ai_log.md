# AI transparency log — Team O, Project 3

> Source material for Appendix B of `report/main.tex`.  The audit worksheet
> asks for, for each significant AI-assisted claim: (1) the claim / use and
> the assumptions, (2) the AI contribution, (3) the reasonable risk, (4) the
> independent check with evidence, (5) the decision.  Four challenge prompts
> are required.  The format below follows Project 2, Section A of Appendix A.

## A1. Tools used

| tool | date | use |
|---|---|---|
| AI assistant with code execution | Nov–Dec 2026 | scheme scaffolding, experiment drivers, derivation cross-checks, LaTeX preparation |
| routine autocomplete | Nov–Dec 2026 | spelling and formatting only |

## A2. Significant claim audits

### 1. One-step amplification factors and the sign convention
*Claim / use.* $G_{\rm FTCS}=1-4r\sin^2(\theta/2)$,
$G_{\rm CN}=(1-2r\sin^2(\theta/2))/(1+2r\sin^2(\theta/2))$, with $L$ negative
semidefinite and $u_t=Lu$.  *AI contribution:* drafted `code/heat.py` and the
modal audit.  *Risk:* a sign flip in the stencil or in the implicit matrix can
still produce a plausible-looking run (it converges, to the wrong PDE).
*Independent check:* hand-computed $N=1$ factors (FTCS $0.92$, CN $12/13$,
Rannacher $(1+4\Delta t)^{-2}$, see `tests/test_smoke.py`) and the dense
step-matrix comparison at $N=20$, $k=7$ (Table~\ref{tab:modal}, worst relative
error $2.2\times10^{-14}$).  *Decision:* kept the convention; the guard against
$r>r_{\rm sharp}(N)$ and the audit hook remain.

### 2. Separated refinements and the reference object
*Claim / use.* temporal order is measured against the same-grid semidiscrete
oracle $\rho_h(t)$, spatial order against the exact solution.  *AI
contribution:* implemented the sine-basis oracle and the refinement runs.
*Risk:* cancellation between spatial and temporal errors gives a spurious
minimum against the exact solution (the measured $1.4\times10^{-7}$ at $M=40$
is smaller than the $1.3\times10^{-5}$ spatial floor).  *Independent check:*
the contamination table (Table~\ref{tab:contam}) shows fitted slopes $0.23$
and $0.12$ against the exact solution, while the oracle fits give $1.0000$
and $2.0001$; pre-registered in P2.  *Decision:* all temporal fits use the
oracle; the cancellation is reported, not exploited.

### 3. Positivity thresholds and the Rannacher start-up
*Claim / use.* closed forms for the one-step cone limit (spike
$4-2\sqrt2$, interior $3/2$, incompatible step $4$, CN half step
$8-4\sqrt2$) and after two BE half steps ($1+\sqrt2$).  *AI contribution:*
drafted the half-line Green-function derivation and the bisections.
*Risk:* the hand derivation silently used the full-line Green function (no
Dirichlet image), giving a wrong formula for the start-up case; the measured
threshold $2.414213562373095$ was initially unexplained.  *Independent
check:* dense step matrices and the production steppers agree with the
corrected closed form to round-off (Table~\ref{tab:closedcheck}); finite-grid
corrections decay with $N$ (Table~\ref{tab:positivity}).  *Decision:* corrected
the derivation, kept both uncertain predictions P10/P11 and recorded their
falsification; the amendment is dated in `docs/precomputation_record.md`.

### 4. Cost–accuracy construction and wall-clock
*Claim / use.* $N$ chosen by the spatial floor, $M$ by the temporal budget,
triangle inequality certifies the target.  *AI contribution:* drafted the
construction and the timing loop.  *Risk:* a non-monotone temporal error can
hide an earlier crossing; wall-clock ratios can be misread as algorithmic
superiority.  *Independent check:* all achieved combined errors are below
their targets (Table~\ref{tab:cost}); P9 explicitly predicted only the step
counts, and the wall-clock numbers are labelled "not predicted".
*Decision:* kept the conservative doubling + bisection search; report both.

## A3. The four challenge prompts (required)

1. *"Show me a run that would make your stability claim false."* →
   FTCS at $r=0.51$ with top-mode data: first growth at step 53,
   $\|U^{100}\|/\|U^0\|=1.313$ (Table~\ref{tab:cnbound}); the stability guard
   must be explicitly bypassed and labelled.
2. *"How do you know the Rannacher start-up is not just hiding the oscillation
   until later?"* → projection history through step 60: $|P^n|$ drops below
   $1.5\times10^{-7}$ at step 46 and stays below; the late-time $L^2$ errors
   of both schemes at $T=0.5$ are the same to four digits (Table~\ref{tab:clinic}).
3. *"Your pulse datum is discontinuous — what exactly is your reference?"
   * → series truncation measured against $K=8000$: at $K=20$ the error is
   $6.2\times10^{-3}$ at $\Delta t$, at $K=60$ it is $1.3\times10^{-10}$;
   $K=4000$ is converged (Table~\ref{tab:trunc}); the series is a reference
   for $t>0$ only.
4. *"If a line of your code were wrong, which audit would catch it?"* →
   four planted defects (sign, order, boundary closure, final time) in local
   copies; all four are flagged by distinct audit patterns while the clean
   code passes all seven audits (Table~\ref{tab:falsification}).

## A4. Independent verification and decisions (summary)

| claim | independent evidence | decision |
|---|---|---|
| modal factors | hand $N=1$ cases, dense step matrices | keep convention |
| temporal orders | oracle refits, contamination exposure | oracle only |
| positivity limits | dense matrices, corrected derivation, finite-grid decay | report falsified P10/P11 |
| cost table | achieved errors ≤ targets, step/wall separated | keep conservative search |
| audits | four local defects, clean code passes all | keep audit suite |

## A5. Intellectual ownership

The AI drafted code and LaTeX; the team owns the derivations, the choice of
evidence, the interpretation of the falsified predictions and every number
reproduced by `python code/run_all.py`.  Members sign the individual
contribution statements in Appendix~C of the report.  No AI use is permitted
in the viva.
