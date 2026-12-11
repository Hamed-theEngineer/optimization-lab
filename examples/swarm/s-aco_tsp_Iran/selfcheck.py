"""Proves that the hand-worked numbers in theory.md / solutions.md match the notebook code."""
import numpy as np

from optlab.selfcheck import approx, load_notebook_functions

ns = load_notebook_functions("notebook.ipynb", ["transition_probs", "update_pheromone", "tour_length"])
tp, up, tl = ns["transition_probs"], ns["update_pheromone"], ns["tour_length"]

D = np.array([[0, 2, 4, 5], [2, 0, 3, 6], [4, 3, 0, 2], [5, 6, 2, 0]], float)   # cities A, B, C, D
eta = 1 / (D + np.eye(4))
tau = np.ones((4, 4))

# theory.md section 5, step 1 and section 6
assert np.allclose(tp(0, [1, 2, 3], tau, 1.0), [1 / 3] * 3)
assert np.allclose(tp(0, [1, 2, 3], tau, 1.0, eta, 2.0), [0.709, 0.177, 0.113], atol=1e-3)

# step 3: one ant on A-B-C-D-A, rho = 0.5, Q = 10
tour = [0, 1, 2, 3]
assert tl(tour, D) == 12
tau2 = up(tau.copy(), [tour], [12.0], 0.5, 10.0)
assert approx(tau2[0, 1], 1.3333) and approx(tau2[0, 2], 0.5)
# step 4 and the heuristic variant after the update
assert np.allclose(tp(0, [1, 2, 3], tau2, 1.0), [0.421, 0.158, 0.421], atol=1e-3)
assert np.allclose(tp(0, [1, 2, 3], tau2, 1.0, eta, 2.0), [0.798, 0.075, 0.128], atol=1e-3)

# exercises 2 and 5 (solutions.md)
tau3 = np.ones((4, 4)); tau3[0, 1] = 2.0; tau3[0, 3] = 0.5
assert np.allclose(tp(0, [1, 2, 3], tau3, 1.0), [0.571, 0.286, 0.143], atol=1e-3)
assert np.allclose(tp(0, [1, 2, 3], tau3, 2.0), [0.762, 0.190, 0.048], atol=1e-3)
t1, t2 = [0, 1, 2, 3], [0, 1, 3, 2]
tt = up(np.ones((4, 4)), [t1, t2], [tl(t1, D), tl(t2, D)], 0.5, 10.0)
for (a, b), want in {(0, 1): 2.0476, (1, 2): 1.3333, (2, 3): 2.0476, (3, 0): 1.3333, (1, 3): 1.2143, (2, 0): 1.2143}.items():
    assert approx(tt[a, b], want), (a, b, tt[a, b], want)
print("selfcheck ok: hand-worked numbers match the code")
