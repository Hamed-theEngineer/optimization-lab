# Theory: Simple Ant Colony Optimization (S-ACO) for the TSP

## 1. The problem
Given `n` cities and distances `d_ij`, find the shortest **closed tour** that visits every city exactly once.
Here `n = 31` (Iran's provincial capitals) and every tour starts and ends in **Shiraz**.

With a fixed start and a symmetric distance matrix there are `(n-1)!/2` distinct tours:

| n | tours |
|---|-------|
| 4 | 3 |
| 5 | 12 |
| 10 | 181,440 |
| 31 | about 1.3 x 10^32 |

Brute force is impossible for n = 31, which is why we use a heuristic.

## 2. The idea
Real ants leave **pheromone** on the paths they walk. Shorter paths are completed faster, get reinforced more often, and attract more ants. Pheromone also **evaporates**, so bad choices are slowly forgotten.

## 3. What S-ACO is
**Simple-ACO (S-ACO)** is the didactic ant algorithm introduced by Dorigo and Stuetzle (*Ant Colony Optimization*, MIT Press, 2004, chapter 1) to study the core mechanisms of ACO on shortest-path problems. It has three ingredients:

1. **Probabilistic forward construction, pheromone only.** No distance information is used when choosing the next node. Forward ants deposit nothing.
2. **Backward pheromone deposit** after the solution is complete, proportional to solution quality.
3. **Evaporation** at every iteration.

### Adaptation to the TSP (what this lab does)
The original S-ACO builds paths from a source to a destination, with loop elimination. For the TSP we:
- choose the next city among the **unvisited** cities (so loops cannot occur and loop elimination is not needed),
- close the tour back to the start city (Shiraz),
- deposit on every edge of the closed tour.

### Equations

**Transition rule** (ant in city `i`, `U` = unvisited cities):

```
                 tau_ij^alpha
P_ij  =  ------------------------------
          sum over k in U of tau_ik^alpha
```

**Pheromone update**, once per iteration after all ants have finished:

```
tau_ij  <-  (1 - rho) * tau_ij  +  sum over ants a of  delta_a(i,j)

delta_a(i,j) = Q / L_a   if ant a used edge (i,j),  else 0        (quality-based deposit)
```
A **constant deposit** variant gives every ant the same amount (here `Q / mean(L)`). The book's experiments show that quality-based deposits work better.

| Symbol | Meaning | Effect |
|---|---|---|
| `alpha` | weight of pheromone | high = follow the crowd, risk of premature convergence |
| `rho` | evaporation rate in (0, 1] | near 0 = never forget, near 1 = never remember |
| `Q` | deposit constant | scales how much a good tour reinforces |
| `L_a` | length of ant a's closed tour | shorter tour = larger deposit |
| `tau_0` | initial pheromone, equal on all edges | the first iteration is a uniformly random walk |

## 4. Algorithm
```
initialise tau_ij = tau_0 for all edges
repeat for each iteration:
    for each ant:
        start at Shiraz
        while unvisited cities remain:
            choose next city with the S-ACO transition rule
        close the tour, compute its length L
    keep track of the best tour found so far
    evaporate pheromone, then let every ant deposit Q / L on its tour
return the best tour
```
Cost per iteration: `O(m * n^2)` for `m` ants and `n` cities.

## 5. Hand-worked example (4 cities, S-ACO)

Cities A, B, C, D (start at A), symmetric distances:

| | A | B | C | D |
|---|---|---|---|---|
| A | 0 | 2 | 4 | 5 |
| B | 2 | 0 | 3 | 6 |
| C | 4 | 3 | 0 | 2 |
| D | 5 | 6 | 2 | 0 |

Parameters: `alpha = 1`, `rho = 0.5`, `Q = 10`, `tau_0 = 1` on all edges.

**Step 0: brute force (only 3 tours).**
- A-B-C-D-A = 2 + 3 + 2 + 5 = **12** (optimal)
- A-B-D-C-A = 2 + 6 + 2 + 4 = 14
- A-C-B-D-A = 4 + 3 + 6 + 5 = 18

**Step 1: first move from A.** All `tau = 1`, so each city has weight 1: `P(B) = P(C) = P(D) = 1/3`. Distances play no role in S-ACO.

**Step 2: suppose the ant picks B, then C.** From B, unvisited = {C, D}, both with weight 1: `P = 1/2` each. After C, only D remains (forced), then the ant returns to A.
Tour A-B-C-D-A, `L = 12`.

**Step 3: pheromone update (only this ant, for simplicity).**
Deposit = `Q / L = 10 / 12 = 0.8333`.
- Used edges AB, BC, CD, DA: `tau = (1 - 0.5) * 1 + 0.8333 = 1.3333`
- Unused edges AC, BD: `tau = 0.5 * 1 = 0.5`

**Step 4: how does the next decision at A change?** Weights `tau^1`: B `1.3333`, C `0.5`, D `1.3333`; sum = `3.1667`.

| next | before | after |
|---|---|---|
| B | 0.333 | **0.421** |
| C | 0.333 | 0.158 |
| D | 0.333 | **0.421** |

D is reinforced as well because the tour closes with D back to A. S-ACO reinforces whole tours, not individual good edges, which is why it learns slowly on larger problems.

## 6. Extension: adding heuristic information (beta > 0)
Multiplying the weight by a distance heuristic `eta_ij = 1 / d_ij` gives

```
                tau_ij^alpha * eta_ij^beta
P_ij  =  ----------------------------------------
          sum over k in U of tau_ik^alpha * eta_ik^beta
```

With `beta > 0` this is Dorigo's **Ant System** (1996). In the notebook it is the same code with `beta = 2`.

Same 4-city instance, `alpha = 1`, `beta = 2`, `tau = 1`: `eta_AB = 0.5`, `eta_AC = 0.25`, `eta_AD = 0.2`; weights `eta^2` = `0.25`, `0.0625`, `0.04`; sum `0.3525`.

| next | S-ACO (beta = 0) | with heuristic (beta = 2) |
|---|---|---|
| B | 0.333 | **0.709** |
| C | 0.333 | 0.177 |
| D | 0.333 | 0.113 |

After the pheromone update of Step 3 (`tau_AB = tau_AD = 1.3333`, `tau_AC = 0.5`), the weights become `0.3333`, `0.03125`, `0.0533` (sum `0.4179`) and the probabilities `0.798`, `0.075`, `0.128`.

## 7. What the Iran experiment shows
On the 31 capitals, pure S-ACO learns (the colony average falls) but ends far worse than the simple nearest-neighbour rule, because with about 10^32 tours, rewarding whole tours is a very weak signal. Adding the distance heuristic is what makes the colony competitive. Measured results are in the notebook and in the example README.

## 8. Common pitfalls
- **Premature convergence:** large `alpha` or tiny `rho` locks all ants onto one early tour.
- **No learning:** `rho` too large, or `Q` too small compared with `tau_0`.
- **One run proves nothing:** ACO is stochastic. Compare over several seeds.
- **Scale of `Q`:** deposits `Q / L` must be comparable to `tau_0`, otherwise pheromone never matters (or never fades).
- **No optimality guarantee:** ACO returns a good tour, not a proven shortest one.
- **Mislabeling:** S-ACO is pheromone-only. Once `beta > 0` the algorithm is Ant System.

## 9. Further reading
- M. Dorigo and T. Stuetzle, *Ant Colony Optimization*, MIT Press, 2004 (S-ACO in chapter 1).
- M. Dorigo, V. Maniezzo, A. Colorni, "Ant System: Optimization by a Colony of Cooperating Agents", IEEE Trans. SMC-B, 1996.
