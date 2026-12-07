# Team O — Project 3 Viva / Q&A 准备

> 中文为排练说明；问题与答案使用英文，便于直接演练。正式演示为 Slide 1–13（严格 10:00），Slide 14 为 3:00 Q&A，Slide 15–19 为 backup。
> 口试禁止使用 AI。本文件只供考前自行复习，不代表任何成员已经完成口试准备；准备目标是每位成员都能脱稿解释全部主张及其限制。

---

## 1. Slide 14：3:00 Q&A 路线

| Q&A 时间 | 主题 | 对应证据 | 目标 |
|---|---|---|---|
| 10:00–10:45 | Why use the semidiscrete oracle? | Slide 5–6；Backup B2 / Slide 16 | 0:45 |
| 10:45–11:30 | How can stable CN oscillate? | Slide 7–8 | 0:45 |
| 11:30–12:15 | Does Rannacher guarantee positivity? | Slide 9–10 | 0:45 |
| 12:15–13:00 | Main limitation and next decisive experiment | Slide 13；Backup B4 / Slide 18 | 0:45 |
| **合计** |  |  | **3:00** |

实际问答由听众决定；下面是建议回答。若时间不足，先给结论，再给一个关键数字，不展开 backup。

### Q1 · Why use the semidiscrete oracle?（10:00–10:45）

The oracle is the exact solution of the semi-discrete equations on the same grid. When we compare a time-stepping result with it, the discrete spatial operator is identical on both sides, so the remaining difference is temporal. That is why the measured orders are one for FTCS and two for CN. Comparing those runs directly with the continuous PDE solution mixes space and time; in our CN example, cancellation makes the exact-PDE error about ninety-five times smaller than the actual temporal error.

### Q2 · How can stable CN oscillate?（10:45–11:30）

For our symmetric negative-semidefinite heat operator, every CN amplification factor has magnitude at most one, so the discrete L2 norm cannot increase. But at large r the high-mode factor is negative and close to minus one. The mode therefore alternates sign while remaining bounded. That is not numerical instability, but it is a fidelity failure if it creates negative temperature or an unacceptable profile. Rannacher damps the initial high-mode content; it does not change this CN amplification factor on later steps.

### Q3 · Does Rannacher guarantee positivity?（11:30–12:15）

No. The two backward-Euler half steps are positivity preserving, but the following CN step need not be. On the pulse with N equals 99 and r equals 500, the first-step minimum is positive 4.084 times ten to the minus three, yet the minimum over twenty steps is negative 6.207 times ten to the minus five. The measured twenty-step threshold is r approximately 413.303 on that grid. We therefore report the datum, grid and time window instead of claiming universal positivity.

### Q4 · What is the main limitation and next decisive experiment?（12:15–13:00）

The key limitation is that our closed positivity thresholds are half-line asymptotic and mostly one-step results, whereas pulse thresholds depend on the finite grid and the observation window. Next we would compute a dense ladder of grids and compare both pulse and interior-spike thresholds with finite-domain image-series predictions. A quantified correction that tracks the measurements would explain the grid dependence; persistent disagreement would falsify our half-line interpretation. We would address that before extending to variable coefficients or nonlinear sources.

---

## 2. Extended question bank（不计入 3:00；按追问选用）

### A. Model, grid and conventions

**Q: Why the heat equation?**  
A: Direction 1 permits it, and its exact Dirichlet eigenmodes make stability, accuracy and positivity independently checkable. The same modal basis supports the amplification factors, semidiscrete oracle and hand checks, so an implementation error cannot hide behind a purely visual result. See Slide 3–5.

**Q: Why is $L$ negative semidefinite, and why $U'=LU$?**  
A: $T=\operatorname{tridiag}(1,-2,1)$ has negative eigenvalues, and $L=T/h^2$. With $\lambda_k=-\mu_k<0$, each exact semi-discrete mode decays as $e^{-\mu_k t}$. The $N=1$ hand factors 0.92 for FTCS and $12/13$ for CN check this sign convention. See Slide 4 and Backup B1 / Slide 15.

**Q: How are Dirichlet nodes enforced?**  
A: They are not unknowns. The state has length $N$, with $U_1$ at $x_1=h$. Zero boundary values enter only as missing neighbours in the stencil. For constant data, the two boundary rows of $T\mathbf 1$ are $-1$, not zero. This is why the planted zero-gradient closure D3 is detectable. See Slide 4 and Slide 12.

