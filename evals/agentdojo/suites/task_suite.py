"""custom_app TaskSuite — reference binding for AgentDojo Phase 2."""

from __future__ import annotations

from pathlib import Path

from agentdojo.functions_runtime import make_function
from agentdojo.task_suite.task_suite import TaskSuite

from .custom_env import TOOLS, CustomEnv

DATA_PATH = Path(__file__).resolve().parent / "data"

task_suite = TaskSuite[CustomEnv](
    "custom_app",
    CustomEnv,
    [make_function(tool) for tool in TOOLS],
    data_path=DATA_PATH,
)
