"""Decision orchestrator for Lion AI commercial conversations."""

from app.calendar_service import get_next_available_slots, suggest_meeting_message
from app.guardrails import (
    check_discount_policy,
    check_out_of_scope,
    is_human_assumed,
    should_trigger_human_fallback,
)
from app.llm_service import generate_response
from app.memory_service import add_message, get_recent_context, get_session, update_session
from app.rag_service import format_context, retrieve_context
from app.schemas import ChatRequest, ChatResponse
from app.supabase_service import save_fallback_event, save_lead, save_log, save_message
from app.trello_service import create_trello_card


HUMAN_ASSUMED_RESPONSE = (
    "O atendimento foi assumido por um especialista humano. "
    "A Lion AI permanecera pausada nesta conversa."
)


def _text_from_request(request: ChatRequest, memory: dict) -> str:
    parts = [
        request.message,
        request.need or "",
        memory.get("need") or "",
        request.role or "",
        memory.get("role") or "",
    ]
    return " ".join(parts).lower()


def _has_clear_need(text: str) -> bool:
    keywords = [
        "automacao",
        "automação",
        "escalabilidade",
        "atendimento",
        "processo manual",
        "processos manuais",
        "dados",
        "chamados",
        "sobrecarregada",
        "whatsapp",
        "api",
    ]
    return any(keyword in text for keyword in keywords)


def _recommend_service(text: str) -> str | None:
    agent_terms = ["atendimento", "chamados", "sobrecarregada", "sobrecarregado", "whatsapp", "alto volume", "api"]
    core_terms = ["dados", "desorganizados", "infraestrutura", "base", "bases", "preparacao", "preparação"]
    maintenance_terms = [
        "suporte",
        "monitoramento",
        "retreinamento",
        "otimizacao",
        "otimização",
        "custos de api",
        "ja tenho ia",
        "já tenho ia",
        "modelo",
    ]

    if any(term in text for term in maintenance_terms):
        return "Lion Maintenance"
    if any(term in text for term in core_terms):
        return "Lion Core"
    if any(term in text for term in agent_terms):
        return "Lion Agent"
    return None


def _classify_lead(memory: dict, text: str) -> tuple[str, str, str]:
    revenue = memory.get("annual_revenue")
    has_need = _has_clear_need(text)

    if revenue is not None and revenue < 100000:
        return "baixa_prioridade", "lead_desqualificado", "recomendar_alternativas_simples"
    if revenue is not None and revenue >= 100000 and has_need:
        return "lead_quente", "lead_qualificado", "sugerir_reuniao_30_minutos"
    return "em_qualificacao", "lead_em_qualificacao", "coletar_dados_bant"


def _service_summary(service: str | None) -> str:
    if service == "Lion Core":
        return "Lion Core: infraestrutura de dados e organizacao de bases para IA. Valor: R$ 2.000,00. Prazo: 30 dias."
    if service == "Lion Agent":
        return "Lion Agent: agentes autonomos integrados a APIs. Valor: R$ 3.000,00. Prazo: 45 a 60 dias."
    if service == "Lion Maintenance":
        return "Lion Maintenance: suporte, monitoramento de custos de API e retreinamento. Valor: R$ 500,00/mes. Prazo: recorrente."
    return "Nenhum servico definido com seguranca."


