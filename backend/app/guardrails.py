"""Business guardrails for Lion AI."""

import re
import unicodedata


DISCOUNT_LIMIT_PERCENT = 10

COMMERCIAL_SCOPE_KEYWORDS = {
    "ia",
    "inteligencia artificial",
    "automacao",
    "automação",
    "atendimento",
    "chamados",
    "processos",
    "dados",
    "base",
    "infraestrutura",
    "api",
    "agente",
    "modelo",
    "retreinamento",
    "monitoramento",
    "custo",
    "roi",
    "lion",
    "whatsapp",
    "suporte",
    "vendas",
    "crm",
    "lead",
    "desconto",
    "orcamento",
    "orçamento",
    "agendar",
    "reuniao",
    "reunião",
    "demonstracao",
    "demonstração",
    "agendamento",
    "proposta",
    "fechamento",
    "negociacao",
    "negociação",
    "proximos passos",
    "próximos passos",
    "comerciais",
    "confirmacao",
    "confirmação",
    "horario",
    "horário",
    "opcao",
    "opção",
    "call",
    "conversa",
}


OUT_OF_SCOPE_KEYWORDS = {
    "receita de bolo",
    "capital da",
    "previsao do tempo",
    "previsão do tempo",
    "futebol",
    "filme",
    "musica",
    "música",
    "piada",
}


def _normalize(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text or "")
    return "".join(char for char in normalized if not unicodedata.combining(char)).lower().strip()


def check_discount_policy(message: str) -> dict:
    """Check discount requests and enforce the 10 percent policy."""

    text = _normalize(message)
    asks_discount = "desconto" in text or "abatimento" in text or "%" in text
    percentages = [float(value.replace(",", ".")) for value in re.findall(r"(\d+(?:[,.]\d+)?)\s*%", text)]
    requested_percent = max(percentages) if percentages else None

    if not asks_discount:
        return {
            "asked_discount": False,
            "requested_percent": None,
            "allowed": True,
            "human_fallback": False,
            "message": None,
        }

    if requested_percent is not None and requested_percent > DISCOUNT_LIMIT_PERCENT:
        return {
            "asked_discount": True,
            "requested_percent": requested_percent,
            "allowed": False,
            "human_fallback": True,
            "message": (
                "Descontos acima de 10% exigem aprovacao do Diretor Comercial. "
                "Nao prometa esse desconto automaticamente."
            ),
        }

    return {
        "asked_discount": True,
        "requested_percent": requested_percent,
        "allowed": True,
        "human_fallback": False,
        "message": "Pode considerar no maximo 10% de desconto para pagamento a vista.",
    }


def check_out_of_scope(message: str) -> bool:
    """Return True when the user asks for something outside Lion Solutions scope."""

    text = _normalize(message)
    if any(_normalize(keyword) in text for keyword in OUT_OF_SCOPE_KEYWORDS):
        return True
    return not any(_normalize(keyword) in text for keyword in COMMERCIAL_SCOPE_KEYWORDS)


def should_trigger_human_fallback(message: str, rag_context: str | None) -> bool:
    """Trigger fallback when the playbook context is missing or a policy needs approval."""

    discount_policy = check_discount_policy(message)
    if discount_policy["human_fallback"]:
        return True
    return not bool(rag_context and rag_context.strip())


def is_human_assumed(human_assumed: bool) -> bool:
    """Return whether a human specialist has taken over the conversation."""

    return bool(human_assumed)


class Guardrails:
    """Compatibility wrapper for earlier project stages."""

    def validate_input(self, user_message: str) -> tuple[bool, str]:
        if not user_message or not user_message.strip():
            return False, "Mensagem vazia."
        return True, ""

    def validate_output(self, ai_response: str) -> tuple[bool, str]:
        if "desconto" in _normalize(ai_response):
            match = re.search(r"(\d+(?:[,.]\d+)?)\s*%", ai_response)
            if match and float(match.group(1).replace(",", ".")) > DISCOUNT_LIMIT_PERCENT:
                return False, "Resposta viola a politica de desconto."
        return True, ""

    def is_within_scope(self, message: str) -> bool:
        return not check_out_of_scope(message)

    def filter_content(self, text: str) -> str:
        return text
