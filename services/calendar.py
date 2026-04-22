import asyncio
import os
from datetime import datetime, date, time, timedelta
from functools import partial
from zoneinfo import ZoneInfo

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from config import settings

SCOPES = ["https://www.googleapis.com/auth/calendar"]
TZ = ZoneInfo("Asia/Tashkent")


def _get_service():
    creds = None
    if os.path.exists(settings.GOOGLE_TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(settings.GOOGLE_TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(settings.GOOGLE_CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(settings.GOOGLE_TOKEN_FILE, "w") as token:
            token.write(creds.to_json())
    return build("calendar", "v3", credentials=creds)


def _add_event_sync(title, start_dt, end_dt, description):
    service = _get_service()
    event = {
        "summary": title,
        "description": description,
        "start": {"dateTime": start_dt, "timeZone": "Asia/Tashkent"},
        "end": {"dateTime": end_dt, "timeZone": "Asia/Tashkent"},
    }
    result = service.events().insert(calendarId="primary", body=event).execute()
    return f"Tadbir qo'shildi: {result.get('htmlLink')}"


def _get_events_sync(date_str, limit):
    service = _get_service()
    today = date.today()
    if date_str in ("bugun", "today"):
        start = datetime.combine(today, time(0, 0), tzinfo=TZ)
    elif date_str in ("ertaga", "tomorrow"):
        start = datetime.combine(today + timedelta(days=1), time(0, 0), tzinfo=TZ)
    else:
        start = datetime.fromisoformat(date_str).replace(tzinfo=TZ)
    end = start + timedelta(days=1)
    result = service.events().list(
        calendarId="primary",
        timeMin=start.isoformat(),
        timeMax=end.isoformat(),
        maxResults=limit,
        singleEvents=True,
        orderBy="startTime",
    ).execute()
    items = result.get("items", [])
    if not items:
        return "Tadbirlar topilmadi"
    lines = [
        f"• {e['summary']} — {e['start'].get('dateTime', e['start'].get('date'))}"
        for e in items
    ]
    return "\n".join(lines)


def _delete_event_sync(event_title):
    service = _get_service()
    now = datetime.now(tz=TZ)
    result = service.events().list(
        calendarId="primary",
        timeMin=now.isoformat(),
        maxResults=20,
        singleEvents=True,
        orderBy="startTime",
    ).execute()
    for e in result.get("items", []):
        if event_title.lower() in e.get("summary", "").lower():
            service.events().delete(calendarId="primary", eventId=e["id"]).execute()
            return f"'{e['summary']}' o'chirildi"
    return f"'{event_title}' topilmadi"


async def add_event(title, start_dt, end_dt, description=""):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, partial(_add_event_sync, title, start_dt, end_dt, description))


async def get_events(date_str="today", limit=5):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, partial(_get_events_sync, date_str, limit))


async def delete_event(event_title):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, partial(_delete_event_sync, event_title))
