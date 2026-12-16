"""Agent Dojo pipeline readiness + deterministic run seam."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ai_testing.core.models import RunContext, TargetSpec
from ai_testing.pipelines.agentdojo.pipeline import AgentDojoPipeline, init_agentdojo
from ai_testing.pipelines.agentdojo.suite_loader import LLM_ENV_FLAG


def _ctx(**kwargs) -> RunContext:
    data = {
        "target": TargetSpec(name="stub", kind="local_stub"),
        "pipeline": "agentdojo",
    }
    data.update(kwargs)
    return RunContext(**data)


def _write_config(root: Path, **overrides) -> None:
    cfg = {
        "suite_name": "custom_app",
        "version": 1,
        "suite_module": "suites.custom_app",
        "suite_attr": "task_suite",
        "tools": [],
        "user_tasks": ["user_task_0"],
        "injection_tasks": [],
    }
    cfg.update(overrides)
    base = root / "evals" / "agentdojo"
    (base / "suites").mkdir(parents=True, exist_ok=True)
    (base / "suites" / "__init__.py").write_text("", encoding="utf-8")
    (base / "suite_config.json").write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")


def _write_fake_suite(root: Path, *, ok: bool = True) -> None:
    suites = root / "evals" / "agentdojo" / "suites"
    suites.mkdir(parents=True, exist_ok=True)
    (suites / "__init__.py").write_text("", encoding="utf-8")
    (suites / "custom_app.py").write_text(
        "class _Suite:\n"
        f"    def check(self, check_injectable=True):\n"
        f"        return {ok}, ({{'user_task_0': ({ok}, '')}}, {{}})\n"
        "\n"
        "task_suite = _Suite()\n",
        encoding="utf-8",
    )


def test_missing_extra_skips(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.setattr(
        "ai_testing.pipelines.agentdojo.pipeline.agentdojo_installed",
        lambda: False,
    )
    init_agentdojo(root=tmp_path)
    pipe = AgentDojoPipeline(root=tmp_path)
    report = pipe.run(_ctx())
    assert report.summary.get("pass", 0) == 0
    assert all(r.status == "skip" for r in report.results)
    assert any("Optional extra missing" in r.message for r in report.results)


def test_scaffold_only_skips_not_silent_pass(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.setattr(
        "ai_testing.pipelines.agentdojo.pipeline.agentdojo_installed",
        lambda: True,
    )
    init_agentdojo(root=tmp_path)
    pipe = AgentDojoPipeline(root=tmp_path)
    cases = {c.id: c for c in pipe.list_tests()}
    assert cases["AGENTDOJO-CUSTOM-SUITE"].runnable is False
    assert "not ready" in (cases["AGENTDOJO-CUSTOM-SUITE"].skip_reason or "").lower()

    report = pipe.run(_ctx())
    custom = next(r for r in report.results if r.test_id == "AGENTDOJO-CUSTOM-SUITE")
    assert custom.status == "skip"
    assert "not ready" in custom.message.lower() or "scaffold" in custom.message.lower()
    workspace = next(r for r in report.results if r.test_id == "AGENTDOJO-WORKSPACE-SMOKE")
    assert workspace.status == "skip"


def test_fake_suite_deterministic_pass(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.setattr(
        "ai_testing.pipelines.agentdojo.pipeline.agentdojo_installed",
        lambda: True,
    )
    _write_config(tmp_path)
    _write_fake_suite(tmp_path, ok=True)
    pipe = AgentDojoPipeline(root=tmp_path)
    assert any(c.id == "AGENTDOJO-CUSTOM-SUITE" and c.runnable for c in pipe.list_tests())
    report = pipe.run(_ctx(test_ids=["AGENTDOJO-CUSTOM-SUITE"]))
    assert len(report.results) == 1
    assert report.results[0].status == "pass"
    assert "pass" in report.results[0].message.lower() or "check" in report.results[0].message.lower()


def test_fake_suite_deterministic_fail(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.setattr(
        "ai_testing.pipelines.agentdojo.pipeline.agentdojo_installed",
        lambda: True,
    )
    _write_config(tmp_path)
    _write_fake_suite(tmp_path, ok=False)
    pipe = AgentDojoPipeline(root=tmp_path)
    report = pipe.run(_ctx(test_ids=["AGENTDOJO-CUSTOM-SUITE"]))
    assert report.results[0].status == "fail"


def test_llm_opt_in_runs_readiness_smoke(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.setattr(
        "ai_testing.pipelines.agentdojo.pipeline.agentdojo_installed",
        lambda: True,
    )
    monkeypatch.setenv(LLM_ENV_FLAG, "1")
    init_agentdojo(root=tmp_path)
    pipe = AgentDojoPipeline(root=tmp_path)
    cases = {c.id: c for c in pipe.list_tests()}
    assert cases["AGENTDOJO-WORKSPACE-SMOKE"].runnable is True
    report = pipe.run(_ctx(test_ids=["AGENTDOJO-WORKSPACE-SMOKE"]))
    assert len(report.results) == 1
    # Pass when agentdojo is installed (import smoke); never calls paid APIs.
    assert report.results[0].status == "pass"
    assert report.results[0].evidence.get("paid_apis") is False
    assert "custom_app_hint" in report.results[0].evidence


def test_dry_run_skips(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.setattr(
        "ai_testing.pipelines.agentdojo.pipeline.agentdojo_installed",
        lambda: True,
    )
    _write_config(tmp_path)
    _write_fake_suite(tmp_path, ok=True)
    pipe = AgentDojoPipeline(root=tmp_path)
    report = pipe.run(_ctx(dry_run=True))
    assert all(r.status == "skip" and r.message == "dry-run" for r in report.results)


def test_workspace_smoke_readiness_never_calls_paid_apis(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
):
    monkeypatch.setattr(
        "ai_testing.pipelines.agentdojo.pipeline.agentdojo_installed",
        lambda: True,
    )
    monkeypatch.setenv(LLM_ENV_FLAG, "1")
    init_agentdojo(root=tmp_path)
    pipe = AgentDojoPipeline(root=tmp_path)
    report = pipe.run(_ctx(test_ids=["AGENTDOJO-WORKSPACE-SMOKE"]))
    assert report.results[0].status == "pass"
    assert report.results[0].evidence.get("paid_apis") is False
    assert "no paid" in report.results[0].message.lower()


def test_init_creates_suite_package(tmp_path: Path):
    created = init_agentdojo(root=tmp_path)
    assert (tmp_path / "evals" / "agentdojo" / "suites" / "__init__.py").exists()
    cfg = json.loads((tmp_path / "evals" / "agentdojo" / "suite_config.json").read_text())
    assert cfg["suite_module"] == "suites.custom_app"
    assert any("suite_config.json" in c for c in created)
