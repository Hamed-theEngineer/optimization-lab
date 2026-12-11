# Solutions (instructors)

## Paper exercises

**1. Counting.** `(n-1)!/2`. For n = 5: `4!/2 = 12`. For n = 31: `30!/2 = 1.33 x 10^32`.

**2. S-ACO transition probabilities.**
(a) `alpha = 1`: weights 2, 1, 0.5; sum 3.5 -> P(B) = 0.571, P(C) = 0.286, P(D) = 0.143.
(b) `alpha = 2`: weights 4, 1, 0.25; sum 5.25 -> P(B) = 0.762, P(C) = 0.190, P(D) = 0.048. A larger `alpha` sharpens the preference for the strongest trail.

**3. Evaporation.** `2 * (1 - 0.3)^3 = 2 * 0.343 = 0.686`.

**4. Deposit rules.**
(a) Quality: ant 1 `10 / 12 = 0.833`, ant 2 `10 / 14 = 0.714` per edge.
(b) Constant: mean length 13, so both ants deposit `10 / 13 = 0.769` per edge.

**5. Two ants.** Evaporation first: every edge `0.5 * 1 = 0.5`.
Ant 1 (L = 12, deposit 0.8333) uses AB, BC, CD, DA. Ant 2 (L = 14, deposit 0.7143) uses AB, BD, DC, CA.

| edge | evaporated | ant 1 | ant 2 | final tau |
|---|---|---|---|---|
| AB | 0.5 | 0.8333 | 0.7143 | **2.0476** |
| BC | 0.5 | 0.8333 | 0 | 1.3333 |
| CD | 0.5 | 0.8333 | 0.7143 | **2.0476** |
| DA | 0.5 | 0.8333 | 0 | 1.3333 |
| BD | 0.5 | 0 | 0.7143 | 1.2143 |
| CA | 0.5 | 0 | 0.7143 | 1.2143 |

Edges used by both ants (AB, CD) become the most attractive: the reinforcement effect.

**6. Conceptual.**
(a) `rho = 0`: nothing is forgotten, early (possibly bad) choices stay forever, premature convergence.
(b) `rho = 1`: all memory is erased every iteration; only the latest deposits count, so learning does not accumulate.
(c) `alpha = 0`: pheromone is ignored, every choice is uniform, the search is a pure random walk with no learning. (a) and (c) are the most dangerous for quality.

**7. Heuristic extension.** Weights `eta^2`: 0.25, 0.0625, 0.04; sum 0.3525 -> P(B) = 0.709, P(C) = 0.177, P(D) = 0.113, versus 1/3 each for S-ACO. Distance information immediately favors the short edge AB.

**8. Coding link.** Exercise 2 is `transition_probs`. Exercise 5 is `update_pheromone`.

## Notebook checkpoint questions

1. `(n-1)!/2 = 30!/2`, about 1.3 x 10^32 tours. Even at a billion tours per second it would take about 4 x 10^15 years.
2. Pure S-ACO has no distance information. It only rewards whole tours, which is a weak signal among 10^32 possibilities, so a 10-line greedy rule that uses distances beats it.
3. Distances are strong local information: they eliminate most obviously bad moves immediately, while pheromone needs many iterations to accumulate. The first unit of `beta` removes the largest amount of randomness.
4. Evaporation forgets unreinforced edges so the colony can leave early mistakes. `rho = 0` freezes early choices; `rho = 1` erases all memory each iteration.
5. ACO is stochastic: one run can be lucky or unlucky; mean, best and standard deviation over seeds are needed.
6. Likely yes: roads are not straight lines, so the distance matrix changes, and so does the best tour. Terrain and borders can make a straight-line neighbour far in road terms.
