import { useEffect, useRef, useState } from "react";
import { api } from "../api.js";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

function Sources({ sources }) {
  const [open, setOpen] = useState(null);
  if (!sources?.length) return null;
  return (
    <div className="sources">
      {sources.map((s, i) => (
        <div key={i}>
          <button className="chip" onClick={() => setOpen(open === i ? null : i)}>
            {s.filename} · p.{s.page}
          </button>
          {open === i && <blockquote>{s.snippet}…</blockquote>}
        </div>
      ))}
    </div>
  );
}

export default function ChatPanel({ chat, onChanged }) {
  const [messages, setMessages] = useState(chat.messages);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const bottom = useRef(null);

  useEffect(() => {
    bottom.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, busy]);

  const send = async (e) => {
    e.preventDefault();
    const question = input.trim();
    if (!question || busy) return;
    setInput("");
    setError("");
    setBusy(true);
    setMessages((m) => [...m, { id: `tmp-${Date.now()}`, role: "user", content: question }]);
    try {
      const reply = await api.ask(chat.id, question);
      setMessages((m) => [...m, reply]);
      onChanged();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="chat">
      <header>
        <strong>{chat.title}</strong>
        <span className="muted"> · {chat.documents.map((d) => d.filename).join(", ")}</span>
      </header>
      <div className="messages">
        {!messages.length && <p className="muted">Ask anything about the selected documents.</p>}
        {messages.map((m) => (
          <div key={m.id} className={`msg ${m.role}`}>
            <div className="bubble">
  {m.role === "assistant" ? (
    <ReactMarkdown remarkPlugins={[remarkGfm]}>{m.content}</ReactMarkdown>
  ) : (
    m.content
  )}
</div>
            {m.role === "assistant" && <Sources sources={m.sources} />}
          </div>
        ))}
        {busy && <div className="msg assistant"><div className="bubble muted">Thinking…</div></div>}
        {error && <div className="error">{error}</div>}
        <div ref={bottom} />
      </div>
      <form onSubmit={send} className="composer">
        <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask a question…" disabled={busy} />
        <button disabled={busy || !input.trim()}>Send</button>
      </form>
    </div>
  );
}
