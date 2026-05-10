# Decisoes Tecnicas

## Python + FastAPI

Python foi escolhido pela maturidade do ecossistema de IA, RAG e integracoes. FastAPI oferece tipagem, documentacao automatica em `/docs` e boa ergonomia para APIs locais.

## Ollama Local

Ollama permite executar o modelo localmente, reduzindo dependencia de APIs externas para geracao de respostas e mantendo a proposta de IA proprietaria local.

## RAG com PDF Vetorizado

O playbook comercial e usado como fonte de conhecimento. O PDF e processado em chunks, convertido em embeddings e salvo no ChromaDB para recuperacao de contexto.

## Supabase

Supabase foi usado para persistir leads, mensagens, logs e eventos de fallback. Isso fornece rastreabilidade para a avaliacao tecnica.

## Trello

Trello foi usado como CRM visual. Leads quentes e leads de baixa prioridade sao enviados para listas diferentes, demonstrando automacao comercial simples.

## Google Calendar

Google Calendar foi integrado via OAuth local/desktop. Quando um lead qualificado solicita ou confirma reuniao, o backend cria um evento real.

A simulacao foi mantida como fallback porque OAuth, credenciais, token ou API externa podem falhar. O endpoint `/chat` continua respondendo e retorna horarios sugeridos.

## Memoria

A memoria em dicionario por `session_id` guarda dados do lead, historico recente e slots sugeridos. Isso permite que uma resposta como "prefiro a opcao 3" seja convertida no horario correspondente.

## Guardrails

As regras de desconto, escopo, fallback humano e atendimento humano assumido foram implementadas no backend para manter controle sobre decisoes sensiveis.

## React + Vite

React + Vite foi escolhido para uma interface local simples, rapida e demonstravel. O frontend mostra metadados do orquestrador e status das integracoes.