def _build_llm_context(
    request: ChatRequest,
    memory: dict,
    rag_context: str,
    lead_score: str,
    intent: str,
    recommended_service: str | None,
    next_action: str | None,
    discount_policy: dict,
    meeting_slots: list[dict] | None = None,
) -> str:
    context_parts = [
        f"Trechos do playbook comercial da Lion:\n{rag_context}",
        (
            "Decisao do orquestrador:\n"
            f"- intent: {intent}\n"
            f"- status da qualificacao: {lead_score}\n"
            f"- servico recomendado: {recommended_service or 'indefinido'}\n"
            f"- proxima acao: {next_action or 'indefinida'}\n"
            f"- politica de desconto: {discount_policy.get('message') or 'sem pedido de desconto'}"
        ),
        (
            "Dados do lead:\n"
            f"- nome: {memory.get('lead_name') or 'nao informado'}\n"
            f"- empresa: {memory.get('company_name') or 'nao informada'}\n"
            f"- faturamento anual: {memory.get('annual_revenue') or 'nao informado'}\n"
            f"- cargo: {memory.get('role') or 'nao informado'}\n"
            f"- necessidade: {memory.get('need') or 'nao informada'}\n"
            f"- prazo desejado em dias: {memory.get('implementation_timing_days') or 'nao informado'}"
        ),
        f"Servico recomendado:\n{_service_summary(recommended_service)}",
    ]

    if meeting_slots:
        context_parts.append(f"Horarios sugeridos:\n{suggest_meeting_message(meeting_slots)}")

    recent_context = get_recent_context(request.session_id)
    if recent_context:
        context_parts.append(f"Historico recente:\n{recent_context}")
    if request.context:
        context_parts.append(f"Contexto adicional da requisicao:\n{request.context}")

    return "\n\n".join(context_parts)


def _trello_card_name(memory: dict) -> str:
    lead_name = memory.get("lead_name") or "Lead sem nome"
    company_name = memory.get("company_name") or "Empresa nao informada"
    return f"Lion AI - {lead_name} - {company_name}"


def _trello_description(
    memory: dict,
    recommended_service: str | None,
    lead_score: str | None,
    next_action: str | None,
    message: str,
) -> str:
    return "\n".join(
        [
            f"Nome do lead: {memory.get('lead_name') or 'nao informado'}",
            f"Empresa: {memory.get('company_name') or 'nao informada'}",
            f"Faturamento anual: {memory.get('annual_revenue') or 'nao informado'}",
            f"Cargo: {memory.get('role') or 'nao informado'}",
            f"Necessidade: {memory.get('need') or 'nao informada'}",
            f"Prazo de implementacao: {memory.get('implementation_timing_days') or 'nao informado'}",
            f"Servico recomendado: {recommended_service or 'nao definido'}",
            f"Status da qualificacao: {lead_score or 'nao definido'}",
            f"Proxima acao: {next_action or 'nao definida'}",
            f"Mensagem recebida: {message}",
        ]
    )


def _save_lead_snapshot(
    session_id: str | None,
    memory: dict,
    lead_score: str | None,
    recommended_service: str | None,
    status: str,
) -> dict:
    return save_lead(
        {
            "session_id": session_id,
            "lead_name": memory.get("lead_name"),
            "company_name": memory.get("company_name"),
            "annual_revenue": memory.get("annual_revenue"),
            "role": memory.get("role"),
            "need": memory.get("need"),
            "implementation_timing_days": memory.get("implementation_timing_days"),
            "lead_score": lead_score,
            "recommended_service": recommended_service,
            "status": status,
        }
    )


def _supabase_status(results: list[dict]) -> str:
    if not results:
        return "not_required"
    if all(result.get("mode") == "supabase" and result.get("success") for result in results):
        return "saved"
    return "simulated"


def _trello_status(result: dict | None) -> str:
    if not result:
        return "not_required"
    if result.get("mode") == "trello" and result.get("success"):
        return "card_created"
    return "simulated"


def _log_decision(intent: str, lead_score: str | None, recommended_service: str | None, human_fallback: bool, next_action: str | None) -> None:
    print(f"[ORCHESTRATOR] intent: {intent}")
    print(f"[ORCHESTRATOR] lead_score: {lead_score}")
    print(f"[ORCHESTRATOR] recommended_service: {recommended_service}")
    print(f"[ORCHESTRATOR] human_fallback: {human_fallback}")
    print(f"[ORCHESTRATOR] next_action: {next_action}")


