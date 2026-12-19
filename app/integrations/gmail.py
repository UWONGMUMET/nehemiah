from datetime import datetime, timezone
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from app.config import GMAIL_TOKEN_PATH
from app.modules.inbox.schemas import GmailEmail

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

def read_important_emails() -> list[GmailEmail]:
    credentials = Credentials.from_authorized_user_file(GMAIL_TOKEN_PATH, SCOPES)
    gmail = build("gmail", "v1", credentials=credentials)
    messages = gmail.users().messages()

    emails = []
    page_token = None

    while True:
        page = messages.list(
            userId="me",
            q="in:inbox newer_than:1d",
            pageToken=page_token
        ).execute()

        for item in page.get("messages", []):
            message = messages.get(
                userId="me",
                id=item["id"],
                format="full",
                fields="id,threadId,internalDate,snippet,payload(headers)"
            ).execute()

            headers = {}
            for header in message.get("payload", {}).get("headers", []):
                headers[header["name"].lower()] = header["value"]

            received_at = datetime.fromtimestamp(
                int(message["internalDate"]) / 1000,
                tz=timezone.utc
            )

            emails.append(
                GmailEmail(
                    gmail_message_id=message["id"],
                    thread_id=message["threadId"],
                    sender=headers.get("from", "(Unknown sender)"),
                    subject=headers.get("subject", "(No subject)"),
                    snippet=message.get("snippet", ""),
                    received_at=received_at
                )
            )

        page_token = page.get("nextPageToken")
        if not page_token:
            return emails