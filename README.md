# Team O — MTH321 Project 3: numerical solution of a 1-D heat IBVP

**Members:** Zihan Xu (2360751) · Beixue Liang (2359957) · Yumo Li (2253567)

**Public repository:** https://github.com/2360751/mth321-team-o-project3

## The problem

$$
u_t = u_{xx}\quad(0<x<1,\; t>0),\qquad u(0,t)=u(1,t)=0,\qquad u(x,0)=u_0(x).
$$

We compare **forward-time centred-space (FTCS)** with **Crank–Nicolson (CN)**,
plus a documented modification of CN: two backward-Euler half steps covering
the first time interval (Rannacher start-up). Two data are used: the compatible
smooth datum $u_0=\sin(\pi x)$, with exact solution
$e^{-\pi^2t}\sin\pi x$, and the internally discontinuous stress datum
$u_0=\mathbf 1_{[1/4,\,1/2]}$, with a sine-series reference for $t>0$.

The investigation covers smooth and stress runs, separated spatial/temporal
refinement, directly tested stability bounds, a PDE-specific positivity
diagnostic, matched-target cost–accuracy and a falsification suite for the
audits themselves. See `report/main.pdf` for the complete report and
`docs/precomputation_record.md` for predictions recorded before the runs.

## One-command reproduction

```bash
python -m pip install -r requirements.txt
python code/run_all.py                        # or: python run_all.py
```

The driver:

1. runs the hand-computable smoke checks;
2. removes the previous generated JSON and seven final PNGs so stale evidence
   cannot silently be reused;
3. runs all seven experiments in order and stops immediately on failure;
4. regenerates every LaTeX table from `figures/results.json`;
5. runs `tests/test_consistency.py`, including independent final-time and
   ratio-direction checks.

Runtime is several minutes on the development machine and is dominated by the
2.36-million-step FTCS cost case and its repeated solve-only timings. Dense
positivity bisections may emit expected runtime warnings; a non-zero exit status
always means reproduction failed.

The machine-readable metadata in `figures/results.json` records the numerical
source commit, whether source/evidence inputs were dirty (generated figures,
tables and PDFs are excluded), UTC time, Python/NumPy/SciPy versions, platform,
processor and reproduction command. Wall-clock results are machine-dependent;
deterministic modal, order, threshold and error results are the primary evidence.
The delivered numerical evidence was generated from source commit `172a656`
with `git_source_dirty=false`; the full hash is stored in the JSON. Subsequent
artifact commits update prose, PDFs and the archive without changing the numerical
algorithms. A fresh run records its own commit and wall-clock measurements.

## Build the PDF deliverables

A LaTeX distribution with Beamer and `algorithmicx` is required. The report uses
an inline `thebibliography`; **BibTeX is not needed**.

```bash
python code/build_deliverables.py
```

This verified build command compiles each PDF twice, refreshes the three files
in `deliverables/`, creates a deterministic ZIP containing the complete
reproduction source and current evidence, and checks every PDF copy and ZIP
member byte-for-byte. The equivalent manual compilation commands are:

```bash
cd report
pdflatex main.tex
pdflatex main.tex

cd ../slides
pdflatex Team_O.tex
pdflatex Team_O.tex
```

The slide deck has **19 frames**: frames 1–13 are the exactly timed 10-minute
main talk, frame 14 supports the 3-minute Q&A, and frames 15–19 are backup.
The three-speaker script in `video/presentation_script_3speakers.md` uses the
same frame numbers and timing.

## Repository layout

| path | contents |
|---|---|
| `code/heat.py` | team schemes, grid, exact solutions, semidiscrete oracle, norms, step matrices |
| `code/run_all.py` | fail-fast one-command reproduction driver |
| `code/build_deliverables.py` | verified PDF compilation and deterministic source/evidence packaging |
| `experiments/exp01…exp07` | numbered experiments and seven final figures |
| `experiments/common.py` | fitting with slope standard errors, strict JSON, metadata, registry, plotting |
| `experiments/make_tables.py` | all LaTeX tables generated from the current results |
| `tests/test_smoke.py` | measured hand-computable checks and `figures/smoke_results.json` |
| `tests/test_consistency.py` | cross-file protocol, table and narrative regressions |
| `figures/` | seven PNGs, strict `results.json`, actual smoke-test output |
| `report/` | report source, generated tables and compiled 30-page PDF |
| `slides/` | 16:9 Beamer source and compiled PDF |
| `docs/` | pre-computation record, AI log, role handover, problem sheet, three ICS drafts |
| `video/` | three-speaker 10-minute presentation script |
| `Q&A_prep.md`, `VIVA_slide_by_slide.md` | assessment preparation |
| `deliverables/` | submission copies: report PDF, slides PDF and code ZIP |

