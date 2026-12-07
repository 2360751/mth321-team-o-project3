"""code/heat.py -- Team O, Project 3: the 1-D heat equation IBVP.

    u_t = u_xx        0 < x < 1,  0 < t <= T,
    u(0,t) = u(1,t) = 0,
    u(x,0) = u0(x).

Team-owned code: both time-stepping schemes, the boundary enforcement, the
start-up (Rannacher) and the final-time handling.  Library calls are named in
the README; the only numerical one is the tridiagonal implicit solve
``scipy.sparse.linalg.splu`` (SuperLU sparse LU -- a direct factorisation,
no tolerance to set), factorised once per constant time step and reused.

Grid convention (one convention, used everywhere)
    N interior nodes x_j = j h,  j = 1..N,  h = 1/(N+1).
    The Dirichlet nodes x_0 and x_{N+1} are never unknowns: a state vector U
    has length N and U[0] is the value at x_1.  The zero boundary values
    enter only through the stencil, as the missing neighbours.

Spatial operator
    (L U)_j = (U_{j-1} - 2 U_j + U_{j+1}) / h^2,   U_0 = U_{N+1} = 0,
    i.e. L = T / h^2 with T = tridiag(1, -2, 1): symmetric, negative
    semidefinite.  Sign convention: L is NEGATIVE semidefinite, so the PDE
    reads u_t = L u (no minus sign in front of L).

Eigenpairs (exact -- this is the reference object of the project)
    v_k(j) = sin(k pi j / (N+1)),
    L v_k = -mu_k v_k,   mu_k = 4 sin^2(theta_k/2) / h^2,
    theta_k = k pi / (N+1),   k = 1..N.
The semidiscrete system U' = L U therefore has the closed-form solution
    U_h(t) = sum_k a_k exp(-mu_k t) v_k,   a_k = sine coefficients of U(0),
called the "semidiscrete oracle" below.
"""
from functools import lru_cache

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla


# ----------------------------------------------------------------- grid ----
def grid(N):
    """Interior-node grid: returns (x, h) with x_j = j/(N+1), j = 1..N."""
    h = 1.0 / (N + 1)
    x = np.arange(1, N + 1, dtype=float) * h
    return x, h


def stencil(u):
    """T u  (unscaled second difference; zero Dirichlet neighbours).

    (T u)_j = u_{j-1} - 2 u_j + u_{j+1}, with u_0 = u_{N+1} = 0 supplied by
    the boundary data.  Returns a new array; ``u`` is not modified.
    """
    out = -2.0 * u
    out[:-1] += u[1:]
    out[1:] += u[:-1]
    return out


def lap_matrix(N, h, fmt="csc"):
    """L = T/h^2 as a sparse matrix (csc for splu, csr for products)."""
    T = sp.diags(
        (np.ones(N - 1), -2.0 * np.ones(N), np.ones(N - 1)), (-1, 0, 1),
        shape=(N, N), format="csr")
    return (T / h ** 2).asformat(fmt)


# ----------------------------------------------------------- exact data ----
def sine_datum(N):
    """Smooth reference datum u0 = sin(pi x) on the interior grid."""
    x, _ = grid(N)
    return np.sin(np.pi * x)


def pulse_datum(N):
    """Stress datum u0 = 1 on [1/4, 1/2], 0 elsewhere (the indicator of
    [1/4, 1/2]).  Node selection is done in node indices so that grid
    values are exact: x_j = j h lies in [1/4, 1/2] iff j h >= 1/4 and
    j h <= 1/2.  Discontinuous, and compatible with the zero boundary
    data (u0 = 0 next to both ends)."""
    x, _ = grid(N)
    return ((x >= 0.25 - 1e-12) & (x <= 0.5 + 1e-12)).astype(float)


def top_mode(N):
    """Most-resolved Dirichlet sine mode v_N(j) = sin(j theta_max)."""
    theta = N * np.pi / (N + 1)
    return np.sin(np.arange(1, N + 1) * theta)


