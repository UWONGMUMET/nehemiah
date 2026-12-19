from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, HTTPException
from google.auth.exceptions import GoogleAuthError
from googleapiclient.errors import HttpError

from app.db.session import SessionLocal
from app.modules.inbox.repository import list_emails_since
from app.modules.inbox.schemas import DigestResponse, EmailRead, InboxCheckResponse
from app.modules.inbox.service import check_inbox

router = APIRouter()

@router.post("/jobs/tick", tags=["jobs"])
def run_inbox_check() -> InboxCheckResponse:
    try:
        sent_count = check_inbox()
    except FileNotFoundError:
        raise HTTPException(
            status_code=503, detail="Gmail token file is missing"
        ) from None
    except (GoogleAuthError, HttpError):
        raise HTTPException(status_code=502, detail="Gmail check failed") from None
    except RuntimeError as error:
        raise HTTPException(status_code=502, detail=str(error)) from None

    return InboxCheckResponse(sent_count=sent_count)

@router.get("/digest", tags=["digest"])
def get_digest(period: Literal["week", "month"] = "week") -> DigestResponse:
    days = 7 if period == "week" else 30
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    with SessionLocal() as db:
        records = list_emails_since(db, cutoff)
        emails = [EmailRead.model_validate(record) for record in records]

    return DigestResponse(period=period, total=len(emails), emails=emails)
   