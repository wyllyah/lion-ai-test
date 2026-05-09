# Arquitetura

O Lion AI Test foi estruturado como uma aplicacao local com backend em FastAPI, frontend em React + Vite e integracoes externas controladas por variaveis de ambiente.

## Diagrama Geral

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
        +--> RAG / ChromaDB / PDF Playbook
        +--> Ollama / LLM local
        +--> Supabase
        +--> Trello
        +--> Calendario simulado
```

## Fluxo da Requisicao

1. O usuario envia uma mensagem pelo frontend.
2. O frontend chama `POST http://localhost:8000/chat`.
3. O FastAPI valida o payload com Pydantic.
4. O orquestrador atualiza a memoria da sessao.
5. A mensagem e salva no Supabase quando configurado.
6. O RAG busca trechos relevantes no playbook vetorizado.
7. Os guardrails aplicam regras comerciais e de seguranca.
8. O orquestrador classifica o lead, recomenda servico e define `next_action`.
9. Quando necessario, cards sao criados no Trello.
10. Para lead quente, o calendario simulado sugere horarios.
11. O LLM local via Ollama gera a resposta usando o contexto.
12. A resposta, logs e eventos sao persistidos no Supabase.

## Modulos do Backend

- `main.py`: ponto de entrada FastAPI e rotas HTTP.
- `schemas.py`: contratos de entrada e saida da API.
- `config.py`: carregamento de variaveis de ambiente.
- `llm_service.py`: integracao com Ollama.
- `rag_service.py`: leitura do PDF, chunking, embeddings e busca vetorial.
- `orchestrator.py`: centro de decisao comercial.
- `guardrails.py`: regras de seguranca, escopo e fallback.
- `memory_service.py`: memoria simples em dicionario por `session_id`.
- `supabase_service.py`: persistencia de leads, mensagens, logs e fallback.
- `trello_service.py`: criacao de cards no Trello.
- `calendar_service.py`: horarios simulados para reuniao.

## Frontend

O frontend em React + Vite simula um canal de atendimento comercial. Ele permite preencher dados do lead, enviar mensagens, acompanhar respostas da Lion AI e visualizar o status do orquestrador.
