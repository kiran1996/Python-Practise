import os
import json
import base64
import logging
from email.message import EmailMessage
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import openai
from dotenv import load_dotenv

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
NOTIFICATION_EMAIL = os.getenv("NOTIFICATION_EMAIL", "naikiran29@gmail.com")

if not OPENAI_API_KEY:
    raise RuntimeError("Set OPENAI_API_KEY in env or .env")

openai.api_key = OPENAI_API_KEY

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.send",
]

logging.basicConfig(level=logging.INFO)

def authenticate_gmail():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            credentials_path = "credentials.json"
            if not os.path.exists(credentials_path):
                raise FileNotFoundError(
                    "credentials.json not found. Create OAuth credentials in the Google Cloud Console and save the file as 'credentials.json' in this project folder."
                )
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as f:
            f.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)

def fetch_unread_emails(service, max_results=5):
    res = service.users().messages().list(userId="me", q="is:unread", maxResults=max_results).execute()
    msgs = res.get("messages", [])
    out = []
    for m in msgs:
        md = service.users().messages().get(userId="me", id=m["id"], format="full").execute()
        headers = md.get("payload", {}).get("headers", [])
        subject = next((h["value"] for h in headers if h["name"].lower()=="subject"), "")
        sender = next((h["value"] for h in headers if h["name"].lower()=="from"), "")
        snippet = md.get("snippet", "")
        out.append({"id": m["id"], "subject": subject, "sender": sender, "snippet": snippet})
    return out

def evaluate_email_importance(sender, subject, snippet):
    prompt = (
        "Evaluate the email below and return ONLY a JSON object with fields:\n"
        '{"is_important": boolean, "reason": string}\n'
        f"From: {sender}\n"
        f"Subject: {subject}\n"
        f"Content: {snippet}\n"
    )
    try:
        resp = openai.ChatCompletion.create(
            model=OPENAI_MODEL,
            messages=[{"role":"user","content":prompt}],
            max_tokens=256,
            temperature=0.0,
        )
        choice = resp.choices[0]
        text = choice.get("message", {}).get("content") if isinstance(choice, dict) else getattr(choice, "text", None)
        if not text:
            return {"is_important": False, "reason": "empty model reply"}
        text = text.strip()
        try:
            return json.loads(text)
        except Exception:
            s = text.find("{"); e = text.rfind("}")
            if s!=-1 and e!=-1:
                try:
                    return json.loads(text[s:e+1])
                except Exception:
                    pass
            return {"is_important": False, "reason": "could not parse model JSON"}
    except Exception as exc:
        logging.exception("OpenAI call failed")
        return {"is_important": False, "reason": f"OpenAI error: {exc}"}

def send_alert_notification(service, subject, reason):
    msg = EmailMessage()
    msg.set_content(f"Your AI agent flagged an email as IMPORTANT.\n\nReason: {reason}")
    msg["Subject"] = f"🚨 AI Agent Alert: {subject}"
    msg["From"] = NOTIFICATION_EMAIL
    msg["To"] = NOTIFICATION_EMAIL
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    service.users().messages().send(userId="me", body={"raw": raw}).execute()

def mark_email_as_read(service, email_id):
    service.users().messages().batchModify(userId="me", body={"ids":[email_id],"removeLabelIds":["UNREAD"]}).execute()

def main():
    svc = authenticate_gmail()
    emails = fetch_unread_emails(svc, max_results=5)
    for e in emails:
        logging.info("Analyzing: %s", e["subject"] or e["snippet"][:60])
        analysis = evaluate_email_importance(e["sender"], e["subject"], e["snippet"])
        if analysis.get("is_important"):
            send_alert_notification(svc, e["subject"], analysis.get("reason","No reason provided"))
            mark_email_as_read(svc, e["id"])
        else:
            logging.info("Not important: %s", analysis.get("reason"))

if __name__ == "__main__":
    main()