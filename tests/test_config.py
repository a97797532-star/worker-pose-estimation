from pathlib import Path

import pytest

from src.utils.config import PROJECT_ROOT, load_config, resolve_project_path


def test_default_config_resolves_from_other_directory(monkeypatch, tmp_path) -> None:
    monkeypatch.chdir(tmp_path)
    config = load_config()
    assert sum(config["data"]["split"].values()) == pytest.approx(1)
    assert resolve_project_path(config["data"]["raw_dir"]) == PROJECT_ROOT / "data/raw"
    assert resolve_project_path(Path("data/raw")).is_absolute()


def test_absolute_config_and_invalid_yaml_root(tmp_path) -> None:
    path = tmp_path / "config.yaml"
    path.write_text("model: test\n", encoding="utf-8")
    assert load_config(path) == {"model": "test"}
    path.write_text("- invalid\n", encoding="utf-8")
    with pytest.raises(ValueError, match="YAML mapping"):
        load_config(path)
