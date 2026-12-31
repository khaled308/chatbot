import { useEffect, useRef, useState } from "react";
import type { Conversation, Message, Tag } from "../types";
import { Composer } from "./Composer";
import { ChevronIcon, DotsIcon, MenuIcon, ShareIcon, TrashIcon } from "./Icons";
import { Markdown } from "./Markdown";

interface ThreadProps {
  conversation: Conversation | null;
  drafting: boolean;
  messages: Message[];
  tags: Tag[];
  model: string;
  streaming: boolean;
  error: string | null;
  draft: string;
  onDraft: (value: string) => void;
  onSend: () => void;
  onOpenSidebar: () => void;
  onDelete: () => void;
  onShare: () => void;
}

export function Thread({
  conversation,
  drafting,
  messages,
  tags,
  model,
  streaming,
  error,
  draft,
  onDraft,
  onSend,
  onOpenSidebar,
  onDelete,
  onShare,
}: ThreadProps) {
  const scroller = useRef<HTMLDivElement>(null);
  const [modelOpen, setModelOpen] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    const element = scroller.current;
    if (element) element.scrollTop = element.scrollHeight;
  }, [messages, streaming]);

  const empty = messages.length === 0;

  return (
    <main className="thread">
      <header className="thread-header">
        <div className="thread-header-left">
          <button type="button" className="icon-button menu-button" onClick={onOpenSidebar} aria-label="Chats">
            <MenuIcon />
          </button>
          <div className="model">
            <button type="button" className="model-button" onClick={() => setModelOpen((value) => !value)}>
              {model}
              <ChevronIcon />
            </button>
            {modelOpen && (
              <div className="popover model-popover">
                <p className="popover-label">Model</p>
                <p className="popover-value">{model}</p>
                <p className="popover-note">Set LLM_MODEL in the API's .env to change it.</p>
              </div>
            )}
          </div>
        </div>

        <span className="mobile-title">{conversation?.title ?? (drafting ? "New chat" : "Chatbot")}</span>

        <div className="thread-header-right">
          <button type="button" className="icon-button" onClick={onShare} aria-label="Copy conversation" title="Copy conversation">
            <ShareIcon />
          </button>
          <div className="menu-wrap">
            <button
              type="button"
              className="icon-button"
              onClick={() => setMenuOpen((value) => !value)}
              aria-label="More"
            >
              <DotsIcon />
            </button>
            {menuOpen && (
              <div className="popover header-popover">
                <button
                  type="button"
                  className="danger"
                  disabled={!conversation}
                  onClick={() => {
                    setMenuOpen(false);
                    onDelete();
                  }}
                >
                  <TrashIcon />
                  Delete chat
                </button>
              </div>
            )}
          </div>
        </div>
      </header>

      <div className="thread-scroll" ref={scroller}>
        <div className="thread-column">
          {empty && !conversation && (
            <div className="thread-empty">
              <h1>What's on your mind?</h1>
              <p>Ask anything about your FastAPI backend, your commits, or the bug you are stuck on.</p>
            </div>
          )}

          {conversation && (
            <div className="thread-title">
              <h1>{conversation.title}</h1>
              {tags.length > 0 && (
                <div className="tags">
                  {tags.map((tag) => (
                    <span key={tag.id} className="tag">
                      {tag.name}
                    </span>
                  ))}
                </div>
              )}
            </div>
          )}

          {messages.map((message, index) => {
            if (message.role === "user") {
              return (
                <div className="row user" key={message.id}>
                  <div className="bubble">{message.content}</div>
                </div>
              );
            }

            const isLast = index === messages.length - 1;
            return (
              <div className="row assistant" key={message.id}>
                {message.content ? (
                  <Markdown>{message.content}</Markdown>
                ) : (
                  streaming && isLast && <span className="typing" aria-label="Chatbot is answering">
                    <i /><i /><i />
                  </span>
                )}
              </div>
            );
          })}

          {error && <p className="stream-error">{error}</p>}
        </div>
      </div>

      <div className="composer-wrap">
        <div className="composer-column">
          <Composer value={draft} onChange={onDraft} onSend={onSend} streaming={streaming} />
        </div>
      </div>
    </main>
  );
}
