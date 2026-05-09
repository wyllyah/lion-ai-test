"""Trello CRM integration with safe simulated fallback."""

import requests

from app.config import settings


def _trello_configured() -> bool:
    return bool(settings.TRELLO_API_KEY and settings.TRELLO_TOKEN and settings.TRELLO_BOARD_ID)


def _list_id_for_type(list_type: str) -> str | None:
    if list_type == "lead_quente":
        return settings.TRELLO_LIST_HOT_LEADS_ID
    if list_type == "baixa_prioridade":
        return settings.TRELLO_LIST_LOW_PRIORITY_ID
    return None


def _simulated(name: str, description: str, list_type: str, reason: str | None = None, error: str | None = None) -> dict:
    if error:
        print(f"[TRELLO] Aviso: falha ao criar card. Modo simulado: {error}")
    else:
        print(f"[TRELLO] {reason or 'Trello nao configurado'}. Card em modo simulado.")
    return {
        "success": False,
        "mode": "simulated",
        "name": name,
        "description": description,
        "list_type": list_type,
        "reason": reason,
        "error": error,
    }


def create_trello_card(name: str, description: str, list_type: str) -> dict:
    """Create a Trello card or simulate it when credentials are missing."""

    list_id = _list_id_for_type(list_type)
    if not _trello_configured():
        return _simulated(name, description, list_type, reason="Trello não configurado")
    if not list_id:
        return _simulated(name, description, list_type, reason=f"Lista Trello nao configurada para {list_type}")

    try:
        response = requests.post(
            "https://api.trello.com/1/cards",
            params={
                "key": settings.TRELLO_API_KEY,
                "token": settings.TRELLO_TOKEN,
                "idList": list_id,
                "name": name,
                "desc": description,
            },
            timeout=15,
        )
        response.raise_for_status()
        print(f"[TRELLO] Card criado em {list_type}.")
        return {
            "success": True,
            "mode": "trello",
            "card": response.json(),
            "list_type": list_type,
            "error": None,
        }
    except Exception as exc:
        return _simulated(name, description, list_type, error=str(exc))


class TrelloService:
    """Compatibility wrapper for earlier stages."""

    def __init__(self, api_key: str | None = None, token: str | None = None, board_id: str | None = None):
        self.api_key = api_key
        self.token = token
        self.board_id = board_id

    def create_card(self, list_id: str, name: str, description: str = "") -> str:
        result = create_trello_card(name=name, description=description, list_type=list_id)
        card = result.get("card") or {}
        return card.get("id") or "simulated-card"

    def get_board_data(self) -> dict:
        print("[TRELLO] get_board_data nao implementado nesta etapa.")
        return {}

    def get_cards_in_list(self, list_id: str) -> list:
        print("[TRELLO] get_cards_in_list nao implementado nesta etapa.")
        return []

    def get_card_details(self, card_id: str) -> dict:
        print("[TRELLO] get_card_details nao implementado nesta etapa.")
        return {}

    def update_card(self, card_id: str, data: dict) -> bool:
        print("[TRELLO] update_card nao implementado nesta etapa.")
        return False
