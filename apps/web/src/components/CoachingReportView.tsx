"use client";

import { useState } from "react";
import { FileCode2, MessageSquareText, Sparkles } from "lucide-react";
import { t, type Locale } from "@/lib/i18n";

export interface ReportDimension {
  key: string;
  label: string;
  score: number;
}

export interface ReportMoment {
  timestampLabel: string;
  title: string;
  chipLabel: string;
  evidenceType: string;
  evidenceId: string;
  quote: string;
}

export interface CoachingReportData {
  sessionId: string;
  scenarioTitle: string;
  level: string;
  overallScore: number;
  summaryMd: string;
  dimensions: ReportDimension[];
  moments: ReportMoment[];
  missedEdgeCases: string[];
  referenceComparison: string;
  nextPractice: string[];
}

export interface CoachingReportViewProps {
  report: CoachingReportData;
  locale: Locale;
}

function buildRadarPolygon(dimensions: ReportDimension[]): string {
  const cx = 100;
  const cy = 100;
  const maxR = 72;
  return dimensions
    .map((dim, idx) => {
      const angle = (Math.PI * 2 * idx) / dimensions.length - Math.PI / 2;
      const ratio = Math.max(0, Math.min(5, dim.score)) / 5;
      const x = cx + Math.cos(angle) * maxR * ratio;
      const y = cy + Math.sin(angle) * maxR * ratio;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");
}

export function CoachingReportView({ report, locale }: CoachingReportViewProps) {
  const [selectedMoment, setSelectedMoment] = useState<ReportMoment | null>(null);

  return (
    <div className="mx-auto max-w-5xl space-y-6 px-6 py-8 text-primary">
      <header className="flex flex-wrap items-center justify-between gap-4 rounded-md border border-subtle bg-surface p-5">
        <div>
          <h1 className="text-xl font-semibold">
            {report.scenarioTitle} · {report.level}
          </h1>
          <p className="mt-1 text-sm text-muted">{report.summaryMd}</p>
        </div>
        <div className="text-right">
          <div className="text-xs text-muted">Genel Skor</div>
          <div className="font-mono text-2xl font-bold text-accent tabular-nums">
            {report.overallScore.toFixed(1)} / 5.0
          </div>
        </div>
      </header>

      <div className="grid gap-6 md:grid-cols-2">
        <section className="rounded-md border border-subtle bg-surface p-5">
          <h2 className="mb-4 text-sm font-semibold">{t(locale, "radarTitle")}</h2>
          <div className="flex items-center gap-6">
            <svg
              aria-label={t(locale, "radarTitle")}
              viewBox="0 0 200 200"
              className="h-44 w-44 shrink-0"
            >
              <circle cx="100" cy="100" r="72" fill="none" stroke="var(--border)" />
              <circle cx="100" cy="100" r="43" fill="none" stroke="var(--border)" />
              <polygon
                points={buildRadarPolygon(report.dimensions)}
                fill="rgba(91, 140, 255, 0.25)"
                stroke="var(--accent)"
                strokeWidth="2"
              />
            </svg>
            <ul className="flex-1 space-y-2 text-xs">
              {report.dimensions.map((d) => (
                <li key={d.key} className="flex items-center justify-between">
                  <span className="text-muted">{d.label}</span>
                  <span className="font-mono font-semibold tabular-nums">{d.score.toFixed(1)}</span>
                </li>
              ))}
            </ul>
          </div>
        </section>

        <section className="rounded-md border border-subtle bg-surface p-5">
          <h2 className="mb-3 text-sm font-semibold">{t(locale, "evidenceDetail")}</h2>
          {selectedMoment ? (
            <div className="rounded-sm border border-accent/40 bg-canvas p-3 text-xs">
              <div className="mb-1 font-medium text-accent">
                {selectedMoment.title} ({selectedMoment.timestampLabel})
              </div>
              <blockquote className="font-mono leading-relaxed text-primary">
                &ldquo;{selectedMoment.quote}&rdquo;
              </blockquote>
            </div>
          ) : (
            <p className="text-xs text-muted">{t(locale, "selectEvidencePrompt")}</p>
          )}

          <div className="mt-4 space-y-2">
            {report.moments.map((m) => (
              <div
                key={m.evidenceId}
                className="flex items-center justify-between rounded-sm border border-subtle bg-surface-elevated px-3 py-2 text-xs"
              >
                <span>
                  <span className="mr-2 font-mono text-muted tabular-nums">
                    {m.timestampLabel}
                  </span>
                  {m.title}
                </span>
                <button
                  type="button"
                  onClick={() => setSelectedMoment(m)}
                  className="flex items-center gap-1 rounded-sm border border-accent/40 bg-accent/10 px-2 py-0.5 font-mono text-accent hover:bg-accent/20"
                >
                  {m.evidenceType === "code_snapshot" ? (
                    <FileCode2 className="h-3 w-3" aria-hidden="true" />
                  ) : (
                    <MessageSquareText className="h-3 w-3" aria-hidden="true" />
                  )}
                  <span>{m.chipLabel}</span>
                </button>
              </div>
            ))}
          </div>
        </section>
      </div>

      <section className="grid gap-6 md:grid-cols-2">
        <div className="rounded-md border border-subtle bg-surface p-5">
          <h2 className="mb-2 text-sm font-semibold">{t(locale, "missedEdgeCases")}</h2>
          <ul className="space-y-1.5 text-xs text-muted">
            {report.missedEdgeCases.map((item) => (
              <li key={item}>• {item}</li>
            ))}
          </ul>
          <h3 className="mt-4 text-xs font-semibold text-primary">
            {t(locale, "referenceComparison")}
          </h3>
          <p className="mt-1 text-xs leading-relaxed text-muted">{report.referenceComparison}</p>
        </div>

        <div className="rounded-md border border-subtle bg-surface p-5">
          <h2 className="mb-3 flex items-center gap-1.5 text-sm font-semibold">
            <Sparkles className="h-4 w-4 text-accent" aria-hidden="true" />
            <span>{t(locale, "nextPractice")}</span>
          </h2>
          <div className="flex flex-wrap gap-2">
            {report.nextPractice.map((topic) => (
              <span
                key={topic}
                className="rounded-sm border border-subtle bg-surface-elevated px-3 py-1.5 text-xs text-primary"
              >
                {topic}
              </span>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
