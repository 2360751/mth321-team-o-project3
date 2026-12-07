# Individual Contribution Statement — Project 3

**Name:** Zihan Xu  
**Student ID:** 2360751  
**Team:** O

> **Draft for Zihan Xu to verify, modify and sign.** This document was prepared from the repository and the recorded role plan. It is not evidence that Zihan personally performed every action below. Replace every inaccurate first-person statement, add genuine personal file/issue/commit/experiment/review evidence, and sign only after independently checking the claims. Repository artifacts identify what exists; they do not by themselves establish individual authorship.

## Owned contributions

### Model and analysis

**Draft contribution and personal decision.** I chose the constant-coefficient heat IBVP with a smooth sine datum and a discontinuous pulse datum. I fixed the convention \(L=T/h^2\), symmetric negative semidefinite, so that \(U'=LU\), and used the Dirichlet sine eigenbasis to derive the FTCS and CN amplification factors. For positivity, I decided to treat the Green-function formulas as **half-line asymptotic limits**, not exact identities on every finite grid, and to retain the falsified P10/P11 predictions rather than rewrite them.

**Repository evidence for my verification.** `report/main.tex`, Sections 2 and 5; `code/heat.py` (`theta_all`, `mu_all`, `G_ftcs`, `G_cn`); `experiments/exp05_positivity.py`; `docs/precomputation_record.md`, P10/P11 and their dated amendments; `figures/results.json`, `exp01_modal_audit` and `exp05_positivity`.

### Implementation

**Draft contribution and personal decision.** I decided that all schemes should use \(N\) interior unknowns with homogeneous Dirichlet values supplied only by the stencil, and that accuracy runs should use \(\Delta t=T/M\), with no shortened final step. I also decided that the Rannacher variant should cover the first interval with two backward-Euler half steps and then continue with CN, reusing the same sparse LU factorisation.

**Repository evidence for my verification.** `code/heat.py` (`stencil`, `CrankNicolson`, `CNRannacher`, `solve_to_T`); `experiments/exp04_clinic.py`, especially the separate early-step and exact-final-time runs; `tests/test_smoke.py`, the hand-checkable \(N=1\) start-up case. I must distinguish my own implementation or review work from code drafted by AI or committed by another person.

### Verification

**Draft contribution and personal decision.** I decided to check the analysis against hand-computable one-node factors, measured modal factors, dense one-step matrices and production steppers. In particular, I decided that dense matrices and steppers must be compared on the **same \(N=49\) grid**, while the half-line formula is a separate asymptotic comparison.

**Repository evidence for my verification.** `tests/test_smoke.py`; `experiments/exp01_modal_audit.py`; `experiments/exp05_positivity.py`, part (c); `tests/test_consistency.py`, “positivity scope”; `figures/results.json`, where `worst_rel_err` is \(1.96\times10^{-14}\), `max_dense_stepper_abs_diff` is \(1.11\times10^{-16}\), and `max_halfline_dense_abs_diff` is \(2.06\times10^{-4}\).

### Communication/review

**Draft contribution and personal decision.** I decided that the report and review notes should preserve the failed predictions, distinguish bounded CN sign alternation from instability, and state the finite-grid and data-dependent limitations of the positivity thresholds. I also decided that this ICS must remain a draft until I can defend its contents without AI.

**Repository evidence for my verification.** `report/main.tex`, Sections 5 and 7 and Appendix D; `docs/ai_log.md`, audits 1 and 3 and the correction register; `docs/precomputation_record.md`; `docs/role_handover.md`. I should add the specific review I personally performed, with a date and any resulting change, before signing.

## Claim I can defend

**Draft numerical claim.** For a boundary spike \(e_1\), two backward-Euler half steps followed by one CN step have the half-line positivity threshold \(r=1+\sqrt2\approx2.414213562\), not \(3/2\).

**Assumptions.** The operator is the one-dimensional Dirichlet second-difference operator with the sign convention above; the threshold concerns the first node after the specified start-up and one subsequent CN step; the closed form is a half-line limit. Finite-grid values are measured separately and other initial data can have different thresholds.

**Evidence that could falsify it.** A corrected hand derivation with a different zero, a dense finite-grid bisection inconsistent with the asymptotic limit as the grid is refined, or a production-stepper result on the same grid that disagrees with the dense matrix beyond round-off would falsify the implementation or the claimed scope. Earlier evidence did falsify the prediction \(3/2\), and the first full-line Green-function derivation failed the finite-grid check.

**Observed evidence and conclusion.** `experiments/exp05_positivity.py` and `figures/results.json` report the finite \(N=49\) bisection \(2.414214\), the corrected formula \(w_j=w_1j\rho^{j-1}\), and same-grid dense/stepper agreement to \(1.11\times10^{-16}\). I therefore accept \(1+\sqrt2\) as the half-line limit and P11 as falsified, but I do **not** claim a universal pulse threshold or round-off equality between every half-line and finite-grid value.

## AI claim audit

**Draft first-person audit; retain only if it describes my actual use and checking.**

- **What AI suggested:** AI drafted a Green-function derivation for the Rannacher positivity threshold and associated numerical checks, initially using a full-line tail without the required Dirichlet image.
- **Plausible failure:** A plausible closed form could omit the boundary image and predict the wrong threshold while still looking consistent with a limited set of values.
- **Independent check:** I checked the derivation against the measured threshold, dense one-step matrices and production steppers on the same \(N=49\) grid, and compared finite grids with the half-line limit separately. Evidence: `experiments/exp05_positivity.py`, `report/tables/tab14_closedcheck.tex`, `tests/test_consistency.py`, and the dated amendment in `docs/precomputation_record.md`.
- **Decision:** **Modified, not accepted as drafted.** I retained the corrected \(w_j=w_1j\rho^{j-1}\) tail and \(1+\sqrt2\) limit, marked P11 falsified, and narrowed the closed-form claim to its asymptotic scope. The remaining limitation is that no general finite-grid positivity formula or long-time positivity result has been proved for arbitrary data.

## Team process and declaration

**Teammate contributions to verify with them.** Beixue Liang's useful contribution is the reference hierarchy and falsification design represented by `experiments/exp02_separated_refinement.py`, `experiments/exp03_stability.py` and `experiments/exp07_falsification.py`. Yumo Li's useful contribution is the reproducible solver/driver structure represented by `code/heat.py`, `code/run_all.py` and `tests/test_consistency.py`. These artifact links are review leads, not assertions about either teammate's unverified personal authorship.

**Role rotation to confirm.** The recorded plan rotates me from Project 2 project management + algorithms to Project 3 Model & Analysis Lead. I must confirm that this rotation actually occurred; the plan alone does not verify my contribution.

**Limitation I raised for discussion.** The pulse positivity threshold depends on the grid and datum, and the measured three-grid values do not provide a grid-asymptotic formula. The work also does not prove positivity over arbitrary times for arbitrary nonnegative data.

**Declaration to make only after verification and any necessary revision:** I can explain the submitted work and have accurately represented my contribution and AI use.

**Signature:** ____________________________________  
**Date:** ____________________________________
