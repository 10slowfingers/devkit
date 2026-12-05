"use client";

import { Clock, Lightbulb, WifiOff } from "lucide-react";
import { t, type Locale } from "@/lib/i18n";

export interface SessionTopBarProps {
  modeLabel: string;
  scenarioTitle: string;
  level: string;
  remainingLabel: string;
  hintCount: number;
  maxHints?: number;
  locale: Locale;
  reconnecting?: boolean;
  onEndSession: () => void;
}

export function SessionTopBar({
  modeLabel,
  scenarioTitle,
  level,
  remainingLabel,
  hintCount,
  maxHints = 3,
  locale,
  reconnecting = false,
  onEndSession,
}: SessionTopBarProps) {
  return (
    <header className="border-b border-subtle bg-surface">
      <div className="flex h-12 items-center justify-between px-4 text-sm">
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-2 font-semibold text-primary">
            <span className="h-2.5 w-2.5 rounded-full bg-accent" aria-hidden="true" />
            {t(locale, "brand")}
          </span>
          <span className="text-subtle">|</span>
          <span className="rounded-sm border border-subtle bg-surface-elevated px-2 py-0.5 text-xs text-muted">
            {modeLabel}
          </span>
          <span className="truncate font-medium text-primary">{scenarioTitle}</span>
          <span className="text-xs text-muted">· {level}</span>
        </div>

        <div className="flex items-center gap-4">
          <span className="flex items-center gap-1.5 font-mono text-xs text-primary tabular-nums">
            <Clock className="h-3.5 w-3.5 text-muted" aria-hidden="true" />
            {remainingLabel}
          </span>
          <span className="flex items-center gap-1 text-xs text-muted">
            <Lightbulb className="h-3.5 w-3.5 text-status-warning" aria-hidden="true" />
            {t(locale, "hintLabel")} {hintCount}/{maxHints}
          </span>
          <button
            type="button"
            onClick={onEndSession}
            className="rounded-sm border border-status-danger/50 bg-status-danger/10 px-3 py-1 text-xs font-medium text-status-danger hover:bg-status-danger/20"
          >
            {t(locale, "endSession")}
          </button>
        </div>
      </div>

      {reconnecting ? (
        <div
          role="alert"
          className="flex items-center justify-center gap-2 border-t border-status-warning/40 bg-status-warning/10 px-3 py-1 text-xs text-status-warning"
        >
          <WifiOff className="h-3.5 w-3.5" aria-hidden="true" />
          <span>{t(locale, "reconnecting")}</span>
        </div>
      ) : null}
    </header>
  );
}
