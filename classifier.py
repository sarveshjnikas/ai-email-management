import re
import os
import json

_PROMPT_PREFIX = (
    'Return JSON only: {"category":"Rejected|Applied|Interview|Screening|Info|Masters|None"}\n'
    "Info = job board alerts/newsletters/recommendations/digests; not an application status.\n"
    "Masters = masters programs / grad school / university admissions / application / offers / deadlines.\n"
    "Text:\n"
)

_ALLOWED = {"Rejected", "Applied", "Interview", "Screening", "Info", "Masters"}
_OPENAI_CLIENT = None


def _normalize(text: str) -> str:
    text = (text or "").lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _classify_email_rules(text: str):
    text = _normalize(text)
    if not text:
        return None
    
        # ✅ APPLIED
    if any(
        x in text
        for x in [
            "application submitted",
            "application received",
            "thank you for applying",
            "thanks for applying",
            "we received your application",
            "we have received your application",
            "your application has been submitted",
        ]
    ) or (("application" in text) and ("submitted" in text or "received" in text)):
        return "Applied"

    # ❌ REJECTED (highest priority)
    if any(
        x in text
        for x in [
            "regret to inform",
            "not moving forward",
            "unfortunately",
            "not selected",
            "chosen to not move forward",
            "we will not be proceeding",
            "we have decided to move forward with other candidates",
            "we have decided to pursue other candidates",
        ]
    ):
        return "Rejected"

    # 🎯 INTERVIEW
    if any(
        x in text
        for x in [
            "interview",
            "next round",
            "availability",
            "meet with",
            "technical round",
            "final round",
            "onsite",
            "on site",
        ]
    ):
        return "Interview"

    # 📞 SCREENING
    if any(
        x in text
        for x in [
            "recruiter",
            "intro call",
            "initial call",
            "quick chat",
            "screening call",
            "questionnaire",
            "you have a new message from",
        ]
    ):
        return "Screening"



    # 🎓 MASTERS / GRAD SCHOOL
    if any(
        x in text
        for x in [
            "masters",
            "master s",
            "graduate program",
            "grad program",
            "graduate admissions",
            "admissions",
            "university",
            "college of",
            "application portal",
            "application deadline",
            "offer of admission",
            "admitted",
            "enrollment",
            "tuition",
        ]
    ):
        return "Masters"

    # ℹ️ INFO (job board alerts/digests)
    if any(
        x in text
        for x in [
            "job alert",
            "jobs you may like",
            "recommended jobs",
            "new jobs",
            "job recommendations",
            "daily digest",
            "weekly digest",
            "newsletter",
            "based on your profile",
            "based on your search",
        ]
    ):
        return "Info"

    return None


def _classify_email_openai(text: str):
    global _OPENAI_CLIENT
    text = (text or "").strip()
    if not text:
        return None

    try:
        from openai import OpenAI
    except Exception:
        return None

    if _OPENAI_CLIENT is None:
        # Let the SDK pick up OPENAI_API_KEY if present; don't hard-fail at import time.
        _OPENAI_CLIENT = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

    resp = _OPENAI_CLIENT.chat.completions.create(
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


def classify_email(text: str):
    """
    Classify an email into a category.

    Backend selection (optional):
      - EMAIL_CLASSIFIER_BACKEND=openai  -> OpenAI JSON classifier
      - (default)                        -> rule-based classifier

    If OpenAI is selected but not configured/available, the function falls back to rules.
    """
    backend = (os.environ.get("EMAIL_CLASSIFIER_BACKEND") or "").strip().lower()
    if not backend:
        # Back-compat / convenience toggles:
        if (os.environ.get("USE_OPENAI_CLASSIFIER") or "").strip().lower() in {"1", "true", "yes"}:
            backend = "openai"
        else:
            backend = "rules"

    if backend in {"openai", "llm"}:
        category = _classify_email_openai(text)
        if category is not None:
            return category
        return _classify_email_rules(text)

    return _classify_email_rules(text)
