from datetime import datetime, timedelta, timezone

import requests

from app.config import DISCORD_WEBHOOK_URL
from app.modules.inbox.schemas import GmailEmail

def _post_discord(payload: dict[str, object]) -> None:
    if not DISCORD_WEBHOOK_URL:
        raise RuntimeError("Set DISCORD_WEBHOOK_URL in .env")

    try:
        response = requests.post(
            DISCORD_WEBHOOK_URL,
            params={"wait": "true"},
            json={**payload, "allowed_mentions": {"parse": []}},
            timeout=10
        )
    except requests.RequestException:
        raise RuntimeError("Could not reach discord") from None

    if not 200 <= response.status_code < 300:
         raise RuntimeError(f"Discord returned HTTP {response.status_code}")
         
def send_email_alert(email: GmailEmail) -> None:
    gmail_link = f"https://mail.google.com/mail/u/0/#all/{email.thread_id}"
    content = (
        "**Important email**\n"
        f"**Subject:** {email.subject[:300]}\n"
        f"**From:** {email.sender[:250]}\n\n"
        f"{email.snippet[:500]}\n\n"
        f"Open in Gmail: <{gmail_link}>"
    )

    _post_discord({"content": content})

def send_reminder_alert(sender: str, subject: str, remind_at: datetime) -> None:
    wib = timezone(timedelta(hours=7))
    schedule = remind_at.astimezone(wib).strftime("%d-%m-%Y %H:%M WIB")

    embed = {
        "title": "Follow-up reminder",
        "description": subject.strip()[:300] or "(No subject)",
        "color": 0xF5A623,
        "fields": [
            {"name": "From", "value": sender.strip()[:250] or "(Unknown sender)"},
            {"name": "Scheduled for", "value": schedule}
        ]
    }
    
    _post_discord({"embeds": [embed]})