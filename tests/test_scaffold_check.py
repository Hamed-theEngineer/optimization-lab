from pathlib import Path

from optlab.checks import check_example
from optlab.manifest import load_manifest, validate_manifest
from optlab.scaffold import new_example


def make(repo):
    return new_example(repo, "evolutionary/es-sphere", "Evolution strategy on sphere", algorithm="es", problem="sphere")


def errors(issues):
    return [i for i in issues if i.level == "error"]


def test_fresh_scaffold_passes_check(repo):
    d = make(repo)
    assert validate_manifest(load_manifest(d)) == []
    assert errors(check_example(d, repo)) == []


def test_wrong_id_is_rejected(repo):
    d = make(repo)
    p = d / "example.yaml"
    p.write_text(p.read_text().replace("evolutionary/es-sphere", "evolutionary/other"))
    assert any("must equal the folder path" in i.msg for i in errors(check_example(d, repo)))


def test_notebook_with_outputs_is_rejected(repo):
    import nbformat
    d = make(repo)
    nb = nbformat.read(d / "notebook.ipynb", as_version=4)
    nb.cells[-1].cell_type = "code"
    nb.cells[-1]["outputs"] = [nbformat.v4.new_output("stream", text="x")]
    nb.cells[-1]["execution_count"] = 1
    nbformat.write(nb, d / "notebook.ipynb")
    assert any("contains outputs" in i.msg for i in errors(check_example(d, repo)))


def test_missing_next_steps_and_non_english(repo):
    d = make(repo)
    p = d / "README.md"
    p.write_text(p.read_text().replace("Improvement suggestions for the next steps", "Ideas") + "\nпривет\n", encoding="utf-8")
    msgs = " | ".join(i.msg for i in errors(check_example(d, repo)))
    assert "Improvement suggestions" in msgs and "non-English" in msgs


def test_selfcheck_failure_is_reported(repo):
    d = make(repo)
    p = d / "selfcheck.py"
    p.write_text(p.read_text().replace("== 25 and", "== 26 and", 1))
    assert any("selfcheck.py" == i.where for i in errors(check_example(d, repo)))


def test_existing_example_cannot_be_overwritten(repo):
    import pytest
    make(repo)
    with pytest.raises(SystemExit):
        make(repo)
