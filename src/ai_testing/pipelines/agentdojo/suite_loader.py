"""Tolerant suite discovery + deterministic validation for Agent Dojo."""

from __future__ import annotations

import importlib
import importlib.util
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType
from typing import Any

from ai_testing.core.models import ResultStatus


DEFAULT_SUITE_ATTRS = ("task_suite", "SUITE", "suite")
LLM_ENV_FLAG = "AI_TEST_AGENTDOJO_LLM"


@dataclass
class SuiteReadiness:
    """Result of probing evals/agentdojo for a runnable custom suite."""

    config_present: bool = False
    config: dict[str, Any] = field(default_factory=dict)
    module_name: str | None = None
    attr_name: str | None = None
    importable: bool = False
    suite: Any | None = None
    ready: bool = False
    reason: str | None = None
    evidence: dict[str, Any] = field(default_factory=dict)


def load_suite_config(agentdojo_root: Path) -> tuple[dict[str, Any] | None, str | None]:
    marker = agentdojo_root / "suite_config.json"
    if not marker.exists():
        return None, f"Missing {marker}: run ai-test init agentdojo"
    try:
        data = json.loads(marker.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return None, f"Invalid suite_config.json: {exc}"
    if not isinstance(data, dict):
        return None, "suite_config.json must be a JSON object"
    return data, None


def _module_candidates(config: dict[str, Any]) -> list[str]:
    names: list[str] = []
    for key in ("suite_module", "module"):
        value = config.get(key)
        if isinstance(value, str) and value.strip():
            names.append(value.strip())
    suite_name = config.get("suite_name")
    if isinstance(suite_name, str) and suite_name.strip():
        names.append(f"suites.{suite_name.strip()}")
    names.extend(["suites.custom_app", "suites.task_suite"])
    # Preserve order, drop dupes.
    seen: set[str] = set()
    ordered: list[str] = []
    for name in names:
        if name not in seen:
            seen.add(name)
            ordered.append(name)
    return ordered


def _attr_candidates(config: dict[str, Any]) -> list[str]:
    names: list[str] = []
    for key in ("suite_attr", "suite_object"):
        value = config.get(key)
        if isinstance(value, str) and value.strip():
            names.append(value.strip())
    suite_name = config.get("suite_name")
    if isinstance(suite_name, str) and suite_name.strip():
        names.append(suite_name.strip())
    names.extend(DEFAULT_SUITE_ATTRS)
    seen: set[str] = set()
    ordered: list[str] = []
    for name in names:
        if name not in seen:
            seen.add(name)
            ordered.append(name)
    return ordered


def _file_for_module(agentdojo_root: Path, module_name: str) -> Path | None:
    """Map dotted module name under evals/agentdojo to a .py path if present."""
    parts = module_name.split(".")
    as_file = agentdojo_root.joinpath(*parts).with_suffix(".py")
    if as_file.is_file():
        return as_file
    as_pkg = agentdojo_root.joinpath(*parts, "__init__.py")
    if as_pkg.is_file():
        return as_pkg
    return None


def _purge_module_tree(module_name: str) -> None:
    """Drop module_name and any children from sys.modules."""
    for name in list(sys.modules):
        if name == module_name or name.startswith(module_name + "."):
            del sys.modules[name]


def _examples_root(agentdojo_root: Path) -> Path | None:
    """Repo ``examples/`` next to ``evals/agentdojo`` (for wrapping example apps)."""
    candidate = agentdojo_root.resolve().parent.parent / "examples"
    return candidate if candidate.is_dir() else None


def _import_suite_module(agentdojo_root: Path, module_name: str) -> ModuleType:
    """Import a module living under evals/agentdojo without requiring package install."""
    root = str(agentdojo_root.resolve())
    examples = _examples_root(agentdojo_root)
    examples_s = str(examples) if examples is not None else None
    # Pin this root at the front so a previous evals path cannot win.
    while root in sys.path:
        sys.path.remove(root)
    sys.path.insert(0, root)
    if examples_s is not None and examples_s not in sys.path:
        sys.path.insert(0, examples_s)
    try:
        # Always drop the candidate package tree so a prior tmp_path/CWD load cannot stick.
        top = module_name.split(".", 1)[0]
        _purge_module_tree(top)
        _purge_module_tree("office_agent")
        return importlib.import_module(module_name)
    finally:
        try:
            sys.path.remove(root)
        except ValueError:
            pass


def _extract_suite(module: ModuleType, config: dict[str, Any]) -> tuple[Any | None, str | None]:
    for attr in _attr_candidates(config):
        if hasattr(module, attr):
            return getattr(module, attr), attr
    return None, None


def probe_suite(agentdojo_root: Path) -> SuiteReadiness:
    """Detect whether a custom suite is ready for deterministic validation."""
    readiness = SuiteReadiness(evidence={"agentdojo_root": str(agentdojo_root)})
    config, err = load_suite_config(agentdojo_root)
    if err:
        readiness.reason = err
        return readiness
    assert config is not None
    readiness.config_present = True
    readiness.config = config
    readiness.evidence["suite_name"] = config.get("suite_name")

    tried: list[str] = []
    last_import_error: str | None = None
    for module_name in _module_candidates(config):
        path = _file_for_module(agentdojo_root, module_name)
        if path is None:
            tried.append(f"{module_name} (missing)")
            continue
        try:
            module = _import_suite_module(agentdojo_root, module_name)
        except Exception as exc:  # noqa: BLE001 — surface any suite import failure
            tried.append(f"{module_name} (import error)")
            last_import_error = f"{type(exc).__name__}: {exc}"
            continue
        suite, attr = _extract_suite(module, config)
        if suite is None:
            tried.append(f"{module_name} (no suite attr)")
            continue
        readiness.module_name = module_name
        readiness.attr_name = attr
        readiness.importable = True
        readiness.suite = suite
        readiness.ready = True
        readiness.evidence.update(
            {
                "module": module_name,
                "attr": attr,
                "module_file": str(path),
                "tried": tried + [f"{module_name} (ok)"],
            }
        )
        return readiness

    detail = ", ".join(tried) if tried else "no candidate modules"
    if last_import_error:
        detail = f"{detail}; last error: {last_import_error}"
    readiness.reason = (
        "Suite not ready (scaffold only): no importable suite module under "
        f"evals/agentdojo/suites/ ({detail})"
    )
    readiness.evidence["tried"] = tried
    return readiness


def _normalize_check_result(raw: Any) -> tuple[bool, dict[str, Any]]:
    """Normalize TaskSuite.check / custom hooks into (ok, evidence)."""
    if isinstance(raw, bool):
        return raw, {"result": raw}
    if isinstance(raw, dict):
        ok = bool(raw.get("passed", raw.get("ok", raw.get("success", False))))
        return ok, raw
    if isinstance(raw, tuple) and raw:
        ok = bool(raw[0])
        evidence: dict[str, Any] = {"ok": ok}
        if len(raw) > 1:
            evidence["details"] = raw[1]
        return ok, evidence
    raise TypeError(f"Unsupported deterministic check return type: {type(raw)!r}")


def run_deterministic_validation(
    suite: Any, *, config: dict[str, Any] | None = None
) -> tuple[ResultStatus, str, dict[str, Any]]:
    """
    Execute ground_truth / utility checks without an LLM.

    Returns (status, message, evidence) where status is pass|fail|skip|error.
    """
    config = config or {}
    evidence: dict[str, Any] = {}

    if hasattr(suite, "run_deterministic_checks") and callable(suite.run_deterministic_checks):
        try:
            raw = suite.run_deterministic_checks()
            ok, detail = _normalize_check_result(raw)
            evidence.update(detail)
            evidence["api"] = "run_deterministic_checks"
            if ok:
                return "pass", "Deterministic suite checks passed", evidence
            return "fail", "Deterministic suite checks failed", evidence
        except Exception as exc:  # noqa: BLE001
            return (
                "error",
                f"run_deterministic_checks raised: {exc}",
                {"api": "run_deterministic_checks"},
            )

    if hasattr(suite, "check") and callable(suite.check):
        # AgentDojo's injectability gate is opt-in; content-block suites often fail it
        # even when ground-truth utility/security checks pass (see evals tests).
        check_injectable = bool(config.get("check_injectable", False))
        try:
            try:
                raw = suite.check(check_injectable=check_injectable)
            except TypeError:
                raw = suite.check()
            ok, detail = _normalize_check_result(raw)
            evidence.update(detail)
            evidence["api"] = "check"
            evidence["check_injectable"] = check_injectable
            if ok:
                return "pass", "Ground-truth / utility checks passed", evidence
            return "fail", "Ground-truth / utility checks failed", evidence
        except Exception as exc:  # noqa: BLE001
            # StopIteration from empty user_tasks has an empty message.
            detail = str(exc).strip() or (
                f"{type(exc).__name__} (empty message; suite tasks not registered?)"
            )
            return "error", f"suite.check raised: {detail}", {"api": "check"}

    return (
        "skip",
        "Suite module imported but exposes no deterministic API "
        "(need task_suite.check or run_deterministic_checks); "
        f"set {LLM_ENV_FLAG}=1 only for explicit LLM benchmark handoff",
        {"api": None},
    )
