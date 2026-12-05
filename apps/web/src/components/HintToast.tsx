"use client";

import { Lightbulb, X } from "lucide-react";
import { t, type Locale } from "@/lib/i18n";

export interface ActiveHint {
  level: number;
  nudge: string;
}

export interface HintToastProps {
  hint: ActiveHint | null;
  locale: Locale;
  onDismiss?: () => void;
}

export function HintToast({ hint, locale, onDismiss }: HintToastProps) {
  if (!hint) return null;

  return (
    <div
      role="status"
      aria-live="assertive"
      className="fixed bottom-4 right-4 z-50 max-w-sm rounded-md border border-status-warning/50 bg-surface-elevated p-3 shadow-xl"
    >
      <div className="flex items-start gap-2.5">
        <Lightbulb className="mt-0.5 h-4 w-4 shrink-0 text-status-warning" aria-hidden="true" />
        <div className="flex-1 text-xs">
          <div className="mb-1 font-semibold text-status-warning">
            {t(locale, "hintLabel")} · {hint.level}/3
          </div>
          <p className="leading-relaxed text-primary">{hint.nudge}</p>
        </div>
        {onDismiss ? (
          <button
            type="button"
            aria-label="Close"
            onClick={onDismiss}
            className="text-muted hover:text-primary"
          >
            <X className="h-3.5 w-3.5" aria-hidden="true" />
          </button>
        ) : null}
      </div>
    </div>
  );
}