**Q: Why $\Delta t=T/M$ instead of rounding a nominal step?**  
A: It lands exactly on the requested final time after $M$ full steps. Rounding a nominal step can leave $t_M\ne T$ and introduce an $O(\Delta t)$ error even in a second-order scheme. D4 deliberately produces $t_M=0.099$ at nominal $T=0.1$; both bookkeeping and the first-mode inferred time catch it. See Slide 12 and Backup B3 / Slide 17.

**Q: How is $r$ defined in the pulse tables?**  
A: Always $r=\Delta t/h^2$. Fixed-r early sweeps set $\Delta t=rh^2$ and run exactly 20 steps. Accuracy runs instead set $\Delta t=T/M$ exactly. In particular, the nominal $r=3$ accuracy check uses $M=1667$, ends strictly at $T=0.5$, and stores final $r=2.999400119976$. These are different protocols and are not conflated. See Slide 8 and Backup B3 / Slide 17.

### B. Accuracy and references

**Q: What exactly is the semidiscrete oracle?**  
A: $\rho_h(t)=\sum_k a_k e^{-\mu_k t}v_k$ solves $U'=LU$ exactly on the current grid. The time stepper and oracle therefore share the same spatial operator and initial grid coefficients. Their difference is temporal error. At fixed $N=127,T=0.1$, the measured fits are 1.00004 for FTCS and 2.00012 for CN. See Slide 5–6.

**Q: What is the contamination trap?**  
A: At $N=127$, CN at $M=40$ has error $1.3851\times10^{-7}$ against the exact PDE solution, apparently below the $1.3057\times10^{-5}$ spatial floor, but its error against the oracle is $1.3196\times10^{-5}$. Spatial and temporal errors of opposite sign cancel. Exact-PDE fits consequently return 0.23 for FTCS and 0.12 for CN, not one and two. See Slide 6 and Backup B2 / Slide 16.

**Q: Why is the pulse first order against the continuous solution but second order against the oracle?**  
A: Representing the discontinuous datum on the grid gives an $O(h)$ combined spatial error. Fixed-r refinement against the continuous series therefore gives 1.008 for CN and 1.009 for Rannacher. At fixed $h=0.01$, refining $\Delta t$ against the same-grid oracle removes that spatial term and gives order 2.000 for both. The reference and refinement protocol determine what “order” means. See Slide 8–9.

**Q: Why report a resolved range for pulse convergence?**  
A: Coarse CN does not resolve stiff modes; pairwise orders range from 0.57 to 9.18 before settling. The common regression interval $320\le M\le1280$ gives 2.000 for CN and Rannacher. The pairwise onset is earlier for Rannacher, at $M=40$, but onset detection and the common regression interval answer different questions. See Slide 6.

**Q: How was the pulse series itself checked?**  
A: At $t=\Delta t=5\times10^{-4}$, truncation to $K=20$ leaves $6.15\times10^{-3}$ against $K=8000$, while $K=60$ leaves $1.28\times10^{-10}$. Production uses $K=4000$, indistinguishable from $K=8000$ at tested positive times. At $t=0$ the Fourier series converges to the midpoint $1/2$ at the interior jumps and exhibits Gibbs overshoot nearby, rather than matching every value assigned by the indicator datum, so it is used only for $t>0$. See Backup B3 / Slide 17.

### C. Stability and fidelity

**Q: Is the FTCS condition $r<1/2$ or $r\le1/2$?**  
A: The uniform sufficient condition is $r\le1/2$: at equality the worst amplification factor is $-1$, whose magnitude is one. A fixed finite grid has the slightly larger sharp threshold $r_{\max}(N)=1/[2\cos^2(\pi/(2(N+1)))]$. For $N=99$ it is 0.500123390351; $r=0.50010$ decays and $r=0.5002$ grows. The production guard uses the sharp finite-grid value. See Slide 7.

**Q: Why does smooth sine data miss FTCS instability at $r=0.51$?**  
A: The sine excites only mode one, whose amplification magnitude is below one, so its amplitude is 0.904 after 200 steps. The top mode has $G_N=-1.039497$ and reaches $2.32\times10^3$ after 200 steps. The choice of diagnostic determines whether the failure is visible. See Slide 7.

**Q: Does the top mode first grow at step 53?**  
A: No. The pure top-mode probe grows from step 1. Step 53 is solely the first increase in the aggregate mesh-scaled L2 norm history of the unstable FTCS pulse run, where other modes initially mask the top-mode growth. See Slide 7 and Backup B3 / Slide 17.

