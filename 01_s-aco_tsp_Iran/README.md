# 01 - Simple Ant Colony Optimization (S-ACO) for the TSP on Iran's 31 provincial capitals

**Goal:** find a short closed tour through all 31 provincial capitals of Iran, starting and ending in **Shiraz**, with **S-ACO**, the pheromone-only ant algorithm of Dorigo and Stuetzle (2004, chapter 1), adapted to the TSP. The notebook also shows what the standard extension (distance heuristic, `beta > 0`, i.e. Ant System) adds.

| File | Purpose |
|---|---|
| `theory.md` | math: S-ACO rules, parameters, hand-worked 4-city example, heuristic extension |
| `exercises.md` / `solutions.md` | paper practice, answers, and answers to the notebook checkpoints |
| `notebook.ipynb` | full solution notebook (with outputs) |
| `notebook_student.ipynb` | same notebook with 2 `TODO` functions to implement |
| `data/iran_capitals.csv` | 31 capitals: city, province, latitude, longitude |
| `outputs/` | videos (GIF and MP4) for both variants, final tours image |
| `kaggle/` | metadata files and `push.sh` for Kaggle |

**Notebook structure:** Imports, Data Preparation, Visualizing Data (distance matrix), Deploying S-ACO from Shiraz, Reality check (baselines, heuristic extension, experiments), Visualizing the process and final solution in a short video, Checkpoint questions, Improvement suggestions.

**Run it:** open `notebook.ipynb` in Jupyter or Kaggle and choose *Run All* (about 1 minute, no internet needed).
**Dependencies:** `numpy`, `pandas`, `matplotlib`, `pillow` (ffmpeg optional for MP4).
**Distances:** straight-line (haversine) in km, not road distances.

## Reference results (seed 42, 31 cities, start Shiraz)

| Method | Tour length |
|---|---|
| random tours (first ants) | about 19,400 km |
| S-ACO, pheromone only (`beta = 0`) | about 13,970 km |
| nearest neighbour | about 8,810 km |
| S-ACO + heuristic (`beta = 2`) | about 6,480 km |

Pure S-ACO learns, but it is not competitive on a 31-city TSP because it has no distance information. This is expected and is the main lesson of the lab.

## Improvement suggestions for the next steps
1. Algorithm ladder: Ant System, Elitist AS, Rank-based AS, MAX-MIN AS, Ant Colony System, one lab each.
2. S-ACO on its home turf: a small shortest-path lab (source to destination, backward ants, loop elimination).
3. ACO plus 2-opt / Or-opt local search.
4. Exact optimum (MILP or OR-Tools) and report the gap to optimum.
5. 30 seeds, boxplots, a nonparametric test, a fixed evaluation budget.
6. Road distances as a second matrix.
7. Auto-checks for the student notebook; an ipywidgets playground; a quiz.
8. Unit tests and a GitHub Action that executes all notebooks.
9. A shared benchmark table across all labs.
