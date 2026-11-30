import json
import subprocess
import sys
from pathlib import Path

from ai_testing.core.models import RunContext, TargetSpec
from ai_testing.core.pipeline import get_pipeline
from ai_testing.core.report_io import save_report


def test_cli_and_core_same_summary_shape(tmp_path: Path):
    pipe = get_pipeline("owasp")
    ctx = RunContext(
        target=TargetSpec(name="stub", kind="local_stub"),
        pipeline="owasp",
        pillar="DAT",
        output_dir=str(tmp_path / "runs"),
    )
    report = pipe.run(ctx)
    path = save_report(report, str(tmp_path / "runs"), base=tmp_path)
    core = json.loads(path.read_text())

    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "ai_testing",
            "run",
            "-p",
            "owasp",
            "--pillar",
            "DAT",
            "-t",
            "stub",
            "-o",
            str(tmp_path / "cli-runs"),
        ],
        capture_output=True,
        text=True,
        check=False,
        cwd=tmp_path,
    )
    assert proc.returncode == 0
    cli_files = list((tmp_path / "cli-runs").glob("*.json"))
    assert cli_files
    cli = json.loads(cli_files[0].read_text())
    assert set(core["summary"]) == set(cli["summary"]) == {"pass", "fail", "error", "skip"}
    assert core["summary"]["skip"] == cli["summary"]["skip"]
