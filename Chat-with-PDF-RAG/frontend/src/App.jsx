import { useCallback, useEffect, useState } from "react";
import { api, hasToken, setToken } from "./api.js";
import AuthForm from "./components/AuthForm.jsx";
import Sidebar from "./components/Sidebar.jsx";
import ChatPanel from "./components/ChatPanel.jsx";

export default function App() {
  const [authed, setAuthed] = useState(hasToken());
  const [documents, setDocuments] = useState([]);
  const [chats, setChats] = useState([]);
  const [activeChat, setActiveChat] = useState(null);
  const [error, setError] = useState("");

  const refresh = useCallback(async () => {
    try {
      const [docs, chatList] = await Promise.all([api.listDocuments(), api.listChats()]);
      setDocuments(docs);
      setChats(chatList);
    } catch (e) {
      setError(e.message);
    }
  }, []);

  useEffect(() => {
    if (authed) refresh();
  }, [authed, refresh]);

  const logout = () => {
    setToken(null);
    setAuthed(false);
    setActiveChat(null);
  };

  if (!authed) return <AuthForm onAuthed={() => setAuthed(true)} />;

  return (
    <div className="app">
      <Sidebar
        documents={documents}
        chats={chats}
        activeChatId={activeChat?.id}
        onRefresh={refresh}
        onOpenChat={async (id) => setActiveChat(await api.getChat(id))}
        onChatDeleted={(id) => activeChat?.id === id && setActiveChat(null)}
        onLogout={logout}
        setError={setError}
      />
      <main className="main">
        {error && (
          <div className="banner" onClick={() => setError("")}>
            {error} <span>(click to dismiss)</span>
          </div>
        )}
        {activeChat ? (
          <ChatPanel key={activeChat.id} chat={activeChat} onChanged={refresh} />
        ) : (
          <div className="empty">
            <h2>📄 Chat with your PDFs</h2>
            <p>Upload PDFs, tick the ones you want, press “New chat”, then ask questions.</p>
          </div>
        )}
      </main>
    </div>
  );
}