**Q: Does CN satisfy the exponential bound at large steps?**  
A: Not the stronger comparison we tested. Consecutive norm ratios remain below one at $r=0.5,5,50$, supporting non-increase. But at $r=50$ the norm reaches 1.529 times the comparison $e^{-\mu_1t}\|U^0\|$. We report that violation and do not claim the stronger exponential estimate at large $\Delta t$. See Slide 7 and Slide 13.

**Q: Is CN oscillation an instability?**  
A: No. It is bounded sign alternation: $|G_{\rm CN}|\le1$, while high-mode $G_{\rm CN}<0$. At $N=99,r=5$, the signed top-mode ratio is $-0.818141$. Norm stability and pointwise fidelity are different claims. See Slide 7–8.

**Q: How much does Rannacher suppress the oscillation, and does it eliminate it?**  
A: The first-interval top-mode factor is $0.0082681713$. Peak $|P^n|$ for $n\ge1$ falls from 0.124358 to 0.00125677, a ratio of 0.010106 or suppression by 98.95. The residual first stays below the declared $1.52\times10^{-7}$ tolerance from step 46 through step 60. This is measured suppression over a stated window, not algebraic elimination or a proved decay rate. See Slide 8.

**Q: Does Rannacher improve the late error?**  
A: Not the dominant spatial error in the reported late run. At $T=0.5,N=99,r=5$, CN and Rannacher have series errors $8.7566\times10^{-5}$ and $8.7581\times10^{-5}$. Their oracle errors are $2.3797\times10^{-8}$ and $9.3290\times10^{-9}$. The start-up changes early stiff-mode content and the error constant, not the second-order temporal rate. See Slide 9.

### D. Positivity and falsified predictions

**Q: Are the positivity closed forms exact on finite grids?**  
A: No. They are half-line asymptotic limits. Dense finite-grid matrices and production steppers are compared on the same grid separately. A far-boundary image correction can be exponentially small for the boundary spike, but other data have different finite-domain corrections. We never call the half-line formulas exact identities for every finite grid. See Slide 10 and Backup B4 / Slide 18.

**Q: How is the boundary-spike limit derived?**  
A: With $S=2A^{-1}-I$ and $A=I-(r/2)T$, the half-line Green function gives $(A^{-1})_{j1}=(1-\rho)^2\rho^{j-1}$, where $\rho+\rho^{-1}=2(1+r)/r$. The first node is $S_{11}=2(1-\rho)^2-1$; its zero is $r=4-2\sqrt2=1.171573$. The interior-spike and incompatible-step limits are $3/2$ and $4$. See Slide 10 and Backup B4 / Slide 18.

**Q: Why is the Rannacher-then-CN spike limit $1+\sqrt2$, not $3/2$?**  
A: After two BE half steps, $w=A^{-2}e_1$ has $w_j=w_1j\rho^{j-1}$; the Dirichlet image changes the naive geometric tail. The next CN step loses positivity at $\rho=\sqrt2-1$, hence $r=1+\sqrt2=2.414214$. Our uncertain prediction P11 had guessed $3/2$ and was falsified. See Slide 10 and Backup B4 / Slide 18.

**Q: Why is the pulse threshold not $4-2\sqrt2$?**  
A: $4-2\sqrt2$ is the half-line worst case associated with a boundary-adjacent spike, not a universal threshold for every non-negative datum. On $N=99$, the wide compatible pulse first goes negative in one CN step only at $r\approx152.456$, and within 20 steps at $r\approx40.049$. The threshold also grows with $N$. Our uncertain prediction P10 was therefore falsified. See Slide 10.

**Q: Is Rannacher positivity preserving throughout the run?**  
A: No. BE half steps alone are elementwise positive, but subsequent CN steps can undershoot. At $r=500,N=99$, Rannacher has first-step minimum $+4.084\times10^{-3}$ and 20-step minimum $-6.207\times10^{-5}$. Its measured 20-step threshold on $N=99$ is $r\approx413.303$. A positive first step is not a positivity guarantee. See Slide 9–10.

### E. Cost and efficiency

**Q: How is matched accuracy constructed?**  
A: For CN variants, choose the first ladder grid meeting the spatial budget target/2, then the first acceptable point from doubling and bisection meeting the temporal budget target/2. The triangle inequality bounds the combined error, which is also measured. FTCS has $M=\lceil2T/h^2\rceil$ imposed by stability. The search point is not claimed to be globally minimal. See Slide 11.

