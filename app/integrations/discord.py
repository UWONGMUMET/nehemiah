import requests

from app.config import DISCORD_WEBHOOK_URL
from app.modules.inbox.schemas import GmailEmail

def send_email_alert(email: GmailEmail) -> None:
    if not DISCORD_WEBHOOK_URL:
        raise RuntimeError("Set DISCORD_WEBHOOK_URL in .env")

    gmail_link = f"https://mail.google.com/mail/u/0/#all/{email.thread_id}"
    content = (
        "**Important email**\n"
        f"**Subject:** {email.subject[:300]}\n"
        f"**From:** {email.sender[:250]}\n\n"
        f"{email.snippet[:500]}\n\n"
        f"Open in Gmail: <{gmail_link}>"
    )

    try:
        response = requests.post(
            DISCORD_WEBHOOK_URL,
            params={"wait": "true"},
            json={"content": content,
                "allowed_mentions": {"parse": []}},
            timeout=10
        )
    except requests.RequestException:
        raise RuntimeError("Could not reach Discord") from None

    if not 200 <= response.status_code < 300:
        raise RuntimeError(f"Discord rejected the alert (HTTP {response.status_code}")