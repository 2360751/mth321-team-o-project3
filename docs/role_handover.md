# Role handover — Team O, Project 3

Roles follow the rotation required by the role cards (Project 2 → Project 3).
Each member owns a set of decisions, not just tasks; the ownership is visible
in the report's contribution statement (Appendix C) and in the git history.
**This handover must be confirmed by the three members before submission** —
it is a draft agreed by the group, not a substitute for their sign-off.

| member | Project 2 role | Project 3 role (this handover) | owns |
|---|---|---|---|
| Zihan Xu (2360751) | project management + algorithms | **Model & analysis lead** | choice of $u_t=u_{xx}$, the two schemes and the Rannacher variant; all derivations in Section 5 (modal factors, cone limits, closed forms); sign conventions; final report integration |
| Beixue Liang (2359957) | theory + testing | **Verification lead + evidence & communication lead** | separated refinements, stability tests, positivity bisections, falsification suite; all references (oracle vs exact vs series); experiment register; slide narrative and Q&A preparation |
| Yumo Li (2253567) | visualisation + reporting | **Software & reproducibility lead + project manager** | `code/heat.py`, `code/run_all.py`, figures, `results.json`, generated tables, smoke tests, git history, deadline tracking, submission package |

## What each role had to decide

* **Model & analysis lead:** which problem is interesting enough to study
  (heat equation with a discontinuous datum rather than a second wave
  problem), which quantities are load-bearing (modal factors, energy norms,
  positivity thresholds), and how each closed form is derived and checked.
* **Verification lead:** which reference supports which claim — the exact
  solution for spatial error, the semidiscrete oracle for temporal error, the
  sine series for the discontinuous datum; how to test a claim so it can fail
  (growth runs, bisected thresholds, planted defects); which failed predictions
  are reported rather than quietly dropped (P10, P11).
* **Software & reproducibility lead:** one grid/sign/final-time convention in
  one module; one command to regenerate all results; direct linear solves with
  no hidden tolerance; git commits and the contribution statement; packaging.

## Evidence in the git history

The contribution statement in Appendix C names concrete artifacts (files and
tables) for each member.  The requirement is that the statement is supported
by git history: use `git log --author=...` and the file-level history of
`code/heat.py`, `experiments/exp0*.py`, `report/main.tex` and `slides/Team_O.tex`.
If the repository was developed in a single working session, **the group must
add its own commits with each member's identity before submitting** — the
current history is authored by Zihan Xu only, and the report says so honestly.
