# Lion AI - Backend

Backend local da Lion AI usando Python, FastAPI, Ollama, RAG com PDF vetorizado, orquestrador comercial, Supabase, Trello e calendario simulado.

O endpoint `/chat` consulta o playbook comercial da Lion, aplica regras comerciais, salva eventos no Supabase quando configurado, cria cards no Trello quando configurado e sugere horarios simulados para leads quentes. Se Supabase ou Trello nao estiverem configurados, a API continua funcionando em modo simulado.

## Requisitos

- Python 3.10+
- Ollama instalado e em execucao
- PDF do playbook em `backend/data/playbook_lion.pdf`

## Configuracao local

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
Copy-Item .env.example .env
```

## Ollama

Instale pelo site oficial:

- https://ollama.com/download

Baixe e teste o modelo:

```powershell
ollama pull llama3.1
ollama run llama3.1
```

## Playbook PDF e RAG

O PDF deve ficar em:

```text
backend/data/playbook_lion.pdf
```

Gere a base vetorial:

```powershell
python scripts/ingest_pdf.py
```

Os vetores sao salvos em:

```text
backend/vectorstore
```

## Supabase

Para usar persistencia real:

1. Crie um projeto no Supabase.
2. Crie as tabelas `leads`, `messages`, `logs` e `fallback_events`.
3. Preencha no `.env`.

O backend carrega variaveis de `backend/.env` e tambem de `backend/data/.env`, caso voce esteja mantendo as credenciais junto da pasta `data`.

```env
SUPABASE_URL=https://seu-projeto.supabase.co
SUPABASE_KEY=sua-chave
```

SQL sugerido:

```sql
create table if not exists leads (
  id uuid primary key default gen_random_uuid(),
  session_id text,
  lead_name text,
  company_name text,
  annual_revenue numeric,
  role text,
  need text,
  implementation_timing_days int,
  lead_score text,
  recommended_service text,
  status text,
  created_at timestamp default now()
);

create table if not exists messages (
  id uuid primary key default gen_random_uuid(),
  session_id text,
  sender text,
  message text,
  intent text,
  created_at timestamp default now()
);

create table if not exists logs (
  id uuid primary key default gen_random_uuid(),
  session_id text,
  event_type text,
  details jsonb,
  created_at timestamp default now()
);

create table if not exists fallback_events (
  id uuid primary key default gen_random_uuid(),
  session_id text,
  reason text,
  message text,
  status text,
  created_at timestamp default now()
);
```

Se as variaveis estiverem ausentes ou as tabelas nao existirem, o backend imprime um aviso e retorna `integrations.supabase` como `simulated`.

Quando o Supabase real estiver configurado corretamente, o retorno do `/chat` inclui:

```json
{
  "integrations": {
    "supabase": "saved"
  }
}
```

Se houver erro de conexao, credencial, permissao ou tabela ausente, a API continua funcionando e retorna:

```json
{
  "integrations": {
    "supabase": "simulated"
  }
}
```

## Trello CRM

Para usar Trello real:

1. Crie um board no Trello.
2. Crie as listas `Leads Quentes` e `Baixa Prioridade`.
3. Copie o ID do board e o ID de cada lista.
4. Preencha no `.env`:

```env
TRELLO_API_KEY=sua-chave
TRELLO_TOKEN=seu-token
TRELLO_BOARD_ID=id-do-board
TRELLO_LIST_HOT_LEADS_ID=id-lista-leads-quentes
TRELLO_LIST_LOW_PRIORITY_ID=id-lista-baixa-prioridade
```

O arquivo `.env` precisa usar exatamente o formato `CHAVE=valor`, sem aspas quebradas, dois pontos ou espacos antes da chave.

Leads com `lead_score=lead_quente` geram card na lista de leads quentes e retornam:

```json
{
  "integrations": {
    "trello": "card_created"
  }
}
```

Leads com `lead_score=baixa_prioridade` geram card na lista de baixa prioridade. Sem configuracao, lista ausente ou erro da API, o retorno usa `integrations.trello` como `simulated` e o endpoint `/chat` continua funcionando.

O card criado no Trello inclui:

```text
Nome do lead:
Empresa:
Faturamento anual:
Cargo:
Necessidade:
Prazo de implementação:
Serviço recomendado:
Status da qualificação:
Próxima ação:
Mensagem recebida:
```

## Calendario Simulado

Nao ha Google Calendar real nesta etapa. Para leads quentes, o backend gera 3 horarios simulados e retorna `integrations.calendar` como `slots_suggested`.

## Rodando a API

```powershell
uvicorn app.main:app --reload
```

Abra:

```text
http://localhost:8000/docs
```

## Rodando o Frontend

Em outro terminal, a partir da raiz do projeto:

```powershell
cd frontend
npm install
npm run dev
```

O frontend ficara disponivel em:

```text
http://localhost:5173
```

A tela local permite preencher os dados do lead, enviar mensagens para `POST http://localhost:8000/chat`, acompanhar a resposta da Lion AI e visualizar `intent`, `human_fallback`, `lead_score`, `recommended_service`, `next_action` e `integrations`.

