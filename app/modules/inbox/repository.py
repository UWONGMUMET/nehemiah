from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm.session import Session

from app.modules.inbox.models import EmailRecord
from app.modules.inbox.schemas import GmailEmail

def was_notified(db: Session, gmail_message_id: str) -> bool:
    return db.get(EmailRecord, gmail_message_id) is not None

def add_email_record(db: Session, data: GmailEmail) -> None:
    record = EmailRecord(
        gmail_message_id=data.gmail_message_id,
        sender=data.sender,
        subject=data.subject,
        received_at=data.received_at
    )
    db.add(record)

def list_emails_since(db: Session, cutoff: datetime) -> list[EmailRecord]:
    query = select(EmailRecord).where(
        EmailRecord.received_at >= cutoff
    ).order_by(
        EmailRecord.received_at.desc()
    )
    return list(db.scalars(query))