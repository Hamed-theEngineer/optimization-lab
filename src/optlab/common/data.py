from __future__ import annotations

import io
from pathlib import Path


def load_csv(filename: str, embedded: str | None = None, extra_dirs: tuple = ()):
    """Load a CSV from data/, ../data/, the Kaggle input folder, or an embedded string fallback."""
    import pandas as pd

    cands = [Path("data") / filename, Path("..") / "data" / filename] + [Path(d) / filename for d in extra_dirs]
    kin = Path("/kaggle/input")
    if kin.exists():
        cands += list(kin.glob(f"**/{filename}"))
    for p in cands:
        if p.exists():
            return pd.read_csv(p)
    if embedded is None:
        raise FileNotFoundError(filename)
    return pd.read_csv(io.StringIO(embedded))
