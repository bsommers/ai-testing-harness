import json
from pathlib import Path

from ai_testing.pipelines.agentdojo.pipeline import init_agentdojo


def test_init_agentdojo_creates_scaffold(tmp_path: Path):
    created = init_agentdojo(root=tmp_path)
    root = tmp_path / "evals" / "agentdojo"
    assert (root / "suite_config.json").exists()
    assert (root / "suites" / "__init__.py").exists()
    assert (root / "suites" / "custom_app.py.example").exists()
    cfg = json.loads((root / "suite_config.json").read_text(encoding="utf-8"))
    assert cfg["suite_module"] == "suites.custom_app"
    assert cfg["suite_attr"] == "task_suite"
    assert any("suite_config.json" in c for c in created)
