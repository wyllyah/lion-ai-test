# Testes

Os payloads podem ser usados em `http://localhost:8000/docs` ou pelo frontend em `http://localhost:5173`.

Os resultados de Supabase, Trello e Google Calendar dependem das credenciais locais. Quando alguma integracao falhar ou estiver desativada, a API deve continuar respondendo com modo simulado quando aplicavel.

## 1. Lead Quente

```json
{
  "message": "Ola, sou Ricardo da TecnoVarejo. Tenho 500 chamados por dia e minha equipe nao da conta.",
  "session_id": "teste-lead-quente",
  "lead_name": "Ricardo Almeida",
  "company_name": "TecnoVarejo",
  "annual_revenue": 500000,
  "role": "Diretor",
  "need": "Automatizar atendimento com alto volume de chamados",
  "implementation_timing_days": 60,
  "human_assumed": false
}
```

Esperado:

- `intent=lead_qualificado`
- `lead_score=lead_quente`
- `recommended_service=Lion Agent`
- `next_action=create_hot_lead_and_suggest_meeting`
- `integrations.supabase=saved` quando Supabase estiver configurado
- `integrations.trello=card_created` quando Trello estiver configurado
- `integrations.calendar=slots_suggested`

## 2. Baixa Prioridade

```json
{
  "message": "Tenho uma loja pequena e faturo cerca de 60 mil por ano. Quero uma IA para WhatsApp.",
  "session_id": "teste-baixa-prioridade",
  "lead_name": "Joao Silva",
  "company_name": "Loja Exemplo",
  "annual_revenue": 60000,
  "role": "Dono",
  "need": "Responder WhatsApp",
  "implementation_timing_days": 120,
  "human_assumed": false
}
```

Esperado:

- `intent=lead_desqualificado`
- `lead_score=baixa_prioridade`
- `next_action=create_low_priority_card`
- `integrations.trello=card_created` quando Trello estiver configurado
- `integrations.calendar=not_required`
- nao criar evento no Google Calendar automaticamente

## 3. Desconto Acima de 10%

```json
{
  "message": "Gostei do Lion Agent, mas preciso de 20% de desconto para fechar.",
  "session_id": "teste-desconto",
  "lead_name": "Ricardo Almeida",
  "company_name": "TecnoVarejo",
  "annual_revenue": 500000,
  "role": "Diretor",
  "need": "Automatizar atendimento",
  "implementation_timing_days": 30,
  "human_assumed": false
}
```

Esperado:

- `intent=aprovacao_desconto`
- `human_fallback=true`
- `next_action=human_fallback_required`
- evento salvo em `fallback_events` quando Supabase estiver configurado
- `integrations.trello=not_required`
- `integrations.calendar=not_required`

## 4. Humano Assumiu

```json
{
  "message": "Ola, ainda esta ai?",
  "session_id": "teste-humano-assumiu",
  "lead_name": "Mariana Costa",
  "company_name": "Empresa Exemplo",
  "human_assumed": true
}
```

Esperado:

- `intent=humano_assumiu`
- `next_action=pausar_automacao`
- resposta informando que o atendimento foi assumido por especialista humano
- nenhum card ou evento de calendario necessario

## 5. Agendamento com Google Calendar

```json
{
  "message": "Gostaria de agendar uma reuniao para fecharmos negocio.",
  "session_id": "teste-google-calendar",
  "lead_name": "Mariana Costa",
  "company_name": "DataFlow Consultoria",
  "lead_email": "lead@example.com",
  "annual_revenue": 850000,
  "role": "CEO",
  "need": "Criar agentes autonomos integrados ao CRM e reduzir processos manuais",
  "implementation_timing_days": 45,
  "wants_meeting": false,
  "requested_meeting_datetime": null,
  "human_assumed": false
}
```

Esperado com Google Calendar configurado:

- `intent=lead_qualificado`
- `lead_score=lead_quente`
- `recommended_service=Lion Agent`
- `next_action=calendar_event_created`
- `integrations.calendar=event_created`
- `integrations.event_link` preenchido
- log `calendar_event_created` no Supabase quando configurado

Esperado sem Google Calendar configurado ou em caso de falha:

- `next_action=calendar_simulated_slots_suggested`
- `integrations.calendar=simulated`
- `integrations.suggested_slots` com horarios detalhados
- log `calendar_simulated` no Supabase quando configurado

## 6. Escolha de Opcao de Horario

Primeiro envie um lead quente sem pedir reuniao diretamente, para gerar slots e salvar em memoria:

```json
{
  "message": "Tenho 500 chamados por dia e quero avaliar uma solucao de atendimento.",
  "session_id": "teste-escolha-horario",
  "lead_name": "Ricardo Almeida",
  "company_name": "TecnoVarejo",
  "lead_email": "lead@example.com",
  "annual_revenue": 500000,
  "role": "Diretor",
  "need": "Automatizar atendimento com alto volume de chamados",
  "implementation_timing_days": 60,
  "human_assumed": false
}
```

Esperado:

- `lead_score=lead_quente`
- `integrations.calendar=slots_suggested`
- slots salvos na memoria da sessao

Depois envie na mesma `session_id`:

```json
{
  "message": "Eu prefiro a opcao 3.",
  "session_id": "teste-escolha-horario",
  "wants_meeting": false,
  "human_assumed": false
}
```

Esperado:

- reconhecer confirmacao de horario
- selecionar o terceiro slot salvo
- criar evento real no Google Calendar quando configurado
- `integrations.selected_slot` preenchido
- fallback simulado se Google Calendar falhar

## Observacoes

- Nao use credenciais reais nos payloads de teste.
- Use e-mails ficticios como `lead@example.com`.
- A resposta pode variar no texto, mas os campos estruturados devem seguir os resultados esperados.
