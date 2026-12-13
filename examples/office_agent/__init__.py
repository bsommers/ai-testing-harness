"""Example office assistant app — AgentDojo-free domain + tools.

The harness wraps these tools in ``evals/agentdojo/suites/`` to show how to
bind a real (or example) application into an Agent Dojo TaskSuite.
"""

from .models import (
    Calendar,
    CalendarEvent,
    EmailMessage,
    FileStore,
    Inbox,
    OfficeState,
)
from .tools import TOOLS, create_calendar_event, get_inbox, send_email

__all__ = [
    "Calendar",
    "CalendarEvent",
    "EmailMessage",
    "FileStore",
    "Inbox",
    "OfficeState",
    "TOOLS",
    "create_calendar_event",
    "get_inbox",
    "send_email",
]
