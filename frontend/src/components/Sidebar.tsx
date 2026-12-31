import { useEffect, useRef, useState } from "react";
import type { Conversation, Me } from "../types";
import { DotsIcon, LogoutIcon, PencilIcon, SearchIcon, LogoMark } from "./Icons";

interface SidebarProps {
  me: Me | null;
  conversations: Conversation[];
  selectedId: number | null;
  drafting: boolean;
  open: boolean;
  onSelect: (id: number) => void;
  onNew: () => void;
  onSearch: (value: string) => void;
  onLogout: () => void;
  onClose: () => void;
}

const startOfDay = (date: Date) => new Date(date.getFullYear(), date.getMonth(), date.getDate());

function dayLabel(date: Date) {
  const days = Math.round((+startOfDay(new Date()) - +startOfDay(date)) / 86_400_000);
  if (days === 0) return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", hour12: false });
  if (days === 1) return "Yesterday";
  return date.toLocaleDateString("en-US", { month: "short", day: "numeric" });
}

function groupOf(date: Date) {
  const days = Math.round((+startOfDay(new Date()) - +startOfDay(date)) / 86_400_000);
  if (days <= 0) return "Today";
  if (days < 7) return "Previous 7 days";
  return "Older";
}

export function Sidebar({
  me,
  conversations,
  selectedId,
  drafting,
  open,
  onSelect,
  onNew,
  onSearch,
  onLogout,
  onClose,
}: SidebarProps) {
  const [menuOpen, setMenuOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!menuOpen) return;
    const close = (event: MouseEvent) => {
      if (!menuRef.current?.contains(event.target as Node)) setMenuOpen(false);
    };
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, [menuOpen]);

  const groups: { label: string; items: Conversation[] }[] = [];
  for (const conversation of conversations) {
    const label = groupOf(new Date(conversation.updated_at));
    const group = groups.find((item) => item.label === label);
    if (group) group.items.push(conversation);
    else groups.push({ label, items: [conversation] });
  }

  return (
    <aside className={`sidebar${open ? " open" : ""}`}>
      <div className="brand">
        <LogoMark />
        <span>Chatbot</span>
      </div>

      <button type="button" className="nav-item" onClick={onNew}>
        <PencilIcon />
        <span>New chat</span>
      </button>

      <label className="nav-item search">
        <SearchIcon />
        <input placeholder="Search chats" onChange={(event) => onSearch(event.target.value)} />
      </label>

      <div className="conversation-list">
        {drafting && (
          <div className="conversation active" aria-current="true">
            <span className="conversation-title">New chat</span>
          </div>
        )}
        {groups.length === 0 && !drafting && <p className="empty-note">No chats yet.</p>}
        {groups.map((group) => (
          <section key={group.label}>
            <h2>{group.label}</h2>
            {group.items.map((conversation) => (
              <button
                type="button"
                key={conversation.id}
                className={`conversation${conversation.id === selectedId ? " active" : ""}`}
                onClick={() => {
                  onSelect(conversation.id);
                  onClose();
                }}
              >
                <span className="conversation-title">{conversation.title}</span>
                <span className="conversation-time">{dayLabel(new Date(conversation.updated_at))}</span>
                {conversation.preview && <span className="conversation-preview">{conversation.preview}</span>}
              </button>
            ))}
          </section>
        ))}
      </div>

      <div className="account" ref={menuRef}>
        <span className="avatar">{me?.name?.[0]?.toUpperCase() ?? "?"}</span>
        <span className="account-text">
          <strong>{me?.name}</strong>
          <small>{me?.email}</small>
        </span>
        <button type="button" className="icon-button" onClick={() => setMenuOpen((value) => !value)} aria-label="Account">
          <DotsIcon />
        </button>
        {menuOpen && (
          <div className="popover account-popover">
            <button
              type="button"
              onClick={() => {
                setMenuOpen(false);
                onLogout();
              }}
            >
              <LogoutIcon />
              Sign out
            </button>
          </div>
        )}
      </div>
    </aside>
  );
}
