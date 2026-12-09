"""Read project configuration and resolve repository-relative paths."""

from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = Path("configs/config.yaml")


def resolve_project_path(path: str | Path) -> Path:
    """Resolve a path using the repository root for relative inputs."""
    return (PROJECT_ROOT / path).resolve()


def load_config(path: str | Path = DEFAULT_CONFIG) -> dict[str, Any]:
    """Load a YAML configuration whose top level is a mapping."""
    with resolve_project_path(path).open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    if not isinstance(config, dict) or not all(isinstance(key, str) for key in config):
        raise ValueError("Expected a top-level YAML mapping with string keys")
    return config
