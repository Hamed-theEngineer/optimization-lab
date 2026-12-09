# Paper exercises: S-ACO for the TSP

Use the 4-city example from `theory.md` (distances AB=2, AC=4, AD=5, BC=3, BD=6, CD=2). Solutions are in `solutions.md`. Try them by hand first.

1. **Counting.** How many distinct closed tours exist for 5 cities with a fixed start (symmetric distances)? And for 31 cities (order of magnitude)?
2. **S-ACO transition probabilities.** An ant is in A. Pheromone: `tau_AB = 2`, `tau_AC = 1`, `tau_AD = 0.5`. Compute the probabilities of moving to B, C, D for (a) `alpha = 1`, (b) `alpha = 2`.
3. **Evaporation.** An unused edge starts with `tau = 2`. With `rho = 0.3` and no deposits, what is `tau` after 3 iterations?
4. **Deposit rules.** Two ants finish with tour lengths 12 and 14. With `Q = 10`, compute each ant's deposit per edge under (a) the quality rule `Q / L`, (b) the constant rule `Q / mean(L)`.
5. **Two ants, one update.** Ant 1 follows A-B-C-D-A, ant 2 follows A-B-D-C-A. With `rho = 0.5`, `Q = 10`, `tau_0 = 1`, compute every edge's `tau` after one update (quality rule).
6. **Conceptual.** What happens (a) if `rho = 0`, (b) if `rho = 1`, (c) if `alpha = 0`? Which is the most dangerous for solution quality?
7. **Heuristic extension.** With `tau = 1` everywhere, `alpha = 1`, `beta = 2`, compute the probabilities of moving from A to B, C, D. Compare with S-ACO.
8. **Coding link.** Which notebook function implements exercise 2? Which implements exercise 5?
