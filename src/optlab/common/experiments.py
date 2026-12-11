from __future__ import annotations


def run_seeds(fn, seeds=(0, 1, 2), **kw) -> list[dict]:
    """Run fn(seed=s, **kw) for each seed. Stochastic algorithms need several seeds."""
    return [fn(seed=s, **kw) for s in seeds]


def sweep(label: str, settings, fn, seeds=(0, 1, 2), value_key: str = "best_value"):
    """settings: iterable of (name, kwargs). Returns a DataFrame with mean/best/std over seeds."""
    import numpy as np
    import pandas as pd

    rows = []
    for name, kw in settings:
        vals = [r[value_key] for r in run_seeds(fn, seeds, **kw)]
        rows.append({label: name, "mean": float(np.mean(vals)), "best": float(np.min(vals)), "std": float(np.std(vals))})
    return pd.DataFrame(rows)
