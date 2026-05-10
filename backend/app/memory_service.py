"""Simple in-memory session storage for Lion AI conversations."""

from copy import deepcopy


MAX_HISTORY_MESSAGES = 10
_SESSIONS: dict[str, dict] = {}


def _empty_session() -> dict:
    return {
        "lead_name": None,
        "company_name": None,
        "annual_revenue": None,
        "role": None,
        "need": None,
        "lead_email": None,
        "implementation_timing_days": None,
        "lead_score": None,
        "recommended_service": None,
        "suggested_slots": [],
        "conversation_history": [],
    }


def get_session(session_id: str | None) -> dict:
    """Return a mutable memory record for the given session."""

    key = session_id or "default"
    if key not in _SESSIONS:
        _SESSIONS[key] = _empty_session()
    return _SESSIONS[key]


def update_session(session_id: str | None, **values) -> dict:
    """Update known lead fields without overwriting existing values with None."""

    session = get_session(session_id)
    for key, value in values.items():
        if value is not None and key in session:
            session[key] = value
    return session


def add_message(session_id: str | None, role: str, content: str) -> None:
    """Append a conversation message and keep only the recent history."""

    session = get_session(session_id)
    session["conversation_history"].append({"role": role, "content": content})
    session["conversation_history"] = session["conversation_history"][-MAX_HISTORY_MESSAGES:]


def get_recent_context(session_id: str | None, num_messages: int = 5) -> str:
    """Return recent conversation history formatted for the LLM prompt."""

    history = get_session(session_id)["conversation_history"][-num_messages:]
    return "\n".join(f"{item['role']}: {item['content']}" for item in history)


def snapshot_session(session_id: str | None) -> dict:
    """Return a copy of a session for inspection or prompt building."""

    return deepcopy(get_session(session_id))


def clear_memory(session_id: str | None = None) -> None:
    """Clear one session or the whole in-memory store."""

    if session_id is None:
        _SESSIONS.clear()
    else:
        _SESSIONS.pop(session_id, None)


class MemoryService:
    """Compatibility wrapper around the module-level memory store."""

    def __init__(self, session_id: str | None = None, max_memory_messages: int = MAX_HISTORY_MESSAGES):
        self.session_id = session_id
        self.max_memory_messages = max_memory_messages

    def add_message(self, role: str, content: str) -> None:
        add_message(self.session_id, role, content)

    def get_conversation_history(self) -> list:
        return get_session(self.session_id)["conversation_history"]

    def get_recent_context(self, num_messages: int = 5) -> str:
        return get_recent_context(self.session_id, num_messages)

    def clear_memory(self) -> None:
        clear_memory(self.session_id)
