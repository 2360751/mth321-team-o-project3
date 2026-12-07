# Individual Contribution Statement — Project 3

**Name:** Yumo Li  
**Student ID:** 2253567  
**Team:** O

> **Draft for Yumo Li to verify, modify and sign.** This document was prepared from the repository and the recorded role plan. It is not evidence that Yumo personally performed every action below. Replace every inaccurate first-person statement, add genuine personal file/issue/commit/experiment/review evidence, and sign only after independently checking the claims. Repository artifacts identify what exists; they do not by themselves establish individual authorship.

## Owned contributions

### Model and analysis

**Draft contribution and personal decision.** I decided to keep one discrete convention throughout the software: \(N\) interior nodes, \(h=1/(N+1)\), \(L=T/h^2\) negative semidefinite, \(\Delta t=T/M\) for exact-final-time runs, and mesh-scaled discrete \(L^2\) and maximum norms over interior nodes. For cost, I decided to report both a machine-independent step count and a narrowly defined solve-only wall-clock measurement, without treating a ladder search as a global minimisation.

**Repository evidence for my verification.** `code/heat.py`, grid/scheme/norm conventions and `solve_to_T`; `experiments/exp06_cost_accuracy.py`, especially `LADDER`, `M_selection` and `timed_scope`; `report/main.tex`, Sections 2 and 6; `docs/precomputation_record.md`, fixed conventions and P9.

### Implementation

**Draft contribution and personal decision.** I implemented or reviewed the team-owned FTCS/CN/Rannacher steppers, one shared stencil for homogeneous Dirichlet boundaries, the guarded instability route, and the one-command driver that clears stale generated evidence before regenerating it. I decided that setup and LU factorisation should occur outside the timed `stepper.run` region and be measured separately.

**Repository evidence for my verification.** `code/heat.py`; `code/run_all.py`; `run_all.py`; `experiments/common.py`; `experiments/make_tables.py`; `experiments/exp06_cost_accuracy.py` (`measure_cost`). I must distinguish my personal implementation from AI-drafted code and from commits authored by another person before signing.

### Verification

**Draft contribution and personal decision.** I decided that smoke tests must include hand-computable \(N=1\) and \(N=2\) cases and that cross-file checks should independently recompute sensitive values rather than trust generated prose. I also decided that the D3 planted boundary defect must use the zero-gradient closure consistently in **both** CN operators, not only in the right-hand side.

**Repository evidence for my verification.** `tests/test_smoke.py`; `tests/test_consistency.py`; `figures/smoke_results.json`; `experiments/exp07_falsification.py` (`CNClosure` and A4); `code/run_all.py`, which runs smoke tests, all seven experiments, table generation and consistency checks. The current `figures/results.json` records a clean pass and all four planted defects caught.

### Communication/review

**Draft contribution and personal decision.** I decided that reproduction instructions and result metadata should expose dependencies, environment, commit identifier, timing scope and raw repeats, and that setup should not disappear from the record merely because it is excluded from solve-only timing. I also decided that role assignments and this ICS must not be presented as git-proven individual contributions when the existing history cannot support that conclusion.

**Repository evidence for my verification.** `README.md`, reproduction and library sections; `experiments/common.py` (`_metadata`); `figures/results.json`, `_meta` and `exp06_cost`; `docs/role_handover.md`; `docs/ai_log.md`, cost audit and correction register. I should add my own dated packaging/review action before signing.

## Claim I can defend

**Draft numerical claim.** At the declared smooth-datum target \(10^{-6}\), the recorded search selects \(N=767\) for both FTCS and CN, with \(M=117\,965\) for FTCS and \(M=206\) for CN, an FTCS/CN step ratio of \(572.6\). Their achieved mesh-scaled \(L^2\) errors at \(T=0.1\) are \(7.254\times10^{-7}\) and \(1.348\times10^{-7}\), respectively, so both meet the target. The same result file stores five-repeat **median solve-only** times on the recorded machine; I will quote those volatile timings from the final `report/tables/tab16_cost.tex`, not from an earlier run.

**Assumptions.** The reference is the exact sine solution; \(\Delta t=T/M\); FTCS uses its stability-pinned step count; CN uses the declared spatial ladder and temporal doubling+bisection construction. Timing wraps only `stepper.run`; grid/matrix setup, LU factorisation, reference/oracle construction, error evaluation, I/O and plotting are excluded, with setup stored separately. The selected \(M\) is the first acceptable point returned by that search, **not a proved global minimum**.

**Evidence that could falsify it.** Regeneration showing an achieved error above target, different stored \(N,M\) values under the declared construction, timing contamination inside `stepper.run`, or an FTCS/CN step ratio not equal to \(117965/206\) would falsify the corresponding numerical statement. Different wall-clock times on another machine would limit portability, not by itself falsify the step count.

**Observed evidence and conclusion.** `figures/results.json`, `exp06_cost`, stores achieved errors, `wall_median_s`, all five repeats and setup times; `report/tables/tab16_cost.tex` reports the same search point and ratio direction; `tests/test_consistency.py` checks target attainment, ratio direction and timing metadata. I accept the declared-search step-count comparison and report the timing only as a machine-dependent solve-only observation.

## AI claim audit

**Draft first-person audit; retain only if it describes my actual use and checking.**

- **What AI suggested:** AI drafted the cost–accuracy search and an earlier wall-clock loop based on a best-of-five measurement around a broader solve route, with the implicit setup/factorisation not cleanly separated from stepping.
- **Plausible failure:** A lucky minimum can understate typical cost, setup can be hidden or counted inconsistently, and a non-monotone error curve can make a searched \(M\) look globally optimal when it is not.
- **Independent check:** I inspected the timed region and stored outputs, checked that five `stepper.run` repeats produce `wall_median_s`, `wall_best_s` and `wall_all_s`, verified separate `setup_median_s`/`setup_all_s`, and recomputed achieved errors and FTCS/current-scheme ratios. Evidence: `experiments/exp06_cost_accuracy.py`, `figures/results.json`, `report/tables/tab16_cost.tex`, and `tests/test_consistency.py`.
- **Decision:** **Modified.** I retained the conservative declared search but rejected a global-minimum interpretation and changed the headline timing to the median of five solve-only repeats, with setup disclosed separately. Remaining limitations are single-machine Python overhead, excluded factorisation cost, and no proof that an earlier non-monotone crossing does not exist.

## Team process and declaration

**Teammate contributions to verify with them.** Zihan Xu's useful contribution is the sign/modal and positivity analysis represented by `code/heat.py`, `report/main.tex`, Section 5, and `experiments/exp05_positivity.py`. Beixue Liang's useful contribution is the separated-reference and falsification framework represented by `experiments/exp02_separated_refinement.py`, `experiments/exp03_stability.py` and `experiments/exp07_falsification.py`. These artifact links are review leads, not assertions about either teammate's unverified personal authorship.

**Role rotation to confirm.** The recorded plan rotates me from Project 2 visualisation + reporting to Project 3 Software & Reproducibility Lead + Project Manager. I must confirm that this rotation actually occurred; the plan alone does not verify my contribution.

**Limitation I raised for discussion.** Solve-only timing omits setup/factorisation and remains machine- and interpreter-dependent, so it is not total cost or an asymptotic complexity result. The tight pulse target also requires 2,359,296 FTCS steps, making full reproduction computationally expensive.

**Declaration to make only after verification and any necessary revision:** I can explain the submitted work and have accurately represented my contribution and AI use.

**Signature:** ____________________________________  
**Date:** ____________________________________
