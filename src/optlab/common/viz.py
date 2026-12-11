from __future__ import annotations

BG, PANEL, INK, MUTED, ACCENT, PHEROMONE = "#0f1117", "#161a23", "#e6e9ef", "#9aa3b2", "#ff5c6c", "#5aa9ff"


def use_dark_theme() -> None:
    """Apply the Optimization Lab dark theme to every matplotlib figure, animation and saved image."""
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "figure.dpi": 100, "figure.facecolor": BG, "savefig.facecolor": BG, "axes.facecolor": PANEL,
        "axes.edgecolor": "#3a4152", "axes.labelcolor": INK, "axes.titlecolor": INK, "text.color": INK,
        "xtick.color": MUTED, "ytick.color": MUTED, "axes.grid": True, "grid.color": "#2a3142", "grid.alpha": 0.6,
        "legend.facecolor": PANEL, "legend.edgecolor": "#3a4152", "legend.labelcolor": INK,
    })


def plot_convergence(res: dict, baseline: float | None = None, ylabel: str = "objective", ax=None):
    import matplotlib.pyplot as plt

    if ax is None:
        _, ax = plt.subplots(figsize=(8, 4))
    ax.plot(res["iter_mean"], alpha=0.8, label="mean of candidates")
    ax.plot(res["best_so_far"], lw=2, color=ACCENT, label="best so far")
    if baseline is not None:
        ax.axhline(baseline, ls="--", color=MUTED, label=f"baseline ({baseline:.3g})")
    ax.set_xlabel("Iteration")
    ax.set_ylabel(ylabel)
    ax.legend()
    return ax


def save_gif(draw, n_frames: int, path, fps: int = 8, dpi: int = 60, figsize=(10, 4.6), hold: int = 10):
    """draw(fig, frame_index) repaints the figure; the last frame is held for `hold` frames."""
    import matplotlib.pyplot as plt
    from matplotlib import animation

    fig = plt.figure(figsize=figsize)
    frames = list(range(n_frames)) + [n_frames - 1] * hold
    ani = animation.FuncAnimation(fig, lambda i: draw(fig, frames[i]), frames=len(frames), interval=1000 / fps)
    ani.save(str(path), writer=animation.PillowWriter(fps=fps), dpi=dpi)
    plt.close(fig)
