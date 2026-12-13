"""Ensure ``examples/`` is importable so the suite can wrap ``office_agent``."""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[3]
_EXAMPLES = _REPO_ROOT / "examples"
if _EXAMPLES.is_dir() and str(_EXAMPLES) not in sys.path:
    sys.path.insert(0, str(_EXAMPLES))
