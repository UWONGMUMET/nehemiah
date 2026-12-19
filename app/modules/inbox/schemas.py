from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict

class GmailEmail(BaseModel):
    gmail_message_id: str
    thread_id: str
    sender: str
    subject: str
    snippet: str
    received_at: datetime

class EmailRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    gmail_message_id: str
    sender: str
    subject: str
    received_at: datetime
    notified_at: datetime

class DigestResponse(BaseModel):
    period: Literal["week", "month"]
    total: int
    emails: list[EmailRead]

class InboxCheckResponse(BaseModel):
    sent_count: int