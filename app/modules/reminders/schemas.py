from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

class ReminderCreate(BaseModel):
    gmail_message_id: str = Field(min_length=1)
    remind_at: AwareDatetime

class ReminderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    gmail_message_id: str
    remind_at: AwareDatetime
    sent_at: AwareDatetime | None
    completed_at: AwareDatetime | None

class ReminderTickResponse(BaseModel):
    sent_count: int