def exact_sine(x, t):
    """Exact PDE solution for the sine datum: e^{-pi^2 t} sin(pi x)."""
    return np.exp(-np.pi ** 2 * t) * np.sin(np.pi * x)


def exact_pulse(x, t, K=4000):
    """Exact PDE solution (t > 0) for the pulse datum: the sine series

        u(x,t) = sum_k (2/(k pi)) [cos(k pi/4) - cos(k pi/2)]
                        e^{-k^2 pi^2 t} sin(k pi x),

    truncated at K terms.  At t = 0 the Fourier series converges to the
    midpoint 1/2 at the interior jumps (with Gibbs overshoot nearby), rather
    than to every value assigned by the indicator datum.  We therefore use
    this as a reference for t > 0 only."""
    x = np.asarray(x, dtype=float)
    k = np.arange(1, K + 1)
    coef = (2.0 / (k * np.pi)) * (np.cos(k * np.pi / 4) - np.cos(k * np.pi / 2))
    decay = np.exp(-(k * np.pi) ** 2 * t)
    return np.sin(np.pi * np.outer(x, k)) @ (coef * decay)


# ------------------------------------------------------------- analysis ----
def theta_all(N):
    """Grid mode angles theta_k = k pi/(N+1), k = 1..N."""
    return np.arange(1, N + 1) * np.pi / (N + 1)


def mu_all(N):
    """Exact eigenvalues -mu_k of L on the Dirichlet grid (mu_k > 0)."""
    _, h = grid(N)
    return 4.0 * np.sin(theta_all(N) / 2.0) ** 2 / h ** 2


def G_ftcs(r, theta):
    """FTCS amplification factor  G = 1 - 4 r sin^2(theta/2)."""
    return 1.0 - 4.0 * r * np.sin(np.asarray(theta) / 2.0) ** 2


def G_cn(r, theta):
    """Crank--Nicolson amplification factor
    G = (1 - 2 r s^2)/(1 + 2 r s^2),  s = sin(theta/2)."""
    x = 2.0 * r * np.sin(np.asarray(theta) / 2.0) ** 2
    return (1.0 - x) / (1.0 + x)


def G_be(r, theta, length=1.0):
    """Backward-Euler amplification factor for a step of ``length`` time
    steps (length = 1/2 is the Rannacher half step):
    G = 1/(1 + 4 length r sin^2(theta/2))."""
    x = 4.0 * length * r * np.sin(np.asarray(theta) / 2.0) ** 2
    return 1.0 / (1.0 + x)


def r_sharp(N):
    """Exact finite-grid FTCS threshold 1/(2 sin^2(theta_max/2)): the
    largest r with |1 - 4 r sin^2(theta_k/2)| <= 1 for every grid mode.
    Slightly above the mesh-independent bound 1/2, and -> 1/2."""
    return 1.0 / (2.0 * np.sin(N * np.pi / (2.0 * (N + 1))) ** 2)


# -------------------------------------------------------- modal toolkit ----
@lru_cache(maxsize=8)
def sine_matrix(N):
    """S[j-1, k-1] = sin(k pi j/(N+1)); columns are the eigenmodes v_k."""
    j = np.arange(1, N + 1)
    return np.sin(np.pi * np.outer(j, j) / (N + 1))


def sine_coeffs(u, N=None):
    """Coefficients a_k of U in the eigenbasis: a = (2/(N+1)) S^T U."""
    N = len(u) if N is None else N
    return (2.0 / (N + 1)) * (sine_matrix(N).T @ u)


def from_coeffs(a, N=None):
    """Inverse transform: U = S a."""
    N = len(a) if N is None else N
    return sine_matrix(N) @ a


def oracle(u0, t, N=None):
    """Semidiscrete oracle U_h(t) = sum_k a_k e^{-mu_k t} v_k: the exact
    solution of U' = L U with U(0) = u0 on the same grid (reference object
    that isolates the temporal error of a time integrator)."""
    N = len(u0) if N is None else N
    a = sine_coeffs(u0, N)
    return from_coeffs(a * np.exp(-mu_all(N) * t), N)


