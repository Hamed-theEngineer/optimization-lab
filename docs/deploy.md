# Deploying: GitHub and Kaggle (brief)

GitHub is the source of truth. Kaggle is the published, runnable copy. A GitHub Action pushes to Kaggle after every merge.

![Architecture](architecture.svg)

## A. One-time Kaggle setup (project account)

1. Create one Kaggle account for the project (for example `optimization-lab`). Everything is published under it, and contributors are credited in each notebook header.
2. Open *Settings > API* and create a token. Depending on Kaggle's current UI you get either a `kaggle.json` file (username + key) or a single API token.
3. Test locally:
   ```bash
   pip install -e ".[deploy]"
   export KAGGLE_USERNAME=<project-account> KAGGLE_KEY=<key-from-kaggle.json>
   optlab kaggle-push examples/swarm/saco-tsp-iran --dry-run   # generates metadata only
   optlab kaggle-push examples/swarm/saco-tsp-iran             # dataset, then notebook
   ```
4. Open the notebook on Kaggle, check that *Run All* succeeds, and that the dataset is public.

## B. One-time GitHub setup

1. Create the repository, push this folder, enable Actions.
2. *Settings > Secrets and variables > Actions*: add the secret `KAGGLE_KEY` and the variable `KAGGLE_USERNAME` (for a single-token account, follow the comment in `.github/workflows/deploy.yml`).
3. *Settings > Branches*: protect `main`, require the `CI` checks, and require review from code owners. Fill in `.github/CODEOWNERS`.
4. Optional: *Settings > Environments > kaggle* with a required reviewer if you want a manual approval before every publication.

## C. Daily flow

| Who | What |
|---|---|
| Contributor | fork, `pip install -e ".[all]"`, `optlab new family/slug --title "..."`, fill it in, `optlab strip`, `optlab check examples/family/slug --execute`, `optlab catalog --write-readme`, open a pull request |
| CI | runs `optlab check --execute` on the changed examples and verifies the catalog is current |
| Maintainer | reviews and merges |
| Deploy action | runs `optlab kaggle-push --changed-since HEAD~1`, then refreshes the hub notebook |
| Kaggle-only student | *Copy & Edit* a notebook, finish it, submit the link with the issue form; a maintainer runs `optlab import-kaggle owner/slug --id family/slug` |

## D. Rules that keep it healthy

- Never edit a published notebook in Kaggle's web editor: the next deploy overwrites it. Edit the folder in GitHub.
- Commit notebooks **without outputs** (`optlab strip`); Kaggle regenerates them when the notebook runs.
- Keep each example offline, seeded and under 10 minutes.
- Never commit `kaggle.json`; it is in `.gitignore`.
