import json
from pathlib import Path

def test_suite_config_exists():
    cfg = Path(__file__).resolve().parents[1] / 'suite_config.json'
    data = json.loads(cfg.read_text())
    assert data['suite_name']
