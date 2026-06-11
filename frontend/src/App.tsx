import { LogOut, PanelLeft, Plus, Send, Square, Trash2 } from "lucide-react";
import { FormEvent, useEffect, useMemo, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

type User = { id?: string; email: string };
type ModelOption = { provider: string; model: string; label: string };
type Conversation = {
  id: string;
  title: string;
  default_provider: string;
  default_model: string;
  updated_at: string;
};
type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  provider?: string | null;
  model?: string | null;
};

const api = async <T,>(path: string, init?: RequestInit): Promise<T> => {
  const response = await fetch(path, {
    credentials: "include",
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    ...init,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(body.detail ?? "Request failed");
  }
  if (response.status === 204) return undefined as T;
  return response.json();
};

function AuthGate({ onAuth }: { onAuth: (user: User) => void }) {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setError("");
    try {
      const user = await api<User>(mode === "login" ? "/api/auth/login" : "/api/auth/register", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      onAuth(user);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to authenticate");
    }
  };

  return (
    <main className="flex min-h-screen items-center justify-center bg-shell px-4">
      <section className="w-full max-w-sm">
        <h1 className="mb-2 text-2xl font-semibold">
          {mode === "login" ? "Welcome back" : "Create your account"}
        </h1>
        <p className="mb-6 text-sm text-muted">Sign in to continue your chats.</p>
        <form onSubmit={submit} className="space-y-3">
          <label className="block text-sm">
            Email
            <input
              aria-label="Email"
              className="mt-1 w-full rounded-md border border-neutral-300 bg-white px-3 py-2"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
            />
          </label>
          <label className="block text-sm">
            Password
            <input
              aria-label="Password"
              className="mt-1 w-full rounded-md border border-neutral-300 bg-white px-3 py-2"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
          </label>
          {error ? <p className="text-sm text-red-600">{error}</p> : null}
          <button className="w-full rounded-md bg-ink px-3 py-2 text-sm font-medium text-white">
            {mode === "login" ? "Login" : "Register"}
          </button>
        </form>
        <button
          className="mt-4 text-sm text-muted underline"
          onClick={() => setMode(mode === "login" ? "register" : "login")}
        >
          {mode === "login" ? "Need an account?" : "Already have an account?"}
        </button>
      </section>
    </main>
  );
}

export default function App() {
  const [user, setUser] = useState<User | null>(null);
  const [authChecked, setAuthChecked] = useState(false);
  const [models, setModels] = useState<ModelOption[]>([]);
  const [selectedModel, setSelectedModel] = useState("");
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversation, setActiveConversation] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [draft, setDraft] = useState("");
  const [streaming, setStreaming] = useState(false);
  const [error, setError] = useState("");
  const abortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    api<User>("/api/auth/me")
      .then(setUser)
      .catch(() => setUser(null))
      .finally(() => setAuthChecked(true));
  }, []);

  useEffect(() => {
    if (!user) return;
    Promise.all([
      api<{ models: ModelOption[] }>("/api/models"),
      api<Conversation[]>("/api/conversations"),
    ]).then(([modelResult, history]) => {
      setModels(modelResult.models);
      setSelectedModel((current) => current || modelResult.models[0]?.provider + ":" + modelResult.models[0]?.model);
      setConversations(history);
    });
  }, [user]);

  const selected = useMemo(() => {
    const [provider, model] = selectedModel.split(":");
    return { provider, model };
  }, [selectedModel]);

  const openConversation = async (id: string) => {
    const detail = await api<Conversation & { messages: Message[] }>(`/api/conversations/${id}`);
    setActiveConversation(detail.id);
    setMessages(detail.messages);
  };

  const refreshHistory = async () => {
    setConversations(await api<Conversation[]>("/api/conversations"));
  };

  const send = async (event: FormEvent) => {
    event.preventDefault();
    if (!draft.trim() || streaming || !selected.provider) return;
    const userMessage: Message = { id: crypto.randomUUID(), role: "user", content: draft };
    setMessages((items) => [...items, userMessage, { id: "streaming", role: "assistant", content: "" }]);
    setDraft("");
    setStreaming(true);
    setError("");
    const controller = new AbortController();
    abortRef.current = controller;
    try {
      const response = await fetch("/api/chat/stream", {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...selected, message: userMessage.content, conversation_id: activeConversation }),
        signal: controller.signal,
      });
      if (!response.ok || !response.body) throw new Error("Unable to generate response");
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const events = buffer.split("\n\n");
        buffer = events.pop() ?? "";
        for (const item of events) {
          const data = item
            .split("\n")
            .find((line) => line.startsWith("data: "))
            ?.slice(6);
          if (data && !item.startsWith("event: done")) {
            setMessages((items) =>
              items.map((message) =>
                message.id === "streaming"
                  ? { ...message, content: message.content + data, provider: selected.provider, model: selected.model }
                  : message,
              ),
            );
          }
        }
      }
      await refreshHistory();
    } catch (err) {
      if (!(err instanceof DOMException && err.name === "AbortError")) {
        setError(err instanceof Error ? err.message : "Unable to generate response");
      }
    } finally {
      setStreaming(false);
      abortRef.current = null;
    }
  };

  const logout = async () => {
    await api<void>("/api/auth/logout", { method: "POST" });
    setUser(null);
  };

  const removeConversation = async (id: string) => {
    await api<void>(`/api/conversations/${id}`, { method: "DELETE" });
    if (activeConversation === id) {
      setActiveConversation(null);
      setMessages([]);
    }
    await refreshHistory();
  };

  if (!authChecked) return null;
  if (!user) return <AuthGate onAuth={setUser} />;

  return (
    <main className="grid h-screen grid-cols-[280px_1fr] bg-shell text-ink">
      <aside className="flex min-h-0 flex-col border-r border-neutral-200 bg-sidebar">
        <div className="flex items-center gap-2 p-3">
          <button
            className="flex flex-1 items-center gap-2 rounded-md border border-neutral-300 bg-white px-3 py-2 text-sm"
            onClick={() => {
              setActiveConversation(null);
              setMessages([]);
            }}
          >
            <Plus size={16} /> New chat
          </button>
          <PanelLeft size={18} />
        </div>
        <div className="min-h-0 flex-1 overflow-y-auto px-2">
          {conversations.map((conversation) => (
            <div key={conversation.id} className="group flex items-center gap-1">
              <button
                className="min-w-0 flex-1 truncate rounded-md px-3 py-2 text-left text-sm hover:bg-white"
                onClick={() => openConversation(conversation.id)}
              >
                {conversation.title}
              </button>
              <button
                aria-label={`Delete ${conversation.title}`}
                className="rounded-md p-2 opacity-60 hover:bg-white"
                onClick={() => removeConversation(conversation.id)}
              >
                <Trash2 size={15} />
              </button>
            </div>
          ))}
        </div>
        <div className="border-t border-neutral-200 p-3 text-sm">
          <div className="truncate text-muted">{user.email}</div>
          <button className="mt-2 flex items-center gap-2 text-sm" onClick={logout}>
            <LogOut size={15} /> Logout
          </button>
        </div>
      </aside>
      <section className="flex min-h-0 flex-col">
        <header className="flex h-14 items-center border-b border-neutral-200 px-4">
          <select
            aria-label="Model"
            className="rounded-md border border-neutral-300 bg-white px-3 py-2 text-sm"
            value={selectedModel}
            onChange={(event) => setSelectedModel(event.target.value)}
          >
            {models.map((model) => (
              <option key={`${model.provider}:${model.model}`} value={`${model.provider}:${model.model}`}>
                {model.label}
              </option>
            ))}
          </select>
        </header>
        <div className="mx-auto flex w-full max-w-3xl flex-1 flex-col overflow-hidden px-4">
          <div className="min-h-0 flex-1 overflow-y-auto py-6">
            {messages.length === 0 ? (
              <div className="flex h-full items-center justify-center text-2xl font-semibold">
                What can I help with?
              </div>
            ) : (
              <div className="space-y-5">
                {messages.map((message) => (
                  <article
                    key={message.id}
                    className={message.role === "user" ? "ml-auto max-w-[80%] rounded-2xl bg-white p-3" : "max-w-none"}
                  >
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content}</ReactMarkdown>
                    {message.role === "assistant" && message.model ? (
                      <div className="mt-2 text-xs text-muted">{message.model}</div>
                    ) : null}
                  </article>
                ))}
              </div>
            )}
            {error ? <p className="mt-4 rounded-md bg-red-50 p-3 text-sm text-red-700">{error}</p> : null}
          </div>
          <form onSubmit={send} className="pb-5">
            <div className="flex items-end gap-2 rounded-2xl border border-neutral-300 bg-white p-2 shadow-sm">
              <textarea
                aria-label="Message"
                className="max-h-40 min-h-12 flex-1 resize-none border-0 bg-transparent px-2 py-2 outline-none"
                placeholder="Message ChatGPT Mock"
                value={draft}
                onChange={(event) => setDraft(event.target.value)}
              />
              {streaming ? (
                <button
                  aria-label="Stop generation"
                  className="rounded-lg bg-ink p-2 text-white"
                  type="button"
                  onClick={() => abortRef.current?.abort()}
                >
                  <Square size={18} />
                </button>
              ) : (
                <button aria-label="Send message" className="rounded-lg bg-ink p-2 text-white">
                  <Send size={18} />
                </button>
              )}
            </div>
          </form>
        </div>
      </section>
    </main>
  );
}
