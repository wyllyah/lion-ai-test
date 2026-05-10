"""Pydantic schemas used by the Lion AI API."""

from pydantic import BaseModel


class ChatRequest(BaseModel):
    """Payload sent by the chat client."""

    message: str
    context: str | None = None
    session_id: str | None = None
    lead_name: str | None = None
    company_name: str | None = None
    annual_revenue: float | None = None
    role: str | None = None
    need: str | None = None
    implementation_timing_days: int | None = None
    lead_email: str | None = None
    requested_meeting_datetime: str | None = None
    wants_meeting: bool = False
    human_assumed: bool = False


class ChatResponse(BaseModel):
    """Response returned by the Lion AI chat endpoint."""

    response: str
    intent: str
    status: str
    human_fallback: bool
    lead_score: str | None = None
    recommended_service: str | None = None
    next_action: str | None = None
    integrations: dict | None = None
