# The manifest: `example.yaml`

One small file per example. It is the single source of truth for the catalog, the Kaggle publication and the CI gate. Nothing else is written by hand: no `kernel-metadata.json`, no catalog rows.

![One manifest drives everything](manifest-flow.svg)

```yaml
id: swarm/saco-tsp-iran            # family/slug, must equal the folder path under examples/
title: S-ACO TSP on Iran Capitals  # 5 to 40 characters; Kaggle title becomes "Opt Lab - <title>"
summary: Pheromone-only ant colony search for a 31-city tour from Shiraz.   # 20 to 80 characters
family: swarm                      # swarm | evolutionary | trajectory | gradient | bayesian | ml-training | other
algorithm: saco                    # lowercase-hyphen
problem: tsp                       # lowercase-hyphen
difficulty: intro                  # intro | intermediate | advanced
tags: [aco, tsp, pheromone]        # 1 to 8, lowercase-hyphen
runtime_minutes: 1                 # Run All on Kaggle CPU; hard limit 10
data: [iran_capitals.csv]          # files inside data/ that ship with the example
authors: [Your Name]
license: MIT                       # MIT | Apache-2.0 | BSD-3-Clause
status: stable                     # draft examples are checked but never published
kaggle:                            # optional
  dataset_slug: iran-provincial-capitals
  dataset_title: Iran Provincial Capitals (31 cities)
  dataset_subtitle: Latitude and longitude of Iran's 31 provincial capitals   # 20 to 80 characters
  dataset_license: CC0-1.0
  is_private: false
  enable_internet: false
```

## What each field drives

| Field | Used by |
|---|---|
| `id` | folder check, catalog key, Kaggle notebook slug |
| `title`, `summary` | catalog table, Kaggle notebook title, dataset subtitle |
| `family`, `algorithm`, `problem`, `difficulty`, `tags` | catalog grouping and search |
| `runtime_minutes` | CI time budget (3 x the value, at least 2 minutes) and the catalog |
| `data` | CI file check, Kaggle dataset upload, notebook `dataset_sources` |
| `status` | `draft` is never pushed to Kaggle |
| `kaggle.*` | overrides for the generated Kaggle metadata |

The full schema is `src/optlab/schema/example.schema.json`. `optlab check` validates it and reports every error in plain words.

## The Result contract

Every algorithm notebook returns the same dictionary so shared helpers (`optlab.common`) work for any algorithm:

| Key | Meaning |
|---|---|
| `best_so_far` | one float per iteration, non-increasing (minimization) |
| `iter_mean` | mean objective of the candidates in each iteration |
| `best_solution`, `best_value` | the final answer |
| `snapshots` | optional per-iteration state, used by animations |

Notebooks stay self-contained and readable: the helpers are optional conveniences, never required to run a notebook on Kaggle.
