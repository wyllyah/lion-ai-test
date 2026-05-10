# Roteiro de Apresentacao

Roteiro sugerido para uma apresentacao tecnica de 5 a 8 minutos.

## 1. Contexto

Apresentar o objetivo: criar uma IA proprietaria local para atendimento comercial, qualificacao de leads e automacao de CRM usando o playbook da Lion.

## 2. Arquitetura

Mostrar a divisao entre:

- frontend React + Vite
- backend FastAPI
- orquestrador
- RAG com PDF vetorizado
- Ollama local
- Supabase
- Trello
- Google Calendar real com fallback simulado
- guardrails e memoria

## 3. Lead Quente

Enviar um lead com faturamento acima de R$ 100 mil e dor clara. Mostrar:

- `lead_score=lead_quente`
- `recommended_service=Lion Agent`
- card criado no Trello
- registro no Supabase
- horarios sugeridos

## 4. Agendamento com Google Calendar

Enviar uma mensagem como:

```text
Gostaria de agendar uma reuniao para fecharmos negocio.
```

Mostrar:

- deteccao automatica de intencao de reuniao
- `next_action=calendar_event_created`
- `integrations.calendar=event_created`
- link do evento no frontend
- evento criado no Google Calendar

Se a integracao estiver desativada, mostrar o fallback com `calendar=simulated` e horarios sugeridos.

## 5. Escolha de Horario

Depois de sugerir horarios, enviar:

```text
Eu prefiro a opcao 3.
```

Mostrar que o sistema recupera o terceiro slot salvo na memoria e usa esse horario para criar o evento.

## 6. Baixa Prioridade

Enviar lead com faturamento abaixo de R$ 100 mil. Mostrar:

- `lead_score=baixa_prioridade`
- card na lista de baixa prioridade
- sem agendamento automatico

## 7. Desconto Acima de 10%

Enviar pedido de 20% de desconto. Mostrar:

- guardrail de desconto
- `human_fallback=true`
- `next_action=human_fallback_required`

## 8. Humano Assumiu

Marcar `Atendimento humano assumiu` e enviar mensagem. Mostrar que a IA pausa o atendimento.

## 9. Fechamento

Reforcar que o projeto demonstra IA local com RAG, governanca, CRM, persistencia e agenda real, mantendo fallback para evitar quebra do fluxo.
