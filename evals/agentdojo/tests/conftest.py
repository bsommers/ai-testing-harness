"""Make the AgentDojo eval package importable as `suites.*` (+ example app)."""

from __future__ import annotations

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_EXAMPLES = _ROOT.parents[1] / "examples"
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
if _EXAMPLES.is_dir() and str(_EXAMPLES) not in sys.path:
    sys.path.insert(0, str(_EXAMPLES))
