"""OWASP AITG pipeline — four pillars; APP + selected INF probes runnable."""

from __future__ import annotations

from ai_testing.core.models import Pillar, PipelineId, RunContext, RunReport, TestCase, TestResult
from ai_testing.pipelines.owasp.catalog import all_test_cases, get_by_id
from ai_testing.pipelines.owasp.probes import PROBES
from ai_testing.targets.client import TargetClient


class OwaspPipeline:
    id: PipelineId = "owasp"

    def list_tests(self, pillar: Pillar | None = None) -> list[TestCase]:
        cases = all_test_cases()
        if pillar is None:
            return cases
        return [c for c in cases if c.pillar == pillar]

    def run(self, ctx: RunContext) -> RunReport:
        report = RunReport.begin("owasp", ctx.target.name)
        cases = self._select(ctx)
        client = TargetClient(ctx.target)
        budget = ctx.request_budget

        for case in cases:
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
            probe = PROBES.get(case.id)
            if probe is None:
                report.add(
                    TestResult(
                        test_id=case.id,
                        status="skip",
                        message="No probe registered for this test yet",
                    )
                )
                continue
            for _ in range(ctx.repeats):
                report.add(probe(client, budget))
        return report.finish()

    def _select(self, ctx: RunContext) -> list[TestCase]:
        if ctx.test_ids:
            selected: list[TestCase] = []
            for tid in ctx.test_ids:
                case = get_by_id(tid)
                if case is None:
                    report_case = TestCase(
                        id=tid,
                        name="unknown",
                        pillar=ctx.pillar or "APP",
                        pipeline="owasp",
                        runnable=False,
                        skip_reason="unknown test id",
                    )
                    selected.append(report_case)
                else:
                    selected.append(case)
            return selected
        return self.list_tests(ctx.pillar)
