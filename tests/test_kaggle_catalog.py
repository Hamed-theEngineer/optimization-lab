import json
from pathlib import Path

from optlab import catalog, kaggle
from optlab.manifest import load_manifest
from optlab.scaffold import new_example


def example(repo, with_data=False):
    d = new_example(repo, "swarm/pso-sphere", "PSO on sphere function", algorithm="pso", problem="sphere")
    if with_data:
        (d / "data" / "pts.csv").write_text("a,b\n1,2\n")
        p = d / "example.yaml"
        p.write_text(p.read_text().replace("data: []", "data: [pts.csv]"))
    return d


def test_kernel_metadata(repo):
    m = load_manifest(example(repo))
    k = kaggle.kernel_metadata(m, "labbot")
    assert k["id"] == "labbot/opt-lab-pso-on-sphere-function"
    assert k["title"] == "Opt Lab - PSO on sphere function"
    assert k["enable_internet"] == "false" and k["is_private"] == "false" and k["code_file"] == "notebook.ipynb"
    assert k["dataset_sources"] == []


def test_stage_with_dataset(repo, tmp_path):
    d = example(repo, with_data=True)
    st = kaggle.stage(d, "labbot", tmp_path / "stage")
    ds = json.loads((st["dataset_dir"] / "dataset-metadata.json").read_text())
    assert ds["id"] == "labbot/pso-sphere-data" and (st["dataset_dir"] / "pts.csv").exists()
    ker = json.loads((st["kernel_dir"] / "kernel-metadata.json").read_text())
    assert ker["dataset_sources"] == ["labbot/pso-sphere-data"]
    assert (st["kernel_dir"] / "notebook.ipynb").exists()


def test_publish_dry_run_does_not_call_kaggle(repo, tmp_path):
    d = example(repo, with_data=True)
    st = kaggle.publish(d, "labbot", dry_run=True, out=tmp_path / "o")
    assert st["kernel_meta"]["id"].startswith("labbot/")


def test_catalog_table_and_readme_markers(repo):
    example(repo)
    rows = catalog.collect(repo, "labbot")
    assert rows[0]["id"] == "swarm/pso-sphere" and rows[0]["kaggle_url"].startswith("https://www.kaggle.com/code/labbot/")
    readme = repo / "README.md"
    readme.write_text(f"intro\n{catalog.START}\nold\n{catalog.END}\nend\n")
    assert catalog.update_readme(readme, rows)
    txt = readme.read_text()
    assert "PSO on sphere function" in txt and "old" not in txt and txt.endswith("end\n")


def test_hub_builds(repo, tmp_path):
    example(repo)
    out = catalog.build_hub(catalog.collect(repo, "labbot"), tmp_path / "hub", "labbot")
    meta = json.loads((out / "kernel-metadata.json").read_text())
    assert meta["id"] == "labbot/optimization-lab-hub"
