# Contributing a new example

1. Copy `templates/` files into a new folder `NN_algorithm_problem/`.
2. Write `theory.md` first, including a **hand-solvable instance** (3 to 5 elements) with every number computed.
3. Build the notebook with the standard sections (see `templates/notebook_outline.md`).
4. Make it reproducible: fixed seed, no internet, runs top to bottom in under 2 minutes, embedded fallback for data.
5. Provide `notebook_student.ipynb` (2 to 3 `TODO` cells) and `solutions.md`.
6. Run the notebook with *Restart and Run All* and commit it **with outputs**.
7. Add the example to the table in the root `README.md`.

Checklist before opening a pull request:
- [ ] seed fixed, results stable across reruns
- [ ] hand-worked numbers in `theory.md` match the code
- [ ] at least one baseline compared against
- [ ] runs on Kaggle with *Run All*
