# Team O — Project 3 演讲稿（三人版 · 10:00 正式演示 + 3:00 Q&A）

**主线：Slide 1–13 = title + 12 页正文；总时长严格 10:00。**  
**Slide 14 为 3:00 Q&A 提示页；Slide 15–19 为 backup，不计入演示或 Q&A 的规定时长。**

> 中文内容是排练说明；正式发言和幻灯片均为英文。时间按约 130–140 英文词/分钟设计，并保留翻页与停顿。
> 本文件仅供团队排练。口试禁止使用 AI；成员是否准备好必须由本人实际演练证明，本文不作此声称。

## 分工与精确时间

| 主讲人 | 幻灯片 | 正式演示时间 | 合计 |
|---|---:|---:|---:|
| **Zihan Xu** | 1–5 | 0:00–3:30 | **3:30** |
| **Beixue Liang** | 6–9 | 3:30–7:00 | **3:30** |
| **Yumo Li** | 10–13 | 7:00–10:00 | **3:00** |
| **总计** | **1–13** | **0:00–10:00** | **10:00** |

| Slide | 时间区间 | 时长 | 主讲人 | 结论式主题 |
|---:|---:|---:|---|---|
| 1 | 0:00–0:25 | 0:25 | Zihan | Title |
| 2 | 0:25–1:00 | 0:35 | Zihan | Four falsifiable tests |
| 3 | 1:00–1:45 | 0:45 | Zihan | Smooth datum versus pulse |
| 4 | 1:45–2:40 | 0:55 | Zihan | FTCS, CN and Rannacher |
| 5 | 2:40–3:30 | 0:50 | Zihan | Reference hierarchy |
| 6 | 3:30–4:25 | 0:55 | Beixue | Separated refinement |
| 7 | 4:25–5:25 | 1:00 | Beixue | Stability tested to failure |
| 8 | 5:25–6:25 | 1:00 | Beixue | CN clinic and Rannacher suppression |
| 9 | 6:25–7:00 | 0:35 | Beixue | Suppression is not positivity |
| 10 | 7:00–7:55 | 0:55 | Yumo | Positivity thresholds |
| 11 | 7:55–9:00 | 1:05 | Yumo | Matched cost and achieved error |
| 12 | 9:00–9:30 | 0:30 | Yumo | Planted-defect audits |
| 13 | 9:30–10:00 | 0:30 | Yumo | Limitations, next experiment, conclusion |
| 14 | 10:00–13:00 | 3:00 | 按提问响应 | Q&A；不计入 10:00 演示 |

---

## 逐页正式讲稿

### Zihan Xu — Slide 1–5（0:00–3:30）

**【Slide 1 · Title · 0:00–0:25 · 0:25】**

Good afternoon. We are Team O: Zihan Xu, Beixue Liang and Yumo Li. We compare explicit FTCS with Crank–Nicolson for the heat equation, and with Crank–Nicolson started by two backward-Euler half steps. Our focus is not only stability, but whether a numerical result is faithful, accurate at a stated reference, and worth its measured cost.

**【Slide 2 · Four falsifiable tests · 0:25–1:00 · 0:35】**

We organise the talk around four claims, each with a test that can fail. Stability must excite the growing mode. Accuracy must separate space from time. Fidelity must measure sign alternation and negative values, not just norms. Cost must be compared at the same achieved target. Across our targets, CN needs twenty-one to six hundred eleven times fewer steps than FTCS. Rannacher suppresses the early top-mode peak by almost ninety-nine times, but neither CN stability nor its start-up guarantees positivity.

**【Slide 3 · Smooth datum versus pulse · 1:00–1:45 · 0:45】**

The problem is nondimensional heat flow on the unit interval with zero Dirichlet boundaries. The smooth sine datum has the exact exponentially decaying solution shown here, including the midpoint reference value. It is ideal for checking spatial accuracy. The second datum is a block between one quarter and one half. It is internally discontinuous but vanishes near both boundaries. For positive time, its reference is a sine series. That pulse excites the stiff modes, so it exposes what a smooth run can hide: a bounded numerical oscillation may still create an unphysical sign or shape.

**【Slide 4 · FTCS, CN and Rannacher · 1:45–2:40 · 0:55】**

We use N interior unknowns and a symmetric negative-semidefinite discrete Laplacian. FTCS has amplification factor one minus four r sine-squared, giving the uniform restriction r at most one half. The code uses the slightly larger sharp finite-grid threshold and rejects anything beyond it unless an instability experiment explicitly opts in. CN is the trapezoidal rule. Its amplification magnitude never exceeds one for this operator, but its highest modes approach minus one, so they alternate in sign. One sparse LU is reused. Rannacher replaces the first CN interval by two backward-Euler half steps with the same matrix. At r equals five, the top-mode factor is positive 0.008268 instead of negative 0.818141.

