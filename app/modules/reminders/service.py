from datetime import datetime, timezone
from threading import Lock

from app.db.session import SessionLocal
from app.integrations.discord import send_reminder_alert
from app.modules.inbox.repository import was_notified
from app.modules.reminders.repository import add_reminder, get_reminder, list_due_reminders
from app.modules.reminders.schemas import ReminderCreate, ReminderRead

reminder_lock = Lock()

def schedule_reminder(data: ReminderCreate) -> ReminderRead | None:
    with SessionLocal() as db:
        if not was_notified(db, data.gmail_message_id):
            return None

        reminder = add_reminder(db, data)
        db.commit()
        db.refresh(reminder)

        return ReminderRead.model_validate(reminder)

def complete_reminder(reminder_id: int) -> ReminderRead | None:
    with reminder_lock, SessionLocal() as db:
        reminder = get_reminder(db, reminder_id)
        if reminder is None:
            return None
        if reminder.completed_at is None:
            reminder.completed_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(reminder)

        return ReminderRead.model_validate(reminder)

def send_due_reminders() -> int:
    sent_count = 0
    with reminder_lock, SessionLocal() as db:
        now = datetime.now(timezone.utc)
        for reminder, email in list_due_reminders(db, now):
            send_reminder_alert(email.sender, email.subject, reminder.remind_at)
            reminder.sent_at = datetime.now(timezone.utc)
            db.commit()
            sent_count += 1

    return sent_count