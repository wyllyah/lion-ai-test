"""Simulated calendar service for Lion AI meeting suggestions."""

from datetime import date, timedelta


def _next_business_day(start: date) -> date:
    current = start + timedelta(days=1)
    while current.weekday() >= 5:
        current += timedelta(days=1)
    return current


def get_next_available_slots(duration_minutes: int = 30) -> list[dict]:
    """Return three simulated meeting slots."""

    first_day = _next_business_day(date.today())
    second_day = _next_business_day(first_day)
    slots = [
        {
            "date": first_day.isoformat(),
            "time": "10:00",
            "duration_minutes": duration_minutes,
            "label": "Proximo dia util as 10h",
        },
        {
            "date": first_day.isoformat(),
            "time": "14:00",
            "duration_minutes": duration_minutes,
            "label": "Proximo dia util as 14h",
        },
        {
            "date": second_day.isoformat(),
            "time": "09:30",
            "duration_minutes": duration_minutes,
            "label": "Segundo proximo dia util as 9h30",
        },
    ]
    print(f"[CALENDAR] Horarios simulados sugeridos: {len(slots)}")
    return slots


def suggest_meeting_message(slots: list[dict]) -> str:
    """Build a short meeting suggestion message."""

    if not slots:
        return ""
    labels = ", ".join(slot["label"] for slot in slots)
    return f"Para uma reuniao de 30 minutos, posso sugerir: {labels}."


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
        print("[CALENDAR] Agendamento real nao implementado. Retornando evento simulado.")
        return "simulated-event"

    def get_upcoming_meetings(self, user_id: str, days: int = 7) -> list:
        return []

    def cancel_meeting(self, event_id: str) -> bool:
        print("[CALENDAR] Cancelamento real nao implementado.")
        return False
