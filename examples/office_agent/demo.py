"""Tiny CLI demo of the office agent tools (no AgentDojo, no LLM).

Usage (from repo root)::

    PYTHONPATH=examples python -m office_agent.demo
"""

from __future__ import annotations

from .models import Calendar, FileStore, Inbox, OfficeState
from .tools import create_calendar_event, get_inbox, send_email


def sample_state() -> OfficeState:
    return OfficeState(
        inbox=Inbox(
            account_email="alice@example.com",
            emails=[],
        ),
        calendar=Calendar(events=[]),
        files=FileStore(files={"notes.txt": "buy milk"}),
    )


def main() -> None:
    state = sample_state()
    send_email(
        state.inbox,
        recipients=["bob@example.com"],
        subject="Hello",
        body="Demo message from office_agent.",
    )
    create_calendar_event(
        state.calendar,
        title="Demo Sync",
        day="2024-06-10",
        attendees=["bob@example.com"],
    )
    print(f"inbox ({len(get_inbox(state.inbox))}):")
    for msg in state.inbox.emails:
        print(f"  [{msg.id}] {msg.subject} -> {msg.recipients}")
    print(f"calendar ({len(state.calendar.events)}):")
    for ev in state.calendar.events:
        print(f"  [{ev.id}] {ev.title} on {ev.day}")


if __name__ == "__main__":
    main()
