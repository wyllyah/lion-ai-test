# Governanca

O projeto implementa guardrails simples e objetivos para controlar a atuacao da Lion AI no contexto comercial da Lion Solutions.

## Guardrails Implementados

### Limite de Desconto

A Lion AI nao deve prometer descontos acima de 10%. Quando o lead solicita desconto maior que 10%, o orquestrador aciona fallback humano e direciona a decisao para aprovacao do Diretor Comercial.

### Escopo da Lion Solutions

Perguntas fora do escopo de IA, automacao, dados, atendimento, agentes, APIs, CRM, ROI ou solucoes da Lion sao respondidas com educacao e limite claro de atuacao.

### Baixa Confianca ou Contexto Insuficiente

Quando o RAG nao encontra contexto suficiente no playbook, a resposta e cautelosa e `human_fallback` e marcado como `true`.

### Atendimento Humano Assumido

Quando `human_assumed=true`, a IA pausa a conversa e responde apenas que o atendimento foi assumido por um especialista humano.

## Logs no Supabase

O orquestrador salva eventos na tabela `logs`, incluindo:

- `intent`
- `lead_score`
- `recommended_service`
- `human_fallback`
- `next_action`

As mensagens sao salvas em `messages`, os dados comerciais em `leads` e os eventos de fallback em `fallback_events`.

## Consideracoes para Producao

Em producao, seriam adicionadas politicas mais robustas, como:

- autenticacao e autorizacao de usuarios;
- mascaramento de dados sensiveis;
- auditoria detalhada por usuario;
- politicas de retencao de dados;
- controle de acesso por ambiente;
- validacao mais forte de prompts e respostas;
- monitoramento de custo e latencia;
- protecao contra prompt injection;
- trilhas de auditoria para decisoes comerciais.
