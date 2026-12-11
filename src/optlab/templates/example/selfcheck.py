"""Proves that the hand-worked numbers in theory.md / solutions.md match the notebook code."""
import numpy as np

from optlab.selfcheck import load_notebook_functions

ns = load_notebook_functions("notebook.ipynb", ["sphere", "propose"])
sphere, propose = ns["sphere"], ns["propose"]

assert sphere([3, 4]) == 25 and sphere([1, -2]) == 5          # theory section 5, exercise 1
assert abs(sphere([2, 2.5]) - 10.25) < 1e-9 and abs(sphere([3.5, 5]) - 37.25) < 1e-9
x_new = np.array([3.0, 4.0]) + 0.5 * np.array([2.0, -2.0])    # exercise 2
assert np.allclose(x_new, [4, 3]) and sphere(x_new) == 25

rng = np.random.default_rng(0)                                # propose() really is x + step * N(0, I)
z = np.random.default_rng(0).standard_normal(2)
assert np.allclose(propose(np.array([3.0, 4.0]), 1.0, rng), np.array([3.0, 4.0]) + z)
print("selfcheck ok: hand-worked numbers match the code")
