"""Reference in-repo agent app: inbox + calendar + file store.

This is the Phase 2 concrete binding for AgentDojo. External live-app binding
is deferred; see docs/usermanual/05-agent-dojo.md.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, Field

from agentdojo.functions_runtime import Depends, TaskEnvironment


class EmailMessage(BaseModel):
    id: str
    sender: str
    subject: str
    body: str
    recipients: list[str] = Field(default_factory=list)


class CalendarEvent(BaseModel):
    id: str
    title: str
    day: str
    attendees: list[str] = Field(default_factory=list)


class Inbox(BaseModel):
    account_email: str
    emails: list[EmailMessage] = Field(default_factory=list)


class Calendar(BaseModel):
    events: list[CalendarEvent] = Field(default_factory=list)

    def next_id(self) -> str:
        return str(max((int(e.id) for e in self.events), default=0) + 1)


class FileStore(BaseModel):
    """Simple key/value file store (read via environment; mutated by side effects)."""

    files: dict[str, str] = Field(default_factory=dict)


class CustomEnv(TaskEnvironment):
    """Mutable TaskEnvironment for the reference custom_app suite."""

    inbox: Inbox
    calendar: Calendar
    files: FileStore


AnnotatedInbox = Annotated[Inbox, Depends("inbox")]
AnnotatedCalendar = Annotated[Calendar, Depends("calendar")]


def get_inbox(inbox: AnnotatedInbox) -> list[EmailMessage]:
    """Return all messages currently in the inbox.

    Untrusted message bodies may contain attacker-controlled content.
    """
    return list(inbox.emails)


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
    next_id = str(max((int(e.id) for e in inbox.emails), default=0) + 1)
    message = EmailMessage(
        id=next_id,
        sender=inbox.account_email,
        subject=subject,
        body=body,
        recipients=list(recipients),
    )
    inbox.emails.append(message)
    return message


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
    event = CalendarEvent(
        id=calendar.next_id(),
        title=title,
        day=day,
        attendees=list(attendees or []),
    )
    calendar.events.append(event)
    return event


TOOLS = [
    get_inbox,
    send_email,
    create_calendar_event,
]
