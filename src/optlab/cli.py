"""optlab command line interface."""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import nbformat

from . import __version__
from .manifest import find_repo_root, iter_examples, load_manifest, validate_manifest


def _targets(root: Path, paths: list[str]) -> list[Path]:
    if not paths:
        return iter_examples(root)
    out = []
    for p in paths:
        pp = Path(p).resolve()
        if (pp / "example.yaml").exists():
            out.append(pp)
        else:  # a family folder or examples/ itself
            out.extend(sorted(x.parent for x in pp.rglob("example.yaml")))
    return out


def changed_examples(root: Path, base: str, head: str = "HEAD") -> list[Path]:
    r = subprocess.run(["git", "diff", "--name-only", base, head], cwd=root, text=True, capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"git diff failed: {r.stderr.strip()}")
    found = set()
    for line in r.stdout.splitlines():
        parts = Path(line).parts
        if len(parts) >= 3 and parts[0] == "examples" and (root / "examples" / parts[1] / parts[2] / "example.yaml").exists():
            found.add(root / "examples" / parts[1] / parts[2])
    return sorted(found)


def cmd_new(a) -> int:
    from .scaffold import new_example
    root = find_repo_root()
    target = new_example(root, a.id, a.title, a.summary, a.algorithm, a.problem, a.difficulty, a.author)
    print(f"created {target.relative_to(root)}\nnext: edit example.yaml, theory.md and notebook.ipynb, "
          f"then run `optlab check {target.relative_to(root)} --execute`")
    return 0


def cmd_check(a) -> int:
    from .checks import check_example
    root = find_repo_root()
    dirs = changed_examples(root, a.changed_since) if a.changed_since else _targets(root, a.paths)
    if not dirs:
        print("no examples to check")
        return 0
    failed = 0
    for d in dirs:
        issues = check_example(d, root, execute=a.execute, allow_outputs=a.allow_outputs)
        errs = [i for i in issues if i.level == "error"]
        print(f"{'FAIL' if errs else 'ok  '}  {d.relative_to(root)}")
        for i in issues:
            print("   ", i)
        failed += bool(errs)
    print(f"\n{len(dirs) - failed}/{len(dirs)} examples passed")
    return 1 if failed else 0


