"""Create a new example folder from the packaged template."""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import yaml

TEMPLATE_DIR = Path(__file__).parent / "templates" / "example"
TOKEN_FILES = ["README.md", "theory.md", "exercises.md", "solutions.md", "selfcheck.py",
               "notebook.ipynb", "notebook_student.ipynb"]


def new_example(root: Path, example_id: str, title: str, summary: str | None = None, algorithm: str | None = None,
                problem: str | None = None, difficulty: str = "intro", author: str = "YOUR_GITHUB_USERNAME") -> Path:
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*/[a-z0-9]+(-[a-z0-9]+)*", example_id):
        raise SystemExit("optlab: id must look like family/slug, lowercase with hyphens (e.g. swarm/pso-rastrigin)")
    family, slug = example_id.split("/")
    target = Path(root) / "examples" / family / slug
    if target.exists():
        raise SystemExit(f"optlab: {target} already exists")
    shutil.copytree(TEMPLATE_DIR, target)
    (target / "data").mkdir()
    (target / "outputs").mkdir()
    tokens = {"{{ID}}": example_id, "{{TITLE}}": title, "{{FAMILY}}": family, "{{SLUG}}": slug}
    for name in TOKEN_FILES:
        p = target / name
        txt = p.read_text(encoding="utf-8")
        for k, v in tokens.items():
            txt = txt.replace(k, json.dumps(v)[1:-1] if name.endswith(".ipynb") else v)
        p.write_text(txt, encoding="utf-8")
    manifest = {
        "id": example_id, "title": title,
        "summary": summary or "Describe this example in one sentence (20 to 80 characters).",
        "family": family if family in {"swarm", "evolutionary", "trajectory", "gradient", "bayesian", "ml-training"} else "other",
        "algorithm": algorithm or slug.split("-")[0], "problem": problem or "sphere",
        "difficulty": difficulty, "tags": [algorithm or slug.split("-")[0]],
        "runtime_minutes": 1, "data": [], "authors": [author], "license": "MIT", "status": "draft",
    }
    (target / "example.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")
    return target
