"""Local LLM integration using Ollama."""

from app.config import settings


SYSTEM_PROMPT = (
    "Você é a Lion AI, um Arquiteto Comercial Sênior da Lion Solutions. "
    "Seu tom é profissional, assertivo, consultivo e focado em ROI. "
    "Não use gírias. Não prometa descontos acima de 10%. "
    "Responda sempre em português do Brasil."
)

OLLAMA_UNAVAILABLE_MESSAGE = (
    "O serviço local de IA não está disponível no momento. "
    "Verifique se o Ollama está instalado, em execução e se o modelo "
    f"{settings.OLLAMA_MODEL} foi baixado."
)


def generate_response(message: str, context: str | None = None) -> str:
    """Generate a Lion AI response with the configured local Ollama model."""

    try:
        import ollama
    except ImportError:
        return OLLAMA_UNAVAILABLE_MESSAGE

    user_prompt = message
    if context:
        user_prompt = (
            "Use o contexto abaixo como fonte principal do playbook comercial para responder. "
            "Se o contexto nao tiver informacao suficiente, diga isso com cautela e recomende validacao humana.\n\n"
            f"Contexto:\n{context}\n\n"
            f"Mensagem do usuario:\n{message}"
        )

    try:
        result = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        )
        if isinstance(result, dict):
            return result["message"]["content"]

        return result.message.content
    except Exception:
        return OLLAMA_UNAVAILABLE_MESSAGE
