"""FastAPI entry point for the Lion AI backend."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings, validate_config
from app.orchestrator import process_chat
from app.schemas import ChatRequest, ChatResponse


validate_config()

app = FastAPI(
    title=settings.APP_NAME,
    description="Local API for the Lion AI assistant.",
    version="0.1.0",
)

# Open CORS policy for local development. Tighten this before production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root() -> dict[str, str]:
    """Return basic project status."""

    return {
        "project": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "status": "running",
    }


@app.get("/health")
def health() -> dict[str, str]:
    """Health check endpoint."""

    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """Process chat through the Lion AI commercial decision orchestrator."""

    return process_chat(request)
