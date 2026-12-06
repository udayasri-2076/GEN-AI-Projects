import { useRef, useState } from "react";
import { api } from "../api.js";

export default function Sidebar({
  documents, chats, activeChatId, onRefresh, onOpenChat, onChatDeleted, onLogout, setError,
}) {
  const fileInput = useRef(null);
  const [selected, setSelected] = useState([]);
  const [uploading, setUploading] = useState(false);

  const toggle = (id) =>
    setSelected((s) => (s.includes(id) ? s.filter((x) => x !== id) : [...s, id]));

  const upload = async (e) => {
    const files = [...e.target.files];
    e.target.value = "";
    setUploading(true);
    for (const file of files) {
      try {
        const doc = await api.uploadDocument(file);
        setSelected((s) => [...s, doc.id]);
      } catch (err) {
        setError(`${file.name}: ${err.message}`);
      }
    }
    setUploading(false);
    onRefresh();
  };

  const removeDoc = async (id) => {
    try {
      await api.deleteDocument(id);
      setSelected((s) => s.filter((x) => x !== id));
      onRefresh();
    } catch (err) {
      setError(err.message);
    }
  };

  const newChat = async () => {
    try {
      const chat = await api.createChat(selected);
      await onRefresh();
      onOpenChat(chat.id);
    } catch (err) {
      setError(err.message);
    }
  };

  const removeChat = async (id) => {
    try {
      await api.deleteChat(id);
      onChatDeleted(id);
      onRefresh();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <aside className="sidebar">
      <section>
        <h3>Documents</h3>
        <input ref={fileInput} type="file" accept="application/pdf" multiple hidden onChange={upload} />
        <button onClick={() => fileInput.current.click()} disabled={uploading}>
          {uploading ? "Processing…" : "+ Upload PDFs"}
        </button>
        <ul>
          {documents.map((d) => (
            <li key={d.id}>
              <label title={`${d.page_count} pages, ${d.chunk_count} chunks`}>
                <input type="checkbox" checked={selected.includes(d.id)} onChange={() => toggle(d.id)} />
                <span className="name">{d.filename}</span>
              </label>
              <button className="icon" onClick={() => removeDoc(d.id)} title="Delete">✕</button>
            </li>
          ))}
          {!documents.length && <li className="muted">No documents yet</li>}
        </ul>
        <button onClick={newChat} disabled={!selected.length}>
          New chat with {selected.length || "…"} selected
        </button>
      </section>

      <section className="grow">
        <h3>Chat history</h3>
        <ul>
          {chats.map((c) => (
            <li key={c.id} className={c.id === activeChatId ? "active" : ""}>
              <span className="name clickable" onClick={() => onOpenChat(c.id)}>{c.title}</span>
              <button className="icon" onClick={() => removeChat(c.id)} title="Delete">✕</button>
            </li>
          ))}
          {!chats.length && <li className="muted">No chats yet</li>}
        </ul>
      </section>

      <button className="link" onClick={onLogout}>Log out</button>
    </aside>
  );
}
