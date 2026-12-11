"""Load and validate example.yaml manifests."""
from __future__ import annotations

import json
from pathlib import Path

import yaml
from jsonschema import Draft7Validator

SCHEMA_PATH = Path(__file__).parent / "schema" / "example.schema.json"
MANIFEST_NAME = "example.yaml"


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def find_repo_root(start: Path | None = None) -> Path:
    """Walk up from `start` until a folder containing `examples/` and `pyproject.toml` is found."""
    p = Path(start or Path.cwd()).resolve()
    for cand in [p, *p.parents]:
        if (cand / "examples").is_dir() and (cand / "pyproject.toml").exists():
            return cand
    raise SystemExit("optlab: run inside the repository (no examples/ + pyproject.toml found above here)")


def load_manifest(example_dir: Path) -> dict:
    path = Path(example_dir) / MANIFEST_NAME
    if not path.exists():
        raise FileNotFoundError(f"{path} not found")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a YAML mapping")
    return data


def validate_manifest(data: dict) -> list[str]:
    """Return human-readable schema errors (empty list = valid)."""
    v = Draft7Validator(load_schema())
    errs = []
    for e in sorted(v.iter_errors(data), key=lambda e: list(e.absolute_path)):
        where = ".".join(str(x) for x in e.absolute_path) or "(root)"
        errs.append(f"{where}: {e.message}")
    return errs


def iter_examples(root: Path) -> list[Path]:
    """All example folders (those that contain an example.yaml) under root/examples."""
    return sorted(p.parent for p in (Path(root) / "examples").rglob(MANIFEST_NAME))


def expected_id(example_dir: Path, root: Path) -> str:
    rel = Path(example_dir).resolve().relative_to((Path(root) / "examples").resolve())
    return "/".join(rel.parts)
