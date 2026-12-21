from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.inbox.models import EmailRecord
from app.modules.reminders.models import Reminder
from app.modules.reminders.schemas import ReminderCreate

def add_reminder(db: Session, data: ReminderCreate) -> Reminder:
    reminder = Reminder(
        gmail_message_id=data.gmail_message_id,
        remind_at=data.remind_at
    )
    db.add(reminder)
    return reminder

def get_reminder(db: Session, reminder_id: int) -> Reminder | None:
    return db.get(Reminder, reminder_id)

def list_due_reminders(
    db: Session, now: datetime
) -> list[tuple[Reminder, EmailRecord]]:
    query = select(
        Reminder, EmailRecord
    ).join(
        EmailRecord, EmailRecord.gmail_message_id == Reminder.gmail_message_id
    ).where(
        Reminder.remind_at <= now,
        Reminder.sent_at.is_(None),
        Reminder.completed_at.is_(None)
    ).order_by(Reminder.remind_at, Reminder.id)

    return [(reminder, email) for reminder, email in db.execute(query)]