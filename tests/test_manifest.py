import copy

from optlab.manifest import validate_manifest

GOOD = {"id": "swarm/pso-sphere", "title": "PSO on the sphere function", "summary": "Particle swarm minimizing a 2-D sphere function.",
        "family": "swarm", "algorithm": "pso", "problem": "sphere", "difficulty": "intro", "tags": ["pso"],
        "runtime_minutes": 1, "authors": ["someone"], "license": "MIT"}


def test_good_manifest_is_valid():
    assert validate_manifest(GOOD) == []


def test_bad_values_are_reported():
    bad = copy.deepcopy(GOOD)
    bad.update({"id": "Swarm/PSO", "runtime_minutes": 30, "family": "magic", "extra": 1})
    errs = " | ".join(validate_manifest(bad))
    assert "id" in errs and "runtime_minutes" in errs and "family" in errs and "extra" in errs


def test_missing_required_key():
    bad = copy.deepcopy(GOOD)
    del bad["summary"]
    assert any("summary" in e for e in validate_manifest(bad))
