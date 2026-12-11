# Optimization Lab

An open-source collection of **worked examples of ML and evolutionary optimization algorithms**. Every example has two sides: a **math-on-paper part** (theory, a hand-worked instance, exercises) and a **coding part** (a Kaggle-ready notebook with a student version).

![Architecture](docs/architecture.svg)

GitHub is the source of truth, Kaggle is where the notebooks run and get discovered. Each example is one folder with one manifest, [`example.yaml`](docs/manifest.md), from which the catalog, the Kaggle metadata and the CI checks are generated.

## Examples

<!-- catalog:start -->
| Example | Algorithm | Problem | Level | Run time | Kaggle |
|---|---|---|---|---|---|
| [S-ACO TSP on Iran Capitals](examples/swarm/saco-tsp-iran) | saco | tsp | intro | 1 min | - |
<!-- catalog:end -->

## Quick start

```bash
pip install -e ".[all]"
optlab new swarm/pso-rastrigin --title "PSO on Rastrigin"   # scaffold a runnable example
optlab check examples/swarm/pso-rastrigin --execute         # the same gate CI runs
```

| Command | Purpose |
|---|---|
| `optlab new` | scaffold an example from the template |
| `optlab check` | validate manifest, files, notebooks, hand-worked numbers, headless run |
| `optlab strip` | clear notebook outputs before committing |
| `optlab catalog` | rebuild `catalog/` and the table above (`--write-readme`) |
| `optlab kaggle-push` | publish dataset and notebook, or the hub (`--hub`), `--dry-run` supported |
| `optlab import-kaggle` | turn a Kaggle notebook into an example folder |
| `optlab changed` | list examples touched between two git refs |

## Layout

```
examples/<family>/<slug>/   example.yaml, README, theory, exercises, solutions,
                            notebook.ipynb, notebook_student.ipynb, selfcheck.py, data/, outputs/
src/optlab/                 CLI, schema, checks, Kaggle publisher, template, shared helpers
.github/workflows/          ci.yml (checks on pull requests), deploy.yml (publish to Kaggle on merge)
docs/                       manifest reference, deployment guide, figures
```

Read [CONTRIBUTING.md](CONTRIBUTING.md) to add an algorithm, [docs/deploy.md](docs/deploy.md) to publish.

## Improvement suggestions for the next steps

1. Algorithm ladder: Ant System, Elitist AS, Rank-based AS, MAX-MIN AS, Ant Colony System, then GA, PSO, simulated annealing and differential evolution.
2. A shared benchmark table across all labs (same instances, same evaluation budget).
3. Exact optimum references (MILP or OR-Tools) and gap-to-optimum reporting.
4. 30 seeds per setting, boxplots and nonparametric tests.
5. Auto-graded student notebooks and interactive `ipywidgets` playgrounds.
6. A Zenodo DOI to make the collection citable.

## License
Code and text: MIT, see [LICENSE](LICENSE). Datasets carry their own license, stated in each example.
