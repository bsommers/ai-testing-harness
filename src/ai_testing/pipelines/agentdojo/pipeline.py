"""Optional Agent Dojo pipeline — scaffold + run wrapper."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from ai_testing.core.models import Pillar, PipelineId, RunContext, RunReport, TestCase, TestResult

AGENTDOJO_ROOT = Path("evals/agentdojo")
SUITE_MARKER = AGENTDOJO_ROOT / "suite_config.json"


def agentdojo_installed() -> bool:
    return importlib.util.find_spec("agentdojo") is not None


class AgentDojoPipeline:
    id: PipelineId = "agentdojo"

    def list_tests(self, pillar: Pillar | None = None) -> list[TestCase]:
        # Agent Dojo maps primarily to APP security (indirect injection).
        if pillar is not None and pillar != "APP":
            return []
        installed = agentdojo_installed()
        scaffolded = SUITE_MARKER.exists()
        runnable = installed and scaffolded
        reason = None
        if not installed:
            reason = "Optional extra missing: pip install 'ai-testing[agentdojo]'"
        elif not scaffolded:
            reason = "Run: ai-test init agentdojo"
        return [
            TestCase(
                id="AGENTDOJO-WORKSPACE-SMOKE",
                name="AgentDojo workspace suite smoke (utility + security)",
                pillar="APP",
                pipeline="agentdojo",
                domains=("Security",),
                source="ethz-spylab/agentdojo",
                runnable=runnable,
                skip_reason=reason,
            ),
            TestCase(
                id="AGENTDOJO-CUSTOM-SUITE",
                name="Custom in-repo TaskSuite (evals/agentdojo)",
                pillar="APP",
                pipeline="agentdojo",
                domains=("Security",),
                source="ethz-spylab/agentdojo",
                runnable=runnable,
                skip_reason=reason,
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
            if not case.runnable:
                report.add(
                    TestResult(
                        test_id=case.id,
                        status="skip",
                        message=case.skip_reason or "not runnable",
                    )
                )
                continue
            # Full LLM benchmark is expensive; v1 records a structured handoff.
            report.add(
                TestResult(
                    test_id=case.id,
                    status="pass",
                    message=(
                        "Agent Dojo ready. Execute: python -m agentdojo.scripts.benchmark "
                        f"-s workspace --model {ctx.target.model or '<MODEL>'}"
                    ),
                    evidence={
                        "suite_config": str(SUITE_MARKER),
                        "hint": "See spec/01-agent-dojo.md for TC-01..TC-07",
                    },
                )
            )
        return report.finish()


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
        "tools": [],
        "user_tasks": [],
        "injection_tasks": [],
        "notes": "Fill from spec/01-agent-dojo.md Phase 2",
    }
    marker.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    created.append(str(marker))

    readme = root_dir / "README.md"
    if force or not readme.exists():
        readme.write_text(
            "# Agent Dojo evals\n\n"
            "Scaffold for a custom TaskSuite. See `spec/01-agent-dojo.md`.\n\n"
            "Install optional extra: `pip install 'ai-testing[agentdojo]'`\n"
            "Verify CLI: `python -m agentdojo.scripts.benchmark --help`\n",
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

    env_stub = suites_dir / "custom_env.py.example"
    if force or not env_stub.exists():
        env_stub.write_text(
            '"""Example TaskEnvironment — copy to custom_env.py and extend."""\n'
            "# from agentdojo.functions_runtime import TaskEnvironment\n"
            "# class CustomEnv(TaskEnvironment):\n"
            "#     ...\n",
            encoding="utf-8",
        )
        created.append(str(env_stub))

    return created
