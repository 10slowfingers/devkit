"use client";

import { Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { LobbyView } from "@/components/LobbyView";
import { createSession, FALLBACK_SCENARIOS } from "@/lib/api";
import type { Locale } from "@/lib/i18n";

function LobbyContent() {
  const router = useRouter();
  const params = useSearchParams();
  const scenarioId = params.get("scenario") ?? "coding-lru-cache-v1";
  const mode = params.get("mode") ?? "coding";
  const language = (params.get("language") === "en" ? "en" : "tr") as Locale;
  const level = params.get("level") ?? "senior";

  const scenario = FALLBACK_SCENARIOS.find((s) => s.id === scenarioId) ?? FALLBACK_SCENARIOS[0];

  const handleStart = async () => {
    const created = await createSession({
      scenario_version_id: scenarioId,
      mode,
      language,
    });
    const nextParams = new URLSearchParams({
      mode,
      language,
      level,
      scenario: scenarioId,
    });
    router.push(`/session/${created.session_id}?${nextParams.toString()}`);
  };

  return (
    <LobbyView
      locale={language}
      scenarioTitle={scenario.title[language] ?? scenario.id}
      mode={mode}
      level={level}
      durationMinutes={scenario.duration_minutes}
      onStart={() => void handleStart()}
    />
  );
}

export default function LobbyPage() {
  return (
    <Suspense fallback={<div className="p-8 text-sm text-muted">Lobi yükleniyor...</div>}>
      <LobbyContent />
    </Suspense>
  );
}