def modal_projection(u, N=None, k=None):
    """Signed projection onto one grid mode (default: the most-resolved
    mode k = N), P = sum_j U_j sin(j theta_k)."""
    N = len(u) if N is None else N
    k = N if k is None else k
    return float(np.dot(u, np.sin(np.arange(1, N + 1) * k * np.pi / (N + 1))))


# -------------------------------------------------------------- schemes ----
class FTCS:
    """Scheme A.  Forward-Time Centred-Space (forward Euler on U' = L U):

        U^{n+1}_j = U^n_j + r (U^n_{j-1} - 2 U^n_j + U^n_{j+1}),  r = dt/h^2,
        with the two boundary values equal to the (zero) Dirichlet data.

    Stability guard (default on): rejects r above the exact finite-grid
    threshold ``r_sharp(N)``.  ``bypass_guard=True`` is reserved for the
    labelled instability experiments of exp03."""
    scheme = "FTCS"

    def __init__(self, N, h, dt, bypass_guard=False):
        self.N, self.h, self.dt = N, h, dt
        self.r = dt / h ** 2
        if not bypass_guard and self.r > r_sharp(N):
            raise ValueError(
                f"FTCS: r = {self.r:.6f} exceeds the finite-grid stability "
                f"limit {r_sharp(N):.6f} (N = {N}); pass bypass_guard=True "
                "only for a labelled instability experiment.")

    def run(self, u0, M, record=None):
        """Advance M full steps of size dt from u0.  Returns U^M (a new
        array).  ``record``: optional dict to receive copies {n: U^n} for
        n = 0..M (every step -- only for short runs)."""
        u = np.array(u0, dtype=float)
        if record is None:             # fast path: two pre-allocated buffers
            v = np.empty_like(u)
            r = self.r
            for _ in range(M):
                np.multiply(u, 1.0 - 2.0 * r, out=v)
                v[:-1] += r * u[1:]
                v[1:] += r * u[:-1]
                u, v = v, u
            return u.copy()
        rec = record                 # slow path: store every step (small M)
        rec[0] = u.copy()
        v = np.empty_like(u)
        r = self.r
        for n in range(1, M + 1):
            np.multiply(u, 1.0 - 2.0 * r, out=v)
            v[:-1] += r * u[1:]
            v[1:] += r * u[:-1]
            u, v = v, u
            rec[n] = u.copy()
        return u.copy()


class CrankNicolson:
    """Scheme B.  Trapezoidal rule on U' = L U (Crank--Nicolson):

        (I - (dt/2) L) U^{n+1} = (I + (dt/2) L) U^n.

    One sparse LU factorisation of (I - (dt/2) L) is built when dt is fixed
    and reused for every step.  Boundary enforcement: L already carries the
    zero Dirichlet data (interior unknowns only).  Start-up: none needed
    (one-step method)."""
    scheme = "CN"

    def __init__(self, N, h, dt):
        self.N, self.h, self.dt = N, h, dt
        self.r = dt / h ** 2
        L = lap_matrix(N, h, fmt="csc")
        I = sp.identity(N, format="csc", dtype=float)
        self.A = (I - 0.5 * dt * L).tocsc()
        self.lu = spla.splu(self.A)          # SuperLU, direct, no tolerance
        self.rhs = I + 0.5 * dt * L           # kept for inspection/audit

    def step(self, u):
        """One CN step.  RHS = (I + (dt/2) L) u is applied with the team's
        own stencil, not with the sparse matrix product."""
        return self.lu.solve(u + 0.5 * self.r * stencil(u))

    def run(self, u0, M, record=None):
        u = np.array(u0, dtype=float)
        if record is None:
            for _ in range(M):
                u = self.step(u)
            return u
        record[0] = u.copy()
        for n in range(1, M + 1):
            u = self.step(u)
            record[n] = u.copy()
        return u.copy()


