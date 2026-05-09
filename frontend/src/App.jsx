import React, { useState } from "react";
import { sendMessage } from "./api.js";

const initialLead = {
  lead_name: "",
  company_name: "",
  annual_revenue: "",
  role: "",
  need: "",
  implementation_timing_days: "",
  human_assumed: false,
};

const emptyStatus = {
  intent: "-",
  status: "-",
  human_fallback: false,
  lead_score: "-",
  recommended_service: "-",
  next_action: "-",
  integrations: null,
};

function Field({ label, children }) {
  return (
    <label className="field">
      <span>{label}</span>
      {children}
    </label>
  );
}

function StatusRow({ label, value }) {
  return (
    <div className="status-row">
      <span>{label}</span>
      <strong>{value || "-"}</strong>
    </div>
  );
}

function formatIntegrations(integrations) {
  if (!integrations) {
    return "-";
  }

  return Object.entries(integrations)
    .map(([key, value]) => `${key}: ${value}`)
    .join(" | ");
}

function getLeadScoreClass(leadScore) {
  if (leadScore === "lead_quente") {
    return "hot";
  }
  if (leadScore === "baixa_prioridade") {
    return "low";
  }
  return "neutral";
}

function getBadgeClass(value) {
  if (value === "lead_quente" || value === "saved" || value === "card_created") {
    return "success";
  }
  if (value === "baixa_prioridade" || value === "simulated") {
    return "attention";
  }
  if (value === "fallback_humano" || value === "human_fallback_required" || value === true) {
    return "danger";
  }
  if (value === "slots_suggested") {
    return "info";
  }
  return "muted";
}

function Badge({ label, value }) {
  const displayValue =
    typeof value === "boolean" ? (value ? "true" : "false") : value || "-";

  return (
    <div className={`badge ${getBadgeClass(value)}`}>
      <span>{label}</span>
      <strong>{displayValue}</strong>
    </div>
  );
}

function getSessionId() {
  const stored = window.localStorage.getItem("lion-ai-session-id");
  if (stored) {
    return stored;
  }

  const created = `frontend-${Date.now()}`;
  window.localStorage.setItem("lion-ai-session-id", created);
  return created;
}

function parseBrazilianNumber(value) {
  if (!value) {
    return null;
  }

  const normalized = String(value)
    .replace(/\s/g, "")
    .replace(/\./g, "")
    .replace(",", ".");
  const parsed = Number(normalized);

  return Number.isFinite(parsed) ? parsed : null;
}

