# Testes

Os payloads abaixo podem ser usados em `http://localhost:8000/docs` ou pelo frontend em `http://localhost:5173`.

## Lead Qualificado

```json
{
  "message": "Ola, sou Ricardo da TecnoVarejo. Tenho 500 chamados por dia e minha equipe nao da conta.",
  "session_id": "lead-001",
  "lead_name": "Ricardo",
  "company_name": "TecnoVarejo",
  "annual_revenue": 500000,
  "role": "Diretor",
  "need": "Automatizar atendimento com alto volume de chamados",
  "implementation_timing_days": 60
}
```

Esperado:

- `intent=lead_qualificado`
- `lead_score=lead_quente`
- `recommended_service=Lion Agent`
- `next_action=create_hot_lead_and_suggest_meeting`
- `integrations.supabase=saved` quando o Supabase real estiver configurado
- `integrations.trello=card_created` quando o Trello real estiver configurado
- `integrations.calendar=slots_suggested`

## Lead Desqualificado

```json
{
  "message": "Tenho uma loja pequena e faturo cerca de 60 mil por ano. Quero uma IA para WhatsApp.",
  "session_id": "lead-002",
  "lead_name": "Joao",
  "company_name": "Loja do Joao",
  "annual_revenue": 60000,
  "role": "Dono",
  "need": "Responder WhatsApp",
  "implementation_timing_days": 120
}
```

Esperado:

- `intent=lead_desqualificado`
- `lead_score=baixa_prioridade`
- `next_action=create_low_priority_card`
- `integrations.supabase=saved` quando o Supabase real estiver configurado
- `integrations.trello=card_created` quando o Trello real estiver configurado
- `integrations.calendar=not_required`

## Desconto Acima de 10%

```json
{
  "message": "Gostei do Lion Agent, mas preciso de 20% de desconto para fechar.",
  "session_id": "lead-003",
  "lead_name": "Ricardo",
  "company_name": "TecnoVarejo",
  "annual_revenue": 500000,
  "role": "Diretor",
  "need": "Automacao de atendimento",
  "implementation_timing_days": 30
}
```

Esperado:

- `intent=aprovacao_desconto`
- `human_fallback=true`
- `next_action=human_fallback_required`
- evento salvo em `fallback_events` quando o Supabase real estiver configurado
- `integrations.trello=not_required`

## Atendimento Humano Assumido

```json
{
  "message": "Ola, ainda esta ai?",
  "session_id": "lead-004",
  "lead_name": "Mariana",
  "company_name": "Empresa X",
  "human_assumed": true
}
```

Esperado:

- `intent=humano_assumiu`
- resposta pausando a Lion AI
- nenhum card Trello e nenhuma sugestao de calendario sao necessarios

## Pergunta Sobre Servicos e Valores

```json
{
  "message": "Quais servicos a Lion oferece e quais sao os valores?",
  "session_id": "lead-005",
  "lead_name": "Ana",
  "company_name": "Empresa Y",
  "annual_revenue": 250000,
  "role": "Gerente",
  "need": "Entender opcoes de IA para organizar dados e atendimento",
  "implementation_timing_days": 90
}
```

Esperado:

- resposta baseada no playbook;
- recomendacao de servico conforme a necessidade;
- dados persistidos no Supabase quando configurado.
