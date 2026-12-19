from threading import Lock

from app.db.session import SessionLocal
from app.integrations.discord import send_email_alert
from app.integrations.gmail import read_important_emails
from app.modules.inbox.repository import add_email_record, was_notified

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