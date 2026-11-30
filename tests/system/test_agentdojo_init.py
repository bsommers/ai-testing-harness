from pathlib import Path

from ai_testing.pipelines.agentdojo.pipeline import init_agentdojo


def test_init_agentdojo_creates_scaffold(tmp_path: Path):
    created = init_agentdojo(root=tmp_path)
    assert (tmp_path / "evals" / "agentdojo" / "suite_config.json").exists()
    assert any("suite_config.json" in c for c in created)
