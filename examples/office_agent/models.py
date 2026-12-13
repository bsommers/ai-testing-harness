"""Domain models for the example office assistant (no AgentDojo imports)."""

from __future__ import annotations

from pydantic import BaseModel, Field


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
    """Simple key/value file store."""

    files: dict[str, str] = Field(default_factory=dict)


class OfficeState(BaseModel):
    """Full mutable app state (inbox + calendar + files)."""

    inbox: Inbox
    calendar: Calendar
    files: FileStore
