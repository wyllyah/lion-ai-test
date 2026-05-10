"""Google Calendar integration with simulated fallback for Lion AI."""

import os
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from app.config import settings


SCOPES = ["https://www.googleapis.com/auth/calendar.events"]
SAO_PAULO_TIMEZONE = "America/Sao_Paulo"


def _next_business_day(start: date) -> date:
    current = start + timedelta(days=1)
    while current.weekday() >= 5:
        current += timedelta(days=1)
    return current


def _weekday_pt(day: date) -> str:
    weekdays = {
        0: "Segunda-feira",
        1: "Terça-feira",
        2: "Quarta-feira",
        3: "Quinta-feira",
        4: "Sexta-feira",
        5: "Sábado",
        6: "Domingo",
    }
    return weekdays[day.weekday()]


def _format_slot_label(day: date, time_value: str) -> str:
    hour, minute = time_value.split(":")
    return f"{_weekday_pt(day)}, {day.strftime('%d/%m/%Y')} às {hour}h{minute}"


def _build_slot(day: date, time_value: str, duration_minutes: int) -> dict:
    return {
        "date": day.isoformat(),
        "weekday": _weekday_pt(day),
        "time": time_value,
        "duration_minutes": duration_minutes,
        "label": _format_slot_label(day, time_value),
        "datetime": f"{day.isoformat()}T{time_value}:00",
    }


def get_next_available_slots(duration_minutes: int = 30) -> list[dict]:
    """Return three detailed simulated meeting slots."""

    first_day = _next_business_day(date.today())
    second_day = _next_business_day(first_day)
    slots = [
        _build_slot(first_day, "10:00", duration_minutes),
        _build_slot(first_day, "14:00", duration_minutes),
        _build_slot(second_day, "09:30", duration_minutes),
    ]
    print(f"[CALENDAR] Horarios simulados sugeridos: {len(slots)}")
    return slots


def suggest_meeting_message(slots: list[dict]) -> str:
    """Build a short meeting suggestion message."""

    if not slots:
        return ""
    duration_minutes = slots[0].get("duration_minutes", 30)
    options = "\n".join(f"{index}. {slot['label']}" for index, slot in enumerate(slots, start=1))
    return (
        f"Tenho as seguintes opções disponíveis para uma reunião de {duration_minutes} minutos:\n"
        f"{options}\n\n"
        "Qual desses horários funciona melhor para você?"
    )


def _resolve_backend_path(file_path: str) -> Path:
    path = Path(os.path.expandvars(file_path)).expanduser()
    if path.is_absolute():
        return path
    return Path(__file__).resolve().parents[1] / path


def _parse_requested_datetime(start_datetime: str | None) -> datetime | None:
    """Parse an optional requested datetime using Sao Paulo timezone by default."""

    if not start_datetime:
        return None

    try:
        normalized = start_datetime.strip().replace("Z", "+00:00")
        parsed = datetime.fromisoformat(normalized)
        timezone = ZoneInfo(SAO_PAULO_TIMEZONE)
        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=timezone)
        return parsed.astimezone(timezone)
    except ValueError:
        print(f"[CALENDAR] Data/hora solicitada invalida: {start_datetime}")
        return None


def _get_default_start_datetime() -> datetime:
    """Return the first simulated slot in Sao Paulo timezone."""

    first_slot = get_next_available_slots(duration_minutes=settings.DEFAULT_MEETING_DURATION_MINUTES)[0]
    parsed = datetime.fromisoformat(first_slot["datetime"])
    return parsed.replace(tzinfo=ZoneInfo(SAO_PAULO_TIMEZONE))


def _fallback_result(reason: str, duration_minutes: int) -> dict:
    return {
        "success": False,
        "mode": "simulated",
        "reason": reason,
        "suggested_slots": get_next_available_slots(duration_minutes=duration_minutes),
    }


