# Lion AI Test

IA proprietaria local em Python para atendimento comercial, qualificacao de leads e automacao de CRM baseada em RAG.

Este projeto foi desenvolvido para um teste tecnico de IA proprietaria local. A solucao simula um canal de atendimento comercial da Lion AI, consulta um playbook em PDF, qualifica leads, aplica regras de governanca comercial, salva dados no Supabase e cria cards no Trello.

## Funcionalidades

- Chat local para simular o atendimento comercial da Lion AI.
- RAG com PDF vetorizado a partir do playbook comercial.
- Orquestrador de decisao para classificar leads e definir proximas acoes.
- Qualificacao BANT com campos de budget, authority, need e timing.
- Supabase para salvar leads, mensagens, logs e eventos de fallback humano.
- Trello como CRM para criar cards em `Leads Quentes` e `Baixa Prioridade`.
- Calendario simulado para sugerir horarios de reuniao.
- Guardrails comerciais, incluindo limite de desconto e controle de escopo.
- Fallback humano quando ha baixa confianca, desconto acima de 10% ou atendimento assumido por especialista.

## Stack

- Python
- FastAPI
- Ollama
- ChromaDB
- LangChain Community, LangChain Text Splitters e PyPDF
- sentence-transformers
- Supabase
- Trello API via requests
- React + Vite

## Estrutura de Pastas

```text
lion-ai-test/
  backend/
    app/
      main.py
      config.py
      schemas.py
      llm_service.py
      rag_service.py
      orchestrator.py
      guardrails.py
      memory_service.py
      supabase_service.py
      trello_service.py
      calendar_service.py
    data/
      playbook_lion.pdf
      .env
    scripts/
      ingest_pdf.py
    vectorstore/
    requirements.txt
    README.md
  frontend/
    package.json
    index.html
    src/
      main.jsx
      App.jsx
      api.js
      styles.css
  docs/
    arquitetura.md
    governanca.md
    roteiro_apresentacao.md
    testes.md
    decisoes_tecnicas.md
  LICENSE.md
  README.md
```

## Variaveis de Ambiente

As variaveis podem ser mantidas em `backend/.env` ou `backend/data/.env`.

Nao exponha chaves reais em repositorios publicos, prints ou documentacao.

```env
APP_NAME=Lion AI
APP_ENV=development

OLLAMA_MODEL=llama3.1

SUPABASE_URL=https://seu-projeto.supabase.co
SUPABASE_KEY=sua-chave

TRELLO_API_KEY=sua-chave
TRELLO_TOKEN=seu-token
TRELLO_BOARD_ID=id-do-board
TRELLO_LIST_HOT_LEADS_ID=id-lista-leads-quentes
TRELLO_LIST_LOW_PRIORITY_ID=id-lista-baixa-prioridade

PDF_PATH=./data/playbook_lion.pdf
VECTORSTORE_PATH=./vectorstore
```

Se Supabase ou Trello nao estiverem configurados, o backend continua respondendo em modo simulado para essas integracoes.

## Configuracao do Supabase

Crie um projeto no Supabase e configure as tabelas abaixo. Use a `SUPABASE_URL` e uma chave adequada no arquivo `.env`, sem versionar ou compartilhar credenciais reais.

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

Quando configurado corretamente, a resposta do `/chat` retorna `integrations.supabase` como `saved`. Se ocorrer erro ou faltar configuracao, retorna `simulated` sem quebrar a API.

## Configuracao do Trello

Crie um board no Trello com duas listas:

- `Leads Quentes`
- `Baixa Prioridade`

Depois preencha no `.env`:

```env
TRELLO_API_KEY=sua-chave
TRELLO_TOKEN=seu-token
TRELLO_BOARD_ID=id-do-board
TRELLO_LIST_HOT_LEADS_ID=id-lista-leads-quentes
TRELLO_LIST_LOW_PRIORITY_ID=id-lista-baixa-prioridade
```

Quando configurado corretamente, leads quentes criam cards na lista `Leads Quentes` e leads de baixa prioridade criam cards em `Baixa Prioridade`. A resposta do `/chat` retorna `integrations.trello` como `card_created`. Em caso de erro ou configuracao ausente, retorna `simulated`.

## Como Rodar o Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Instale o Ollama e baixe o modelo:

```powershell
ollama pull llama3.1
ollama run llama3.1
```

Execute a API:

```powershell
uvicorn app.main:app --reload
```

Endpoints principais:

- `GET http://localhost:8000/`
- `GET http://localhost:8000/health`
- `POST http://localhost:8000/chat`
- `http://localhost:8000/docs`

## Como Processar o PDF

Coloque o playbook em:

```text
backend/data/playbook_lion.pdf
```

Gere ou atualize a base vetorial:

```powershell
cd backend
python scripts/ingest_pdf.py
```

Os vetores sao salvos em `backend/vectorstore`.

## Como Rodar o Frontend

```powershell
cd frontend
npm install
npm run dev
```

Acesse:

```text
http://localhost:5173
```

O frontend chama:

```text
POST http://localhost:8000/chat
```

## Exemplos de Teste

### Lead Qualificado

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

Resultado esperado: `lead_score=lead_quente`, `recommended_service=Lion Agent`, Trello em `Leads Quentes` e sugestao de reuniao.

Integracoes esperadas quando configuradas: `supabase=saved`, `trello=card_created`, `calendar=slots_suggested`.

### Lead Desqualificado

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

Resultado esperado: `lead_score=baixa_prioridade` e card no Trello em `Baixa Prioridade`.

Integracoes esperadas quando configuradas: `supabase=saved`, `trello=card_created`, `calendar=not_required`.

### Desconto Acima de 10%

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

Resultado esperado: `human_fallback=true` e `next_action=human_fallback_required`.

Integracoes esperadas quando configuradas: `supabase=saved`, `trello=not_required`, `calendar=not_required`.

### Atendimento Humano Assumido

```json
{
  "message": "Ola, ainda esta ai?",
  "session_id": "lead-004",
  "lead_name": "Mariana",
  "company_name": "Empresa X",
  "human_assumed": true
}
```

Resultado esperado: a Lion AI pausa a conversa.

## Documentacao Complementar

- [Arquitetura](docs/arquitetura.md)
- [Governanca](docs/governanca.md)
- [Roteiro de apresentacao](docs/roteiro_apresentacao.md)
- [Testes](docs/testes.md)
- [Decisoes tecnicas](docs/decisoes_tecnicas.md)

## Licença e uso autorizado

Este projeto possui licenca proprietaria. O uso, copia, modificacao, redistribuicao, publicacao ou uso comercial sem autorizacao previa e expressa do autor e proibido.

O material e disponibilizado exclusivamente para avaliacao tecnica no contexto do teste para o qual foi apresentado. Consulte [LICENSE.md](LICENSE.md).
