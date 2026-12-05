"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowRight } from "lucide-react";
import { FALLBACK_SCENARIOS, fetchScenarios, type ScenarioItem } from "@/lib/api";
import type { Locale } from "@/lib/i18n";

const ROLES = ["Backend", "Frontend", "Full-Stack", "SRE/Platform", "Data"];
const LEVELS = ["junior", "mid", "senior", "staff"];

export default function SetupPage() {
  const router = useRouter();
  const [role, setRole] = useState("Backend");
  const [level, setLevel] = useState("senior");
  const [language, setLanguage] = useState<Locale>("tr");
  const [mode, setMode] = useState<"coding" | "behavioral">("coding");
  const [scenarios, setScenarios] = useState<ScenarioItem[]>(FALLBACK_SCENARIOS);
  const [selectedScenario, setSelectedScenario] = useState("coding-lru-cache-v1");

  useEffect(() => {
    void fetchScenarios().then((items) => setScenarios(items));
  }, []);

  const filtered = scenarios.filter((s) => s.mode === mode);
  const activeScenario = filtered[0]?.id ?? selectedScenario;

  const handleContinue = () => {
    const query = new URLSearchParams({
      scenario: activeScenario,
      mode,
      language,
      level,
      role,
    });
    router.push(`/lobby?${query.toString()}`);
  };

  return (
    <div className="mx-auto max-w-3xl px-6 py-10">
      <div className="mb-6 flex items-center justify-between">
        <Link href="/" className="text-sm font-semibold text-primary">
          ● DevKit
        </Link>
        <span className="text-xs text-muted">Faz 0 Kurulum Sihirbazı</span>
      </div>

      <h1 className="mb-6 text-2xl font-semibold">Yeni Mülakat Başlat</h1>

      <div className="space-y-6 rounded-md border border-subtle bg-surface p-6 text-sm">
        <div>
          <label className="mb-2 block text-xs font-semibold text-muted">1. Hedef Rol</label>
          <div className="flex flex-wrap gap-2">
            {ROLES.map((item) => (
              <button
                key={item}
                type="button"
                onClick={() => setRole(item)}
                className={`rounded-sm border px-3 py-1.5 text-xs ${
                  role === item
                    ? "border-accent bg-accent/20 text-primary"
                    : "border-subtle bg-canvas text-muted"
                }`}
              >
                {item}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="mb-2 block text-xs font-semibold text-muted">2. Seviye</label>
          <div className="flex flex-wrap gap-2">
            {LEVELS.map((lv) => (
              <button
                key={lv}
                type="button"
                onClick={() => setLevel(lv)}
                className={`rounded-sm border px-3 py-1.5 text-xs capitalize ${
                  level === lv
                    ? "border-accent bg-accent/20 text-primary"
                    : "border-subtle bg-canvas text-muted"
                }`}
              >
                {lv}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="mb-2 block text-xs font-semibold text-muted">3. Mülakat Dili</label>
          <div className="flex gap-2">
            {(["tr", "en"] as const).map((lang) => (
              <button
                key={lang}
                type="button"
                onClick={() => setLanguage(lang)}
                className={`rounded-sm border px-3 py-1.5 text-xs ${
                  language === lang
                    ? "border-accent bg-accent/20 text-primary"
                    : "border-subtle bg-canvas text-muted"
                }`}
              >
                {lang === "tr" ? "Türkçe (TR)" : "English (EN)"}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="mb-2 block text-xs font-semibold text-muted">4. Mod</label>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => {
                setMode("coding");
                setSelectedScenario("coding-lru-cache-v1");
              }}
              className={`rounded-sm border px-3 py-1.5 text-xs ${
                mode === "coding"
                  ? "border-accent bg-accent/20 text-primary"
                  : "border-subtle bg-canvas text-muted"
              }`}
            >
              Live Coding
            </button>
            <button
              type="button"
              onClick={() => {
                setMode("behavioral");
                setSelectedScenario("behavioral-tech-lead-v1");
              }}
              className={`rounded-sm border px-3 py-1.5 text-xs ${
                mode === "behavioral"
                  ? "border-accent bg-accent/20 text-primary"
                  : "border-subtle bg-canvas text-muted"
              }`}
            >
              Behavioral (2D)
            </button>
            <button
              type="button"
              disabled
              className="cursor-not-allowed rounded-sm border border-subtle bg-canvas px-3 py-1.5 text-xs text-muted opacity-50"
            >
              System Design (Faz 1)
            </button>
            <button
              type="button"
              disabled
              className="cursor-not-allowed rounded-sm border border-subtle bg-canvas px-3 py-1.5 text-xs text-muted opacity-50"
            >
              Incident ER (Faz 2)
            </button>
          </div>
        </div>

        <div>
          <label htmlFor="scenario-select" className="mb-2 block text-xs font-semibold text-muted">
            5. Senaryo
          </label>
          <select
            id="scenario-select"
            value={activeScenario}
            onChange={(e) => setSelectedScenario(e.target.value)}
            className="w-full rounded-sm border border-subtle bg-canvas px-3 py-2 text-xs text-primary"
          >
            {filtered.map((s) => (
              <option key={s.id} value={s.id}>
                {s.title[language] ?? s.id} ({s.duration_minutes} dk)
              </option>
            ))}
          </select>
        </div>

        <div className="flex justify-end pt-2">
          <button
            type="button"
            onClick={handleContinue}
            className="inline-flex items-center gap-2 rounded-sm bg-accent px-4 py-2 text-xs font-medium text-canvas"
          >
            <span>Lobi ve Cihaz Kontrolüne Geç</span>
            <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
          </button>
        </div>
      </div>
    </div>
  );
}