## Grid and sign conventions

* $N$ interior nodes $x_j=jh$, $j=1,\dots,N$, $h=1/(N+1)$; Dirichlet nodes are
  not unknowns.
* $(LU)_j=(U_{j-1}-2U_j+U_{j+1})/h^2$ with $U_0=U_{N+1}=0$; $L$ is symmetric
  negative semidefinite and $U'=LU$.
* Exact grid modes are $v_k(j)=\sin(k\pi j/(N+1))$ with
  $\lambda_k=-\mu_k$, $\mu_k=4\sin^2(\theta_k/2)/h^2$ and
  $\theta_k=k\pi/(N+1)$.
* Final time is exact: $\Delta t=T/M$ and $M$ full steps, with no shortened
  last step. Early fixed-$r$ positivity sweeps are separate protocols and may
  run beyond the final-time accuracy horizon; the two are never conflated.
* The FTCS guard rejects $r>r_{\rm sharp}(N)$ unless `bypass_guard=True` is
  explicitly supplied for a labelled instability experiment.

## Numerical libraries

| operation | call | iterative tolerance? |
|---|---|---|
| sparse LU of $I-\tfrac{\Delta t}{2}L$ | `scipy.sparse.linalg.splu` | no (direct) |
| sparse matrix construction/arithmetic | `scipy.sparse.diags` | no |
| Fourier sine synthesis (oracle) | NumPy matrix products | no |
| eigen/check and dense positivity matrices | `numpy.linalg.solve/inv/eigvalsh` | no (direct) |
| least-squares order fits | `numpy.polyfit` | no |
| plotting | Matplotlib | no numerical role |

The time-stepping schemes, boundary enforcement, Rannacher start-up and
final-time handling are implemented in `code/heat.py`.

## Evidence, timing and provenance

* `figures/results.json` is the machine-readable source for every generated
  table and the experiment registry. Important hand-written narrative values
  are additionally checked by `tests/test_consistency.py`; this is not a claim
  that prose can never contain an unchecked error.
* Log–log order fits report both slope and standard error. Positivity closed
  forms are labelled **half-line asymptotic limits**; dense matrices and
  production steppers are compared on the same finite grid.
* The primary wall-clock is the **median of five solve-only runs**. Grid/matrix
  setup, LU factorisation, reference/oracle construction, error evaluation,
  plotting and I/O are excluded. Setup is measured separately, and best/all
  repeats remain in the JSON. Cost plots use $x={}$cost and $y={}$achieved error.
* The matched-cost search returns the first acceptable point from the declared
  doubling/bisection protocol. It is not presented as a proof of globally
  minimal $M$.
* `experiments/exp07_falsification.py` plants four defects only in local copies.
  Clean code passes all seven audits; every planted defect has a distinct flag
  pattern. A rejected run is recorded as a rejection, not a fabricated error.
* Predictions P10 and P11 were falsified and remain visible in
  `docs/precomputation_record.md` and the generated outcome table.

## AI transparency and individual confirmation

`docs/ai_log.md` and Appendix B record substantial AI assistance, reasonable
failure modes, independent checks, limitations and corrections found during
post-generation audit. The three files `docs/ics_*.md` and Appendix C are
**drafts for individual verification**, not signatures or proof of personal
contribution. Each member must correct inaccuracies, inspect the evidence and
sign/date only their own statement.

The existing git history was authored under Zihan Xu's identity. It must not be
rewritten or supplemented with fabricated authors to imply work that did not
happen. Role rotation and actual contributions require confirmation by all
three members. The peer-review fields, CORE upload, peer assessment and the
no-AI viva also remain human responsibilities.
