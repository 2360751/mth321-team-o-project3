# Team O — MTH321 Project 3: numerical solution of a 1-D heat IBVP

**Members:** Zihan Xu (2360751) · Beixue Liang (2359957) · Yumo Li (2253567)

## The problem

$$
u_t = u_{xx}\quad(0<x<1,\; t>0),\qquad u(0,t)=u(1,t)=0,\qquad u(x,0)=u_0(x).
$$

We compare **forward-time centred-space (FTCS)** with **Crank–Nicolson (CN)**,
plus a documented modification of CN: a two-half-step backward-Euler start-up
(Rannacher).  Two data are used: the compatible smooth datum $u_0=\sin(\pi x)$
(exact solution $e^{-\pi^2 t}\sin\pi x$) and the discontinuous stress datum
$u_0=\mathbf 1_{[1/4,\,1/2]}$ (compatible with the zero Dirichlet data).

The investigation covers the eight-item minimum evidence chain, separated
spatial/temporal refinements, a directly-tested stability argument, a
PDE-specific positivity diagnostic, a cost–accuracy study and a falsification
suite for the audits.  See `report/main.tex` (once compiled: `report/main.pdf`)
for the full write-up, and `docs/precomputation_record.md` for predictions
written before the experiments.

## One-command reproduction

```bash
python -m pip install -r requirements.txt     # numpy, scipy, matplotlib
python code/run_all.py                        # or: python run_all.py
```

This runs the seven experiment scripts, regenerates every table in
`report/tables/` from `figures/results.json` and runs `tests/test_smoke.py`.
It takes about eight minutes on the development machine (the tightest
cost–accuracy target forces a 2.36-million-step FTCS run).  Runtime warnings
from the dense positivity bisections are expected and harmless.

**Compiling the report** (needs a LaTeX distribution with `algorithmic`):

```bash
cd report
pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex
# or: tectonic main.tex
```

**Slides:** `slides/Team_O.tex` (Beamer, 16:9) → `slides/Team_O.pdf` (build with `tectonic Team_O.tex`; no spaces in the file names, so the commands above copy and paste cleanly).

## Repository layout

| path | contents |
|---|---|
| `code/heat.py` | team-written schemes, grid, exact solutions, oracle, norms, step matrices |
| `code/run_all.py` | the one-command reproduction driver |
| `experiments/exp01…exp07` | numbered experiments; each writes its figure and its `results.json` block |
| `experiments/common.py` | fitting, result merging, experiment registry, plotting helpers |
| `experiments/make_tables.py` | **all** LaTeX tables, generated from `figures/results.json` |
| `tests/test_smoke.py` | hand-computable N=1, N=2 checks and pre-registered expectations |
| `figures/` | seven PNGs and the machine-readable `results.json` |
| `report/` | `main.tex`, generated `tables/*.tex`, compiled PDF |
| `slides/` | Beamer source and PDF |
| `docs/` | pre-computation record, role handover, ICS and audit source material |
| `video/` | three-speaker presentation script |
| `Q&A_prep.md`, `VIVA_slide_by_slide.md`, `SUBMISSION_CHECKLIST.md` | assessment preparation |

## Grid and sign conventions (one convention everywhere)

* $N$ interior nodes $x_j=jh$, $j=1,\dots,N$, $h=1/(N+1)$; the Dirichlet
  nodes are **not** unknowns, so a state vector has length $N$.
* $(LU)_j=(U_{j-1}-2U_j+U_{j+1})/h^2$ with $U_0=U_{N+1}=0$; $L$ is symmetric
  **negative** semidefinite and the PDE reads $U'=LU$.
* Exact grid modes: $v_k(j)=\sin(k\pi j/(N+1))$, $\lambda_k=-\mu_k$,
  $\mu_k=4\sin^2(\theta_k/2)/h^2$, $\theta_k=k\pi/(N+1)$.
* Final time: $\Delta t=T/M$ exactly — $M$ full steps, no shortened last step.

## Numerical libraries used (and nothing else)

| operation | call | settable tolerance? |
|---|---|---|
| sparse LU factorisation of $I-\tfrac{\Delta t}{2}L$ | `scipy.sparse.linalg.splu` | no (direct) |
| sparse matrix construction / arithmetic | `scipy.sparse.diags` | no |
| Fourier sine synthesis (oracle) | `numpy` matrix product | no |
| eigen-checks and dense positivity matrices | `numpy.linalg.solve/inv/eigvalsh` | no (dense direct) |
| least-squares order fits | `numpy.polyfit` | no |
| plotting | `matplotlib` | no numerical role |

Both time-stepping schemes, the boundary enforcement, the start-up and the
final-time handling are team-written in `code/heat.py`.  The FTCS stability
guard rejects $r>r_{\rm sharp}(N)$ unless `bypass_guard=True` is passed for a
labelled instability experiment.

## Evidence and provenance

* `figures/results.json` is the single source of numbers: every table in
  `report/tables/` is generated from it, and the experiment register in the
  appendix is generated from the same file.
* `docs/precomputation_record.md` fixes the predictions before the runs;
  Appendix D prints outcomes beside them, including the two predictions that
  were **falsified** (P10, P11).
* `experiments/exp07_falsification.py` plants four defects in local copies
  of the schemes (never in production code) and shows that the audit suite
  catches all four; the clean code passes every audit.
* Git history: `git log` records the development; the contribution statement
  in Appendix C is supported by that history and by the per-member role cards
  in `docs/role_handover.md`.

## AI transparency

The AI contribution, the four challenge prompts and the independent checks
are recorded in Appendix B of the report and in `docs/ai_log.md`.  The AI was
used for code drafting, derivation cross-checks and LaTeX preparation; every
number in the report was regenerated from the experiments, and the
hand-checkable cases in `tests/test_smoke.py` were used to catch sign,
scaling, indexing and boundary errors.
