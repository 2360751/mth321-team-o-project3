# Problem Definition Sheet — Project 3

**Team/topic:** Team O — Direction 1, explicit versus implicit time stepping for a one-dimensional heat IBVP

1. **State the PDE, spatial/time domains, coefficients/units, initial data, boundary data, compatibility, and quantity of interest.**  
   We solve \(u_t=u_{xx}\) for \(0<x<1\) and \(0<t\le T\), with \(u(0,t)=u(1,t)=0\) and \(u(x,0)=u_0(x)\). Nondimensionalisation \(x'=x/L_0\), \(t'=\alpha t/L_0^2\), \(u'=u/U_*\) makes diffusivity one; all solution values, \(x,t,h,\Delta t\) and errors are dimensionless, while only computational timings use seconds. The smooth datum is \(u_0=\sin(\pi x)\), with \(T=0.1\); it is smooth and satisfies the homogeneous boundary compatibility conditions. The stress datum is \(u_0=\mathbf1_{[1/4,1/2]}\), with \(T=0.5\); it vanishes near both boundaries and is boundary-compatible, but has interior jumps and is treated as \(L^2\) initial data with smoothing for \(t>0\). Quantities of interest are \(u(0.5,0.1)\), mesh-scaled \(L^2\) and maximum errors, modal amplification, \(L^2\) norm history, \(\min U\), \(\max U\), positivity thresholds, time steps and solve-only cost.

2. **What establishes well-posedness at the course level? What sign convention is used for the spatial operator?**  
   Separation of variables gives the sine-series solution and existence for smooth compatible data; the same sine semigroup gives the generalised solution for the \(L^2\) pulse and smooths it for \(t>0\). For a classical solution, the energy identity
   \(\frac{d}{dt}\frac12\|u(t)\|_2^2=-\|u_x(t)\|_2^2\le0\)
   gives uniqueness and continuous dependence on the initial data in \(L^2\); subtraction of two solutions establishes uniqueness. On \(N\) interior nodes, \(x_j=jh\), \(h=1/(N+1)\), \((LU)_j=(U_{j-1}-2U_j+U_{j+1})/h^2\) with \(U_0=U_{N+1}=0\). Thus \(L=T/h^2\) is symmetric **negative semidefinite**, and the semidiscrete equation is \(U'=LU\), not \(-LU\).

3. **Scheme A and Scheme B: spatial stencil/basis, time integrator, boundary treatment, start-up, and linear/nonlinear solve.**  
   Both schemes use the same three-point second-difference stencil and Dirichlet sine basis; boundary nodes are not unknowns and their zero values enter only through missing stencil neighbours. **Scheme A (FTCS)** is forward Euler:
   \(U_j^{n+1}=U_j^n+r(U_{j-1}^n-2U_j^n+U_{j+1}^n)\), \(r=\Delta t/h^2\), requiring no linear solve. It needs no multistep start-up and rejects \(r>r_{\rm sharp}(N)\) unless a labelled instability experiment explicitly bypasses the guard. **Scheme B (CN)** is trapezoidal:
   \((I-\Delta tL/2)U^{n+1}=(I+\Delta tL/2)U^n\), solved by one sparse SuperLU factorisation reused at every step; no nonlinear solve or iterative tolerance arises. Its Rannacher modification replaces only the first CN interval by two backward-Euler half steps using the same matrix, then resumes CN. Accuracy runs set \(\Delta t=T/M\), so all \(M\) full steps end exactly at \(T\).

4. **Reference object: exact solution, manufactured solution, invariant, benchmark, or demonstrably converged computation.**  
   The smooth exact solution \(e^{-\pi^2t}\sin(\pi x)\), including \(u(0.5,0.1)=0.3727078389\), is the spatial and combined-error reference. The same-grid semidiscrete oracle \(\rho_h(t)=\sum_{k=1}^N a_ke^{-\mu_kt}v_k\) is the temporal-error reference because it solves \(U'=LU\) exactly on that grid. For the pulse, combined error at \(t>0\) uses the truncated sine series with \(K=4000\), checked against \(K=8000\); it is not used as a pointwise reference at \(t=0\). Hand-computed \(N=1,N=2\) cases, dense one-step matrices and the exact modal factors provide additional independent checks.

5. **Selected analysis pathway: list assumptions and explain why they fit.**  
   The primary pathway is **Fourier amplification**, supplemented by a matrix/energy norm estimate and an M-matrix positivity diagnostic. On the uniform interior-node Dirichlet grid, sine vectors are exact eigenvectors of symmetric \(L\), with \(-\mu_k= -4\sin^2(\theta_k/2)/h^2\). Hence FTCS gives \(G=1-4r\sin^2(\theta/2)\), the uniform sufficient condition \(r\le1/2\), and the sharp finite-grid threshold \(1/[2\sin^2(N\pi/(2(N+1)))]\). CN gives \(G=(1-2r\sin^2(\theta/2))/(1+2r\sin^2(\theta/2))\), so \(|G|\le1\) for every \(r>0\) and the discrete \(L^2\) norm is non-increasing; \(G\to-1\) for stiff modes means bounded sign alternation, not instability. These arguments assume the stated constant-coefficient linear PDE, homogeneous Dirichlet data, fixed uniform grid and constant step. Positivity is analysed separately because norm stability does not imply it.

6. **Separate space/time refinement design: fixed quantities and expected orders.**  
   **Space:** at \(T=0.1\), compare the semidiscrete oracle directly with the exact sine solution for \(N=31,63,127,255,511,1023\), with no time stepping; expected order 2. A separate fixed-\(r=5\), \(T=0.5\) pulse mesh study uses \(N=39,79,159,319\) against the series; expected combined spatial order about 1 because the datum is discontinuous. **Time:** freeze \(N=127\), \(T=0.1\), the grid datum and reference, and refine \(\Delta t=T/M\) against the same-grid oracle. Expected orders are FTCS 1 and CN 2 on the recorded smooth ladders, and CN/Rannacher 2 for the pulse on the common resolved interval \(320\le M\le1280\); coarse pulse results are reported as pre-asymptotic. A fixed-\(h=0.01\) pulse refinement against the oracle provides a further second-order check. No diagonal \(h\)-\(\Delta t\) refinement is used to claim separate orders.

7. **Fidelity diagnostic and falsification test: what observation would make the main claim false?**  
   Fidelity uses \(\min U\) and \(\max U\) for positivity/maximum-principle behaviour, signed top-mode projection for bounded CN oscillation, and full discrete \(L^2\) norm histories for stability. The main stability/accuracy claim would be falsified if measured modal factors differed from their closed forms by more than \(10^{-4}\) relative; if the \(N=99\) top-mode FTCS run at \(r=0.5002\) failed to grow while \(r=0.50010\) grew; if any tested CN norm ratio exceeded \(1+10^{-12}\); or if oracle-based temporal fits fell outside \(1.00\pm0.01\) (FTCS) and \(2.00\pm0.01\) (CN/Rannacher in the resolved range). The deliberately unstable pure top-mode run at \(r=0.51\) must grow from step 1; the separate pulse norm history first increases at step 53. Bounded oscillation, loss of positivity and violation of the stronger exponential bound are reported as distinct outcomes rather than reclassified away.

8. **Main computational risk, extension only after core acceptance, and repository reproduction command.**  
   The main computational risk is misleading or irreproducible evidence: spatial/temporal cancellation can contaminate a temporal fit, nominal \(r\) can drift the final time, and the tight pulse target requires 2,359,296 FTCS steps. Dense positivity matrices are restricted to small grids; wall-clock is single-machine and solve-only, with setup/LU/reference/error/I/O/plotting excluded and setup recorded separately. **Core acceptance comes first:** hand/modal checks, smooth and stress runs, separated refinements, direct stability/fidelity tests, exact final times and clean audit regressions must pass. Only then are the Rannacher positivity analysis and matched-target cost extension accepted; no search point is called a global minimum. From the repository root, reproduce with:
   ```bash
   python -m pip install -r requirements.txt
   python code/run_all.py
   ```
   The driver runs smoke tests, clears stale generated outputs, regenerates all seven experiments/tables, and runs `tests/test_consistency.py`.

---

**Peer checker:** ____________________________________  
**Date:** ____________________________________

**One assumption challenged or clarification requested:**  
____________________________________________________________________________  
____________________________________________________________________________  
____________________________________________________________________________

**Team response and resulting revision (if any):**  
____________________________________________________________________________  
____________________________________________________________________________  
____________________________________________________________________________

**Optional instructor consultation note, only if the team remains uncertain:**  
____________________________________________________________________________  
____________________________________________________________________________
