"""Quality gate for an example folder. Used by `optlab check` and by CI."""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

import nbformat

from .manifest import expected_id, load_manifest, validate_manifest

REQUIRED_FILES = ["example.yaml", "README.md", "theory.md", "exercises.md", "solutions.md",
                  "notebook.ipynb", "notebook_student.ipynb", "selfcheck.py"]
NEXT_STEPS = "Improvement suggestions for the next steps"
NON_ENGLISH = re.compile(r"[Ѐ-ӿ֐-ࣿऀ-ॿ぀-ヿ一-鿿가-힯]")
NEEDS_INTERNET = re.compile(r"^\s*[!%]\s*pip\s+install|requests\.(get|post)|urlopen\(|urlretrieve\(", re.M)
MAX_NOTEBOOK_BYTES = 1_000_000
MAX_OUTPUT_FILE_BYTES = 3_000_000
MAX_EXAMPLE_BYTES = 15_000_000
TEXT_SUFFIXES = {".md", ".ipynb", ".py", ".yaml", ".yml", ".json"}


@dataclass
class Issue:
    level: str   # "error" or "warning"
    where: str
    msg: str

    def __str__(self) -> str:
        return f"[{self.level}] {self.where}: {self.msg}"


def _code(nb) -> str:
    return "\n".join(c.source for c in nb.cells if c.cell_type == "code")


def _md(nb) -> str:
    return "\n".join(c.source for c in nb.cells if c.cell_type == "markdown")


def _has_outputs(nb) -> bool:
    return any(c.get("outputs") for c in nb.cells if c.cell_type == "code")


def check_example(example_dir: Path, root: Path, execute: bool = False, allow_outputs: bool = False,
                  run_selfcheck: bool = True) -> list[Issue]:
    d = Path(example_dir).resolve()
    issues: list[Issue] = []
    err = lambda where, msg: issues.append(Issue("error", where, msg))
    warn = lambda where, msg: issues.append(Issue("warning", where, msg))

    for f in REQUIRED_FILES:
        if not (d / f).exists():
            err(f, "missing required file")
    if issues:
        return issues

    # manifest
    try:
        m = load_manifest(d)
    except Exception as e:  # noqa: BLE001
        return [Issue("error", "example.yaml", f"cannot parse: {e}")]
    for e in validate_manifest(m):
        err("example.yaml", e)
    exp = expected_id(d, root)
    if m.get("id") != exp:
        err("example.yaml", f"id '{m.get('id')}' must equal the folder path '{exp}'")
    for fname in m.get("data", []) or []:
        if not (d / "data" / fname).exists():
            err("example.yaml", f"data file listed but missing: data/{fname}")

    # text rules
    for p in d.rglob("*"):
        if p.is_file() and p.suffix in TEXT_SUFFIXES and "__pycache__" not in p.parts:
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if NON_ENGLISH.search(txt):
                err(str(p.relative_to(d)), "non-English script found (the project language is English)")

    # notebooks
    for name, student in (("notebook.ipynb", False), ("notebook_student.ipynb", True)):
        p = d / name
        try:
            nb = nbformat.read(p, as_version=4)
        except Exception as e:  # noqa: BLE001
            err(name, f"not a valid notebook: {e}")
            continue
        if p.stat().st_size > MAX_NOTEBOOK_BYTES:
            err(name, f"larger than {MAX_NOTEBOOK_BYTES // 1000} KB (commit it without outputs: `optlab strip`)")
        if _has_outputs(nb) and not allow_outputs:
            err(name, "contains outputs; commit notebooks clean (run `optlab strip`). Kaggle regenerates outputs.")
        code, md = _code(nb), _md(nb)
        if "SEED" not in code:
            err(name, "no fixed SEED constant found")
        if "assert" not in code:
            err(name, "no assert statements (validate your data and invariants)")
        if NEXT_STEPS not in md:
            err(name, f"missing the section '{NEXT_STEPS}'")
        if NEEDS_INTERNET.search(code):
            err(name, "needs internet (pip install / downloads); Kaggle runs with internet off")
        if student and "NotImplementedError" not in code:
            err(name, "student notebook has no TODO / NotImplementedError cells")
        if not student and "NotImplementedError" in code:
            err(name, "solution notebook still contains NotImplementedError")

    # docs
    theory = (d / "theory.md").read_text(encoding="utf-8")
    if "hand-worked" not in theory.lower():
        err("theory.md", "needs a 'Hand-worked example' section (3 to 5 elements, every number computed)")
    ex = (d / "exercises.md").read_text(encoding="utf-8")
    if len(re.findall(r"^\s*\d+\.\s", ex, re.M)) < 5:
        err("exercises.md", "needs at least 5 numbered exercises")
    if not (d / "solutions.md").read_text(encoding="utf-8").strip():
        err("solutions.md", "is empty")
    if NEXT_STEPS not in (d / "README.md").read_text(encoding="utf-8"):
        err("README.md", f"missing the section '{NEXT_STEPS}'")

    # sizes
    outputs = d / "outputs"
    if outputs.is_dir():
        for p in outputs.rglob("*"):
            if p.is_file() and p.stat().st_size > MAX_OUTPUT_FILE_BYTES:
                err(str(p.relative_to(d)), f"larger than {MAX_OUTPUT_FILE_BYTES // 1_000_000} MB; shrink it")
    total = sum(p.stat().st_size for p in d.rglob("*") if p.is_file())
    if total > MAX_EXAMPLE_BYTES:
        err(".", f"example folder is {total / 1e6:.1f} MB (limit {MAX_EXAMPLE_BYTES // 1_000_000} MB)")

    if any(i.level == "error" for i in issues):
        return issues

    # theory <-> code consistency
    if run_selfcheck:
        r = subprocess.run([sys.executable, "selfcheck.py"], cwd=d, capture_output=True, text=True, timeout=180)
        if r.returncode != 0:
            err("selfcheck.py", "failed:\n" + (r.stdout + r.stderr).strip()[-1500:])

    # execute the solution notebook headlessly in a temp copy
    if execute and not any(i.level == "error" for i in issues):
        budget = int(max(120, float(m["runtime_minutes"]) * 180))
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "ex"
            shutil.copytree(d, work)
            r = subprocess.run(
                [sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "notebook.ipynb",
                 "--output", "executed.ipynb", f"--ExecutePreprocessor.timeout={budget}"],
                cwd=work, capture_output=True, text=True)
            if r.returncode != 0:
                err("notebook.ipynb", "execution failed:\n" + (r.stdout + r.stderr).strip()[-1500:])
    return issues
