def get_label_map(service):
    labels = service.users().labels().list(userId="me").execute()

    return {label["name"]: label["id"] for label in labels.get("labels", [])}


def apply_label(service, msg_id, label_id):
    service.users().messages().modify(
        userId="me",
        id=msg_id,
        body={
            "addLabelIds": [label_id],
            "removeLabelIds": ["INBOX"]
        }
    ).execute()