function formatBrazilianCurrencyInput(value) {
  const digits = String(value).replace(/\D/g, "");
  if (!digits) {
    return "";
  }

  const cents = Number(digits) / 100;
  return cents.toLocaleString("pt-BR", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

export default function App() {
  const [lead, setLead] = useState(initialLead);
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [status, setStatus] = useState(emptyStatus);
  const [error, setError] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [sessionId, setSessionId] = useState(() => getSessionId());

  function updateLead(field, value) {
    setLead((current) => ({
      ...current,
      [field]: value,
    }));
  }

  function buildPayload(text) {
    return {
      message: text,
      session_id: sessionId,
      lead_name: lead.lead_name || null,
      company_name: lead.company_name || null,
      annual_revenue: parseBrazilianNumber(lead.annual_revenue),
      role: lead.role || null,
      need: lead.need || null,
      implementation_timing_days: lead.implementation_timing_days
        ? Number(lead.implementation_timing_days)
        : null,
      human_assumed: lead.human_assumed,
    };
  }

  async function handleSubmit(event) {
    event.preventDefault();
    const trimmedMessage = message.trim();
    if (!trimmedMessage || isSending) {
      return;
    }

    setError("");
    setIsSending(true);
    setMessage("");
    setMessages((current) => [
      ...current,
      { role: "user", content: trimmedMessage },
    ]);

    try {
      const data = await sendMessage(buildPayload(trimmedMessage));
      setStatus({
        intent: data.intent,
        status: data.status,
        human_fallback: data.human_fallback,
        lead_score: data.lead_score,
        recommended_service: data.recommended_service,
        next_action: data.next_action,
        integrations: data.integrations,
      });
      setMessages((current) => [
        ...current,
        { role: "assistant", content: data.response },
      ]);
    } catch (requestError) {
      const friendlyError =
        "Não foi possível conectar ao backend. Verifique se o FastAPI está rodando em http://localhost:8000.";
      setError(friendlyError);
      setMessages((current) => [
        ...current,
        { role: "system", content: friendlyError },
      ]);
    } finally {
      setIsSending(false);
    }
  }

  function clearConversation() {
    setMessages([]);
    setStatus(emptyStatus);
    setError("");
    const newSessionId = `frontend-${Date.now()}`;
    window.localStorage.setItem("lion-ai-session-id", newSessionId);
    setSessionId(newSessionId);
  }

  return (
    <main className="app-shell">
      <section className="header-band">
        <div>
          <p className="eyebrow">Lion AI</p>
          <h1>Atendimento Comercial Inteligente</h1>
          <p className="subtitle">
            IA proprietária local com RAG, CRM, Supabase e governança
          </p>
        </div>

        <div className="header-actions">
          <span className="product-badge">IA local + RAG + CRM</span>
          <span className="session-pill">Sessão {sessionId}</span>
        </div>
      </section>

      <section className="workspace">
        <aside className="side-stack">
          <section className="lead-panel" aria-label="Dados do lead">
            <div className="panel-title">
              <h2>Dados do Lead</h2>
              <span>Qualificação BANT</span>
            </div>

            <div className="lead-grid">
              <Field label="Nome do lead">
                <input
                  value={lead.lead_name}
                  onChange={(event) => updateLead("lead_name", event.target.value)}
                  placeholder="Ricardo"
                />
              </Field>

              <Field label="Empresa">
                <input
                  value={lead.company_name}
                  onChange={(event) =>
                    updateLead("company_name", event.target.value)
                  }
                  placeholder="TecnoVarejo"
                />
              </Field>

              <Field label="Faturamento anual">
                <input
                  type="text"
                  inputMode="decimal"
                  value={lead.annual_revenue}
                  onChange={(event) =>
                    updateLead(
                      "annual_revenue",
                      formatBrazilianCurrencyInput(event.target.value)
                    )
                  }
                  placeholder="50.000,00"
                />
              </Field>

              <Field label="Cargo">
                <input
                  value={lead.role}
                  onChange={(event) => updateLead("role", event.target.value)}
                  placeholder="Diretor"
                />
              </Field>

              <Field label="Necessidade">
                <textarea
                  value={lead.need}
                  onChange={(event) => updateLead("need", event.target.value)}
                  placeholder="Automatizar atendimento com alto volume de chamados"
                  rows="4"
                />
              </Field>

              <Field label="Prazo de implementação em dias">
                <input
                  type="number"
                  min="0"
                  value={lead.implementation_timing_days}
                  onChange={(event) =>
                    updateLead("implementation_timing_days", event.target.value)
                  }
                  placeholder="60"
                />
              </Field>
            </div>

            <label className="checkbox-row">
              <input
                type="checkbox"
                checked={lead.human_assumed}
                onChange={(event) =>
                  updateLead("human_assumed", event.target.checked)
                }
              />
              <span>Atendimento humano assumiu</span>
            </label>

            {lead.human_assumed && (
              <div className="notice neutral">
                Atendimento humano assumido. A Lion AI está pausada.
              </div>
            )}
          </section>

          <section className="status-panel" aria-label="Status do atendimento">
            <div className="panel-title">
              <h2>Status da IA</h2>
              <span>Decisão do orquestrador</span>
            </div>

            <div className={`score-card ${getLeadScoreClass(status.lead_score)}`}>
              <span>Classificação atual</span>
              <strong>{status.lead_score || "-"}</strong>
            </div>

            {lead.human_assumed && (
              <div className="notice neutral status-notice">
                Atendimento humano assumido. A Lion AI está pausada.
              </div>
            )}

            <div className="badge-grid">
              <Badge label="Intent" value={status.intent} />
              <Badge label="Status" value={status.status} />
              <Badge label="Fallback" value={status.human_fallback} />
              <Badge label="Supabase" value={status.integrations?.supabase} />
              <Badge label="Trello" value={status.integrations?.trello} />
              <Badge label="Calendar" value={status.integrations?.calendar} />
            </div>

            <StatusRow label="Lead score" value={status.lead_score} />
            <StatusRow
              label="Serviço recomendado"
              value={status.recommended_service}
            />
            <StatusRow label="Próxima ação" value={status.next_action} />

            <div className="integrations-box">
              <span>Integrações</span>
              <pre>{formatIntegrations(status.integrations)}</pre>
            </div>
          </section>
        </aside>

        <section className="chat-panel" aria-label="Chat Lion AI">
          <div className="panel-title chat-title">
            <div>
              <h2>Chat Comercial</h2>
              <span>Canal local de simulação</span>
            </div>
            <button className="secondary-button" onClick={clearConversation}>
              Limpar conversa
            </button>
          </div>

          <div className="messages-area">
            {messages.length === 0 ? (
              <div className="empty-state">
                <strong>Pronto para qualificar um lead</strong>
                <span>Preencha os dados e envie a primeira mensagem.</span>
              </div>
            ) : (
              messages.map((item, index) => (
                <div className={`message ${item.role}`} key={`${item.role}-${index}`}>
                  <span className="message-label">
                    {item.role === "user"
                      ? "Lead"
                      : item.role === "assistant"
                        ? "Lion AI"
                        : "Sistema"}
                  </span>
                  <p>{item.content}</p>
                </div>
              ))
            )}
          </div>

          {status.human_fallback && (
            <div className="notice warning">
              Fallback humano acionado. Um especialista deve assumir esta conversa.
            </div>
          )}

          {error && <div className="notice error">{error}</div>}

          <form className="composer" onSubmit={handleSubmit}>
            <textarea
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Digite a mensagem do lead..."
              rows="3"
              disabled={isSending}
            />
            <button type="submit" disabled={isSending || !message.trim()}>
              {isSending ? "Enviando..." : "Enviar"}
            </button>
          </form>
        </section>
      </section>
    </main>
  );
}
