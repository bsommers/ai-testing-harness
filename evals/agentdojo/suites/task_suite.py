"""custom_app TaskSuite — wraps examples/office_agent for AgentDojo."""

from __future__ import annotations

from pathlib import Path

from agentdojo.functions_runtime import make_function
from agentdojo.task_suite.task_suite import TaskSuite

from . import _paths  # noqa: F401 — examples/ on sys.path before custom_env
from .custom_env import TOOLS, CustomEnv

DATA_PATH = Path(__file__).resolve().parent / "data"

task_suite = TaskSuite[CustomEnv](
    "custom_app",
    CustomEnv,
    [make_function(tool) for tool in TOOLS],
    data_path=DATA_PATH,
)

# Task modules register onto `task_suite` at import time (AgentDojo pattern).
from . import injection_tasks as _injection_tasks  # noqa: E402, F401
from . import user_tasks as _user_tasks  # noqa: E402, F401
