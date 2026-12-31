import { useCallback, useEffect, useRef, useState } from "react";
import { api, loadTokens, saveTokens, streamChat } from "./api";
import { Login } from "./components/Login";
import { Sidebar } from "./components/Sidebar";
import { Thread } from "./components/Thread";
import type { Conversation, Me, Message, Tag } from "./types";

function useMediaQuery(query: string) {
  const [matches, setMatches] = useState(() => window.matchMedia(query).matches);

  useEffect(() => {
    const list = window.matchMedia(query);
    const handler = () => setMatches(list.matches);
    handler();
    list.addEventListener("change", handler);
    return () => list.removeEventListener("change", handler);
  }, [query]);

  return matches;
}

function appendToLastAssistant(messages: Message[], token: string) {
  const next = [...messages];
  for (let index = next.length - 1; index >= 0; index -= 1) {
    if (next[index].role === "assistant") {
      next[index] = { ...next[index], content: next[index].content + token };
      break;
    }
  }
  return next;
}

export default function App() {
  const [me, setMe] = useState<Me | null>(null);
  const [booting, setBooting] = useState(true);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [drafting, setDrafting] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [tags, setTags] = useState<Tag[]>([]);
  const [model, setModel] = useState("model");
  const [draft, setDraft] = useState("");
  const [streaming, setStreaming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [reloadKey, setReloadKey] = useState(0);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  const isMobile = useMediaQuery("(max-width: 860px)");
  const selectedRef = useRef<number | null>(null);
  const skipLoadRef = useRef<number | null>(null);
  const draftSeq = useRef(0);

  const reload = useCallback(() => setReloadKey((value) => value + 1), []);

  useEffect(() => {
    selectedRef.current = selectedId;
  }, [selectedId]);

  useEffect(() => {
    (async () => {
      if (!loadTokens()) {
        setBooting(false);
        return;
      }
      try {
        setMe(await api.me());
      } catch {
        saveTokens(null);
      } finally {
        setBooting(false);
      }
    })();
  }, []);

  useEffect(() => {
    if (!me) return;
    let cancelled = false;
    const timer = window.setTimeout(async () => {
      try {
        const list = await api.conversations(search || undefined);
        if (!cancelled) setConversations(list);
      } catch {
        if (!cancelled) setConversations([]);
      }
    }, search ? 250 : 0);
    return () => {
      cancelled = true;
      window.clearTimeout(timer);
    };
  }, [me, search, reloadKey]);

  useEffect(() => {
    if (!me) return;
    api.model().then((data) => setModel(data.model)).catch(() => undefined);
  }, [me]);

  useEffect(() => {
    if (selectedId === null) {
      setMessages([]);
      setTags([]);
      return;
    }
    if (skipLoadRef.current === selectedId) {
      skipLoadRef.current = null;
      return;
    }
    let cancelled = false;
    api
      .messages(selectedId)
      .then((list) => {
        if (!cancelled) setMessages(list);
      })
      .catch(() => {
        if (!cancelled) setMessages([]);
      });
    api
      .tags(selectedId)
      .then((list) => {
        if (!cancelled) setTags(list);
      })
      .catch(() => {
        if (!cancelled) setTags([]);
      });
    return () => {
      cancelled = true;
    };
  }, [selectedId]);

  const conversation = conversations.find((item) => item.id === selectedId) ?? null;

  const send = async () => {
    const text = draft.trim();
    if (!text || streaming) return;

    setDraft("");
    setError(null);
    const target = selectedRef.current;
    const stamp = Date.now();
    setMessages((previous) => [
      ...previous,
      {
        id: -stamp,
        conversation_id: target ?? 0,
        role: "user",
        content: text,
        created_at: new Date().toISOString(),
      },
      {
        id: -stamp - 1,
        conversation_id: target ?? 0,
        role: "assistant",
        content: "",
        created_at: new Date().toISOString(),
        pending: true,
      },
    ]);
    setStreaming(true);

    let conversationId = target;
    const seq = draftSeq.current;

    try {
      await streamChat(
        { message: text, conversation_id: target },
        {
          onMeta: ({ conversation_id }) => {
            conversationId = conversation_id;
            // A New chat press while the answer streams moves the user off this
            // draft; only adopt the new conversation if they are still on it.
            if (target === null && draftSeq.current === seq) {
              skipLoadRef.current = conversation_id;
              selectedRef.current = conversation_id;
              setSelectedId(conversation_id);
              setDrafting(false);
              reload();
            }
          },
          onToken: (token) => {
            if (selectedRef.current !== conversationId) return;
            setMessages((previous) => appendToLastAssistant(previous, token));
          },
          onDone: ({ message_id }) => {
            if (selectedRef.current === conversationId) {
              setMessages((previous) =>
                previous.map((message, index) =>
                  index === previous.length - 1 ? { ...message, id: message_id, pending: false } : message,
                ),
              );
            }
            reload();
          },
          onError: (message) => {
            if (selectedRef.current === conversationId) setError(message);
            reload();
            if (conversationId) {
              api
                .messages(conversationId)
                .then((list) => {
                  if (selectedRef.current === conversationId) setMessages(list);
                })
                .catch(() => undefined);
            }
          },
        },
      );
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "Could not send the message");
      setMessages((previous) => previous.filter((message) => !(message.pending && !message.content)));
    } finally {
      setStreaming(false);
    }
  };

  const remove = async () => {
    if (!selectedId) return;
    if (!window.confirm("Delete this chat?")) return;
    try {
      await api.deleteConversation(selectedId);
    } catch {
      setToast("Could not delete that chat");
    }
    setSelectedId(null);
    setDrafting(false);
    setMessages([]);
    setTags([]);
    reload();
  };

  const share = async () => {
    const transcript = messages
      .map((message) => `${message.role === "user" ? "You" : "Chatbot"}: ${message.content}`)
      .join("\n\n");
    if (!transcript) return;
    try {
      await navigator.clipboard.writeText(transcript);
      setToast("Conversation copied");
    } catch {
      setToast("Could not copy the conversation");
    }
  };

  useEffect(() => {
    if (!toast) return;
    const timer = window.setTimeout(() => setToast(null), 2200);
    return () => window.clearTimeout(timer);
  }, [toast]);

  const signOut = () => {
    api.logout();
    setMe(null);
    setConversations([]);
    setSelectedId(null);
    setDrafting(false);
    setMessages([]);
  };

  if (booting) return <div className="boot" />;

  if (!me) {
    return (
      <Login
        onSignedIn={async () => {
          setBooting(true);
          try {
            setMe(await api.me());
          } finally {
            setBooting(false);
          }
        }}
      />
    );
  }

  const listMode = isMobile && selectedId === null && !drafting;

  return (
    <div className={`shell${listMode ? " list-mode" : ""}`}>
      <div className="app">
        {sidebarOpen && <div className="backdrop" onClick={() => setSidebarOpen(false)} />}
        <Sidebar
          me={me}
          conversations={conversations}
          selectedId={selectedId}
          open={sidebarOpen}
          drafting={drafting}
          onSelect={(id) => {
            setDrafting(false);
            setSelectedId(id);
            setError(null);
          }}
          onNew={() => {
            draftSeq.current += 1;
            setDrafting(true);
            setSelectedId(null);
            setMessages([]);
            setTags([]);
            setDraft("");
            setError(null);
            setSidebarOpen(false);
          }}
          onSearch={setSearch}
          onLogout={signOut}
          onClose={() => setSidebarOpen(false)}
        />
        <Thread
          conversation={conversation}
          drafting={drafting}
          messages={messages}
          tags={tags}
          model={model}
          streaming={streaming}
          error={error}
          draft={draft}
          onDraft={setDraft}
          onSend={send}
          onOpenSidebar={() => setSidebarOpen(true)}
          onDelete={remove}
          onShare={share}
        />
        {toast && <div className="toast">{toast}</div>}
      </div>
    </div>
  );
}
