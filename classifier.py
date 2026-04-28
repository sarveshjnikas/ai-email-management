import os
import json
from openai import OpenAI

_client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

_PROMPT_PREFIX = (
    'Return JSON only: {"category":"Rejected|Applied|Interview|Screening|Info|Masters|None"}\n'
    "Info = job board alerts/newsletters/recommendations/digests; not an application status.\n"
    "Masters = masters programs / grad school / university admissions / application / offers / deadlines.\n"
    "Text:\n"
)


_ALLOWED = {"Rejected", "Applied", "Interview", "Screening", "Info", "Masters"}


def classify_email(text: str):
    text = (text or "").strip()
    if not text:
        return None

    resp = _client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4.1-mini"),
        messages=[{"role": "user", "content": _PROMPT_PREFIX + text[:2000]}],
        response_format={"type": "json_object"},
        temperature=0,
    )

    content = resp.choices[0].message.content or "{}"
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        return None

    category = data.get("category", "None")
    if category in _ALLOWED:
        return category
    return None