**【Slide 5 · Reference hierarchy · 2:40–3:30 · 0:50】**

Every error claim needs its own reference. Spatial order uses the exact sine solution. Temporal order uses the semidiscrete oracle: the exact solution of U prime equals L U on the same grid, obtained by decaying each grid eigenmode. This removes spatial error from the temporal fit. The pulse’s combined error uses its sine series for positive time, with truncation checked. Stability uses closed-form factors and norm histories. Positivity combines half-line asymptotic limits with finite-grid matrices; those closed forms are not exact identities on every grid. With that hierarchy fixed, Beixue will now show the refinement, stability and fidelity tests.

> **交接：** “With that hierarchy fixed, Beixue will now show the refinement, stability and fidelity tests.”

---

### Beixue Liang — Slide 6–9（3:30–7:00）

**【Slide 6 · Separated refinement · 3:30–4:25 · 0:55】**

Thank you, Zihan. Spatial refinement against the exact sine gives order 2.00002, and N equals 127 gives a spatial floor of 1.3057 times ten to the minus five. Freezing that grid and refining time against the oracle gives 1.00004 for FTCS and 2.00012 for CN. On the pulse, both variants fit order two over M equals 320 to 1280; coarse CN is pre-asymptotic. At CN M equals forty, the exact-PDE error is 1.39 times ten to the minus seven, but the oracle error is 1.32 times ten to the minus five: opposite errors cancel. Exact-PDE fits therefore give false slopes 0.23 and 0.12.

**【Slide 7 · Stability tested to failure · 4:25–5:25 · 1:00】**

At r equals 0.51, the top mode has amplification minus 1.039497 and grows from the first step, reaching 2.32 times ten cubed after two hundred steps. The smooth sine remains at 0.904, so it cannot test the high-mode limit. Bisection brackets the N equals 99 threshold at 0.500123390351. CN norm ratios remain below one at r equals 0.5, five and fifty. But at r equals fifty the norm exceeds the stronger exponential comparison by 1.529, so we claim only non-increase. Finally, step fifty-three belongs only to the unstable FTCS pulse’s aggregate norm history, not to the top-mode probe.

**【Slide 8 · CN clinic and Rannacher suppression · 5:25–6:25 · 1:00】**

On the pulse at N equals 99 and r equals five, plain CN multiplies the signed top mode by minus 0.818141 each step. Rannacher’s first-interval factor is positive 0.008268. Peak projection falls from 0.124358 to 0.00125677, a 98.95-fold reduction. This is suppression, not elimination: the residual stays below 1.52 times ten to the minus seven from step forty-six through sixty. The refinement panels separate fixed-r spatial order from fixed-h temporal order. All pulse tables use r equals delta t over h squared, and accuracy runs use delta t equals T over M exactly; the nominal r equals three run ends at T equals 0.5.

**【Slide 9 · Suppression is not positivity · 6:25–7:00 · 0:35】**

Rannacher leaves the dominant late spatial error unchanged, and it does not guarantee positivity. At r equals five hundred on N equals 99, the first-step minimum is positive 4.084 times ten to the minus three, but the twenty-step minimum is negative 6.207 times ten to the minus five; the measured threshold is r approximately 413.303. A positive first step is not enough. Yumo will now quantify datum dependence and matched cost.

> **交接：** “Yumo will now quantify that datum dependence and the matched cost.”

---

### Yumo Li — Slide 10–13（7:00–10:00）

**【Slide 10 · Positivity thresholds · 7:00–7:55 · 0:55】**

Thank you, Beixue. On the half-line, the Green function gives asymptotic one-step limits: 4 minus 2 root 2 for a boundary spike, three halves for an interior spike, four for the incompatible step, and 1 plus root 2 after two backward-Euler half steps followed by CN. Finite-grid matrices are checked separately; these formulas are not exact finite-grid identities. The pulse behaves very differently. On N equals 99, plain CN first goes negative at r about 152.456 in one step, or 40.049 within twenty steps. Rannacher’s twenty-step threshold is about 413.303. Our uncertain predictions P10 and P11 were both falsified: the pulse is not the worst-case boundary spike, and the corrected start-up limit is 1 plus root 2, not three halves.

**【Slide 11 · Matched cost and achieved error · 7:55–9:00 · 1:05】**

