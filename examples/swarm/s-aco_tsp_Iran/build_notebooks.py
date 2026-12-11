"""Generate notebook.ipynb (solutions) and notebook_student.ipynb (TODOs) for 01_aco_tsp_iran.

Algorithm: Simple-ACO (S-ACO, Dorigo & Stutzle 2004, ch. 1) adapted to the TSP:
pheromone-only construction, deposit after the tour (backward trip), evaporation every iteration.
Extension: beta > 0 adds the distance heuristic (= Ant System, Dorigo 1996).
"""
import nbformat as nbf
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CSV_TEXT = (ROOT / "data" / "iran_capitals.csv").read_text(encoding="utf-8")

def md(s): return nbf.v4.new_markdown_cell(s.strip("\n"))
def code(s): return nbf.v4.new_code_cell(s.strip("\n"))

PROBS_SOL = '''
def transition_probs(current, unvisited, tau, alpha, eta=None, beta=0.0):
    """S-ACO rule: P(i -> j) = tau_ij^alpha / sum_k tau_ik^alpha, k over unvisited cities.
    If beta > 0 the distance heuristic eta^beta is multiplied in (extension, section 5)."""
    unvisited = np.asarray(unvisited)
    w = tau[current, unvisited] ** alpha
    if beta > 0:
        w = w * eta[current, unvisited] ** beta
    return w / w.sum()
'''
PROBS_TODO = '''
def transition_probs(current, unvisited, tau, alpha, eta=None, beta=0.0):
    """S-ACO rule: P(i -> j) = tau_ij^alpha / sum_k tau_ik^alpha, k over unvisited cities.
    If beta > 0 the distance heuristic eta^beta is multiplied in (extension, section 5)."""
    unvisited = np.asarray(unvisited)
    # TODO 1: weight of every unvisited city from the pheromone only: tau_ij ** alpha
    w = None
    if beta > 0:
        w = w * eta[current, unvisited] ** beta   # extension, already provided
    # TODO 1 (continued): normalise the weights so that they sum to 1 and return them
    raise NotImplementedError("Fill in transition_probs")
'''
UPDATE_SOL = '''
def update_pheromone(tau, tours, lengths, rho, Q, deposit="quality"):
    """Evaporation on every edge, then each ant deposits pheromone on the edges of its closed tour.
    deposit="quality": Q / L_k (shorter tour = more pheromone).  deposit="constant": the same amount for every ant."""
    tau = (1.0 - rho) * tau
    mean_len = float(np.mean(lengths))
    for tour, L in zip(tours, lengths):
        amount = Q / L if deposit == "quality" else Q / mean_len
        for a, b in zip(tour, tour[1:] + tour[:1]):      # closed tour
            tau[a, b] += amount
            tau[b, a] += amount                           # symmetric TSP
    return tau
'''
UPDATE_TODO = '''
def update_pheromone(tau, tours, lengths, rho, Q, deposit="quality"):
    """Evaporation on every edge, then each ant deposits pheromone on the edges of its closed tour.
    deposit="quality": Q / L_k (shorter tour = more pheromone).  deposit="constant": the same amount for every ant."""
    mean_len = float(np.mean(lengths))
    # TODO 2a: evaporation   tau <- (1 - rho) * tau
    # TODO 2b: for every ant add `amount` to both tau[a, b] and tau[b, a] for each edge of its closed tour,
    #          with amount = Q / L (deposit == "quality") or Q / mean_len (deposit == "constant")
    raise NotImplementedError("Fill in update_pheromone")
'''

