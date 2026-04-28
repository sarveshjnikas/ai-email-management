import base64
import json

from auth import get_credentials
from gmail_service import (
    get_gmail_service,
    get_latest_message,
    get_message_detail,
    extract_body
)
from classifier import classify_email
from labels import get_label_map, apply_label


def gmail_pubsub_handler(request):
    envelope = request.get_json()

    if not envelope:
        return ("Bad Request", 400)

    pubsub_message = envelope.get("message", {})

    if "data" not in pubsub_message:
        return ("No data", 200)

    # decode Pub/Sub message
    data = base64.b64decode(pubsub_message["data"]).decode("utf-8")
    message_data = json.loads(data)

    print("HISTORY ID:", message_data.get("historyId"))

    # setup Gmail service
    creds = get_credentials()
    service = get_gmail_service(creds)

    label_map = get_label_map(service)

    # fetch latest message
    messages = get_latest_message(service)

    for msg in messages:
        msg_id = msg["id"]

        message = get_message_detail(service, msg_id)

        # --------- SUBJECT ----------
        payload = message.get("payload", {})
        headers = payload.get("headers", []) or []

        subject = ""
        for h in headers:
            if h.get("name") == "Subject":
                subject = h.get("value", "")
                break

        # --------- SNIPPET ----------
        snippet = message.get("snippet", "")

        # --------- BODY (NEW) ----------
        body = extract_body(message)

        # --------- FULL TEXT ----------
        text = f"{subject} {snippet} {body}"

        # avoid huge logs
        print("EMAIL:", text[:200])

        # --------- CLASSIFY ----------
        category = classify_email(text)
        print("CATEGORY:", category)
        print("version:")

        # --------- APPLY LABEL ----------
        if category:
            label_name = f"Jobs/{category}"

            if label_name in label_map:
                apply_label(service, msg_id, label_map[label_name])
                print("LABEL APPLIED:", label_name)

    return ("OK", 200)


# testing if the source code is getting updated