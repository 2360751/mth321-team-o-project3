# Team O — Project 3 演讲稿（三人版 · 演示录制用）

**总时长目标：18–19 分钟（上限 20 分钟）**
**分工（与报告 Appendix C 的 ICS 一致）：**

| 段落 | 主讲人 | 幻灯片 | 内容 | 时长 |
|---|---|---|---|---|
| 第一段 | **Zihan Xu** | 第 1–6 页 | 开场、问题与两组数据、两种格式、Rannacher 启动、参考体系 | ≈ 6:30 |
| 第二段 | **Beixue Liang** | 第 7–11 页 | 模态审计、分离加密、污染陷阱、稳定性、CN 失败诊所 | ≈ 6:30 |
| 第三段 | **Yumo Li** | 第 12–19 页 | 正性闭式解、两个被证伪的预测、成本、证伪审计、结论与 Q&A 提示 | ≈ 6:00 |

> 交接点：Slide 6→7、Slide 11→12、Slide 19 结束。
> 语速参考：英文约每分钟 130–140 词；每页讲稿按此配速写好。
> **注意：口试（viva）禁止使用 AI；演讲稿只用于录制/演练，不能带入口试现场。**

---

## 录前检查（10 分钟）

1. 建会，三人入会，改备注名（Zihan Xu / Beixue Liang / Yumo Li）。
2. 共享权限设为"所有成员可共享"；轮到谁讲谁共享 PDF 全屏放映，方向键翻页。
3. 主持人点录制（云录制更稳），开场后先等 2 秒再说话。
4. 只共享幻灯片窗口，不要共享桌面；手机静音。
5. 第 19 页说完 "Thank you. We are happy to take questions." 停 3 秒再停录制。
6. 导出 MP4 改名 **Team O.mp4**，与 `deliverables/Team O - Slides.pdf`、`deliverables/Team O - Final Report.pdf` 一起上传。

**超时删减顺序**（每段独立）：Slide 8 的脉冲预渐近细节（-40s）；Slide 16 成本细节（-40s）；Slide 3 物理背景（-30s）。

---

## 逐页讲稿

### ═══ 第一段：Zihan Xu（Slide 1–6，约 6:30）═══

**【Slide 1 · 开场 · 0:00–0:50】**
Good afternoon. We are Team O — Zihan Xu, Beixue Liang and Yumo Li — presenting Project 3 on numerical methods for the heat equation. Our question is deceptively simple: a rod cooling to zero at both ends, solved by an explicit or an implicit time stepper. The subtlety is that an implicit method can be stable in the energy norm and still produce a solution that is faithful to neither the sign nor the shape of the true solution. Today we show four things: the stability limit, the correct way to measure an order, the Crank–Nicolson oscillation, and a positivity analysis in which two of our own predictions turned out to be wrong.

**【Slide 2 · 路线图 · 0:50–1:50】**
Here is the roadmap. We compare forward-time centred space — FTCS — with Crank–Nicolson, plus a documented modification of CN called the Rannacher start-up. Each claim gets a test that can fail: the stability claim gets a growing run, the order claim gets the right reference, the oscillation claim gets a projection onto the highest grid mode, and the positivity claim gets a bisected threshold. The headline numbers: CN needs twenty-nine to six hundred times fewer steps than FTCS, but the reference and the datum must be chosen together.

**【Slide 3 · 问题与数据 · 1:50–3:00】**
The PDE is the heat equation on the unit interval with zero Dirichlet data. We use two initial data. The first is the smooth sine, which is an exact grid mode: the solution is e to the minus pi squared t times sine pi x, and the reference value at the midpoint and t equals 0.1 is 0.3727078389. The second is a block of heat — the indicator of the interval from one quarter to one half. It is discontinuous but compatible with the boundary data, because it vanishes next to both ends. For t positive its exact solution is a sine series. That second datum is where the methods separate: a numerical oscillation there would mean a negative temperature.

**【Slide 4 · 一种约定，两种格式 · 3:00–4:10】**
One convention everywhere: N interior nodes, spacing one over N plus one, and the Dirichlet nodes are never unknowns. The discrete Laplacian is negative semidefinite, and the equation reads U prime equals L U. FTCS advances with U plus r times the second difference. Its amplification factor shows the mesh limit r at most one half. Crank–Nicolson is the trapezoidal rule; its factor has magnitude at most one for any step size, but tends to minus one for the highest mode. Both schemes, the boundary enforcement and the final-time handling are our code; the only numerical library call is a sparse direct LU, reused every step.

