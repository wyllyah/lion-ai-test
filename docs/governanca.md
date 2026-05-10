# Governanca

O projeto usa guardrails simples e rastreaveis para manter previsibilidade no atendimento comercial.

## Regras Implementadas

### Escopo Comercial

A IA responde apenas temas relacionados a solucoes da Lion, IA, automacao, atendimento, dados, agentes, CRM, ROI, proposta comercial, agendamento e proximos passos comerciais.

Mensagens de agendamento, confirmacao de horario e escolha de opcoes nao sao tratadas como fora de escopo.

### Desconto

Pedidos de desconto acima de 10% acionam fallback humano. A IA nao deve prometer desconto acima desse limite automaticamente.

### Atendimento Humano Assumido

Quando `human_assumed=true`, a Lion AI pausa a automacao e informa que um especialista humano assumiu.

### Baixa Confianca

Quando o RAG nao fornece contexto suficiente, o sistema pode acionar fallback humano, exceto nos fluxos controlados de agendamento de lead quente.

## Google Calendar

O Google Calendar real e usado somente quando:

- `lead_score=lead_quente`
- ha intencao de reuniao ou confirmacao de horario
- a integracao OAuth esta configurada

Se a criacao do evento falhar, o sistema usa fallback simulado e retorna horarios disponiveis. Isso evita quebra do atendimento.

Credenciais OAuth e tokens devem ficar somente em `backend/credentials/`, pasta ignorada pelo Git. Nenhuma credencial real deve aparecer em codigo, documentacao, prints ou commits.

## Logs

O Supabase registra:

- mensagens em `messages`
- leads em `leads`
- decisoes e integracoes em `logs`
- fallback humano em `fallback_events`

Eventos relevantes:

- `decision`
- `calendar_event_created`
- `calendar_simulated`

Os logs de decisao incluem `intent`, `lead_score`, `recommended_service`, `human_fallback`, `next_action`, `wants_meeting`, `meeting_intent_detected` e `selected_slot`.

## Consideracoes de Producao

Para producao, seriam recomendados autenticacao, controle de acesso, mascaramento de dados sensiveis, retencao de logs, auditoria por usuario, monitoramento e separacao de credenciais por ambiente.
