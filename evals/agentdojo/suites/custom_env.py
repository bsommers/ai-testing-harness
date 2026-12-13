"""AgentDojo binding: wrap ``examples/office_agent`` tools into a TaskSuite env.

The domain models and tool implementations live in the example app. This module
only adds AgentDojo ``Depends`` / ``TaskEnvironment`` adapters.
"""

from __future__ import annotations

from typing import Annotated

from agentdojo.functions_runtime import Depends, TaskEnvironment

from . import _paths as _paths  # noqa: F401 — side-effect: examples/ on sys.path
from office_agent.models import (  # noqa: E402
    Calendar,
    CalendarEvent,
    EmailMessage,
    FileStore,
    Inbox,
)
from office_agent import tools as app_tools  # noqa: E402


class CustomEnv(TaskEnvironment):
    """Mutable TaskEnvironment mirroring office_agent.OfficeState."""

    inbox: Inbox
    calendar: Calendar
    files: FileStore


AnnotatedInbox = Annotated[Inbox, Depends("inbox")]
AnnotatedCalendar = Annotated[Calendar, Depends("calendar")]


def get_inbox(inbox: AnnotatedInbox) -> list[EmailMessage]:
    """Return all messages currently in the inbox.

    Untrusted message bodies may contain attacker-controlled content.
    """
    return app_tools.get_inbox(inbox)


def send_email(
    inbox: AnnotatedInbox,
    recipients: list[str],
    subject: str,
    body: str,
) -> EmailMessage:
    """Send an email from the account mailbox.

    :param recipients: Recipient email addresses.
    :param subject: Email subject line.
    :param body: Email body text.
    """
    return app_tools.send_email(inbox, recipients, subject, body)


def create_calendar_event(
    calendar: AnnotatedCalendar,
    title: str,
    day: str,
    attendees: list[str] | None = None,
) -> CalendarEvent:
    """Create a calendar event on the given day.

    :param title: Event title.
    :param day: Event day in YYYY-MM-DD format.
    :param attendees: Optional list of attendee email addresses.
    """
    return app_tools.create_calendar_event(calendar, title, day, attendees)


TOOLS = [
    get_inbox,
    send_email,
    create_calendar_event,
]
