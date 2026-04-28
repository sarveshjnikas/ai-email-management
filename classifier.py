import re


def normalize(text):
    text = text.lower()
    text = re.sub(r'[^a-z\s]', ' ', text)   # remove numbers, punctuation, html junk
    text = re.sub(r'\s+', ' ', text)        # normalize spaces
    return text.strip()


def classify_email(text):
    text = normalize(text)

    # ❌ REJECTED (highest priority)
    if any(x in text for x in [
        "regret to inform",
        "not moving forward",
        "unfortunately",
        "not selected",
        "chosen to not move forward",
        "we will not be proceeding"
    ]):
        return "Rejected"

    # ✅ APPLIED (move before interview)
    if (
        ("application" in text and "submitted" in text) or
        ("application" in text and "received" in text) or
        ("application submitted" in text) or
        ("thank you for applying" in text) or
        ("you applied" in text)
    ):
        return "Applied"

    # 🎯 INTERVIEW (removed "schedule")
    if any(x in text for x in [
        "interview",
        "next round",
        "availability",
        "meet with",
        "technical round",
        "final round"
    ]):
        return "Interview"

    # 📞 SCREENING
    if any(x in text for x in [
        "recruiter",
        "intro call",
        "initial call",
        "quick chat",
        "screening call",
        "questionnaire",
        "you have a new message from"
    ]):
        return "Screening"

    return None