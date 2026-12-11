"""Optional shared helpers for notebooks. Notebooks stay readable without them."""
from .data import load_csv
from .experiments import run_seeds, sweep
from .result import make_result, validate_result
from .viz import plot_convergence, save_gif, use_dark_theme

__all__ = ["load_csv", "run_seeds", "sweep", "make_result", "validate_result", "plot_convergence", "save_gif", "use_dark_theme"]
