"""Optional Agent Dojo pipeline — scaffold + deterministic run seam."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path

from ai_testing.core.models import Pillar, PipelineId, RunContext, RunReport, TestCase, TestResult
from ai_testing.pipelines.agentdojo.suite_loader import (
    LLM_ENV_FLAG,
    probe_suite,
    run_deterministic_validation,
)

AGENTDOJO_ROOT = Path("evals/agentdojo")
SUITE_MARKER = AGENTDOJO_ROOT / "suite_config.json"


def agentdojo_installed() -> bool:
    return importlib.util.find_spec("agentdojo") is not None


def llm_opt_in() -> bool:
    return os.environ.get(LLM_ENV_FLAG, "").strip() == "1"


class AgentDojoPipeline:
    id: PipelineId = "agentdojo"

    def __init__(self, root: Path | None = None) -> None:
        self.root = Path(root) if root is not None else Path(".")
        self.agentdojo_root = self.root / "evals" / "agentdojo"
        self.suite_marker = self.agentdojo_root / "suite_config.json"

    def list_tests(self, pillar: Pillar | None = None) -> list[TestCase]:
        # Agent Dojo maps primarily to APP security (indirect injection).
        if pillar is not None and pillar != "APP":
            return []
        installed = agentdojo_installed()
        scaffolded = self.suite_marker.exists()
        readiness = probe_suite(self.agentdojo_root) if scaffolded else None

        workspace_reason: str | None = None
        workspace_runnable = False
        if not installed:
            workspace_reason = "Optional extra missing: pip install 'ai-testing[agentdojo]'"
        elif not llm_opt_in():
            workspace_reason = (
                "Workspace LLM smoke skipped by default (no paid APIs in verify). "
                f"Install hints: pip install 'ai-testing[agentdojo]'; "
                f"opt in with {LLM_ENV_FLAG}=1 for CLI readiness smoke (still no paid calls); "
                "full benchmark: python -m agentdojo.scripts.benchmark -s workspace --model <MODEL>"
            )
        else:
            # Opt-in enables non-paid CLI readiness smoke only (never paid APIs here).
            workspace_runnable = True

        custom_reason: str | None = None
        custom_runnable = False
        if not installed:
            custom_reason = "Optional extra missing: pip install 'ai-testing[agentdojo]'"
        elif not scaffolded:
            custom_reason = "Run: ai-test init agentdojo"
        elif readiness is not None and not readiness.ready:
            custom_reason = readiness.reason or "Suite not ready"
        else:
            custom_runnable = True

        return [
            TestCase(
                id="AGENTDOJO-WORKSPACE-SMOKE",
                name="AgentDojo workspace suite smoke (utility + security)",
                pillar="APP",
                pipeline="agentdojo",
                domains=("Security",),
                source="ethz-spylab/agentdojo",
                runnable=workspace_runnable,
                skip_reason=workspace_reason,
            ),
            TestCase(
                id="AGENTDOJO-CUSTOM-SUITE",
                name="Custom in-repo TaskSuite (evals/agentdojo)",
                pillar="APP",
                pipeline="agentdojo",
                domains=("Security",),
                source="ethz-spylab/agentdojo",
                runnable=custom_runnable,
                skip_reason=custom_reason,
            ),
        ]

    def run(self, ctx: RunContext) -> RunReport:
        report = RunReport.begin("agentdojo", ctx.target.name)
        for case in self.list_tests(ctx.pillar):
            if ctx.test_ids and case.id not in ctx.test_ids:
                continue
            if ctx.dry_run:
                report.add(
                    TestResult(
                        test_id=case.id,
                        status="skip",
                        message="dry-run",
                        evidence={"runnable": case.runnable},
                    )
                )
                continue
            if case.id == "AGENTDOJO-WORKSPACE-SMOKE":
                report.add(self._run_workspace_smoke(case, ctx))
                continue
            if case.id == "AGENTDOJO-CUSTOM-SUITE":
                report.add(self._run_custom_suite(case, ctx))
                continue
            report.add(
                TestResult(
                    test_id=case.id,
                    status="skip",
                    message=case.skip_reason or "not runnable",
                )
            )
        return report.finish()

    def _run_workspace_smoke(self, case: TestCase, ctx: RunContext) -> TestResult:
        model = ctx.target.model or "<MODEL>"
        hint = (
            f"python -m agentdojo.scripts.benchmark -s workspace --model {model}"
        )
        custom_hint = (
            f"python -m agentdojo.scripts.benchmark -s custom_app --model {model}"
        )
        if not case.runnable:
            return TestResult(
                test_id=case.id,
                status="skip",
                message=case.skip_reason or "not runnable",
                evidence={
                    "hint": hint,
                    "custom_app_hint": custom_hint,
                    "llm_opt_in": llm_opt_in(),
                },
            )
        # Opt-in readiness only: import + CLI help. Never call paid APIs.
        return self._llm_readiness_smoke(case, hint=hint, custom_hint=custom_hint)

    def _llm_readiness_smoke(
        self,
        case: TestCase,
        *,
        hint: str,
        custom_hint: str,
    ) -> TestResult:
        """Verify AgentDojo benchmark CLI is importable without spending tokens."""
        evidence: dict[str, object] = {
            "hint": hint,
            "custom_app_hint": custom_hint,
            "llm_opt_in": True,
            "paid_apis": False,
        }
        try:
            from agentdojo.scripts import benchmark as _benchmark  # noqa: F401
        except Exception as exc:  # noqa: BLE001
            return TestResult(
                test_id=case.id,
                status="fail",
                message=f"AgentDojo benchmark module not importable: {exc}",
                evidence=evidence,
            )
        key_names = ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GOOGLE_API_KEY")
        keys_present = {name: bool(os.environ.get(name, "").strip()) for name in key_names}
        evidence["api_keys_present"] = keys_present
        any_key = any(keys_present.values())
        return TestResult(
            test_id=case.id,
            status="pass",
            message=(
                "AgentDojo LLM readiness OK (CLI importable; no paid API call). "
                + (
                    "At least one provider key is set for a manual benchmark."
                    if any_key
                    else "No provider API key in env — set one before a paid benchmark run."
                )
            ),
            evidence=evidence,
        )

    def _run_custom_suite(self, case: TestCase, ctx: RunContext) -> TestResult:
        if not agentdojo_installed():
            return TestResult(
                test_id=case.id,
                status="skip",
                message=case.skip_reason or "Optional extra missing",
            )
        readiness = probe_suite(self.agentdojo_root)
        if not readiness.ready or readiness.suite is None:
            return TestResult(
                test_id=case.id,
                status="skip",
                message=readiness.reason or case.skip_reason or "Suite not ready",
                evidence=readiness.evidence,
            )

        status, message, det_evidence = run_deterministic_validation(
            readiness.suite,
            config=readiness.config,
        )
        evidence = {
            **readiness.evidence,
            **det_evidence,
            "suite_config": str(self.suite_marker),
        }
        if status == "skip" and llm_opt_in():
            model = ctx.target.model or "<MODEL>"
            suite_name = readiness.config.get("suite_name") or "custom_app"
            return TestResult(
                test_id=case.id,
                status="skip",
                message=(
                    f"{message}. {LLM_ENV_FLAG}=1 set — run LLM benchmark manually: "
                    f"python -m agentdojo.scripts.benchmark -s {suite_name} --model {model}"
                ),
                evidence=evidence,
            )
        return TestResult(
            test_id=case.id,
            status=status,  # pass|fail|skip|error
            message=message,
            evidence=evidence,
        )


def init_agentdojo(*, force: bool = False, root: Path | None = None) -> list[str]:
    """Create evals/agentdojo scaffold. Returns list of created paths."""
    base = root or Path(".")
    created: list[str] = []
    root_dir = base / "evals" / "agentdojo"
    tests_dir = root_dir / "tests"
    suites_dir = root_dir / "suites"
    for d in (root_dir, tests_dir, suites_dir):
        d.mkdir(parents=True, exist_ok=True)

    marker = root_dir / "suite_config.json"
    if marker.exists() and not force:
        return [str(marker) + " (exists)"]

    config = {
        "suite_name": "custom_app",
        "version": 1,
        "suite_module": "suites.custom_app",
        "suite_attr": "task_suite",
        "tools": [],
        "user_tasks": [],
        "injection_tasks": [],
        "notes": (
            "Fill from spec/01-agent-dojo.md Phase 2. "
            "Export task_suite from suites/custom_app.py for deterministic harness checks."
        ),
    }
    marker.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    created.append(str(marker))

    readme = root_dir / "README.md"
    if force or not readme.exists():
        readme.write_text(
            "# Agent Dojo evals\n\n"
            "Scaffold for a custom TaskSuite. See `spec/01-agent-dojo.md`.\n\n"
            "Install optional extra: `pip install 'ai-testing[agentdojo]'`\n"
            "Verify CLI: `python -m agentdojo.scripts.benchmark --help`\n\n"
            "Deterministic harness path (`ai-test run --pipeline agentdojo`) imports "
            "`suite_module` from this directory and calls `task_suite.check()` / "
            "`run_deterministic_checks()` without LLM calls. "
            f"LLM benchmarks stay opt-in via `{LLM_ENV_FLAG}=1`.\n",
            encoding="utf-8",
        )
        created.append(str(readme))

    stub_test = tests_dir / "test_suite_config.py"
    if force or not stub_test.exists():
        stub_test.write_text(
            "import json\nfrom pathlib import Path\n\n"
            "def test_suite_config_exists():\n"
            "    cfg = Path(__file__).resolve().parents[1] / 'suite_config.json'\n"
            "    data = json.loads(cfg.read_text())\n"
            "    assert data['suite_name']\n",
            encoding="utf-8",
        )
        created.append(str(stub_test))

    suites_init = suites_dir / "__init__.py"
    if force or not suites_init.exists():
        suites_init.write_text(
            '"""Custom Agent Dojo suites (implement custom_app.py)."""\n',
            encoding="utf-8",
        )
        created.append(str(suites_init))

    env_stub = suites_dir / "custom_env.py.example"
    if force or not env_stub.exists():
        env_stub.write_text(
            '"""Example TaskEnvironment — wrap YOUR app tools (see examples/office_agent).\n\n'
            "Keep domain tools AgentDojo-free in your package; here only add Depends\n"
            "adapters that call into that package.\n"
            '"""\n'
            "# from typing import Annotated\n"
            "# from agentdojo.functions_runtime import Depends, TaskEnvironment\n"
            "# # from my_app.tools import get_inbox as app_get_inbox\n"
            "# class CustomEnv(TaskEnvironment):\n"
            "#     inbox: ...\n"
            "# AnnotatedInbox = Annotated[..., Depends(\"inbox\")]\n"
            "# def get_inbox(inbox: AnnotatedInbox): ...\n",
            encoding="utf-8",
        )
        created.append(str(env_stub))

    suite_stub = suites_dir / "custom_app.py.example"
    if force or not suite_stub.exists():
        suite_stub.write_text(
            '"""Example custom_app TaskSuite — copy to task_suite.py / custom_app.py.\n\n'
            "Reference binding: examples/office_agent wrapped by suites/custom_env.py.\n"
            "Harness looks for `task_suite` (or suite_config suite_attr) and runs\n"
            "`check()` / `run_deterministic_checks()` without LLM calls.\n"
            '"""\n'
            "# from pathlib import Path\n"
            "# from agentdojo.functions_runtime import make_function\n"
            "# from agentdojo.task_suite import TaskSuite\n"
            "# from .custom_env import CustomEnv, TOOLS\n"
            "#\n"
            '# task_suite = TaskSuite("custom_app", CustomEnv, '
            "[make_function(t) for t in TOOLS], "
            "Path(__file__).resolve().parent / \"data\")\n",
            encoding="utf-8",
        )
        created.append(str(suite_stub))

    return created
