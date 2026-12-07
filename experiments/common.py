"""Shared utilities for the experiment scripts (Team O, Project 3)."""
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "code"))

FIGURES = os.path.join(ROOT, "figures")
os.makedirs(FIGURES, exist_ok=True)

# ------------------------------------------------------------------ fitting
def fit_order(xs, es):
    """Least-squares slope of log(e) against log(x).  Returns (order, max
    |residual| in log10)."""
    xs = np.asarray(xs, float)
    es = np.asarray(es, float)
    good = es > 0
    p = np.polyfit(np.log(xs[good]), np.log(es[good]), 1)
    resid = np.log(es[good]) - np.polyval(p, np.log(xs[good]))
    return float(p[0]), float(np.abs(resid).max() / np.log(10.0))


def fit_standard_error(xs, es):
    """Standard error of the log--log least-squares slope.

    With y_i = log(e_i), x_i = log(x_i), the usual unbiased residual
    variance is SSE/(n-2), so Var(slope) = SSE/(n-2) / sum((x-xbar)^2).
    The value is NaN when fewer than three positive points are available.
    """
    xs = np.asarray(xs, float)
    es = np.asarray(es, float)
    good = es > 0
    x = np.log(xs[good])
    y = np.log(es[good])
    n = len(x)
    if n < 3:
        return float("nan")
    p = np.polyfit(x, y, 1)
    residual = y - np.polyval(p, x)
    sxx = float(np.sum((x - x.mean()) ** 2))
    if sxx == 0:
        return float("nan")
    return float(np.sqrt(np.sum(residual ** 2) / (n - 2) / sxx))


def pairwise(es):
    """Pairwise orders p_i = log2(e_{i-1}/e_i); first entry is None."""
    es = [float(e) for e in es]
    return [None] + [float(np.log2(a / b)) if b > 0 and a > 0 else None
                     for a, b in zip(es[:-1], es[1:])]


# ------------------------------------------------------------------ results
def _results_path():
    return os.path.join(FIGURES, "results.json")


def load_results():
    path = _results_path()
    if os.path.exists(path):
        with open(path) as fh:
            return json.load(fh)
    return {}


def _json_safe(value):
    """Convert NumPy scalars and non-finite values to strict JSON values."""
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    if isinstance(value, np.ndarray):
        return _json_safe(value.tolist())
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        v = float(value)
        return v if np.isfinite(v) else None
    if isinstance(value, (np.bool_,)):
        return bool(value)
    return value


def _write_results(res):
    res = _json_safe(res)
    with open(_results_path(), "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2, allow_nan=False)
    return res


def _metadata():
    import scipy
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
                                capture_output=True, text=True).stdout.strip()
        # Generated figures/tables/PDFs change during a normal run.  Track dirt
        # in the source/evidence inputs separately so the flag remains useful.
        status = subprocess.run([
            "git", "status", "--porcelain", "--untracked-files=all", "--", ".",
            ":(exclude)figures/**", ":(exclude)report/tables/**",
            ":(exclude)deliverables/**", ":(exclude)report/main.pdf",
            ":(exclude)slides/Team_O.pdf", ":(exclude).audit/**"],
            cwd=ROOT, check=True, capture_output=True, text=True).stdout
        source_dirty = bool(status.strip())
    except (OSError, subprocess.CalledProcessError):
        commit = "unknown (not a git checkout)"
        source_dirty = None
    return {"run_started_utc": os.environ.get(
                "TEAMO_RUN_STARTED_UTC", datetime.now(timezone.utc).isoformat()),
            "metadata_updated_utc": datetime.now(timezone.utc).isoformat(),
            "git_commit": commit,
            "git_source_dirty": source_dirty,
            "python": platform.python_version(),
            "numpy": np.__version__, "scipy": scipy.__version__,
            "platform": platform.platform(),
            "processor": platform.processor() or os.environ.get("PROCESSOR_IDENTIFIER", "unknown"),
            "command": "python code/run_all.py"}


def merge_results(update):
    res = load_results()
    res.update(update)
    res["_meta"] = _metadata()
    return _write_results(res)


def registry(exp_id, **fields):
    """Add one experiment-table record (Tutorial 12 checklist columns)."""
    res = load_results()
    reg = res.setdefault("experiments", {})
    rec = reg.get(exp_id, {})
    rec.update(fields)
    rec["script"] = f"experiments/{exp_id}.py"
    reg[exp_id] = rec
    res["_meta"] = _metadata()
    _write_results(res)


# ------------------------------------------------------------------ numbers
def bisect_threshold(f, lo, hi, iters=100):
    """Largest x in [lo, hi] with f(x) >= 0, for a decreasing f
    (f(lo) >= 0 > f(hi))."""
    assert f(lo) >= 0.0 and f(hi) < 0.0, "bracket not valid"
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if f(mid) >= 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ------------------------------------------------------------------ figures
def style():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.size": 9.0,
        "axes.titlesize": 9.5,
        "axes.labelsize": 9.0,
        "legend.fontsize": 7.8,
        "xtick.labelsize": 8.0,
        "ytick.labelsize": 8.0,
        "axes.grid": True,
        "grid.alpha": 0.28,
        "grid.linewidth": 0.5,
        "legend.frameon": False,
        "figure.dpi": 110,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
    return plt


def colors(k):
    """k distinct colours from the viridis colormap."""
    import matplotlib.pyplot as plt
    return [plt.cm.viridis(c) for c in np.linspace(0.08, 0.92, max(k, 1))]


def savefig(fig, name):
    path = os.path.join(FIGURES, name)
    fig.savefig(path)
    import matplotlib.pyplot as plt
    plt.close(fig)
    print(f"  figure -> figures/{name}")
    return path