def build(student: bool):
    P = PROBS_TODO if student else PROBS_SOL
    U = UPDATE_TODO if student else UPDATE_SOL
    c = []
    version = ("**Student version**: fill in the cells marked `TODO` (2 functions). The solutions version is `notebook.ipynb`."
               if student else "**Instructor / solutions version.**")

    c.append(md(r"""
# Optimization Lab 01: TSP on Iran's 31 Provincial Capitals with Simple Ant Colony Optimization (S-ACO)
__VERSION__

**Goal:** find a short closed tour that visits all 31 provincial capitals of Iran exactly once, **starting and ending in Shiraz**, using **Simple-ACO (S-ACO)**, the didactic ant algorithm of Dorigo & Stützle (2004, chapter 1), adapted to the TSP.

**Notebook map**
1. Imports & configuration
2. Data preparation
3. Visualizing the data (map + distance matrix)
4. Deploying S-ACO from Shiraz
5. Reality check: baselines, the effect of heuristic information, experiments
6. Visualizing the process & final solution in a short video
7. Checkpoint questions
8. Improvement suggestions for the next steps

**Companion material:** `theory.md` (math, hand-worked 4-city example), `exercises.md` (paper practice).
""".replace("__VERSION__", version)))

    c.append(md("## 1. Imports & configuration"))
    c.append(code('''
import io, time
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import animation
from IPython.display import Image, display

SEED = 42                      # reproducibility: every run gives the same result
START_CITY = "Shiraz"          # tour starts and ends here
OUT_DIR = Path("outputs"); OUT_DIR.mkdir(exist_ok=True)
# Dark theme for every figure, GIF and saved image (set once, in code)
BG, PANEL, INK, MUTED, ACCENT, PHEROMONE = "#0f1117", "#161a23", "#e6e9ef", "#9aa3b2", "#ff5c6c", "#5aa9ff"
plt.rcParams.update({
    "figure.dpi": 100, "figure.facecolor": BG, "savefig.facecolor": BG, "axes.facecolor": PANEL,
    "axes.edgecolor": "#3a4152", "axes.labelcolor": INK, "axes.titlecolor": INK, "text.color": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.grid": True, "grid.color": "#2a3142", "grid.alpha": 0.6,
    "legend.facecolor": PANEL, "legend.edgecolor": "#3a4152", "legend.labelcolor": INK,
})
print("numpy", np.__version__, "| pandas", pd.__version__)
'''))

    c.append(md(r"""
## 2. Data preparation
We load the 31 provincial capitals (city, province, latitude, longitude).
The loader checks the Kaggle input folder and the local `data/` folder, and finally falls back to an embedded copy, so **Run All** works anywhere.
"""))
    c.append(code(f'''
EMBEDDED_CSV = """{CSV_TEXT}"""

def load_cities():
    candidates = [Path("data/iran_capitals.csv"), Path("../data/iran_capitals.csv")]
    if Path("/kaggle/input").exists():
        candidates += list(Path("/kaggle/input").glob("**/iran_capitals.csv"))
    for p in candidates:
        if p.exists():
            print("Loaded from", p)
            return pd.read_csv(p)
    print("Loaded from embedded copy")
    return pd.read_csv(io.StringIO(EMBEDDED_CSV))

cities = load_cities()
assert len(cities) == 31, "Iran has 31 provinces -> expect 31 capitals"
assert cities[["lat", "lon"]].notna().all().all()
START = int(cities.index[cities["city"] == START_CITY][0])
print(f"{{len(cities)}} cities | start = {{START_CITY}} (index {{START}})")
cities.head(10)
'''))

    c.append(md(r"""
## 3. Visualizing the data

### 3.1 Where are the cities?
No internet or basemap is needed; longitude/latitude already give a recognisable shape of Iran. The x-axis is scaled by cos(latitude) so distances look right.
"""))
    c.append(code('''
def plot_cities(ax, highlight=START):
    ax.scatter(cities.lon, cities.lat, s=40, zorder=3)
    ax.scatter(*cities.loc[highlight, ["lon", "lat"]], s=140, marker="*", color=ACCENT, zorder=4, label=START_CITY)
    for _, r in cities.iterrows():
        ax.annotate(r.city, (r.lon, r.lat), xytext=(3, 3), textcoords="offset points", fontsize=7)
    ax.set_aspect(1 / np.cos(np.deg2rad(cities.lat.mean())))
    ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude"); ax.legend(loc="lower left")

fig, ax = plt.subplots(figsize=(8, 7))
plot_cities(ax); ax.set_title("31 provincial capitals of Iran")
plt.show()
'''))

    c.append(md(r"""
### 3.2 Distance matrix
We use the **haversine** (great-circle) distance in km:

$$d_{ij} = 2R\arcsin\sqrt{\sin^2\!\tfrac{\Delta\varphi}{2} + \cos\varphi_i\cos\varphi_j\sin^2\!\tfrac{\Delta\lambda}{2}},\qquad R = 6371\text{ km}$$

These are straight-line distances, not road distances (see the next-steps section).
"""))
    c.append(code('''
def haversine_matrix(lat, lon, R=6371.0):
    phi, lam = np.deg2rad(lat)[:, None], np.deg2rad(lon)[:, None]
    dphi, dlam = phi - phi.T, lam - lam.T
    a = np.sin(dphi / 2) ** 2 + np.cos(phi) * np.cos(phi.T) * np.sin(dlam / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(a))

D = haversine_matrix(cities.lat.values, cities.lon.values)
n = len(D)
assert np.allclose(D, D.T) and np.allclose(np.diag(D), 0)

dist_df = pd.DataFrame(D, index=cities.city, columns=cities.city).round(0).astype(int)
print("Tehran -> Shiraz:", dist_df.loc["Tehran", "Shiraz"], "km (sanity check: roughly 680 km straight line)")
dist_df.iloc[:6, :6]
'''))
    c.append(code('''
fig, ax = plt.subplots(figsize=(9, 8))
im = ax.imshow(D, cmap="viridis")
ax.set_xticks(range(n)); ax.set_yticks(range(n))
ax.set_xticklabels(cities.city, rotation=90, fontsize=6); ax.set_yticklabels(cities.city, fontsize=6)
ax.grid(False); fig.colorbar(im, label="km"); ax.set_title("Distance matrix (km)")
plt.show()
'''))

    c.append(md(r"""
## 4. Deploying S-ACO in search of the most efficient solution (beginning point: Shiraz)

### 4.1 What S-ACO is (and what we adapt)
S-ACO (Dorigo & Stützle, 2004, ch. 1) is the simplest ACO algorithm. Its three ingredients:

1. **Probabilistic forward construction using pheromone only.** An ant at city $i$ picks an unvisited city $j$ with probability
$$P_{ij} = \frac{\tau_{ij}^{\alpha}}{\sum_{k\in\text{unvisited}}\tau_{ik}^{\alpha}}$$
No distance information is used; forward ants deposit nothing while walking.
2. **Backward pheromone deposit.** After an ant has finished, it deposits pheromone on the edges of its tour, proportional to solution quality: $\Delta\tau_{ij}^{(a)} = Q/L_a$.
3. **Evaporation at every iteration:** $\tau_{ij}\leftarrow(1-\rho)\,\tau_{ij}$.

**Adaptation to the TSP.** The original is formulated for shortest paths between a source and a destination. On the TSP, ants must visit every city once, so we replace the path-building rule by "choose among unvisited cities", the tour is closed back to Shiraz, and loop elimination is unnecessary because ants never revisit a city.

### 4.2 Building blocks
"""))
    c.append(code(P))
    c.append(code('''
def construct_tour(start, tau, eta, alpha, beta, rng):
    """One ant: start at `start`, visit every city once (the return leg is added by tour_length)."""
    tour, unvisited = [start], [i for i in range(len(tau)) if i != start]
    while unvisited:
        p = transition_probs(tour[-1], unvisited, tau, alpha, eta, beta)
        nxt = int(rng.choice(unvisited, p=p))
        tour.append(nxt); unvisited.remove(nxt)
    return tour

def tour_length(tour, D):
    """Length of the CLOSED tour (returns to the first city)."""
    return float(sum(D[a, b] for a, b in zip(tour, tour[1:] + tour[:1])))
'''))
    c.append(code(U))
    c.append(md("### 4.3 The main loop"))
    c.append(code('''
def run_aco(D, start, n_ants=30, n_iter=200, alpha=1.0, beta=0.0, rho=0.1,
            Q=10_000.0, tau0=0.1, deposit="quality", seed=SEED):
    """beta = 0  -> literal S-ACO (pheromone only).  beta > 0 -> adds the distance heuristic (Ant System)."""
    rng = np.random.default_rng(seed)
    n = len(D)
    eta = 1.0 / (D + np.eye(n))            # +eye avoids division by zero on the diagonal (never used)
    tau = np.full((n, n), tau0)

    best_tour, best_len = None, np.inf
    hist = dict(best_so_far=[], iter_best=[], iter_mean=[], tau=[], best_tour=[])
    for it in range(n_iter):
        tours = [construct_tour(start, tau, eta, alpha, beta, rng) for _ in range(n_ants)]
        lengths = [tour_length(t, D) for t in tours]
        k = int(np.argmin(lengths))
        if lengths[k] < best_len:
            best_len, best_tour = lengths[k], tours[k][:]
        tau = update_pheromone(tau, tours, lengths, rho, Q, deposit)
        hist["best_so_far"].append(best_len); hist["iter_best"].append(lengths[k])
        hist["iter_mean"].append(float(np.mean(lengths)))
        hist["tau"].append(tau.copy()); hist["best_tour"].append(best_tour[:])
    return dict(best_tour=best_tour, best_len=best_len, hist=hist,
                params=dict(n_ants=n_ants, n_iter=n_iter, alpha=alpha, beta=beta, rho=rho, Q=Q, tau0=tau0, deposit=deposit, seed=seed))
'''))
    c.append(md("### 4.4 Run S-ACO (pheromone only, `beta = 0`) from Shiraz"))
    c.append(code('''
t0 = time.time()
result_saco = run_aco(D, START, beta=0.0)
print(f"S-ACO finished in {time.time() - t0:.1f}s | best tour: {result_saco['best_len']:.0f} km")
route = [cities.city[i] for i in result_saco["best_tour"]] + [cities.city[START]]
print(" -> ".join(route))
'''))

    c.append(md(r"""
## 5. Reality check: baselines, heuristic information, experiments

### 5.1 Convergence of S-ACO and two baselines
Are the colony's tours any good? Two reference points: the **mean of the very first ants** (pure random tours) and the **nearest-neighbour** rule (always go to the closest unvisited city).
"""))
    c.append(code('''
def nearest_neighbour(D, start):
    tour, left = [start], set(range(len(D))) - {start}
    while left:
        nxt = min(left, key=lambda j: D[tour[-1], j]); tour.append(nxt); left.remove(nxt)
    return tour

nn_len = tour_length(nearest_neighbour(D, START), D)
h = result_saco["hist"]
random_len = h["iter_mean"][0]          # first iteration: pheromone is uniform -> random tours

fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(h["iter_mean"], label="mean of ants (per iteration)", alpha=0.8)
ax.plot(h["best_so_far"], label="S-ACO best so far", lw=2, color=ACCENT)
ax.axhline(nn_len, ls="--", color=MUTED, label=f"nearest neighbour ({nn_len:.0f} km)")
ax.set_xlabel("Iteration"); ax.set_ylabel("Tour length (km)"); ax.legend(); ax.set_title("S-ACO convergence (pheromone only)")
plt.show()
print(f"random tours: ~{random_len:.0f} km | S-ACO: {result_saco['best_len']:.0f} km | nearest neighbour: {nn_len:.0f} km")
'''))
    c.append(md(r"""
**Reading the plot.** S-ACO clearly *learns* (the colony average falls), but a ten-line greedy rule beats it. That is not a bug: pure S-ACO has **no distance information**; it only reinforces whole tours, and with 31 cities there are about $10^{32}$ of them. Pheromone alone is a weak signal at this size.

### 5.2 Extension: add heuristic information (`beta > 0`)
Multiply the pheromone weight by $\eta_{ij}^{\beta}$ with $\eta_{ij}=1/d_{ij}$:
$$P_{ij} = \frac{\tau_{ij}^{\alpha}\,\eta_{ij}^{\beta}}{\sum_{k}\tau_{ik}^{\alpha}\,\eta_{ik}^{\beta}}$$
This is exactly Dorigo's **Ant System** (1996). Nothing else changes.
"""))
    c.append(code('''
result_as = run_aco(D, START, beta=2.0)
summary = pd.DataFrame({
    "method": ["random tours (first ants)", "S-ACO (beta = 0)", "nearest neighbour", "S-ACO + heuristic (beta = 2)"],
    "tour_km": [random_len, result_saco["best_len"], nn_len, result_as["best_len"]],
}).round(0)
summary["vs_nearest_neighbour_%"] = (100 * (1 - summary.tour_km / nn_len)).round(1)
display(summary)
route = [cities.city[i] for i in result_as["best_tour"]] + [cities.city[START]]
print(" -> ".join(route))
'''))
    c.append(md(r"""
### 5.3 Experiments (several seeds, because ACO is stochastic)
**(a) Sweep of `beta`.** `beta = 0` is literal S-ACO, larger values trust distances more.
**(b) Deposit rule for S-ACO.** The book's experiments show that depositing in proportion to *solution quality* matters; we compare it with a *constant* deposit.
Grids are small so the notebook stays fast on Kaggle.
"""))
    c.append(code('''
def experiment(label, settings, seeds=(0, 1, 2), n_iter=80, n_ants=20):
    rows = []
    for name, kw in settings:
        lens = [run_aco(D, START, n_iter=n_iter, n_ants=n_ants, seed=s, **kw)["best_len"] for s in seeds]
        rows.append({label: name, "mean_km": np.mean(lens), "best_km": np.min(lens), "std_km": np.std(lens)})
    df = pd.DataFrame(rows)
    df[["mean_km", "best_km", "std_km"]] = df[["mean_km", "best_km", "std_km"]].round(0)
    return df

display(experiment("beta", [(b, dict(beta=b)) for b in (0.0, 1.0, 2.0, 4.0)]))
display(experiment("deposit (S-ACO)", [("quality  Q/L", dict(deposit="quality")), ("constant", dict(deposit="constant"))]))
'''))
    c.append(md("**Reading the tables:** adding even a little distance information (`beta` = 1) halves the tour length; `beta` above 2 gives smaller gains. Quality-proportional deposits help S-ACO, but far less than heuristic information does."))

    c.append(md(r"""
## 6. Visualizing the process & final solution in a short video
Left: the pheromone map (darker/thicker = more pheromone, scaled per frame) and the best tour found so far. Right: the convergence curve.
We render two videos: pure **S-ACO**, and **S-ACO + heuristic**. The last frames hold on the final solution.
"""))
    c.append(code('''
def make_video(result, cities, gif_path, mp4_path=None, step=5, hold=10, fps=8, label="S-ACO", dpi=60):
    h, n = result["hist"], len(cities)
    xy = cities[["lon", "lat"]].values
    iters = list(range(0, len(h["tau"]), step)) + [len(h["tau"]) - 1] * hold
    fig, (ax, axc) = plt.subplots(1, 2, figsize=(12, 5.5), gridspec_kw=dict(width_ratios=[1.2, 1]))
    asp = 1 / np.cos(np.deg2rad(cities.lat.mean()))
    iu = np.triu_indices(n, 1)

    def draw(frame):
        it = iters[frame]
        ax.clear(); axc.clear()
        tau = h["tau"][it]; vals = tau[iu]
        norm = (tau - vals.min()) / (vals.max() - vals.min() + 1e-12)
        for i, j in zip(*iu):
            w = norm[i, j]
            if w > 0.2:
                ax.plot(*xy[[i, j]].T, color=PHEROMONE, alpha=min(0.8, w), lw=0.3 + 2.5 * w, zorder=1)
        bt = h["best_tour"][it]; closed = bt + bt[:1]
        ax.plot(*xy[closed].T, color=ACCENT, lw=1.6, zorder=2)
        ax.scatter(*xy.T, s=25, color=INK, zorder=3)
        ax.scatter(*xy[START], s=160, marker="*", color="gold", edgecolor=INK, zorder=4)
        ax.set_aspect(asp); ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
        ax.set_title(f"{label} | iteration {it + 1} | best tour {h['best_so_far'][it]:.0f} km")
        axc.plot(h["iter_mean"][:it + 1], alpha=0.7, label="mean of ants")
        axc.plot(h["best_so_far"][:it + 1], color=ACCENT, lw=2, label="best so far")
        axc.set_xlim(0, len(h["tau"])); axc.set_ylim(min(h["best_so_far"]) * 0.9, max(h["iter_mean"]) * 1.03)
        axc.set_xlabel("Iteration"); axc.set_ylabel("km"); axc.legend(loc="upper right")

    ani = animation.FuncAnimation(fig, draw, frames=len(iters), interval=1000 / fps)
    ani.save(gif_path, writer=animation.PillowWriter(fps=fps), dpi=dpi)
    if mp4_path is not None:
        try:
            ani.save(mp4_path, writer=animation.FFMpegWriter(fps=fps), dpi=100)
        except Exception as e:                       # ffmpeg missing -> GIF is enough
            print("MP4 skipped:", type(e).__name__)
    plt.close(fig)

make_video(result_saco, cities, OUT_DIR / "saco_iran.gif", OUT_DIR / "saco_iran.mp4", label="S-ACO (pheromone only)")
display(Image(filename=str(OUT_DIR / "saco_iran.gif")))
'''))
    c.append(code('''
make_video(result_as, cities, OUT_DIR / "saco_heuristic_iran.gif", OUT_DIR / "saco_heuristic_iran.mp4", label="S-ACO + heuristic")
display(Image(filename=str(OUT_DIR / "saco_heuristic_iran.gif")))
'''))
    c.append(md("### Final solutions side by side"))
    c.append(code('''
fig, axes = plt.subplots(1, 2, figsize=(14, 6.5))
for ax, res, title in [(axes[0], result_saco, "S-ACO (pheromone only)"), (axes[1], result_as, "S-ACO + heuristic")]:
    closed = res["best_tour"] + res["best_tour"][:1]
    ax.plot(cities.lon[closed], cities.lat[closed], "-", color=ACCENT, lw=1.6, zorder=2)
    ax.scatter(cities.lon, cities.lat, s=25, color=INK, zorder=3)
    ax.scatter(*cities.loc[START, ["lon", "lat"]], s=160, marker="*", color="gold", edgecolor=INK, zorder=4)
    for order, idx in enumerate(res["best_tour"]):
        ax.annotate(str(order), (cities.lon[idx], cities.lat[idx]), xytext=(4, 4), textcoords="offset points", fontsize=7, weight="bold")
    ax.set_aspect(1 / np.cos(np.deg2rad(cities.lat.mean()))); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"{title}: {res['best_len']:.0f} km")
plt.tight_layout(); plt.savefig(OUT_DIR / "final_tours.png", dpi=150, bbox_inches="tight"); plt.show()
'''))

    c.append(md(r"""
## 7. Checkpoint questions
1. With 31 cities and a fixed start, how many distinct closed tours exist for a symmetric TSP? Why is brute force hopeless?
2. Why does pure S-ACO lose to nearest neighbour here, although it clearly learns? What information is it missing?
3. In the `beta` sweep, why is the jump from `beta = 0` to `beta = 1` so large?
4. What does evaporation do for S-ACO? What would happen with `rho = 0` or `rho = 1`?
5. Why do we average over several seeds before drawing conclusions?
6. Replace haversine by road distances. Would you expect the best tour to change? Why?

*Answers for instructors: `solutions.md`.*
"""))

    c.append(md(r"""
## 8. Improvement suggestions for the next steps

**Algorithm ladder (one new example each, same template)**
1. **Ant System** as its own lab (this notebook's `beta > 0`), then **Elitist AS**, **Rank-based AS**, **MAX-MIN AS** and **Ant Colony System**. Each adds one idea, and students can see what it fixes.
2. **S-ACO on its home turf:** a shortest-path lab on a small graph (source to destination, backward ants, loop elimination), where S-ACO works as designed.
3. **Hybrid:** ACO plus **2-opt / Or-opt local search**; usually the biggest quality jump for the least code.

**Rigor and measurement**
4. **Optimal reference:** solve the 31-city TSP exactly (e.g. MILP with subtour elimination or OR-Tools) and report the **gap to optimum** instead of only comparing methods with each other.
5. **Statistics:** 30 seeds per setting, boxplots, a nonparametric test; add an **evaluation-budget** axis (tours constructed) so methods are compared fairly.
6. **Road distances** (or travel times) as a second matrix to show how the metric changes the optimal tour.

**Teaching quality**
7. **Auto-checks for the student notebook:** assertions that test each TODO function (for example the probabilities sum to 1 on the 4-city example from `theory.md`).
8. **Interactive playground** with `ipywidgets` sliders for alpha, beta, rho and number of ants.
9. **A quiz per lab** and a short "ant trace" worksheet for the paper side.

**Engineering**
10. **Unit tests plus CI:** a GitHub Action that executes every notebook headlessly, so no example in the repo can silently break.
11. **Shared benchmark table** across all labs (same instances, same budget), the seed of the open database's leaderboard.
"""))

    nb = nbf.v4.new_notebook()
    nb.cells = c
    nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                   "language_info": {"name": "python"}}
    return nb

nbf.write(build(False), ROOT / "notebook.ipynb")
nbf.write(build(True), ROOT / "notebook_student.ipynb")
print("notebooks written")