class CNRannacher(CrankNicolson):
    """Scheme B with the Rannacher start-up: the first full interval
    [0, dt] is covered by two backward-Euler half steps of length dt/2,

        (I - (dt/2) L) U^{1/2} = U^0,   (I - (dt/2) L) U^1 = U^{1/2},

    then plain CN from t = dt onwards.  The half steps use the same matrix
    (I - (dt/2) L) as CN, so one factorisation serves the whole run.  The
    final time is unchanged.  (A documented modification of Scheme B, not a
    third scheme.)"""
    scheme = "CN-Rannacher"

    def run(self, u0, M, record=None):
        u = np.array(u0, dtype=float)
        if record is None:
            if M == 0:
                return u
            u = self.lu.solve(u)      # BE half step, t = dt/2
            u = self.lu.solve(u)      # BE half step, t = dt
            for _ in range(M - 1):
                u = self.step(u)
            return u
        record[0] = u.copy()
        if M == 0:
            return u
        u = self.lu.solve(u)          # BE half step, t = dt/2
        u = self.lu.solve(u)          # BE half step, t = dt
        record[1] = u.copy()
        for n in range(2, M + 1):
            u = self.step(u)
            record[n] = u.copy()
        return u.copy()


SCHEMES = {"FTCS": FTCS, "CN": CrankNicolson, "CN-Rannacher": CNRannacher}


def make_stepper(scheme, N, dt, bypass_guard=False):
    """Build the stepper for ``scheme`` in {'FTCS','CN','CN-Rannacher'}."""
    if scheme not in SCHEMES:
        raise KeyError(f"unknown scheme {scheme!r}; choose from {sorted(SCHEMES)}")
    _, h = grid(N)
    return SCHEMES[scheme](N, h, dt, bypass_guard=bypass_guard) \
        if scheme == "FTCS" else SCHEMES[scheme](N, h, dt)


def run_steps(scheme, u0, N, dt, M, record=None, bypass_guard=False):
    """M full steps of size dt (final time t_M = M dt exactly).  Used by the
    stability experiments, where r itself is the controlled factor."""
    return make_stepper(scheme, N, dt, bypass_guard).run(u0, M, record)


def solve_to_T(scheme, u0, N, T, M, record=None, bypass_guard=False):
    """Solve from t = 0 to t = T exactly: the time step is defined as
    dt = T/M, so M full uniform steps land on T with no shortened last
    step.  Returns (U(T), dt)."""
    if M < 1:
        raise ValueError("M must be a positive integer")
    dt = T / M
    uT = make_stepper(scheme, N, dt, bypass_guard).run(u0, M, record)
    return uT, dt


# ----------------------------------------------------------------- norms ----
def l2(e, h):
    """Mesh-scaled discrete L^2 norm  ||e||_{h,2} = (h sum e_j^2)^{1/2}."""
    return float(np.sqrt(h * np.sum(np.asarray(e) ** 2)))


def linf(e):
    """Maximum norm over the interior nodes."""
    return float(np.max(np.abs(e)))


def errors(u, u_ref, h):
    """(L2, Linf) norms of u - u_ref."""
    e = np.asarray(u) - np.asarray(u_ref)
    return l2(e, h), linf(e)


# ----------------------------------------------- positivity diagnostics ----
def step_matrix(scheme, N, r):
    """Dense one-step matrix S(r) of a scheme (positivity study, small N).
    FTCS: I + rT;  CN: (I - rT/2)^{-1} (I + rT/2);
    BE half step: (I - rT/2)^{-1};  BE: (I - rT)^{-1}."""
    T = np.zeros((N, N))
    idx = np.arange(N)
    T[idx, idx] = -2.0
    T[idx[:-1], idx[:-1] + 1] = 1.0
    T[idx[1:], idx[1:] - 1] = 1.0
    I = np.eye(N)
    if scheme == "FTCS":
        return I + r * T
    if scheme == "CN":
        return np.linalg.solve(I - 0.5 * r * T, I + 0.5 * r * T)
    if scheme == "BE-half":
        return np.linalg.inv(I - 0.5 * r * T)
    if scheme == "BE":
        return np.linalg.inv(I - r * T)
    raise KeyError(scheme)
