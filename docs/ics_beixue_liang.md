# Individual Contribution Statement — Project 3

**Name:** Beixue Liang  
**Student ID:** 2359957  
**Team:** O

> **Draft for Beixue Liang to verify, modify and sign.** This document was prepared from the repository and the recorded role plan. It is not evidence that Beixue personally performed every action below. Replace every inaccurate first-person statement, add genuine personal file/issue/commit/experiment/review evidence, and sign only after independently checking the claims. Repository artifacts identify what exists; they do not by themselves establish individual authorship.

## Owned contributions

### Model and analysis

**Draft contribution and personal decision.** I decided which mathematical object could support each accuracy and stability claim: the exact sine solution for spatial error, the same-grid semidiscrete oracle for temporal error, and the truncated sine series for combined pulse error at \(t>0\). I also decided to use modal amplification for FTCS/CN stability and to test CN's discrete \(L^2\) non-increase directly rather than infer it from a smooth profile.

**Repository evidence for my verification.** `report/main.tex`, Sections 2–4; `code/heat.py` (`oracle`, `exact_sine`, `exact_pulse`, `G_ftcs`, `G_cn`); `experiments/exp02_separated_refinement.py`; `experiments/exp03_stability.py`; `docs/precomputation_record.md`, P1–P6.

### Implementation

**Draft contribution and personal decision.** I decided that refinement drivers should hold \(N\) fixed for temporal studies and avoid diagonal \(h\)-\(\Delta t\) refinement, and that each pulse temporal table should print the stored \(r=\Delta t/h^2\) belonging to its own \(M\). I also decided that early undershoot diagnostics and exact-final-time accuracy runs should be separate, so a nominal \(r\) cannot silently change the reported final time.

**Repository evidence for my verification.** `experiments/exp02_separated_refinement.py` (`study` and the pulse \(M\) ladder); `experiments/make_tables.py`, pulse-table generation from `record['r']`; `experiments/exp04_clinic.py`, part (e); `tests/test_consistency.py`, pulse-table and exact-final-time regressions. I must identify which of these changes I personally implemented or reviewed before signing.

### Verification

**Draft contribution and personal decision.** I designed or reviewed falsifiable checks rather than confirmation-only plots: high-mode FTCS growth outside its stability limit, CN norm histories at \(r=0.5,5,50\), separated refinements against the oracle, positivity bisections, and four planted defects in local copies. I decided to report the pure top-mode's growth from its first step separately from the pulse norm history's first increase at step 53.

**Repository evidence for my verification.** `experiments/exp01_modal_audit.py` through `experiments/exp07_falsification.py`; `figures/results.json`, `exp03_stability.failing_run_FTCS_r051`; `tests/test_smoke.py`; `tests/test_consistency.py`; `docs/ai_log.md`, challenge prompts and correction register.

### Communication/review

**Draft contribution and personal decision.** I decided that the experiment register should state what changed, what remained fixed, the grid, final time, reference and norm for every experiment, and that failed predictions and contaminated fits should remain visible. I also decided that captions and review answers must not turn a finite-grid measurement into an unconditional or global claim.

**Repository evidence for my verification.** `experiments/common.py` (`registry`); `figures/results.json`, `experiments`; `report/main.tex`, Appendix A and Sections 3–7; `docs/ai_log.md`; `docs/precomputation_record.md`. Before signing, I should add the specific review or slide/Q&A work I personally performed and its dated evidence.

## Claim I can defend

**Draft numerical claim.** On the smooth sine datum at \(N=127\) and \(T=0.1\), temporal refinement against the same-grid semidiscrete oracle gives fitted mesh-scaled \(L^2\) orders \(1.000041\) for FTCS and \(2.000122\) for CN, consistent with first and second order respectively.

**Assumptions.** The grid is fixed at \(N=127\), \(\Delta t=T/M\), the FTCS runs remain inside their stability restriction, the same-grid oracle removes spatial-error contamination, and the reported fits use the recorded \(M\) ladders in `experiments/exp02_separated_refinement.py`. The pulse claim is separate and uses only its resolved interval \(320\le M\le1280\).

**Evidence that could falsify it.** Independent regeneration producing slopes outside the preregistered \(1.00\pm0.01\) and \(2.00\pm0.01\) tolerances, a mismatch between the table's \(r\) and \(\Delta t/h^2\), or a fit against the continuous PDE solution being used as a substitute temporal reference would invalidate the claim. A small error against the exact PDE solution caused by spatial/temporal cancellation is not supporting evidence.

**Observed evidence and conclusion.** `figures/results.json`, `exp02_separated`, records the slopes above, while the contamination fits against the exact solution are only \(0.23\) and \(0.12\). `tests/test_consistency.py` checks every pulse table's \(r\) against its stored record. I therefore accept the oracle-based temporal-order claim within the tested range, not a blanket claim for unresolved coarse pulse steps or combined space-time error.

## AI claim audit

**Draft first-person audit; retain only if it describes my actual use and checking.**

- **What AI suggested:** AI drafted the sine-basis oracle and refinement loops and suggested comparing computed solutions with the exact PDE solution as well as the semidiscrete oracle.
- **Plausible failure:** Spatial and temporal errors of opposite signs can cancel, producing a deceptively small error or a meaningless fitted order; a generated table can also display an \(r\) inconsistent with its actual \(M\).
- **Independent check:** I compared both references, inspected the spatial floor and contamination fits, regenerated the separated refinements, and checked every printed pulse \(r\) against `record['r']=(T/M)/h^2`. Evidence: `experiments/exp02_separated_refinement.py`, `experiments/make_tables.py`, `figures/results.json` (`contamination`), and `tests/test_consistency.py`.
- **Decision:** **Modified.** I retained the exact solution for spatial/combined error but rejected it as the reference for temporal order; all temporal claims use the same-grid oracle. I also replaced the erroneous pulse-table formula \(M(0.1)/127^2\) with the stored \(r\). The remaining limitation is that fitted orders are local to the tested refinement range, and coarse pulse runs are pre-asymptotic.

## Team process and declaration

**Teammate contributions to verify with them.** Zihan Xu's useful contribution is the modal/positivity analysis and the correction of the half-line Green-function derivation represented by `report/main.tex`, Section 5, `experiments/exp05_positivity.py`, and `docs/precomputation_record.md`. Yumo Li's useful contribution is the reproducible implementation and cross-file regression structure represented by `code/run_all.py`, `experiments/common.py` and `tests/test_consistency.py`. These artifact links are review leads, not assertions about either teammate's unverified personal authorship.

**Role rotation to confirm.** The recorded plan rotates me from Project 2 theory + testing to Project 3 Verification Lead + Evidence & Communication Lead. I must confirm that this rotation actually occurred; the plan alone does not verify my contribution.

**Limitation I raised for discussion.** The residual Rannacher top-mode projection is observed through step 60 and crosses a declared tolerance at step 46, but no asymptotic decay rate is proved; a finite observation window cannot establish that an oscillation is eliminated for all later times.

**Declaration to make only after verification and any necessary revision:** I can explain the submitted work and have accurately represented my contribution and AI use.

**Signature:** ____________________________________  
**Date:** ____________________________________