Both panels plot achieved mesh-scaled L2 error against cost. We choose N from the spatial budget and M from the temporal budget, then measure combined error; no globally minimal M is claimed. At smooth target ten to the minus six, FTCS needs 117,965 steps and 0.645 seconds; CN needs 206 steps and 0.0042 seconds on the same N equals 767. At pulse target ten to the minus five, FTCS needs 2,359,296 steps and 16.367 seconds; CN needs 3,859 steps and 0.193 seconds; Rannacher needs fifty steps and 0.0024 seconds, with both implicit runs on N equals 2047. The FTCS-to-Rannacher ratios are 47,186 in steps and 6,880 in solve-only time. These are local measurements, not asymptotic laws. Timings are medians of five solve-only runs, excluding setup, LU, references, error evaluation, I/O and plotting.

**【Slide 12 · Planted-defect audits · 9:00–9:30 · 0:30】**

Finally, the audits themselves must be falsifiable. Clean code passes seven checks; four planted defects produce distinct flag patterns. D3 changes both CN operators consistently and triggers six flags. D4 ends at 0.099 instead of 0.1, giving CN reference error 3.7 times ten to the minus three. Its FTCS guard rejection is recorded as a rejection, not a numerical error.

**【Slide 13 · Limitations, next experiment, conclusion · 9:30–10:00 · 0:30】**

Our scope is one-dimensional heat flow, two data, local timings, and half-line one-step positivity. Next, compare a dense grid ladder with finite-domain image-series predictions; persistent disagreement would falsify our interpretation. Match every claim to its reference, diagnostic and failure mode, and compare schemes at matched accuracy and fidelity. Thank you. We are happy to take questions.

**主线结束：10:00。停在此处；Q&A 使用 Slide 14，不主动播放 Slide 15–19，除非被追问。**

---

## Slide 14 · 3:00 Q&A 建议路线（10:00–13:00）

> 实际问答由听众问题决定；以下四个答案用于时间演练，每题目标 0:45。 extended bank 见 `Q&A_prep.md`。

### Q&A 1 · 10:00–10:45 · Why use the semidiscrete oracle?

The oracle is the exact solution of the semi-discrete equations on the same grid. When we compare a time-stepping result with it, the discrete spatial operator is identical on both sides, so the remaining difference is temporal. That is why the measured orders are one for FTCS and two for CN. Comparing those runs directly with the continuous PDE solution mixes space and time; in our CN example, cancellation makes the exact-PDE error about ninety-five times smaller than the actual temporal error.

### Q&A 2 · 10:45–11:30 · How can stable CN oscillate?

For our symmetric negative-semidefinite heat operator, every CN amplification factor has magnitude at most one, so the discrete L2 norm cannot increase. But at large r the high-mode factor is negative and close to minus one. The mode therefore alternates sign while remaining bounded. That is not numerical instability, but it is a fidelity failure if it creates negative temperature or an unacceptable profile. Rannacher damps the initial high-mode content; it does not change this CN amplification factor on later steps.

### Q&A 3 · 11:30–12:15 · Does Rannacher guarantee positivity?

No. The two backward-Euler half steps are positivity preserving, but the following CN step need not be. On the pulse with N equals 99 and r equals 500, the first-step minimum is positive 4.084 times ten to the minus three, yet the minimum over twenty steps is negative 6.207 times ten to the minus five. The measured twenty-step threshold is r approximately 413.303 on that grid. We therefore report the datum, grid and time window instead of claiming universal positivity.

### Q&A 4 · 12:15–13:00 · What is the main limitation and next decisive experiment?

The key limitation is that our closed positivity thresholds are half-line asymptotic and mostly one-step results, whereas pulse thresholds depend on the finite grid and the observation window. Next we would compute a dense ladder of grids and compare both pulse and interior-spike thresholds with finite-domain image-series predictions. A quantified correction that tracks the measurements would explain the grid dependence; persistent disagreement would falsify our half-line interpretation. We would address that before extending to variable coefficients or nonlinear sources.

---

## 排练与录制检查（中文说明）

1. 用同一版 PDF 核对：Slide 1–13 为正式演示，Slide 14 为 Q&A，Slide 15–19 仅在追问时使用。
2. 三人分别按 3:30、3:30、3:00 排练；交接句包含在各自主讲时间内，不额外加时。
3. 正式演示结束于 Slide 13 的 “Thank you”；不要为展示 backup 而突破 10:00。
4. Slide 11 的时间数字必须读作 **median of five solve-only runs**，不得说成 best of five，也不得把 setup/LU 算入。
5. Slide 7 的 “from the first step” 只指 top mode；“step 53” 只指 pulse norm history。
6. Slide 9–10 不得把 Rannacher 说成始终保正，也不得把 half-line closed forms 说成有限网格精确恒等式。
7. 贡献声明与口试熟练度均需成员本人核实；本讲稿不代表任何成员已经完成签署或口试准备。
