"""The Result contract every algorithm example returns, so shared tooling works for any algorithm."""
from __future__ import annotations

REQUIRED = ("best_so_far", "iter_mean", "best_solution", "best_value")


def make_result(best_so_far, iter_mean, best_solution, best_value=None, snapshots=None, params=None) -> dict:
    """best_so_far / iter_mean: one float per iteration. snapshots: optional per-iteration state for animations."""
    return {
        "best_so_far": list(best_so_far),
        "iter_mean": list(iter_mean),
        "best_solution": best_solution,
        "best_value": float(best_value if best_value is not None else best_so_far[-1]),
        "snapshots": snapshots or [],
        "params": params or {},
    }


def validate_result(res: dict) -> list[str]:
    errs = [f"missing key: {k}" for k in REQUIRED if k not in res]
    if errs:
        return errs
    if len(res["best_so_far"]) != len(res["iter_mean"]):
        errs.append("best_so_far and iter_mean must have the same length")
    bs = res["best_so_far"]
    if any(b2 > b1 + 1e-12 for b1, b2 in zip(bs, bs[1:])):
        errs.append("best_so_far must be non-increasing (minimization)")
    return errs
