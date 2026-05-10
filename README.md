# Lion AI Test

IA proprietaria local para atendimento comercial, qualificacao de leads e automacao de CRM com RAG, Supabase, Trello e Google Calendar.

O projeto simula um canal comercial da Lion AI. O backend consulta um playbook em PDF vetorizado, classifica leads, recomenda servicos, aplica guardrails comerciais, salva dados no Supabase, cria cards no Trello e agenda reunioes reais no Google Calendar quando um lead qualificado solicita reuniao.

## Funcionalidades

- Chat comercial local com frontend React + Vite.
- Backend Python + FastAPI.
- IA local com Ollama.
- RAG com PDF vetorizado em ChromaDB.
- Orquestrador de decisao para lead score, servico recomendado e proxima acao.
- Memoria por `session_id`.
- Supabase real para leads, mensagens, logs e fallback humano.
- Trello real como CRM visual.
- Google Calendar real para criacao de eventos quando `lead_score=lead_quente` e ha intencao de reuniao.
- Fallback simulado de calendario quando Google Calendar esta desativado ou falha.
- Guardrails para escopo, desconto acima de 10% e atendimento humano assumido.

## Stack

- Python, FastAPI e Pydantic
- Ollama
- ChromaDB, LangChain, PyPDF e sentence-transformers
- Supabase
- Trello API
- Google Calendar API com OAuth local/desktop
- React + Vite

## Estrutura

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
    credentials/        # ignorado pelo Git
    data/
      playbook_lion.pdf
    scripts/
      ingest_pdf.py
    requirements.txt
  frontend/
    src/
      App.jsx
      api.js
      styles.css
  docs/
  LICENSE.md
```

## Variaveis de Ambiente

Crie `backend/.env` a partir de `backend/.env.example`. Tambem ha suporte a `backend/data/.env`.

Nao versionar chaves, tokens, credenciais OAuth ou arquivos de token.

```env
APP_NAME=Lion AI
APP_ENV=development

OLLAMA_MODEL=llama3.1
OLLAMA_BASE_URL=http://localhost:11434

SUPABASE_URL=
SUPABASE_KEY=

TRELLO_API_KEY=
TRELLO_TOKEN=
TRELLO_BOARD_ID=
TRELLO_LIST_HOT_LEADS_ID=
TRELLO_LIST_LOW_PRIORITY_ID=

PDF_PATH=./data/playbook_lion.pdf
VECTORSTORE_PATH=./vectorstore

GOOGLE_CALENDAR_ENABLED=false
GOOGLE_CALENDAR_ID=primary
GOOGLE_CLIENT_SECRET_FILE=credentials/google_calendar_credentials.json
GOOGLE_TOKEN_FILE=credentials/google_calendar_token.json
DEFAULT_MEETING_DURATION_MINUTES=30
```

## Google Calendar

Quando um lead qualificado solicita ou confirma uma reuniao, o orquestrador chama o Google Calendar e cria um evento real. O evento inclui lead, empresa, necessidade, origem Lion AI e duracao padrao configurada.

Se o Google Calendar estiver desativado, sem credenciais, com token invalido ou com falha de API, o endpoint continua funcionando e retorna sugestoes simuladas de horario.

Para configurar:

1. Crie um projeto no Google Cloud.
2. Ative a Google Calendar API.
3. Configure a tela de consentimento OAuth.
4. Crie uma credencial OAuth do tipo "App para computador".
5. Baixe o JSON e renomeie para `google_calendar_credentials.json`.
6. Coloque em `backend/credentials/google_calendar_credentials.json`.
7. Configure `GOOGLE_CALENDAR_ENABLED=true` no `.env`.
8. Rode o backend localmente.
9. No primeiro agendamento, o navegador abre para autorizacao.
10. O token fica salvo localmente em `backend/credentials/google_calendar_token.json`.

Arquivos em `backend/credentials/`, credenciais e tokens nao devem ser versionados.

## Como Rodar

Backend:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Ollama:

```powershell
ollama pull llama3.1
ollama run llama3.1
```

RAG:

```powershell
cd backend
python scripts/ingest_pdf.py
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

Acesse `http://localhost:5173` ou teste a API em `http://localhost:8000/docs`.

## Testes Principais

Os payloads completos estao em [docs/testes.md](docs/testes.md).

- Lead quente: cria card Trello, salva no Supabase e sugere reuniao.
- Baixa prioridade: cria card na lista de baixa prioridade e nao agenda automaticamente.
- Desconto acima de 10%: aciona fallback humano.
- Humano assumiu: pausa a IA.
- Agendamento: cria evento real no Google Calendar quando configurado.
- Escolha de horario: usa os slots sugeridos salvos na memoria da sessao.

## Licenca

Este projeto possui licenca proprietaria. O uso, copia, modificacao, redistribuicao, publicacao ou uso comercial sem autorizacao previa e expressa do autor e proibido.

Consulte [LICENSE.md](LICENSE.md).
