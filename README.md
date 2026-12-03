# Gmail Job Application Tracker

**Problem:** While job hunting, the sheer volume of emails cluttering your inbox gets overwhelming fast.

**What it does, in plain English:**

```
Email arrives → Is it job-related? → Yes → Move to the right folder
                                             (Applied / Screening / Interview / Info / ...)
```

**Two classification approaches:**

| | Method | Accuracy | Cost |
|---|--------|----------|------|
| 1 | AI-based classification | ⭐ Great | 💸 Pays for LLM API |
| 2 | Hardcoded rule-based logic | 👍 Decent | 🆓 Free |

**How it runs:** Gmail push notifications arrive through Pub/Sub and trigger a Python Cloud Function, which fetches new emails, classifies them and applies Gmail labels. API keys live in Secret Manager; Cloud Build deploys it from the Dockerfile.

**Stack:** Python · GCP (Cloud Functions, Pub/Sub, Secret Manager, Cloud Build) · Gmail API · OpenAI API

**Notes:**
- This can be adapted for other email classification workflows beyond job hunting.
- Google Cloud setup instructions are coming later.
