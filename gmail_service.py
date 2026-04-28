import base64
from googleapiclient.discovery import build


def get_gmail_service(creds):
    return build("gmail", "v1", credentials=creds)


def get_latest_message(service):
    messages = service.users().messages().list(
        userId="me",
        maxResults=1,
        labelIds=["INBOX"]
    ).execute()

    return messages.get("messages", [])


def get_message_detail(service, msg_id):
    return service.users().messages().get(
        userId="me",
        id=msg_id
    ).execute()


def extract_body(message):
    payload = message.get("payload", {})

    # Case 1: direct body
    body_data = payload.get("body", {}).get("data")
    if body_data:
        return base64.urlsafe_b64decode(body_data).decode("utf-8", errors="ignore")

    # Case 2: multipart
    parts = payload.get("parts", []) or []

    for part in parts:
        if part.get("mimeType") == "text/plain":
            data = part.get("body", {}).get("data")
            if data:
                return base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")

    return ""

