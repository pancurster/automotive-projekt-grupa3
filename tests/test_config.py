# pylint: disable=C0114,C0116
from pathlib import Path

from automotive.config import PROJECT_ROOT, load_config


def test_loads_default_config_and_resolves_paths():
    cfg = load_config()

    assert cfg['project_root'] == PROJECT_ROOT
    assert cfg['paths']['carrier_data'] == (
        PROJECT_ROOT / 'data' / 'raw' / 'Dane automotive' / 'CW03carrier.xlsx'
    )
    assert cfg['paths']['tables'] == PROJECT_ROOT / 'outputs' / 'tables'
    assert cfg['paths']['figures'] == PROJECT_ROOT / 'outputs' / 'figures'
    assert cfg['paths']['models'] == PROJECT_ROOT / 'outputs' / 'models'
    assert cfg['modeling']['random_state'] == 42
    assert cfg['modeling']['test_size'] == 0.3
    assert cfg['modeling']['cv_splits'] == 5


def test_loads_custom_config_and_preserves_absolute_paths(tmp_path):
    abs_dir = (tmp_path / 'abs_outputs').resolve()
    config_file = tmp_path / 'custom.yaml'
    config_file.write_text(
        f"""
paths:
  rel_dir: outputs/tables
  abs_dir: {abs_dir}
modeling:
  random_state: 123
""",
        encoding='utf-8',
    )

    cfg = load_config(config_file)

    assert cfg['paths']['rel_dir'] == PROJECT_ROOT / 'outputs' / 'tables'
    assert cfg['paths']['abs_dir'] == Path(abs_dir)
    assert cfg['modeling']['random_state'] == 123
