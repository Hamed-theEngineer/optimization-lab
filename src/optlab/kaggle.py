"""Generate Kaggle metadata from manifests and publish with the Kaggle CLI."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from .manifest import load_manifest

NOTEBOOK_FILE = "notebook.ipynb"


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def kaggle_title(m: dict) -> str:
    k = m.get("kaggle", {}) or {}
    t = k.get("title") or f"Opt Lab - {m['title']}"
    t = re.sub(r"[^A-Za-z0-9 \-]", "", t)
    return re.sub(r"\s+", " ", t).strip()[:50]


def notebook_slug(m: dict) -> str:
    return slugify(kaggle_title(m))


def dataset_slug(m: dict) -> str | None:
    k = m.get("kaggle", {}) or {}
    if k.get("dataset_slug"):
        return k["dataset_slug"]
    if m.get("data"):
        return f"{slugify(m['id'].split('/')[1])}-data"
    return None


def notebook_url(m: dict, owner: str) -> str:
    return f"https://www.kaggle.com/code/{owner}/{notebook_slug(m)}"


def dataset_metadata(m: dict, owner: str) -> dict | None:
    slug = dataset_slug(m)
    if not slug or not m.get("data"):
        return None
    k = m.get("kaggle", {}) or {}
    return {
        "title": k.get("dataset_title") or f"{m['title']} Data"[:50],
        "id": f"{owner}/{slug}",
        "licenses": [{"name": k.get("dataset_license", "CC0-1.0")}],
        "subtitle": k.get("dataset_subtitle") or f"Data for the Optimization Lab example: {m['title']}"[:80],
        "keywords": [],
    }


def kernel_metadata(m: dict, owner: str) -> dict:
    k = m.get("kaggle", {}) or {}
    slug = dataset_slug(m)
    sources = []
    if slug:
        sources.append(f"{k.get('dataset_owner', owner)}/{slug}")
    meta = {
        "id": f"{owner}/{notebook_slug(m)}",
        "title": kaggle_title(m),
        "code_file": NOTEBOOK_FILE,
        "language": "python",
        "kernel_type": "notebook",
        "is_private": "true" if k.get("is_private", False) else "false",
        "enable_gpu": "false",
        "enable_internet": "true" if k.get("enable_internet", False) else "false",
        "dataset_sources": sources,
        "competition_sources": [],
        "kernel_sources": [],
    }
    if k.get("keywords"):
        meta["keywords"] = k["keywords"]
    return meta


def stage(example_dir: Path, owner: str, out: Path | None = None) -> dict:
    """Write dataset/ and kernel/ staging folders. Returns paths and metadata."""
    example_dir = Path(example_dir)
    m = load_manifest(example_dir)
    out = Path(out) if out else Path(tempfile.mkdtemp(prefix="optlab-kaggle-"))
    result: dict = {"manifest": m, "root": out, "dataset_dir": None, "kernel_dir": None}

    k = m.get("kaggle", {}) or {}
    dmeta = dataset_metadata(m, owner)
    if dmeta and k.get("publish_dataset", True):
        ddir = out / "dataset"
        ddir.mkdir(parents=True, exist_ok=True)
        for fname in m["data"]:
            shutil.copy2(example_dir / "data" / fname, ddir / fname)
        (ddir / "dataset-metadata.json").write_text(json.dumps(dmeta, indent=2), encoding="utf-8")
        result["dataset_dir"], result["dataset_meta"] = ddir, dmeta

    kdir = out / "kernel"
    kdir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(example_dir / NOTEBOOK_FILE, kdir / NOTEBOOK_FILE)
    kmeta = kernel_metadata(m, owner)
    (kdir / "kernel-metadata.json").write_text(json.dumps(kmeta, indent=2), encoding="utf-8")
    result["kernel_dir"], result["kernel_meta"] = kdir, kmeta
    return result


def _checked(cmd: list[str]) -> subprocess.CompletedProcess:
    r = subprocess.run(cmd, text=True, capture_output=True)
    print(r.stdout, end="")
    if r.returncode != 0:
        print(r.stderr, end="")
        raise SystemExit(f"command failed ({r.returncode}): {' '.join(cmd)}")
    return r


def resolve_owner(owner: str | None) -> str:
    o = owner or os.environ.get("KAGGLE_USERNAME") or os.environ.get("OPTLAB_KAGGLE_OWNER")
    if not o:
        raise SystemExit("optlab: Kaggle owner unknown. Pass --owner or set KAGGLE_USERNAME.")
    return o


def wait_dataset_ready(ref: str, timeout: int = 300) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = subprocess.run(["kaggle", "datasets", "status", ref], text=True, capture_output=True)
        if "ready" in (r.stdout + r.stderr).lower():
            return
        time.sleep(10)
    raise SystemExit(f"dataset {ref} not ready after {timeout}s")


def publish(example_dir: Path, owner: str, dry_run: bool = False, out: Path | None = None) -> dict:
    st = stage(example_dir, owner, out)
    print(f"staged in {st['root']}")
    if dry_run:
        return st
    if st["dataset_dir"]:
        ddir, ref = str(st["dataset_dir"]), st["dataset_meta"]["id"]
        v = subprocess.run(["kaggle", "datasets", "version", "-p", ddir, "-m", "optlab deploy", "--dir-mode", "zip"],
                           text=True, capture_output=True)
        print(v.stdout, end="")
        if v.returncode != 0:  # first publication: dataset does not exist yet
            private = bool((st["manifest"].get("kaggle", {}) or {}).get("is_private", False))
            _checked(["kaggle", "datasets", "create", "-p", ddir, "--dir-mode", "zip"] + ([] if private else ["--public"]))
        wait_dataset_ready(ref)
    _checked(["kaggle", "kernels", "push", "-p", str(st["kernel_dir"])])
    return st
