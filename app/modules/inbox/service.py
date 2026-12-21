from datetime import datetime, timezone
from threading import Lock

from app.db.session import SessionLocal
from app.integrations.discord import send_email_alert, send_reminder_alert
from app.integrations.gmail import read_important_emails
from app.modules.inbox.repository import add_email_record, was_notified
from app.modules.reminders.repository import list_due_reminders
from app.modules.reminders.service import reminder_lock

check_lock = Lock()

def check_inbox() -> int:
    sent_count = 0
    with check_lock:
        emails = read_important_emails()
        with SessionLocal() as db:
            for email in emails:
                if was_notified(db, email.gmail_message_id):
                    continue

                send_email_alert(email)
                add_email_record(db, email)
                db.commit()
                sent_count +=1
                
    return sent_count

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