"""Supabase persistence helpers with safe simulated fallback."""

from datetime import datetime, timezone
from functools import lru_cache

from app.config import settings


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _with_created_at(data: dict) -> dict:
    payload = dict(data)
    payload.setdefault("created_at", _now_iso())
    return payload


def _simulated(table: str, data: dict, error: str) -> dict:
    print(f"[SUPABASE] Aviso: {table} em modo simulado: {error}")
    return {
        "success": False,
        "mode": "simulated",
        "table": table,
        "data": data,
        "error": error,
    }


@lru_cache(maxsize=1)
def get_supabase_client():
    """Return a real Supabase client when credentials are configured."""

    if not settings.SUPABASE_URL or not settings.SUPABASE_KEY:
        print("[SUPABASE] SUPABASE_URL ou SUPABASE_KEY ausente. Supabase real desativado.")
        return None

    try:
        from supabase import create_client

        client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
        print("[SUPABASE] Client real inicializado.")
        return client
    except Exception as exc:
        print(f"[SUPABASE] Nao foi possivel criar client: {exc}")
        return None


def _insert(table: str, data: dict) -> dict:
    payload = _with_created_at(data)
    client = get_supabase_client()
    if client is None:
        return _simulated(table, payload, "Supabase nao configurado.")

    try:
        result = client.table(table).insert(payload).execute()
        print(f"[SUPABASE] Registro salvo em {table}.")
        return {
            "success": True,
            "mode": "supabase",
            "table": table,
            "data": getattr(result, "data", None),
        }
    except Exception as exc:
        return _simulated(table, payload, str(exc))


def save_lead(data: dict) -> dict:
    """Save or simulate saving lead qualification data."""

    return _insert("leads", data)


def save_message(data: dict) -> dict:
    """Save or simulate saving a conversation message."""

    return _insert("messages", data)


def save_log(data: dict) -> dict:
    """Save or simulate saving an operational log event."""

    return _insert("logs", data)


def save_fallback_event(data: dict) -> dict:
    """Save or simulate saving a human fallback event."""

    return _insert("fallback_events", data)


class SupabaseService:
    """Compatibility wrapper for earlier stages."""

    def __init__(self, supabase_url: str | None = None, supabase_key: str | None = None):
        self.supabase_url = supabase_url
        self.supabase_key = supabase_key

    def store_conversation(self, user_id: str, conversation: dict) -> bool:
        result = save_message(
            {
                "session_id": user_id,
                "sender": conversation.get("sender", "unknown"),
                "message": conversation.get("message", ""),
                "intent": conversation.get("intent"),
            }
        )
        return bool(result.get("success"))

    def retrieve_user_history(self, user_id: str) -> list:
        print("[SUPABASE] retrieve_user_history nao implementado. Retornando lista vazia.")
        return []

    def store_user_context(self, user_id: str, context: dict) -> bool:
        result = save_log({"session_id": user_id, "event_type": "user_context", "details": context})
        return bool(result.get("success"))

    def get_user_context(self, user_id: str) -> dict:
        print("[SUPABASE] get_user_context nao implementado. Retornando dicionario vazio.")
        return {}