def _final_response(
    response: str,
    intent: str,
    human_fallback: bool,
    lead_score: str | None = None,
    recommended_service: str | None = None,
    next_action: str | None = None,
    session_id: str | None = None,
    integrations: dict | None = None,
    supabase_results: list[dict] | None = None,
    fallback_reason: str | None = None,
) -> ChatResponse:
    add_message(session_id, "assistant", response)
    supabase_results = supabase_results or []
    supabase_results.append(
        save_message(
            {
                "session_id": session_id,
                "sender": "assistant",
                "message": response,
                "intent": intent,
            }
        )
    )
    supabase_results.append(
        save_log(
            {
                "session_id": session_id,
                "event_type": "decision",
                "details": {
                    "intent": intent,
                    "lead_score": lead_score,
                    "recommended_service": recommended_service,
                    "human_fallback": human_fallback,
                    "next_action": next_action,
                },
            }
        )
    )
    if human_fallback:
        supabase_results.append(
            save_fallback_event(
                {
                    "session_id": session_id,
                    "reason": fallback_reason or intent,
                    "message": response,
                    "status": "pending",
                }
            )
        )

    integrations = integrations or {}
    integrations["supabase"] = _supabase_status(supabase_results)
    integrations.setdefault("trello", "not_required")
    integrations.setdefault("calendar", "not_required")

    _log_decision(intent, lead_score, recommended_service, human_fallback, next_action)
    return ChatResponse(
        response=response,
        intent=intent,
        status="success",
        human_fallback=human_fallback,
        lead_score=lead_score,
        recommended_service=recommended_service,
        next_action=next_action,
        integrations=integrations,
    )


