"""Helpers for an example's selfcheck.py: prove that the hand-worked numbers in theory.md match the notebook code."""
from __future__ import annotations

from pathlib import Path

import nbformat


def load_notebook_functions(notebook: str | Path, names: list[str], extra_ns: dict | None = None) -> dict:
    """Execute only the code cells that define one of `names` and return the namespace.

    The cells must be self-contained definitions (imports inside the cell or numpy as np).
    """
    import numpy as np

    ns: dict = {"np": np, "numpy": np, "SEED": 42}
    ns.update(extra_ns or {})
    nb = nbformat.read(str(notebook), as_version=4)
    found = set()
    for cell in nb.cells:
        if cell.cell_type != "code":
            continue
        hit = [n for n in names if f"def {n}(" in cell.source]
        if hit:
            exec(compile(cell.source, f"<{notebook}>", "exec"), ns)
            found.update(hit)
    missing = set(names) - found
    if missing:
        raise AssertionError(f"functions not found in notebook: {sorted(missing)}")
    return ns


def approx(a, b, tol: float = 1e-3) -> bool:
    return abs(a - b) <= tol
