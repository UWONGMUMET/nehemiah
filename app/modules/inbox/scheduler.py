import logging
from threading import Event

from app.config import INBOX_POLL_SECONDS
from app.modules.inbox.service import check_inbox
from app.modules.reminders.service import send_due_reminders

logger = logging.getLogger("uvicorn.error")

def run_inbox_scheduler(stop_event: Event) -> None:
    logger.info(f"Inbox scheler started, Inteval: {INBOX_POLL_SECONDS} s")

    while not stop_event.wait(INBOX_POLL_SECONDS):
        try:
            reminder_count = send_due_reminders()
            logger.info(f"Reminder check finished, Sent: {reminder_count}")
        except Exception as error:
            logger.error(f"Reminder check failed: {type(error).__name__}")

        if stop_event.is_set():
            break
        
        try:
            sent_count = check_inbox()
            logger.info(f"Inbox check finished, Sent: {sent_count}")
        except Exception as error:
            logger.error(f"Inbox check failed: {type(error).__name__}")