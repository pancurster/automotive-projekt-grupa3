"""Project configuration loading helpers."""

from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / 'config' / 'config.yaml'


def _resolve_path(value):
    path = Path(value)
    return path if path.is_absolute() else PROJECT_ROOT / path


def load_config(config_path=None):
    """Load YAML configuration and resolve relative paths against the project root."""
    path = Path(config_path) if config_path is not None else DEFAULT_CONFIG_PATH
    with path.open(encoding='utf-8') as file:
        cfg = yaml.safe_load(file) or {}

    cfg['project_root'] = PROJECT_ROOT
    if 'paths' in cfg and cfg['paths'] is not None:
        cfg['paths'] = {
            key: _resolve_path(rel_path)
            for key, rel_path in cfg['paths'].items()
        }
    return cfg
