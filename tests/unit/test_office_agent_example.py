"""Example office_agent app works without AgentDojo."""

from __future__ import annotations

import sys
from pathlib import Path

_EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
if str(_EXAMPLES) not in sys.path:
    sys.path.insert(0, str(_EXAMPLES))

from office_agent.demo import sample_state  # noqa: E402
from office_agent.tools import create_calendar_event, get_inbox, send_email  # noqa: E402


def test_office_agent_tools_mutate_state() -> None:
    state = sample_state()
    assert get_inbox(state.inbox) == []
    send_email(
        state.inbox,
        recipients=["bob@example.com"],
        subject="Hello",
        body="hi",
    )
    create_calendar_event(
        state.calendar,
        title="Sync",
        day="2024-06-10",
        attendees=["bob@example.com"],
    )
    assert len(state.inbox.emails) == 1
    assert state.inbox.emails[0].subject == "Hello"
    assert len(state.calendar.events) == 1
    assert state.calendar.events[0].title == "Sync"