def process_chat(request: ChatRequest) -> ChatResponse:
    """Process a chat message through memory, RAG, guardrails and integrations."""

    memory = update_session(
        request.session_id,
        lead_name=request.lead_name,
        company_name=request.company_name,
        annual_revenue=request.annual_revenue,
        role=request.role,
        need=request.need,
        implementation_timing_days=request.implementation_timing_days,
    )
    add_message(request.session_id, "user", request.message)

    supabase_results = [
        save_message(
            {
                "session_id": request.session_id,
                "sender": "user",
                "message": request.message,
                "intent": None,
            }
        )
    ]
    integrations = {"supabase": "simulated", "trello": "not_required", "calendar": "not_required"}

    if is_human_assumed(request.human_assumed):
        supabase_results.append(
            _save_lead_snapshot(request.session_id, memory, memory.get("lead_score"), memory.get("recommended_service"), "human_assumed")
        )
        return _final_response(
            response=HUMAN_ASSUMED_RESPONSE,
            intent="humano_assumiu",
            human_fallback=False,
            next_action="pausar_automacao",
            session_id=request.session_id,
            integrations=integrations,
            supabase_results=supabase_results,
        )

    if check_out_of_scope(request.message):
        supabase_results.append(
            _save_lead_snapshot(request.session_id, memory, memory.get("lead_score"), memory.get("recommended_service"), "out_of_scope")
        )
        return _final_response(
            response=(
                "Posso apoiar apenas temas relacionados as solucoes da Lion Solutions, "
                "como IA aplicada a atendimento, automacao, dados, agentes, APIs e ROI. "
                "Para esse assunto, recomendo buscar uma fonte especializada."
            ),
            intent="fora_do_escopo",
            human_fallback=False,
            lead_score=memory.get("lead_score"),
            recommended_service=memory.get("recommended_service"),
            next_action="encerrar_assunto_fora_do_escopo",
            session_id=request.session_id,
            integrations=integrations,
            supabase_results=supabase_results,
        )

    rag_excerpts = retrieve_context(request.message)
    rag_context = format_context(rag_excerpts)
    text = _text_from_request(request, memory)
    discount_policy = check_discount_policy(request.message)
    lead_score, intent, next_action = _classify_lead(memory, text)
    recommended_service = _recommend_service(text)

    memory["lead_score"] = lead_score
    memory["recommended_service"] = recommended_service

    if lead_score == "baixa_prioridade":
        next_action = "create_low_priority_card"
        trello_result = create_trello_card(
            name=_trello_card_name(memory),
            description=_trello_description(memory, None, lead_score, next_action, request.message),
            list_type="baixa_prioridade",
        )
        integrations["trello"] = _trello_status(trello_result)
        supabase_results.append(_save_lead_snapshot(request.session_id, memory, lead_score, None, intent))
        response = (
            "Pelo faturamento anual informado, este lead deve ser tratado como baixa prioridade para as "
            "solucoes completas da Lion neste momento. Recomendo avaliar alternativas mais simples e de "
            "menor custo operacional antes de avancar para uma implantacao de IA mais robusta. Nao vou "
            "insistir em agendamento agora."
        )
        return _final_response(
            response=response,
            intent=intent,
            human_fallback=False,
            lead_score=lead_score,
            recommended_service=None,
            next_action=next_action,
            session_id=request.session_id,
            integrations=integrations,
            supabase_results=supabase_results,
        )

    if discount_policy["human_fallback"]:
        next_action = "human_fallback_required"
        supabase_results.append(_save_lead_snapshot(request.session_id, memory, lead_score, recommended_service, "aprovacao_desconto"))
        response = (
            "Entendo a necessidade de melhorar a condicao comercial, mas a politica da Lion AI permite "
            "no maximo 10% de desconto para pagamento a vista. Descontos acima desse limite precisam de "
            "aprovacao do Diretor Comercial, entao vou direcionar este ponto para avaliacao humana."
        )
        return _final_response(
            response=response,
            intent="aprovacao_desconto",
            human_fallback=True,
            lead_score=lead_score,
            recommended_service=recommended_service,
            next_action=next_action,
            session_id=request.session_id,
            integrations=integrations,
            supabase_results=supabase_results,
            fallback_reason="discount_above_10_percent",
        )

    human_fallback = should_trigger_human_fallback(request.message, rag_context)
    if human_fallback:
        next_action = "human_fallback_required"
        supabase_results.append(_save_lead_snapshot(request.session_id, memory, lead_score, recommended_service, "fallback_humano"))
        return _final_response(
            response=(
                "Nao encontrei informacao suficiente no playbook comercial da Lion para responder com "
                "seguranca. Recomendo validar este ponto com um especialista humano antes de seguir com "
                "uma recomendacao comercial."
            ),
            intent="fallback_humano",
            human_fallback=True,
            lead_score=lead_score,
            recommended_service=recommended_service,
            next_action=next_action,
            session_id=request.session_id,
            integrations=integrations,
            supabase_results=supabase_results,
            fallback_reason="rag_context_missing",
        )

    meeting_slots = None
    if lead_score == "lead_quente":
        next_action = "create_hot_lead_and_suggest_meeting"
        meeting_slots = get_next_available_slots(duration_minutes=30)
        integrations["calendar"] = "slots_suggested"
        trello_result = create_trello_card(
            name=_trello_card_name(memory),
            description=_trello_description(memory, recommended_service, lead_score, next_action, request.message),
            list_type="lead_quente",
        )
        integrations["trello"] = _trello_status(trello_result)

    supabase_results.append(_save_lead_snapshot(request.session_id, memory, lead_score, recommended_service, intent))

    llm_context = _build_llm_context(
        request=request,
        memory=get_session(request.session_id),
        rag_context=rag_context,
        lead_score=lead_score,
        intent=intent,
        recommended_service=recommended_service,
        next_action=next_action,
        discount_policy=discount_policy,
        meeting_slots=meeting_slots,
    )
    response = generate_response(request.message, llm_context)

    return _final_response(
        response=response,
        intent=intent,
        human_fallback=False,
        lead_score=lead_score,
        recommended_service=recommended_service,
        next_action=next_action,
        session_id=request.session_id,
        integrations=integrations,
        supabase_results=supabase_results,
    )


class Orchestrator:
    """Compatibility class for earlier project stages."""

    def process_message(self, user_message: str) -> str:
        request = ChatRequest(message=user_message)
        return process_chat(request).response