**【Slide 5 · Rannacher 启动 · 4:10–5:10】**
The Rannacher modification replaces the first CN step with two backward Euler half steps covering the same interval. Crucially, both half steps use the same matrix as CN, so there is still one factorisation. On the highest mode at r equals five and N equals ninety-nine, the start-up multiplies by 0.008268, whereas one CN step multiplies by minus 0.818. The start-up changes the first interval, not the second-order rate. And the FTCS guard rejects an unsafe r unless a labelled instability experiment explicitly opts in.

**【Slide 6 · 参考体系 · 5:10–6:30】**
This is the methodological core. Spatial order is measured against an exact solution; temporal order against the semidiscrete oracle — the exact solution of the semi-discrete problem on the same grid, obtained by exponentiating each grid eigenvalue. The pulse datum uses the truncated sine series for the combined error, with the truncation measured. Stability uses closed-form amplification factors and a norm history. Positivity uses exact one-step matrices. A temporal fit without a stated reference is not a result. Beixue will now show the audits that put this hierarchy to work.

> **【交接 2 → Beixue】**："So much for the design. Beixue will show whether the schemes really do what the formulas say."

---

### ═══ 第二段：Beixue Liang（Slide 7–11，约 6:30）═══

**【Slide 7 · 模态审计 · 6:30–7:25】**
Thank you, Zihan. Before any convergence claim, we check the algebraic identity that everything rests on. On ninety-nine nodes we apply one step to a single Dirichlet mode and compare the result with the closed-form factor. The worst relative error is 2.2 times ten to the minus fourteen; leakage into other modes is four times ten to the minus twelve. The Rannacher first interval gives 0.008268 as predicted, and the following CN step gives minus 0.818141 — close to the limiting minus nine elevenths, but not equal on a finite grid. Hand checks on the one-node grid — factors 0.92 and twelve thirteenths — catch sign and scaling errors before any experiment runs.

**【Slide 8 · 分离加密 · 7:25–8:35】**
Now the orders. At fixed final time we refine space first: the oracle against the exact sine solution fits order 2.0000, with the error at N equals 127 defining the spatial floor of 1.3 times ten to the minus five. Then we freeze N and refine time. Against the oracle, FTCS fits 1.0000 and CN 2.0001. On the pulse datum, coarse steps are pre-asymptotic — the pairwise orders jump from 0.57 to 9.18 — and only from M equals 320, or M equals 40 with Rannacher, do all later pairwise orders sit within 0.1 of two. We report the resolved range, not a single misleading average.

**【Slide 9 · 污染陷阱 · 8:35–9:30】**
Why not just fit against the exact PDE solution? Here is the trap. At N equals 127, FTCS reaches 3.3 times ten to the minus six against the exact solution at M equals 13108, five times below its own spatial floor. CN reaches 1.4 times ten to the minus seven at M equals forty. Neither is accuracy: at those settings the temporal errors against the oracle are around ten to the minus five, and the spatial and temporal errors have opposite signs. Fitting against the exact solution returns slopes 0.23 and 0.12. We show the cancellation rather than exploiting it.

**【Slide 10 · FTCS 稳定性 · 9:30–10:35】**
A stability claim that cannot be contradicted is not a claim. At r equals 0.51 and with data that excite the highest mode, the amplitude after two hundred steps is 2.32 times ten to the cubed, exactly the predicted growth. The smooth sine datum at the same r stays bounded at 0.904 — a stable-looking run that does not disprove the restriction. Bisecting on growth across five grids gives the sharp finite-grid threshold to one times ten to the minus sixteen. At N equals ninety-nine, r equals 0.50010 decays and r equals 0.5002 grows; the threshold is 0.500123390351.

**【Slide 11 · CN 失败诊所 · 10:35–13:00】**
For CN we test the claimed bound directly. The consecutive norm ratio never exceeds one at r equals 0.5, 5 or 50; the same test on FTCS at r equals 0.51 first grows at step fifty-three. We also tested the stronger exponential decay bound: at r equals fifty it is exceeded by a factor of 1.53. We report that honestly and claim only non-increase.

