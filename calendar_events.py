import os
import json
import tempfile
from datetime import datetime, timezone, date

CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"
SCOPES = ["https://www.googleapis.com/auth/calendar"]  # read + write

def _ensure_files():
    """Write credential files from environment variables if not present (for hosted deployments)."""
    if not os.path.exists(CREDENTIALS_FILE):
        val = os.environ.get("GOOGLE_CREDENTIALS_JSON")
        if val:
            with open(CREDENTIALS_FILE, "w") as f:
                f.write(val)
    if not os.path.exists(TOKEN_FILE):
        val = os.environ.get("GOOGLE_TOKEN_JSON")
        if val:
            with open(TOKEN_FILE, "w") as f:
                f.write(val)

def _get_service():
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build

    _ensure_files()
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w") as f:
            f.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)

def _parse_event(e):
    start = e["start"].get("dateTime", e["start"].get("date", ""))
    if "T" in start:
        dt = datetime.fromisoformat(start)
        time_str = dt.strftime("%-I:%M %p")
    else:
        time_str = "All day"
    return {"id": e["id"], "title": e.get("summary", "(No title)"), "time": time_str}

def get_events():
    """Returns (today_events, upcoming_events) where upcoming covers the next 7 days."""
    if not os.path.exists(CREDENTIALS_FILE):
        placeholder = [{"id": None, "title": "Google Calendar not connected", "time": ""}]
        return placeholder, []
    try:
        from datetime import timedelta
        service = _get_service()
        local_tz = datetime.now().astimezone().tzinfo
        now = datetime.now(local_tz)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        today_end   = now.replace(hour=23, minute=59, second=59, microsecond=0)
        week_end    = today_start + timedelta(days=7)

        def fetch(time_min, time_max):
            return service.events().list(
                calendarId="primary",
                timeMin=time_min.isoformat(),
                timeMax=time_max.isoformat(),
                singleEvents=True,
                orderBy="startTime",
            ).execute().get("items", [])

        today_items    = fetch(today_start, today_end)
        upcoming_items = fetch(today_end, week_end)

        today    = [_parse_event(e) for e in today_items]
        upcoming = [_parse_event(e) for e in upcoming_items]

        # Group upcoming by day label
        grouped = {}
        for e in upcoming_items:
            start = e["start"].get("dateTime", e["start"].get("date", ""))
            if "T" in start:
                day = datetime.fromisoformat(start).strftime("%A, %b %-d")
            else:
                day = datetime.fromisoformat(start).strftime("%A, %b %-d")
            grouped.setdefault(day, []).append(_parse_event(e))

        return (
            today or [{"id": None, "title": "No events today", "time": ""}],
            grouped,
        )

    except Exception as e:
        return [{"id": None, "title": f"Calendar error: {e}", "time": ""}], {}

def create_event(title, event_date, start_time, end_time, location=""):
    """
    title: str
    event_date: "YYYY-MM-DD"
    start_time: "HH:MM" (24h) or "" for all-day
    end_time: "HH:MM" (24h) or "" for all-day
    """
    service = _get_service()

    if start_time:
        # Timed event — use local timezone
        import datetime as dt_module
        local_tz = datetime.now().astimezone().tzinfo
        start_dt = dt_module.datetime.fromisoformat(f"{event_date}T{start_time}:00").astimezone(local_tz)
        end_dt   = dt_module.datetime.fromisoformat(f"{event_date}T{end_time}:00").astimezone(local_tz) if end_time else start_dt.replace(hour=start_dt.hour + 1)
        body = {
            "summary": title,
            "start": {"dateTime": start_dt.isoformat()},
            "end":   {"dateTime": end_dt.isoformat()},
        }
    else:
        # All-day event
        body = {
            "summary": title,
            "start": {"date": event_date},
            "end":   {"date": event_date},
        }

    if location:
        body["location"] = location

    service.events().insert(calendarId="primary", body=body).execute()

def delete_event(event_id):
    _get_service().events().delete(calendarId="primary", eventId=event_id).execute()
