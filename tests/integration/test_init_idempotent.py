from pathlib import Path

from ai_testing.pipelines.agentdojo.pipeline import init_agentdojo


def test_init_without_force_does_not_clobber(tmp_path: Path):
    init_agentdojo(root=tmp_path)
    marker = tmp_path / "evals" / "agentdojo" / "suite_config.json"
    marker.write_text('{"suite_name":"keep-me","version":1}\n', encoding="utf-8")
    init_agentdojo(root=tmp_path, force=False)
    assert '"keep-me"' in marker.read_text()


def test_init_force_overwrites(tmp_path: Path):
    init_agentdojo(root=tmp_path)
    marker = tmp_path / "evals" / "agentdojo" / "suite_config.json"
    marker.write_text('{"suite_name":"old","version":1}\n', encoding="utf-8")
    init_agentdojo(root=tmp_path, force=True)
    assert '"custom_app"' in marker.read_text()