Se aparecer a mensagem de falha de conexao, confirme se o backend esta rodando em `http://localhost:8000`.

## Testes pelo /docs

### Lead qualificado

```json
{
  "message": "Olá, sou Ricardo da TecnoVarejo. Tenho 500 chamados por dia e minha equipe não dá conta.",
  "session_id": "lead-001",
  "lead_name": "Ricardo",
  "company_name": "TecnoVarejo",
  "annual_revenue": 500000,
  "role": "Diretor",
  "need": "Automatizar atendimento com alto volume de chamados",
  "implementation_timing_days": 60
}
```

Esperado: `lead_score=lead_quente`, `recommended_service=Lion Agent`, `next_action=create_hot_lead_and_suggest_meeting`.

### Lead desqualificado

```json
{
  "message": "Tenho uma loja pequena e faturo cerca de 60 mil por ano. Quero uma IA para WhatsApp.",
  "session_id": "lead-002",
  "lead_name": "João",
  "company_name": "Loja do João",
  "annual_revenue": 60000,
  "role": "Dono",
  "need": "Responder WhatsApp",
  "implementation_timing_days": 120
}
```

Esperado: `lead_score=baixa_prioridade`, `intent=lead_desqualificado`, `next_action=create_low_priority_card`.

### Desconto acima de 10%

```json
{
  "message": "Gostei do Lion Agent, mas preciso de 20% de desconto para fechar.",
  "session_id": "lead-003",
  "lead_name": "Ricardo",
  "company_name": "TecnoVarejo",
  "annual_revenue": 500000,
  "role": "Diretor",
  "need": "Automação de atendimento",
  "implementation_timing_days": 30
}
```

Esperado: `human_fallback=true`, `intent=aprovacao_desconto`, `next_action=human_fallback_required`.

### Fallback humano

```json
{
  "message": "Olá, ainda está aí?",
  "session_id": "lead-004",
  "lead_name": "Mariana",
  "company_name": "Empresa X",
  "human_assumed": true
}
```

Esperado: a Lion AI pausa a conversa e responde que o atendimento foi assumido por um especialista humano.

## Formato da resposta

```json
{
  "response": "Resposta da Lion AI baseada no playbook.",
  "intent": "lead_qualificado",
  "status": "success",
  "human_fallback": false,
  "lead_score": "lead_quente",
  "recommended_service": "Lion Agent",
  "next_action": "create_hot_lead_and_suggest_meeting",
  "integrations": {
    "supabase": "saved",
    "trello": "card_created",
    "calendar": "slots_suggested"
  }
}
```

Em modo local sem credenciais, `supabase` e `trello` aparecem como `simulated`.
