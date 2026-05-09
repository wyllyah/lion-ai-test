# Decisoes Tecnicas

## Python + FastAPI

Python foi escolhido pela maturidade do ecossistema de IA, RAG, embeddings e integracoes. FastAPI foi usado por oferecer simplicidade, tipagem com Pydantic, documentacao automatica via `/docs` e boa ergonomia para APIs locais.

## Ollama Local

Ollama permite executar modelos localmente, reduzindo dependencia de APIs externas para a geracao de respostas. Essa escolha reforca a proposta de IA proprietaria local e facilita demonstracoes em ambiente controlado.

## RAG com PDF Vetorizado

O playbook comercial foi usado como fonte principal de conhecimento. O PDF e carregado, dividido em chunks, convertido em embeddings locais e salvo no ChromaDB. Isso permite que a Lion AI responda com base em conhecimento especifico da empresa.

## ChromaDB e Sentence Transformers

ChromaDB foi escolhido por ser simples para persistencia vetorial local. `sentence-transformers` foi usado para gerar embeddings locais, mantendo coerencia com a proposta de execucao local.

## Supabase

Supabase foi escolhido como camada de persistencia para leads, mensagens, logs e eventos de fallback. Ele permite demonstrar rastreabilidade operacional sem criar uma infraestrutura complexa.

## Trello como CRM

Trello foi usado como CRM visual e simples para o teste tecnico. A criacao automatica de cards em `Leads Quentes` e `Baixa Prioridade` demonstra como o orquestrador pode acionar ferramentas comerciais externas.

## Calendario Simulado

O calendario foi mantido simulado para evitar complexidade de OAuth e integracao real com Google Calendar nesta etapa. A simulacao e suficiente para demonstrar a decisao de sugerir reuniao em leads quentes.

## React + Vite

React + Vite foi escolhido para criar rapidamente um frontend local, responsivo e facil de demonstrar. A interface simula um canal de atendimento comercial e exibe os metadados do orquestrador em tempo real.

## Guardrails e Fallback Humano

As regras de governanca foram implementadas em codigo para manter previsibilidade em decisoes sensiveis, como desconto acima de 10%, perguntas fora de escopo, baixa confianca do RAG e atendimento humano assumido.