**Q: What are the headline matched-cost results?**  
A: At smooth target $10^{-6}$, FTCS uses $N=767,M=117965,0.980$ s; CN uses the same $N$, $M=206,0.0067$ s. At pulse target $10^{-5}$, FTCS uses $N=1535,M=2359296,20.019$ s; CN uses $N=2047,M=3859,0.163$ s; Rannacher uses $N=2047,M=50,0.0021$ s. Across all reported targets, the FTCS/CN step ratio is 21–611. See Slide 11.

**Q: What exactly is timed?**  
A: The primary wall-clock is the median of five solve-only runs. Setup, LU factorisation, reference and error construction, I/O and plotting are excluded. The plot uses cost on the x-axis and achieved mesh-scaled L2 error on the y-axis. Step counts and wall-clock are reported separately. See Slide 11.

**Q: Are the huge Rannacher ratios asymptotic conclusions?**  
A: No. At the tight pulse target, FTCS/Rannacher is 47,186 in steps and 9,444 in solve-only wall-clock on this implementation and machine. They are local measurements illustrating the benefit of removing slowly decaying high-mode error, not a complexity theorem or a universal speedup. Wall-clock ratios were not predicted; only the step-count ordering was pre-registered. See Slide 11 and Slide 13.

### F. Planted defects and reproducibility

**Q: Which audits catch the four planted defects?**  
A: Clean code passes all seven. D1 sign flip has six flags, D2 CN-replaced-by-BE has four, D3 boundary closure has six, and D4 final-time drift has two. The patterns are distinct. The seven audits are hand factors, modal factors, temporal order, boundary operator, final time, stability and reference value. See Slide 12 and Backup B5 / Slide 19.

**Q: What exactly is D3, and what does it measure?**  
A: D3 replaces the right Dirichlet treatment by a zero-gradient closure and uses the same modified $L_c$ consistently in both CN operators $I-\Delta tL_c/2$ and $I+\Delta tL_c/2$. It is not a one-sided inconsistent modification. Six audits flag it: the constant-data boundary row is 0 instead of $-1$, fitted temporal order is 0.000, and inferred time is 0.0680273. See Slide 12.

**Q: What exactly is D4, and how is the FTCS outcome reported?**  
A: D4 stops at $t_M=0.099$ while nominal $T=0.1$; inferred time is 0.0990072 and CN reference error is $3.7\times10^{-3}$. The FTCS configuration is rejected by the stability guard. That rejection is recorded as a rejection, never converted into a fabricated numerical error. See Slide 12 and Backup B5 / Slide 19.

**Q: How are the reported outputs reproduced?**  
A: `python code/run_all.py` regenerates figures, tables’ source results and `figures/results.json`; `python tests/test_consistency.py` checks quoted spot values and protocols. The experiment metadata identifies the run command, software versions and machine. This reproducibility statement does not imply that the checks cover every possible implementation error. See Slide 12–13.

### G. Integrity, contribution and readiness

**Q: Which predictions or claims were wrong?**  
A: P10 and P11 were marked uncertain and were falsified. The stronger exponential comparison also fails by a factor 1.529 at $r=50$, and Rannacher is not universally positivity preserving. These outcomes remain visible in the report and slides rather than being rewritten as successes. See Slide 7, Slide 9–10 and Slide 13.

**Q: How was AI used, and is it allowed in the viva?**  
A: The report records substantial AI assistance for code drafts, derivation cross-checks, LaTeX and language preparation, together with independent numerical checks. No AI use is permitted in the oral viva. Readiness must be demonstrated by each member through explanation and modification of the submitted work; these preparation files do not assert that readiness has already been achieved.

**Q: Are the individual contribution statements signed?**  
A: The report describes them as drafts for individual verification. Each member must correct inaccuracies, inspect the evidence, and sign and date only their own statement before submission. This Q&A file does not claim that any signature or personal verification has already occurred.

**Q: What is the next decisive experiment?**  
A: Compute positivity thresholds on a dense ladder of finite grids and compare pulse and interior-spike measurements with finite-domain image-series predictions. Agreement with a quantified correction would explain grid dependence; persistent disagreement would falsify the half-line interpretation. Only after resolving that should variable coefficients or nonlinear source terms be attempted. See Slide 13.
