"""PDF 리포트를 Gmail API로 발송하는 tool.

standalone 실행: python tools/send_gmail_report.py
입력: .tmp/weekly_report.pdf, .tmp/analysis.json (제목에 쓸 주차 정보)
"""
import base64
import json
import os
import sys
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

load_dotenv()

TMP_DIR = Path(__file__).resolve().parent.parent / ".tmp"


def _get_credentials():
    required = ["GOOGLE_OAUTH_CLIENT_ID", "GOOGLE_OAUTH_CLIENT_SECRET", "GOOGLE_OAUTH_REFRESH_TOKEN"]
    missing = [k for k in required if not os.environ.get(k)]
    if missing:
        raise RuntimeError(
            f".env에 {', '.join(missing)}가 없습니다. 먼저 python tools/gmail_auth_setup.py 를 실행하세요."
        )
    creds = Credentials(
        None,
        refresh_token=os.environ["GOOGLE_OAUTH_REFRESH_TOKEN"],
        client_id=os.environ["GOOGLE_OAUTH_CLIENT_ID"],
        client_secret=os.environ["GOOGLE_OAUTH_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
    )
    creds.refresh(Request())
    return creds


def send_email(to: str, subject: str, body: str, attachment_path: Path):
    creds = _get_credentials()
    service = build("gmail", "v1", credentials=creds, cache_discovery=False)

    message = MIMEMultipart()
    message["to"] = to
    message["subject"] = subject
    message.attach(MIMEText(body, "plain"))

    with open(attachment_path, "rb") as f:
        part = MIMEApplication(f.read(), _subtype="pdf")
    part.add_header("Content-Disposition", "attachment", filename=Path(attachment_path).name)
    message.attach(part)

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    sent = service.users().messages().send(userId="me", body={"raw": raw}).execute()
    return sent


if __name__ == "__main__":
    pdf_path = TMP_DIR / "weekly_report.pdf"
    if not pdf_path.exists():
        print("먼저 python tools/generate_pdf_report.py 를 실행하세요.", file=sys.stderr)
        sys.exit(1)

    analysis_path = TMP_DIR / "analysis.json"
    week_label = ""
    if analysis_path.exists():
        week_label = json.loads(analysis_path.read_text(encoding="utf-8")).get("week_label", "")

    recipient = os.environ.get("GMAIL_RECIPIENT_EMAIL", "dct0601@gmail.com")
    subject = f"[세무 유튜브 주간 리포트] {week_label}"
    body = "이번 주 세무 유튜브 트렌드 리포트를 첨부합니다. 좋은 한 주 되세요."

    result = send_email(recipient, subject, body, pdf_path)
    print(f"이메일 발송 완료 (messageId: {result.get('id')})", file=sys.stderr)
