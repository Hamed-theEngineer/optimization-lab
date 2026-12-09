#!/usr/bin/env bash
# Usage: ./push.sh YOUR_KAGGLE_USERNAME     (needs `pip install kaggle` and ~/.kaggle/kaggle.json)
set -euo pipefail
USER_NAME="${1:?Kaggle username required}"
HERE="$(cd "$(dirname "$0")" && pwd)"; EX="$HERE/.."
STAGE="$(mktemp -d)"; mkdir -p "$STAGE/dataset" "$STAGE/kernel"

# 1) dataset
cp "$EX/data/iran_capitals.csv" "$STAGE/dataset/"
sed "s/YOUR_KAGGLE_USERNAME/$USER_NAME/g" "$HERE/dataset-metadata.json" > "$STAGE/dataset/dataset-metadata.json"
kaggle datasets create -p "$STAGE/dataset" --dir-mode zip || kaggle datasets version -p "$STAGE/dataset" -m "update" --dir-mode zip

# 2) notebook (the dataset needs a minute to become available)
cp "$EX/notebook.ipynb" "$STAGE/kernel/"
sed "s/YOUR_KAGGLE_USERNAME/$USER_NAME/g" "$HERE/kernel-metadata.json" > "$STAGE/kernel/kernel-metadata.json"
sleep 60
kaggle kernels push -p "$STAGE/kernel"
echo "Done. Check https://www.kaggle.com/code/$USER_NAME/aco-tsp-iran-optimization-lab-01"
