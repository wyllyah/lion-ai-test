"""
Serviço de Fallback para Atendimento Humano
Responsável por:
- Identificar quando a IA não consegue responder
- Encaminhar para um agente humano
- Manter contexto da conversa para o humano
- Registrar situações de fallback para análise

O fallback garante que clientes sempre recebam suporte,
mesmo quando a IA não consegue resolver.
"""


class FallbackService:
    """
    Gerencia encaminhamento para atendimento humano.
    """
    
    def __init__(self):
        """Inicializa o serviço de fallback."""
        pass
    
    def should_escalate(self, ai_confidence: float, error: str = None) -> bool:
        """
        Determina se uma conversa deve ser escalada para humano.
        
        Args:
            ai_confidence: Confiança da resposta da IA (0-1)
            error: Mensagem de erro, se houver
            
        Returns:
            True se deve escalar, False caso contrário
        """
        pass
    
    def create_escalation_ticket(self, 
                                user_id: str, 
                                conversation_history: list,
                                reason: str) -> str:
        """
        Cria um ticket de escalação para humano.
        
        Args:
            user_id: ID do usuário
            conversation_history: Histórico da conversa
            reason: Motivo da escalação
            
        Returns:
            ID do ticket criado
        """
        pass
    
    def notify_human_agent(self, ticket_id: str) -> None:
        """
        Notifica um agente humano sobre a escalação.
        
        Args:
            ticket_id: ID do ticket a notificar
        """
        pass
    
    def get_escalation_status(self, ticket_id: str) -> dict:
        """
        Obtém o status de um ticket de escalação.
        
        Args:
            ticket_id: ID do ticket
            
        Returns:
            Dicionário com informações do status
        """
        pass
