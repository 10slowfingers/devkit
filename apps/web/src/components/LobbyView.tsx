"use client";

import { useState } from "react";
import { CheckCircle2, Mic, Play, ShieldCheck } from "lucide-react";
import { t, type Locale } from "@/lib/i18n";

export interface LobbyViewProps {
  locale: Locale;
  scenarioTitle: string;
  mode: string;
  level: string;
  durationMinutes: number;
  onStart: () => void;
}

export function LobbyView({
  locale,
  scenarioTitle,
  mode,
  level,
  durationMinutes,
  onStart,
}: LobbyViewProps) {
  const [micVerified, setMicVerified] = useState(false);
  const [consentAccepted, setConsentAccepted] = useState(false);

  const canStart = micVerified && consentAccepted;

  return (
    <div className="mx-auto max-w-4xl px-6 py-10">
      <h1 className="mb-6 text-2xl font-semibold text-primary">
        {scenarioTitle} · {level} ({mode})
      </h1>

      <div className="grid gap-6 md:grid-cols-2">
        <section className="rounded-md border border-subtle bg-surface p-5">
          <h2 className="mb-4 flex items-center gap-2 text-sm font-semibold text-primary">
            <Mic className="h-4 w-4 text-accent" aria-hidden="true" />
            <span>Cihaz & KVKK Kontrolü</span>
          </h2>

          <button
            type="button"
            onClick={() => setMicVerified(true)}
            className="mb-4 flex items-center gap-2 rounded-sm border border-subtle bg-surface-elevated px-3 py-2 text-xs font-medium text-primary hover:border-accent"
          >
            {micVerified ? (
              <CheckCircle2 className="h-4 w-4 text-status-success" aria-hidden="true" />
            ) : (
              <Mic className="h-4 w-4 text-accent" aria-hidden="true" />
            )}
            <span>{micVerified ? t(locale, "micVerified") : t(locale, "verifyMic")}</span>
          </button>

          <label className="flex cursor-pointer items-start gap-2.5 rounded-sm border border-subtle bg-canvas p-3 text-xs leading-relaxed text-primary">
            <input
              type="checkbox"
              checked={consentAccepted}
              onChange={(e) => setConsentAccepted(e.target.checked)}
              className="mt-0.5 h-4 w-4 accent-accent"
            />
            <span className="flex items-start gap-1.5">
              <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-status-info" aria-hidden="true" />
              <span>{t(locale, "kvkkConsent")}</span>
            </span>
          </label>
        </section>

        <section className="flex flex-col justify-between rounded-md border border-subtle bg-surface p-5">
          <div>
            <h2 className="mb-3 text-sm font-semibold text-primary">Senaryo Brifingi</h2>
            <ul className="space-y-2 text-xs leading-relaxed text-muted">
              <li>• Süre: {durationMinutes} dakika</li>
              <li>• Düşünme sürecini sesli paylaş; kod yazarken mülakatçı sözünü kesmez.</li>
              <li>• Kademeli ipucu merdiveni (3 seviye) oturum boyunca aktiftir.</li>
            </ul>
          </div>

          <button
            type="button"
            disabled={!canStart}
            onClick={onStart}
            className="mt-6 flex items-center justify-center gap-2 rounded-sm bg-accent px-4 py-2.5 text-sm font-medium text-canvas disabled:cursor-not-allowed disabled:opacity-40"
          >
            <Play className="h-4 w-4" aria-hidden="true" />
            <span>{t(locale, "startInterview")}</span>
          </button>
        </section>
      </div>
    </div>
  );
}
