"use client";

import { useState } from "react";
import { Captions, Mic, MicOff } from "lucide-react";
import { SessionTopBar } from "@/components/SessionTopBar";
import { t, type Locale } from "@/lib/i18n";

export interface BehavioralWorkspaceProps {
  scenarioTitle: string;
  level: string;
  locale: Locale;
  onEndSession: () => void;
}

export function BehavioralWorkspace({
  scenarioTitle,
  level,
  locale,
  onEndSession,
}: BehavioralWorkspaceProps) {
  const [micMuted, setMicMuted] = useState(false);
  const [captionsOpen, setCaptionsOpen] = useState(true);
  const [notes, setNotes] = useState("");

  return (
    <div className="flex h-screen flex-col overflow-hidden bg-canvas text-primary">
      <SessionTopBar
        modeLabel="Behavioral (2D)"
        scenarioTitle={scenarioTitle}
        level={level}
        remainingLabel="24:10"
        hintCount={0}
        locale={locale}
        onEndSession={onEndSession}
      />

      <main className="grid flex-1 grid-cols-[1fr_320px] overflow-hidden">
        <section className="flex flex-col items-center justify-center gap-6 p-8">
          <div className="flex h-44 w-44 flex-col items-center justify-center rounded-lg border border-accent/40 bg-surface">
            <div className="mb-3 flex h-8 items-center gap-1.5" aria-hidden="true">
              {[0, 1, 2, 3, 4].map((idx) => (
                <span
                  key={idx}
                  style={{ animationDelay: `${idx * 100}ms` }}
                  className="wave-bar h-6 w-1.5 rounded-full bg-accent"
                />
              ))}
            </div>
            <span className="text-xs font-medium text-accent">{t(locale, "speaking")}</span>
          </div>

          {captionsOpen ? (
            <div className="max-w-xl rounded-md border border-subtle bg-surface p-4 text-sm leading-relaxed">
              <span className="font-semibold text-accent">Mülakatçı:</span>{" "}
              {locale === "tr"
                ? "Bu mimari kararda ekibin itirazlarını nasıl yönettin ve bireysel katkın neydi?"
                : "How did you handle team pushback on that architectural decision, and what was your personal contribution?"}
            </div>
          ) : null}

          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setMicMuted((m) => !m)}
              className="flex items-center gap-2 rounded-sm border border-subtle bg-surface px-4 py-2 text-xs text-primary"
            >
              {micMuted ? (
                <MicOff className="h-4 w-4 text-status-danger" aria-hidden="true" />
              ) : (
                <Mic className="h-4 w-4 text-status-success" aria-hidden="true" />
              )}
              <span>{micMuted ? t(locale, "muted") : "Mikrofon Açık"}</span>
            </button>
            <button
              type="button"
              onClick={() => setCaptionsOpen((c) => !c)}
              className="flex items-center gap-2 rounded-sm border border-subtle bg-surface px-4 py-2 text-xs text-primary"
            >
              <Captions className="h-4 w-4 text-accent" aria-hidden="true" />
              <span>{t(locale, "captions")}</span>
            </button>
          </div>
        </section>

        <aside className="flex flex-col border-l border-subtle bg-surface p-4">
          <h2 className="mb-2 text-xs font-semibold uppercase tracking-wide text-muted">
            STAR Not Alanım
          </h2>
          <textarea
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            placeholder="Situation / Task / Action / Result..."
            className="flex-1 resize-none rounded-sm border border-subtle bg-canvas p-3 text-sm text-primary outline-none"
          />
          <p className="mt-2 text-xs text-muted">
            Bu notlar yalnızca senin hazırlığın içindir; değerlendirmeye dahil edilmez.
          </p>
        </aside>
      </main>
    </div>
  );
}
