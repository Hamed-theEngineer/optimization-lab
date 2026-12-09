# Optimization Lab

An open-source collection of **worked examples of ML and evolutionary optimization algorithms**.
Every example has two sides: a **mathematical, hands-on-paper part** and a **coding part** (a Kaggle-ready Jupyter notebook).

## Examples

| # | Example | Algorithm | Problem |
|---|---|---|---|
| 01 | [`01_aco_tsp_iran`](01_aco_tsp_iran) | Simple Ant Colony Optimization (S-ACO) + heuristic extension | TSP on Iran's 31 provincial capitals, start: Shiraz |

*Planned:* Ant System and its variants, genetic algorithm, particle swarm, simulated annealing, differential evolution, gradient descent variants.

## Roadmap
See the *Improvement suggestions for the next steps* section of each example, and of the first one in particular: algorithm ladder, local search, exact optimum and gap, statistics over many seeds, CI that executes every notebook.

## Structure of every example
```
NN_algorithm_problem/
├── README.md           what, how to run, reference result
├── theory.md           math derivation + hand-worked small instance
├── exercises.md        paper problems
├── solutions.md        answers (instructors)
├── notebook.ipynb      full solution, with outputs
├── notebook_student.ipynb   TODO version
├── data/               small datasets
├── outputs/            videos, figures
└── kaggle/             dataset + kernel metadata, push.sh
```
Start a new example from [`templates/`](templates).

## Run on Kaggle
Each example ships `kaggle/push.sh <your-kaggle-username>` which uploads its dataset and notebook with the Kaggle CLI.
See [CONTRIBUTING.md](CONTRIBUTING.md) for the full checklist.

## License
MIT, see [LICENSE](LICENSE). Datasets are documented in each example.