def get_google_calendar_service():
    """Return a Google Calendar service when OAuth is configured, else None."""

    if not settings.GOOGLE_CALENDAR_ENABLED:
        print("[CALENDAR] Google Calendar desativado. Usando fallback simulado.")
        return None

    credentials_path = _resolve_backend_path(settings.GOOGLE_CLIENT_SECRET_FILE)
    token_path = _resolve_backend_path(settings.GOOGLE_TOKEN_FILE)

    if not credentials_path.exists():
        print(f"[CALENDAR] Credenciais Google nao encontradas em {credentials_path}.")
        return None

    try:
        credentials = None
        if token_path.exists():
            credentials = Credentials.from_authorized_user_file(str(token_path), SCOPES)

        if credentials and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())

        if not credentials or not credentials.valid:
            flow = InstalledAppFlow.from_client_secrets_file(str(credentials_path), SCOPES)
            credentials = flow.run_local_server(port=0)

        token_path.parent.mkdir(parents=True, exist_ok=True)
        token_path.write_text(credentials.to_json(), encoding="utf-8")

        service = build("calendar", "v3", credentials=credentials)
        print("[CALENDAR] Google Calendar inicializado.")
        return service
    except Exception as exc:
        print(f"[CALENDAR] Falha ao inicializar Google Calendar: {exc}")
        return None


def create_calendar_event(
    lead_name: str,
    company_name: str,
    email: str | None,
    need: str,
    start_datetime: str | None = None,
    duration_minutes: int = 30,
) -> dict:
    """Create a real Google Calendar event or return simulated fallback slots."""

    print("[CALENDAR] Tentando criar evento no Google Calendar...")
    service = get_google_calendar_service()
    if service is None:
        return _fallback_result("Google Calendar nao configurado", duration_minutes)

    try:
        start = _parse_requested_datetime(start_datetime) or _get_default_start_datetime()
        end = start + timedelta(minutes=duration_minutes)
        event = {
            "summary": f"Reuniao Lion AI - {lead_name} - {company_name}",
            "description": "\n".join(
                [
                    f"Lead: {lead_name}",
                    f"Empresa: {company_name}",
                    f"Necessidade: {need}",
                    "Origem: Lion AI",
                    "Status: Reuniao criada automaticamente pelo assistente",
                ]
            ),
            "start": {"dateTime": start.isoformat(), "timeZone": SAO_PAULO_TIMEZONE},
            "end": {"dateTime": end.isoformat(), "timeZone": SAO_PAULO_TIMEZONE},
        }
        if email:
            event["attendees"] = [{"email": email}]

        created = service.events().insert(calendarId=settings.GOOGLE_CALENDAR_ID, body=event).execute()
        print(f"[CALENDAR] Evento criado no Google Calendar: {created.get('id')}")
        return {
            "success": True,
            "mode": "google_calendar",
            "event_id": created.get("id"),
            "event_link": created.get("htmlLink"),
            "event_start": start.isoformat(),
            "event_end": end.isoformat(),
            "duration_minutes": duration_minutes,
        }
    except Exception as exc:
        print(f"[CALENDAR] Falha ao criar evento. Usando fallback simulado: {exc}")
        return _fallback_result(str(exc), duration_minutes)


class CalendarService:
    """Compatibility wrapper for earlier stages."""

    def __init__(self, use_google_calendar: bool = False):
        self.use_google_calendar = use_google_calendar

    def get_available_slots(self, date: str | None = None, duration_minutes: int = 60) -> list:
        return get_next_available_slots(duration_minutes)

    def schedule_meeting(
        self,
        user_id: str,
        date: str,
        time: str,
        duration_minutes: int = 60,
        description: str = "",
    ) -> str:
        result = create_calendar_event(
            lead_name=user_id,
            company_name="Empresa nao informada",
            email=None,
            need=description,
            start_datetime=f"{date}T{time}:00",
            duration_minutes=duration_minutes,
        )
        return result.get("event_id") or "simulated-event"

    def get_upcoming_meetings(self, user_id: str, days: int = 7) -> list:
        return []

    def cancel_meeting(self, event_id: str) -> bool:
        print("[CALENDAR] Cancelamento real nao implementado.")
        return False