On the block datum at r equals five, plain CN alternates: the signed projection on the highest mode multiplies by minus 0.818 each step. Two backward Euler half steps multiply it by 0.008268 over the first interval, reducing the peak oscillation from 0.124 to 0.00126 — a factor of almost ninety-nine. But this is a bounded oscillation, not an instability, and Rannacher does not change the late-time error: at T equals 0.5 the error against the series is 8.76 times ten to the minus five for both, while the temporal error against the oracle is only 2.4 times ten to the minus eight. At this step size, everything is spatial error. Yumo will now take the positivity question and the cost.

> **【交接 3 → Yumo】**："The remaining question is when a step keeps physical data physical — and what accuracy costs."

---

### ═══ 第三段：Yumo Li（Slide 12–19，约 6:00）═══

**【Slide 12 · 正性闭式解 · 13:00–14:00】**
The CN step matrix is two times A inverse minus I, where A is I minus r over two times the second-difference matrix. On the half-line, the Green function gives a geometric tail with ratio rho, where rho plus one over rho equals two times one plus r over r. For a boundary spike, the first node of the step image is 2 rho squared minus one — sorry, two times one minus rho squared minus one — which vanishes at r equals four minus two root two. An interior spike gives three halves, an incompatible step gives exactly four, and a CN half step would give eight minus four root two. Backward Euler half steps, by contrast, are positive for every r, because A inverse is an M-matrix inverse.

**【Slide 13 · 两个被证伪的预测 · 14:00–14:55】**
Two predictions were marked uncertain in the pre-computation record, and both were wrong. First, we guessed the block datum would first go negative at the worst-case cone limit 1.17. Measured: on ninety-nine nodes the first step goes negative only above r about 152, and within twenty steps above r about 40. The cone limit is a worst case over all non-negative data; a wide pulse is far from worst case. Second, we guessed the Rannacher start-up would raise the spike limit to three halves. Measured: one plus root two, about 2.414. The corrected derivation includes the Dirichlet image: after two half steps the spike is w sub j equals w sub one times j rho to the j minus one. Both predictions remain in the record, marked falsified.

**【Slide 14 · 成本与精度 · 14:55–15:50】**
For each tolerance we pick N from the spatial floor and the smallest M from the temporal budget, with the triangle inequality certifying the target. FTCS has no freedom: r at most one half pins M. At tolerance ten to the minus six on the smooth datum, FTCS needs 117,965 steps and 1.45 seconds; CN needs 206 steps and ten milliseconds. On the block datum at ten to the minus five, FTCS needs over two million steps and forty seconds; CN needs 3,859 steps. Step ratios run from twenty-nine to six hundred — predicted. Wall-clock ratios were explicitly not predicted, because Python loop overhead differs.

**【Slide 15 · 证伪审计 · 15:50–16:35】**
Finally, we asked whether the audits themselves could be wrong. We planted four defects in local copies of the schemes: a sign flip, CN replaced by backward Euler, a zero-gradient closure at the right end, and a final time that is ninety-nine hundredths instead of one tenth. Seven audits run on each variant. The clean code passes all seven; each defect is flagged, and each has a different flag pattern. So when we report a number, there is a visible test that would have caught a wrong implementation.

**【Slide 16–18 · 局限与结论 · 16:35–18:00】**
Our limitations: at r equals fifty the exponential decay bound is exceeded by 1.53, so only non-increase is claimed; positivity limits are one-step results and pulse thresholds depend on the grid; the residual Rannacher oscillation is quantified above a tolerance but no decay rate is proved; timings are from one machine.

The takeaway is methodological: an experiment tests a claim only when the reference, the diagnostic and the failure mode are chosen together. A smooth run hides an unstable high mode; an exact-solution fit hides cancellation; a stability bound hides a bounded oscillation. Every number in this talk is reproduced by one command: python code/run_all.py.

**【Slide 19 · Q&A 提示 · 18:00–18:30】**
This slide lists the questions we expect. The most important answer: our two falsified predictions are data, not embarrassment — we keep them in the report and in the pre-computation record. Thank you. We are happy to take questions.

---

## 时间应急删减
- Slide 8 脉冲预渐近阶数细节（-40s）
- Slide 14 成本数字只报 smooth 一组（-40s）
- Slide 3 物理背景两句（-30s）
