import { useEffect, useRef } from "react";
import { ArrowUpIcon, MicIcon, PlusIcon } from "./Icons";

interface ComposerProps {
  value: string;
  onChange: (value: string) => void;
  onSend: () => void;
  streaming: boolean;
}

export function Composer({ value, onChange, onSend, streaming }: ComposerProps) {
  const ref = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    const element = ref.current;
    if (!element || !element.offsetParent) return;
    element.style.height = "auto";
    element.style.height = `${Math.min(element.scrollHeight, 160)}px`;
  }, [value]);

  const canSend = value.trim().length > 0 && !streaming;

  return (
    <div className="composer">
      <div className="composer-box">
        <button type="button" className="round ghost" disabled title="Attachments are not supported by the API yet">
          <PlusIcon />
        </button>
        <textarea
          ref={ref}
          rows={1}
          value={value}
          placeholder="Message Chatbot"
          onChange={(event) => onChange(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter" && !event.shiftKey) {
              event.preventDefault();
              if (canSend) onSend();
            }
          }}
        />
        <button type="button" className="round ghost" disabled title="Voice input is not supported yet">
          <MicIcon />
        </button>
        <button
          type="button"
          className={`round send${canSend ? "" : " disabled"}`}
          onClick={() => canSend && onSend()}
          aria-label="Send"
        >
          <ArrowUpIcon />
        </button>
      </div>
      <p className="disclaimer">Chatbot can make mistakes. Check important info.</p>
    </div>
  );
}