def cmd_catalog(a) -> int:
    from . import catalog
    root = find_repo_root()
    owner = a.owner
    rows = catalog.collect(root, owner)
    out = root / "catalog"
    out.mkdir(exist_ok=True)
    import json
    (out / "catalog.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    (out / "CATALOG.md").write_text(catalog.markdown(rows), encoding="utf-8")
    updated = catalog.update_readme(root / "README.md", rows) if a.write_readme else False
    if owner:
        catalog.build_hub(rows, out / "hub", owner)
    print(f"{len(rows)} examples cataloged -> catalog/{' (README updated)' if updated else ''}")
    return 0


def cmd_kaggle_push(a) -> int:
    from . import kaggle
    root = find_repo_root()
    owner = kaggle.resolve_owner(a.owner)
    if a.hub:
        from . import catalog
        rows = catalog.collect(root, owner)
        hub = catalog.build_hub(rows, root / "catalog" / "hub", owner)
        if a.dry_run:
            print(f"hub staged in {hub}")
        else:
            kaggle._checked(["kaggle", "kernels", "push", "-p", str(hub)])
        return 0
    dirs = _targets(root, a.paths)
    if a.changed_since:
        dirs = changed_examples(root, a.changed_since)
    for d in dirs:
        m = load_manifest(d)
        if m.get("status") == "draft" and not a.include_drafts:
            print(f"skip draft {m['id']}")
            continue
        st = kaggle.publish(d, owner, dry_run=a.dry_run)
        print(f"  notebook: {st['kernel_meta']['id']}")
    return 0


def cmd_changed(a) -> int:
    root = find_repo_root()
    for d in changed_examples(root, a.base, a.head):
        print(d.relative_to(root))
    return 0


def cmd_strip(a) -> int:
    root = find_repo_root()
    n = 0
    for d in _targets(root, a.paths):
        for name in ("notebook.ipynb", "notebook_student.ipynb"):
            p = d / name
            if not p.exists():
                continue
            nb = nbformat.read(p, as_version=4)
            dirty = False
            for c in nb.cells:
                if c.cell_type == "code" and (c.get("outputs") or c.get("execution_count")):
                    c["outputs"], c["execution_count"], dirty = [], None, True
            if dirty:
                nbformat.write(nb, p)
                n += 1
                print("stripped", p.relative_to(root))
    print(f"{n} notebook(s) cleaned")
    return 0


def cmd_import_kaggle(a) -> int:
    import json
    import shutil
    import tempfile
    from .scaffold import new_example
    root = find_repo_root()
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run(["kaggle", "kernels", "pull", a.ref, "-p", tmp, "-m"], text=True, capture_output=True)
        if r.returncode != 0:
            raise SystemExit(f"kaggle pull failed: {r.stderr.strip()}")
        nbs = list(Path(tmp).glob("*.ipynb"))
        if not nbs:
            raise SystemExit("no .ipynb in the pulled kernel")
        title = a.title
        meta = Path(tmp) / "kernel-metadata.json"
        if not title and meta.exists():
            title = json.loads(meta.read_text())["title"][:40]
        target = new_example(root, a.id, title or a.id, author=a.author)
        shutil.copy2(nbs[0], target / "notebook.ipynb")
    print(f"imported into {target.relative_to(root)}. Now: add theory, exercises, student notebook; run `optlab strip` and `optlab check`.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="optlab", description="Optimization Lab tooling")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("new", help="scaffold a new example")
    s.add_argument("id", help="family/slug, e.g. evolutionary/ga-knapsack")
    s.add_argument("--title", required=True, help="5 to 40 characters")
    s.add_argument("--summary")
    s.add_argument("--algorithm")
    s.add_argument("--problem")
    s.add_argument("--difficulty", choices=["intro", "intermediate", "advanced"], default="intro")
    s.add_argument("--author", default="YOUR_GITHUB_USERNAME")
    s.set_defaults(fn=cmd_new)

    s = sub.add_parser("check", help="validate examples (CI gate)")
    s.add_argument("paths", nargs="*")
    s.add_argument("--execute", action="store_true", help="also run the notebook headlessly")
    s.add_argument("--changed-since", metavar="REF")
    s.add_argument("--allow-outputs", action="store_true")
    s.set_defaults(fn=cmd_check)

    s = sub.add_parser("catalog", help="build catalog.json, CATALOG.md and optionally the hub notebook")
    s.add_argument("--owner", help="Kaggle owner, adds Kaggle links and builds the hub")
    s.add_argument("--write-readme", action="store_true", help="update the table between the catalog markers in README.md")
    s.set_defaults(fn=cmd_catalog)

    s = sub.add_parser("kaggle-push", help="publish dataset + notebook (or the hub) to Kaggle")
    s.add_argument("paths", nargs="*")
    s.add_argument("--owner")
    s.add_argument("--changed-since", metavar="REF")
    s.add_argument("--hub", action="store_true", help="push the generated hub notebook")
    s.add_argument("--dry-run", action="store_true", help="only generate the metadata and staging folders")
    s.add_argument("--include-drafts", action="store_true")
    s.set_defaults(fn=cmd_kaggle_push)

    s = sub.add_parser("changed", help="list example folders touched between two git refs")
    s.add_argument("base")
    s.add_argument("head", nargs="?", default="HEAD")
    s.set_defaults(fn=cmd_changed)

    s = sub.add_parser("strip", help="clear notebook outputs before committing")
    s.add_argument("paths", nargs="*")
    s.set_defaults(fn=cmd_strip)

    s = sub.add_parser("import-kaggle", help="turn a Kaggle notebook into an example folder")
    s.add_argument("ref", help="owner/notebook-slug")
    s.add_argument("--id", required=True, help="family/slug for the new example")
    s.add_argument("--title")
    s.add_argument("--author", default="YOUR_GITHUB_USERNAME")
    s.set_defaults(fn=cmd_import_kaggle)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
