from fastapi import APIRouter, HTTPException

from app.modules.reminders.schemas import ReminderCreate, ReminderRead, ReminderTickResponse
from app.modules.reminders.service import complete_reminder, schedule_reminder, send_due_reminders

router = APIRouter(tags=["reminders"])

@router.post("/reminders", status_code=201)
def create_reminder(data: ReminderCreate) -> ReminderRead:
    reminder = schedule_reminder(data)
    if reminder is None:
        raise HTTPException(status_code=404, detail="Email not found")
    return reminder

@router.patch("/reminders/{reminder_id}/complete")
def mark_reminder_complete(reminder_id: int) -> ReminderRead:
    reminder = complete_reminder(reminder_id)
    if reminder is None:
        raise HTTPException(status_code=404, detail="Reminder not found")
    return reminder

@router.post("/jobs/reminders/tick")
def run_reminder_tick() -> ReminderTickResponse:
    try:
        sent_count = send_due_reminders()
    except RuntimeError as error:
        raise HTTPException(status_code=502, detail=str(error))

    return ReminderTickResponse(sent_count=sent_count)