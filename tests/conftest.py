import pytest


@pytest.fixture
def repo(tmp_path):
    """A throw-away repository root (pyproject.toml + examples/)."""
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'\n")
    (tmp_path / "examples").mkdir()
    return tmp_path
