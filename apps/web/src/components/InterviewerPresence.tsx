"use client";

import {
  Brain,
  Captions,
  Keyboard,
  Mic,
  MicOff,
  Radio,
  Volume2,
  type LucideIcon,
} from "lucide-react";
import { t, type Locale } from "@/lib/i18n";

export type AgentVisualState =
  | "listening"
  | "thinking"
  | "speaking"
  | "waiting_typing"
  | "muted";

const STATE_META: Record<
  AgentVisualState,
  { colorClass: string; dotClass: string; Icon: LucideIcon }
> = {
  listening: { colorClass: "text-status-success", dotClass: "bg-status-success", Icon: Radio },
  thinking: { colorClass: "text-status-warning", dotClass: "bg-status-warning", Icon: Brain },
  speaking: { colorClass: "text-accent", dotClass: "bg-accent", Icon: Volume2 },
  waiting_typing: {
    colorClass: "text-status-info",
    dotClass: "bg-status-info",
    Icon: Keyboard,
  },
  muted: { colorClass: "text-muted", dotClass: "bg-muted", Icon: MicOff },
};

export interface InterviewerPresenceProps {
  state: AgentVisualState;
  locale: Locale;
  micMuted: boolean;
  captionsOpen: boolean;
  onToggleMic: () => void;
  onToggleCaptions: () => void;
}

export function InterviewerPresence({
  state,
  locale,
  micMuted,
  captionsOpen,
  onToggleMic,
  onToggleCaptions,
}: InterviewerPresenceProps) {
  const { colorClass, dotClass, Icon } = STATE_META[state];
  const label = t(locale, state);

  return (
    <section
      aria-label="Interviewer Presence"
      className="rounded-md border border-subtle bg-surface-elevated p-3"
    >
      <div
        aria-live="polite"
        className={`flex items-center gap-2 text-xs font-medium ${colorClass}`}
      >
        <span className={`h-2 w-2 rounded-full ${dotClass}`} aria-hidden="true" />
        <Icon className="h-3.5 w-3.5" aria-hidden="true" />
        <span>{label}</span>
      </div>

      <div className="my-3 flex h-7 items-center justify-center gap-1" aria-hidden="true">
        {[0, 1, 2, 3, 4, 5, 6].map((idx) => (
          <span
            key={idx}
            style={{ animationDelay: `${idx * 90}ms` }}
            className={`wave-bar w-1 rounded-full ${
              state === "speaking" || state === "listening" ? "h-6 bg-accent" : "h-3 bg-border"
            }`}
          />
        ))}
      </div>

      <div className="flex items-center gap-2">
        <button
          type="button"
          aria-label={t(locale, "micToggle")}
          aria-pressed={micMuted}
          onClick={onToggleMic}
          className="flex flex-1 items-center justify-center gap-1.5 rounded-sm border border-subtle bg-surface px-2 py-1 text-xs text-primary hover:bg-canvas"
        >
          {micMuted ? (
            <MicOff className="h-3.5 w-3.5 text-status-danger" aria-hidden="true" />
          ) : (
            <Mic className="h-3.5 w-3.5 text-status-success" aria-hidden="true" />
          )}
          <span>{micMuted ? "Off" : "Mik"}</span>
        </button>
        <button
          type="button"
          aria-label={t(locale, "captionsToggle")}
          aria-pressed={captionsOpen}
          onClick={onToggleCaptions}
          className="flex items-center justify-center gap-1 rounded-sm border border-subtle bg-surface px-2.5 py-1 text-xs text-primary hover:bg-canvas"
        >
          <Captions className="h-3.5 w-3.5 text-accent" aria-hidden="true" />
          <span>CC</span>
        </button>
      </div>
    </section>
  );
}
