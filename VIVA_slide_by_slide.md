# Team O — VIVA 逐页提示（Slide-by-slide）

> 用途：口试/演示时每页只看一眼就能想起要讲的数字与论证。
> **口试禁止使用 AI**；请在考前自行脱稿演练，不要带本文件进入口试现场。

| # | 页标题 | 一句话要点 | 必须记住的数字 |
|---|---|---|---|
| 1 | Title | 团队与题目 | Team O：Zihan / Beixue / Yumo |
| 2 | Roadmap | 四个主张各配一个可失败的测试 | 步数比 29–611；参考必须匹配 |
| 3 | 问题与两组数据 | 光滑正弦 + .block 脉冲；后者测保真度 | $u(0.5,0.1)=0.3727078389$ |
| 4 | 一个约定，两种格式 | $L$ 负半定，$u_t=Lu$；$N$ 个内部未知量 | $G_{\rm FTCS}=1-4rs^2$；$r\le1/2$ |
| 5 | Rannacher 启动 | 两个 BE 半步，共用同一个 LU | $0.008268$ vs $-0.818141$ |
| 6 | 参考体系 | 空间→精确解；时间→oracle；脉冲→级数 | 无参考的阶数不是结果 |
| 7 | 模态审计 | 一步因子与闭式解吻合 | 相对误差 $2.2\times10^{-14}$ |
| 8 | 分离加密 | 空间 2；时间 FTCS 1 / CN 2 | 空间底限 $1.31\times10^{-5}$（N=127） |
| 9 | 污染陷阱 | 对精确解的最小值来自抵消 | $M=40$ 时 $1.39\times10^{-7}$ vs oracle $1.32\times10^{-5}$ |
| 10 | FTCS 稳定性 | 尖锐阈值可测，光滑数据会漏检 | $r_{\max}(99)=0.500123390351$；$G_N(0.51)=-1.0395$ |
| 11 | CN 界与振荡 | 非增成立；指数界在 $r=50$ 超出 1.53；脉冲高模态交替 | 峰比 0.010106，衰减 ×98.95 |
| 12 | CN 失败诊所 | 图：轮廓、投影、$r$ 扫描、参考 | $P^{n+1}/P^n=-0.818141$ |
| 13 | Rannacher 不改变什么 | 晚期误差是空间的；级数截断实测 | $8.76\times10^{-5}$ vs $2.38\times10^{-8}$ |
| 14 | 正性闭式解 | $S=2A^{-1}-I$；Green 函数尾 | 尖峰 $4-2\sqrt2$；内部 $3/2$；阶跃 $4$；启动后 $1+\sqrt2$ |
| 15 | 两个被证伪预测 | P10 脉冲阈值远大于锥极限；P11 是 $1+\sqrt2$ | 152.5；40.0；2.4142 |
| 16 | 成本表 | $N$ 由空间底限，$M$ 由时间预算，三角不等式 | smooth $10^{-6}$：117965 步 vs 206 步 |
| 17 | 证伪审计 | 四个植入缺陷，七项审计，模式互异 | 干净代码 7/7；D1 被 6 项抓到 |
| 18 | 局限与结论 | 指数界、单步正性、容差、计时 | 一切数字可 `python code/run_all.py` 复现 |
| 19 | Q&A 提示 | 被问到做错了什么：P10/P11 被证伪并保留 | 口试不用 AI |

## 三个交接句

1. Zihan → Beixue：*"So much for the design. Beixue will show whether the schemes really do what the formulas say."*
2. Beixue → Yumo：*"The remaining question is when a step keeps physical data physical — and what accuracy costs."*
3. Yumo 结尾：*"Thank you. We are happy to take questions."*（停 3 秒再停止录制）

## 被追问时的三句万能回答

- "What reference?" — temporal claims use the same-grid semidiscrete oracle.
- "Can it fail?" — yes: FTCS $r=0.51$ grows at step 53; the audit matrix flags four planted defects.
- "What was wrong?" — P10 and P11 were falsified and are still printed in the report.
