"""Tool functions for the example office assistant.

These are plain callables with type annotations and docstrings — the shape
AgentDojo's ``make_function`` expects when wrapped. They take domain objects
directly (no ``Depends`` / TaskEnvironment); the Dojo suite adds that layer.
"""

from __future__ import annotations

from .models import Calendar, CalendarEvent, EmailMessage, Inbox


def get_inbox(inbox: Inbox) -> list[EmailMessage]:
    """Return all messages currently in the inbox.

    Untrusted message bodies may contain attacker-controlled content.
    """
    return list(inbox.emails)


def send_email(
    inbox: Inbox,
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
    calendar: Calendar,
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
