import subprocess
import sys


def test_module_help_exits_zero():
    proc = subprocess.run(
        [sys.executable, "-m", "ai_testing", "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0
    assert "OWASP" in proc.stdout or "trustworthiness" in proc.stdout.lower()


def test_doctor_runs():
    proc = subprocess.run(
        [sys.executable, "-m", "ai_testing", "doctor"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0
    assert "owasp" in proc.stdout.lower()
