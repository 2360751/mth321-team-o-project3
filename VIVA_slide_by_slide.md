# Team O — VIVA 逐页提示（Slide-by-slide）

> 用途：排练时每页快速回忆论证、数字和限制。**正式演示 Slide 1–13 严格 10:00；Slide 14 为 3:00 Q&A；Slide 15–19 仅在追问时使用。**
> **口试禁止使用 AI**；请在考前自行脱稿演练，不要带本文件进入口试现场。本文件不代表任何成员已经完成口试准备或签署贡献声明。

## 主线页码、时间与核心数字

| # | 时间 / 主讲 | 页标题与一句话要点 | 必须记住的数字或限制 |
|---:|---|---|---|
| 1 | 0:00–0:25 Zihan | Title：比较 FTCS、CN 与 Rannacher，不只问稳定，还问保真和成本 | Team O：Zihan / Beixue / Yumo |
| 2 | 0:25–1:00 Zihan | Four claims：稳定、精度、保真、成本各配一个可失败的测试 | CN 步数比 **21–611**；Rannacher 峰值抑制 **98.95×** |
| 3 | 1:00–1:45 Zihan | Smooth datum versus pulse：光滑解查精度，脉冲暴露高模态与符号问题 | $u(0.5,0.1)=0.3727078389$；脉冲级数仅用于 $t>0$ |
| 4 | 1:45–2:40 Zihan | One grid, two schemes and start-up：统一负半定 $L$、精确终时刻、一次 LU | $G_F=1-4r\sin^2(\theta/2)$；$0.00826817$ vs $-0.818141$ |
| 5 | 2:40–3:30 Zihan | Reference hierarchy：空间用精确解，时间用同网格 oracle，正性区分半直线与有限网格 | 不得把 half-line 公式说成所有有限网格上的恒等式 |
| 6 | 3:30–4:25 Beixue | Separated refinement：同网格参考恢复一阶/二阶，精确 PDE 拟合会被抵消污染 | 空间 2.00002；FTCS 1.00004；CN 2.00012；脉冲共同区间 $320\le M\le1280$ |
| 7 | 4:25–5:25 Beixue | Stability tested to failure：top mode 从首步增长；CN 只支持范数非增 | $r_{\max}(99)=0.500123390351$；$G_N(0.51)=-1.039497$；$r=50$ 强指数界超出 1.529 |
| 8 | 5:25–6:25 Beixue | CN clinic：Rannacher 抑制而非代数消除；早期扫描与终时刻精度是不同协议 | 峰比 0.010106；从 step 46–60 低于 $1.52\times10^{-7}$；$r=\Delta t/h^2$；$r=3$ 精度严格 $T=0.5$ |
| 9 | 6:25–7:00 Beixue | Suppression is not positivity：晚期主要是空间误差，首步保正也不能外推 20 步 | 晚期约 $8.76\times10^{-5}$；$r=500$ 首步 $+4.084\times10^{-3}$，20 步 $-6.207\times10^{-5}$ |
| 10 | 7:00–7:55 Yumo | Positivity thresholds：数据、网格、观察窗口和启动方式都重要 | 半直线：$4-2\sqrt2$、$3/2$、$4$、$1+\sqrt2$；N=99 CN 阈值 152.456/40.049，R 20 步 413.303 |
| 11 | 7:55–9:00 Yumo | Matched cost：横轴成本、纵轴实际误差；五次 solve-only 中位数 | smooth：117965 步/0.645 s vs 206 步/0.0042 s；pulse：2359296 步/16.367 s，CN 3859/0.193 s，R 50/0.0024 s |
| 12 | 9:00–9:30 Yumo | Planted defects：干净代码 7/7，四种缺陷各有不同审计指纹 | D1/D2/D3/D4 = 6/4/6/2 flags；D3 row 0、order 0.000、time 0.0680273；D4 CN error $3.7\times10^{-3}$ |
| 13 | 9:30–10:00 Yumo | Limitations, next experiment, conclusion：明确模型范围，下一步量化有限网格修正 | 不外推变系数/非线性；不把本机墙钟比当复杂度定律 |
| 14 | 10:00–13:00 全员 | Q&A：oracle、稳定但振荡、Rannacher 不正性、下一步实验 | 四题各约 0:45；按真实提问回答，不机械背稿 |

## Backup 页码

| # | 主题 | 何时使用 / 关键数字 |
|---:|---|---|
| 15 | B1 Modal identities | 被问实现是否先做独立校验：worst relative error $2.0\times10^{-14}$，leak $4.0\times10^{-12}$；N=1 手算 0.92、12/13 |
| 16 | B2 Error cancellation | 被问为何不能直接对精确 PDE 拟合时间阶：CN M=40 时 exact $1.39\times10^{-7}$，oracle $1.32\times10^{-5}$ |
| 17 | B3 Reference/final-time protocols | 被问级数、$r$、终时刻：K=20 截断 $6.15\times10^{-3}$，K=60 为 $1.28\times10^{-10}$；$r=3$ 用 M=1667 严格到 T=0.5 |
| 18 | B4 Half-line versus finite grid | 被问 $1+\sqrt2$ 推导：$w_j=w_1j\rho^{j-1}$；dense 与 stepper 在同一有限网格比较 |
| 19 | B5 Defect signatures | 被问审计是否可靠：D3 一致修改 CN 左右算子；D4 FTCS guard rejection 记录为拒绝而非伪造误差 |

## 三个交接句

1. **Zihan → Beixue：** “With that hierarchy fixed, Beixue will now show the refinement, stability and fidelity tests.”
2. **Beixue → Yumo：** “Yumo will now quantify that datum dependence and the matched cost.”
3. **Yumo 结尾：** “Thank you. We are happy to take questions.”（主线到 10:00 即停止）

## 最容易说错的六句话

- 不说 “top mode 到 step 53 才增长”：**top mode 从 step 1 增长；step 53 仅指 pulse aggregate norm history。**
- 不说 “Rannacher 始终保正”：$r=500$ 的 20 步最小值为 **$-6.207\times10^{-5}$**。
- 不说 “half-line 闭式在有限网格精确”：它们是**渐近极限**，有限网格修正因数据而异。
- 不说 “best of five”：主计时是 **median of five solve-only runs**，setup/LU/reference/I/O/plotting 排除并另记 setup。
- 不说 “找到了全局最小 M”：只是声明的 doubling + bisection 搜索返回的首个可接受点。
- 不说 “所有审计能发现所有错误”：它们覆盖本次声明的失效模式，不是完备正确性证明。

## 三个统一回答框架

- **What reference?** — “Temporal claims use the same-grid semidiscrete oracle; spatial claims use the exact PDE solution.”
- **Can it fail?** — “Yes. The r=0.51 top mode grows from step 1, and each planted defect has a distinct audit pattern.”
- **What was wrong?** — “P10 and P11 were falsified and remain visible; the stronger exponential bound and universal Rannacher positivity are also not claimed.”
