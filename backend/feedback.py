from datetime import datetime, timezone
from time import time
from typing import Optional

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from pydantic import BaseModel


SPREADSHEET_ID = ""
SHEET_NAME = "feedback"

SERVICE_ACCOUNT_INFO = {
    "type": "service_account",
    "project_id": "",
    "private_key_id": "",
    "private_key": "-----BEGIN PRIVATE KEY-----/\n-----END PRIVATE KEY-----\n",
    "client_email": "",
    "client_id": 
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_x509_cert_url": ",
    "universe_domain": "googleapis.com"
}


class FeedbackRequest(BaseModel):
    is_positive: bool
    dislike_reason: Optional[str] = ""
    comment: Optional[str] = ""
    question: str
    answer: str
    is_extension: bool


def get_sheets_service():
    credentials = Credentials.from_service_account_info(
        SERVICE_ACCOUNT_INFO,
        scopes=["https://www.googleapis.com/auth/spreadsheets"]
    )

    return build("sheets", "v4", credentials=credentials)


def create_feedback_id() -> int:
    return int(time() * 1000)


def save_feedback(req: FeedbackRequest) -> dict:
    feedback_id = create_feedback_id()
    created_at = datetime.now(timezone.utc).isoformat()

    row = [
        feedback_id,
        req.is_positive,
        req.dislike_reason or "—",
        req.comment or "—",
        req.question,
        req.answer,
        req.is_extension,
        created_at
    ]

    service = get_sheets_service()

    service.spreadsheets().values().append(
        spreadsheetId=SPREADSHEET_ID,
        range=f"{SHEET_NAME}!A:H",
        valueInputOption="USER_ENTERED",
        insertDataOption="INSERT_ROWS",
        body={
            "values": [row]
        }
    ).execute()

    return {
        "id": feedback_id,
        "created_at": created_at
    }