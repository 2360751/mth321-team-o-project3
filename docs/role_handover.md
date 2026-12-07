# Role handover — Team O, Project 3

## Status and purpose

This file separates the **recorded role plan** from verified personal work.
The role assignments below are the handover plan carried forward from the
existing Project 2 → Project 3 record. They are not, by themselves, evidence
that a member performed a task, made a decision or reviewed a result. Each
member must confirm or correct the plan and provide genuine personal evidence
in `docs/ics_zihan_xu.md`, `docs/ics_beixue_liang.md` and
`docs/ics_yumo_li.md` before signing.

## Recorded rotation plan

| member | Project 2 role in the existing record | Project 3 planned role | Planned decision area | Repository artifacts available for review, not proof of personal authorship |
|---|---|---|---|---|
| Zihan Xu (2360751) | project management + algorithms | **Model & Analysis Lead** | heat IBVP and data; sign/modal conventions; Rannacher analysis; positivity scope; report integration | `report/main.tex` Sections 2 and 5; `code/heat.py`; `experiments/exp05_positivity.py`; `docs/precomputation_record.md` |
| Beixue Liang (2359957) | theory + testing | **Verification Lead + Evidence & Communication Lead** | reference hierarchy; separated refinements; stability/fidelity tests; planted defects; experiment register; presentation/Q&A review | `experiments/exp02_separated_refinement.py`; `experiments/exp03_stability.py`; `experiments/exp07_falsification.py`; `figures/results.json`; `docs/ai_log.md` |
| Yumo Li (2253567) | visualisation + reporting | **Software & Reproducibility Lead + Project Manager** | shared solver conventions; one-command regeneration; smoke/cross-file tests; timing scope; result metadata; packaging | `code/heat.py`; `code/run_all.py`; `experiments/common.py`; `experiments/exp06_cost_accuracy.py`; `tests/test_smoke.py`; `tests/test_consistency.py`; `README.md` |

The planned rotations are therefore:

- Zihan: project management + algorithms → model and analysis;
- Beixue: theory + testing → verification plus evidence/communication;
- Yumo: visualisation + reporting → software/reproducibility plus project
  management.

These rotations must be confirmed as actual practice by the named members.
A planned role is not a verified individual contribution.

## Decisions attached to the planned roles

### Model & Analysis Lead

- Keep one sign and grid convention: \(L=T/h^2\) is negative semidefinite and
  \(U'=LU\); homogeneous Dirichlet nodes are not unknowns.
- Use the exact Dirichlet sine modes for FTCS/CN amplification analysis and
  distinguish the uniform FTCS bound from the sharp finite-grid threshold.
- Treat the positivity Green functions as half-line asymptotic limits, retain
  the falsified P10/P11 predictions, and avoid a universal pulse threshold.

### Verification Lead + Evidence & Communication Lead

- Match the reference to the claim: exact sine for spatial/combined error,
  same-grid semidiscrete oracle for temporal error, and the \(K=4000\) pulse
  series for combined error at \(t>0\).
- Use tests capable of failure: top-mode growth, CN norm histories, separated
  refinements, positivity bisections and four local planted defects.
- Keep the pure top-mode first-step growth separate from the pulse norm
  history's first increase at step 53; retain contaminated fits and failed
  predictions as visible limitations.
- Ensure that review text states grid, final time, reference, norm, timing
  scope and remaining limitations rather than only reporting a favourable
  number.

### Software & Reproducibility Lead + Project Manager

- Keep the schemes, boundary treatment, Rannacher start-up and exact-final-time
  handling in one team-owned module; use direct sparse LU without an iterative
  tolerance.
- Regenerate evidence with `python code/run_all.py`, clearing stale generated
  outputs before the seven experiments and running smoke/cross-file checks.
- Report the median of five `stepper.run`-only timings, store setup separately,
  and do not describe the declared ladder/doubling/bisection result as a global
  minimum in \(M\).
- Preserve environment/commit metadata and truthful provenance in the final
  package.

## Repository and attribution facts at handover

- The numerical artifacts listed above exist, and `figures/results.json` is the
  machine-readable source used by the generated tables and experiment
  register. Their existence establishes team evidence, not individual
  authorship.
- A read-only `git log --all` inspection on **2026-12-07** found five commits,
  `71fc3bb` through `3574e16`, all authored by **Zihan Xu
  <zihan.xu23@student.xjtlu.edu.cn>**. The worktree also contained uncommitted
  changes; uncommitted edits cannot be attributed from `git log`.
- Accordingly, the repository history currently inspected does **not** verify
  Beixue Liang's or Yumo Li's individual contributions and does not by itself
  allocate particular uncommitted edits to any member. No claim of a richer
  submission history should be made.
- **Do not rewrite, backdate or manufacture commits under another member's
  identity.** Future commits should record only work actually performed by
  their author. Genuine reviews, issues, experiments and dated comments may be
  cited where they exist; otherwise the signed ICS must state the attribution
  limitation honestly.

## Required handover before submission

1. Each member reads their own ICS draft, removes any action they did not
   perform, adds traceable evidence for work they did perform, and confirms
   that they can explain the claim and AI audit without AI.
2. Each member confirms or corrects the recorded role rotation and the two
   teammate contributions named in their ICS. The statements remain unsigned
   drafts until then.
3. The team reproduces or reviews the final evidence using
   `python code/run_all.py`; any failure or stale generated artifact is
   resolved rather than hidden. Timing and search results retain their stated
   limitations.
4. A real peer checker completes the name, date, challenge and response fields
   in `docs/problem_definition_sheet.md`. Those fields are intentionally blank
   in this handover.
5. Final sign-off records any remaining attribution, verification and scope
   limitations rather than treating this role plan as a substitute for them.
