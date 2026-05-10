# Arquitetura

O Lion AI Test e uma aplicacao local com backend FastAPI, frontend React + Vite, IA local via Ollama, RAG com PDF vetorizado e integracoes reais com Supabase, Trello e Google Calendar.

## Visao Geral

```text
Frontend React/Vite
        |
        v
FastAPI /chat
        |
        v
Orquestrador
        |
        +--> Guardrails
        +--> Memoria por session_id
        +--> RAG / ChromaDB / PDF
        +--> Ollama
        +--> Supabase
        +--> Trello
        +--> Google Calendar
              +--> fallback simulado de horarios
```

## Fluxo

1. O usuario envia uma mensagem pelo frontend.
2. O frontend monta o payload e detecta sinais de reuniao para enviar `wants_meeting=true` quando aplicavel.
3. O FastAPI valida a entrada com Pydantic.
4. O orquestrador atualiza a memoria da sessao.
5. A mensagem e salva no Supabase quando configurado.
6. O RAG busca contexto no playbook vetorizado.
7. Os guardrails verificam escopo, desconto, fallback humano e atendimento humano assumido.
8. O orquestrador classifica o lead e recomenda um servico.
9. Leads quentes criam card no Trello e recebem sugestao de horarios.
10. Se o lead quente solicita ou confirma reuniao, o Google Calendar cria um evento real.
11. Se o Google Calendar falhar, o calendario simulado retorna horarios detalhados.
12. A resposta e os logs sao persistidos no Supabase.

## Modulos

- `main.py`: rotas FastAPI.
- `schemas.py`: contratos `ChatRequest` e `ChatResponse`.
- `config.py`: variaveis de ambiente.
- `llm_service.py`: integracao com Ollama.
- `rag_service.py`: busca no playbook vetorizado.
- `orchestrator.py`: decisao comercial, integracoes e proximas acoes.
- `guardrails.py`: escopo, desconto e fallback humano.
- `memory_service.py`: memoria por sessao, incluindo slots sugeridos.
- `supabase_service.py`: persistencia de leads, mensagens, logs e fallback.
- `trello_service.py`: criacao de cards.
- `calendar_service.py`: Google Calendar real com fallback simulado.

## Integracoes

Supabase e Trello possuem fallback simulado quando nao configurados ou quando retornam erro. Google Calendar tambem possui fallback: caso OAuth, credenciais, token ou API falhem, o sistema sugere horarios simulados sem interromper o `/chat`.
