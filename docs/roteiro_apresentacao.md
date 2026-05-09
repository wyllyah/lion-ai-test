# Roteiro de Apresentacao

Roteiro sugerido para uma apresentacao de 5 a 8 minutos.

## 1. Contexto do Desafio

Apresentar o objetivo: criar uma IA proprietaria local para atendimento comercial, qualificacao de leads e automacao de CRM baseada no playbook da Lion Solutions.

## 2. Arquitetura Criada

Mostrar a divisao entre frontend, FastAPI, orquestrador, RAG, Ollama, Supabase, Trello, calendario simulado e guardrails.

## 3. Demonstracao do Chat

Abrir `http://localhost:5173`, preencher dados do lead e enviar uma mensagem.

## 4. Demonstracao do RAG

Explicar que o PDF `playbook_lion.pdf` foi processado em chunks, vetorizado com embeddings locais e salvo no ChromaDB.

## 5. Demonstracao de Lead Quente

Enviar um lead com faturamento acima de R$ 100 mil e dor clara de atendimento. Mostrar:

- `lead_score=lead_quente`
- servico recomendado
- sugestao de reuniao
- card criado no Trello
- registro salvo no Supabase

## 6. Demonstracao de Baixa Prioridade

Enviar um lead com faturamento abaixo de R$ 100 mil. Mostrar:

- `lead_score=baixa_prioridade`
- recomendacao cautelosa
- card criado na lista de baixa prioridade
- ausencia de insistencia em agendamento

## 7. Demonstracao de Desconto Acima de 10%

Enviar uma solicitacao de 20% de desconto. Mostrar:

- guardrail de desconto
- `human_fallback=true`
- necessidade de aprovacao humana

## 8. Demonstracao de Fallback Humano

Marcar `Atendimento humano assumiu` no frontend e enviar mensagem. Mostrar que a Lion AI pausa a conversa.

## 9. Supabase e Trello

Abrir Supabase e Trello para mostrar os registros reais:

- leads;
- messages;
- logs;
- fallback_events;
- cards em Leads Quentes e Baixa Prioridade.

## 10. Conclusao

Reforcar que o projeto entrega uma base local e extensivel para IA comercial com governanca, RAG, CRM e persistencia.
