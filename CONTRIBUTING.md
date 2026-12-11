# Contributing an example

Three ways in, same quality gate.

**1. GitHub contributor**
```bash
pip install -e ".[all]"
optlab new evolutionary/ga-knapsack --title "GA on 0/1 knapsack" --algorithm ga --problem knapsack
# edit example.yaml, theory.md, exercises.md, solutions.md, notebook.ipynb, selfcheck.py, notebook_student.ipynb
optlab strip examples/evolutionary/ga-knapsack
optlab check examples/evolutionary/ga-knapsack --execute
optlab catalog --write-readme
```
Open a pull request. CI runs the same checks.

**2. Kaggle-only student**
Build your notebook on Kaggle (*Copy & Edit* any lab), make it public, and open the *Submit a Kaggle notebook* issue. A maintainer imports it and helps with the theory part. You can also link the notebook to your own GitHub fork from Kaggle's *File* menu.

**3. Proposal only**
Use the *Propose an algorithm example* issue form.

## What a good example has

1. **Canonical algorithm.** Implement the algorithm exactly as its primary source defines it. Anything extra (heuristics, elitism, local search) is a labelled, switchable extension.
2. **Theory first.** `theory.md` states the source, the rules, a parameter table and a **hand-worked example** with 3 to 5 elements and every number computed.
3. **`selfcheck.py`** proves that those numbers match the notebook code. CI runs it.
4. **Notebook structure** (see the template): Imports, Data, Visualizing the data, the Algorithm, Baseline and multi-seed experiments, Process visualization, Checkpoint questions, *Improvement suggestions for the next steps*.
5. **Reproducible:** fixed `SEED`, no internet, under 10 minutes, assertions on the data, embedded data fallback.
6. **Student version** with 2 to 3 `TODO` functions, and `exercises.md` (at least 5 exercises) with `solutions.md`.
7. **English only**, MIT-licensed code, notebooks committed without outputs.
8. **Figures** use the dark theme (`optlab.common.use_dark_theme()` or the block in the template).

Full field reference: [docs/manifest.md](docs/manifest.md). Deployment: [docs/deploy.md](docs/deploy.md).
