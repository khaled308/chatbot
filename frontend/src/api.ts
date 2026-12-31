import type { Conversation, Me, Message, Tag } from "./types";

export const API_URL = (import.meta.env.VITE_API_URL ?? "http://localhost:8000").replace(/\/$/, "");

const STORAGE_KEY = "chatbot.tokens";

export interface Tokens {
  access_token: string;
  refresh_token: string;
}

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

export function loadTokens(): Tokens | null {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw) as Tokens;
  } catch {
    return null;
  }
}

export function saveTokens(tokens: Tokens | null) {
  if (tokens) localStorage.setItem(STORAGE_KEY, JSON.stringify(tokens));
  else localStorage.removeItem(STORAGE_KEY);
}

let refreshing: Promise<Tokens | null> | null = null;

async function refreshTokens(): Promise<Tokens | null> {
  const current = loadTokens();
  if (!current) return null;
  if (!refreshing) {
    refreshing = fetch(`${API_URL}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: current.refresh_token }),
    })
      .then(async (response) => {
        if (!response.ok) return null;
        const tokens = (await response.json()) as Tokens;
        saveTokens(tokens);
        return tokens;
      })
      .catch(() => null)
      .finally(() => {
        refreshing = null;
      });
  }
  return refreshing;
}

async function errorMessage(response: Response): Promise<string> {
  try {
    const body = await response.json();
    return body?.error?.message ?? body?.detail ?? response.statusText;
  } catch {
    return response.statusText;
  }
}

export async function authFetch(path: string, init: RequestInit = {}, retry = true): Promise<Response> {
  const headers = new Headers(init.headers);
  const tokens = loadTokens();
  if (tokens) headers.set("Authorization", `Bearer ${tokens.access_token}`);

  const response = await fetch(`${API_URL}${path}`, { ...init, headers });

  if (response.status === 401 && retry && tokens) {
    const next = await refreshTokens();
    if (next) return authFetch(path, init, false);
    saveTokens(null);
  }

  return response;
}

async function json<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await authFetch(path, init);
  if (!response.ok) throw new ApiError(response.status, await errorMessage(response));
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

export const api = {
  async login(email: string, password: string): Promise<Tokens> {
    const response = await fetch(`${API_URL}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    if (!response.ok) throw new ApiError(response.status, await errorMessage(response));
    const tokens = (await response.json()) as Tokens;
    saveTokens(tokens);
    return tokens;
  },

  logout() {
    const tokens = loadTokens();
    saveTokens(null);
    if (!tokens) return;
    fetch(`${API_URL}/auth/logout`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: tokens.refresh_token }),
    }).catch(() => undefined);
  },

  me: () => json<Me>("/auth/me"),

  conversations: (search?: string) =>
    json<Conversation[]>(
      `/conversations?limit=50&sorted_by=updated_at${search ? `&search=${encodeURIComponent(search)}` : ""}`,
    ),

  messages: (conversationId: number) =>
    json<Message[]>(`/conversations/${conversationId}/messages?limit=100`),

  tags: (conversationId: number) => json<Tag[]>(`/conversations/${conversationId}/tags`),

  model: () => json<{ model: string }>("/chat/model"),

  deleteConversation: (conversationId: number) =>
    json<void>(`/conversations/${conversationId}`, { method: "DELETE" }),
};

export interface StreamHandlers {
  onMeta?: (data: { conversation_id: number }) => void;
  onToken?: (token: string) => void;
  onDone?: (data: { message_id: number; conversation_id: number; content: string }) => void;
  onError?: (message: string) => void;
}

export async function streamChat(
  body: { message: string; conversation_id: number | null },
  handlers: StreamHandlers,
): Promise<void> {
  const response = await authFetch("/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!response.ok || !response.body) {
    throw new ApiError(response.status, await errorMessage(response));
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  const handle = (block: string) => {
    let event = "message";
    let data = "";
    for (const line of block.split("\n")) {
      const clean = line.replace(/\r$/, "");
      if (clean.startsWith("event: ")) event = clean.slice(7).trim();
      else if (clean.startsWith("data: ")) data += clean.slice(6);
    }
    if (!data) return;
    const payload = JSON.parse(data);
    if (event === "meta") handlers.onMeta?.(payload);
    else if (event === "token") handlers.onToken?.(payload.content);
    else if (event === "done") handlers.onDone?.(payload);
    else if (event === "error") handlers.onError?.(payload.message);
  };

  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    let index = buffer.indexOf("\n\n");
    while (index !== -1) {
      handle(buffer.slice(0, index));
      buffer = buffer.slice(index + 2);
      index = buffer.indexOf("\n\n");
    }
  }
}
