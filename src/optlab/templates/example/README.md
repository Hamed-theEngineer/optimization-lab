# {{TITLE}}

One paragraph: what problem, which algorithm, what the student learns.

| File | Purpose |
|---|---|
| `example.yaml` | manifest (drives the catalog and the Kaggle publication) |
| `theory.md` | math, parameters, hand-worked example |
| `exercises.md` / `solutions.md` | paper practice and answers |
| `notebook.ipynb` | solution notebook, committed **without outputs** (Kaggle regenerates them) |
| `notebook_student.ipynb` | same notebook with `TODO` cells |
| `selfcheck.py` | proves that the hand-worked numbers match the code |
| `data/`, `outputs/` | small datasets, preview figures |

**Run it:** open `notebook.ipynb` in Jupyter or Kaggle and choose *Run All*. Offline, under 10 minutes.
**Check it:** `optlab check examples/{{ID}} --execute`

## Reference results
Fill in measured numbers (seed 42): baseline vs algorithm.

## Improvement suggestions for the next steps
1. Add a stronger baseline.
2. Report the gap to the optimum.
3. Add an animation and a parameter playground.
