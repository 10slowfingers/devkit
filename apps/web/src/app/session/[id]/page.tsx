"use client";

import { Suspense } from "react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import { BehavioralWorkspace } from "@/components/BehavioralWorkspace";
import { DesktopGuard } from "@/components/DesktopGuard";
import { LiveCodingWorkspace } from "@/components/LiveCodingWorkspace";
import { endSession, sendClientEvent } from "@/lib/api";
import type { Locale } from "@/lib/i18n";

const STARTER_FILES = {
  "solution.py": `class LRUCache:\n    """Fixed-capacity LRU cache supporting O(1) get and put."""\n\n    def __init__(self, capacity: int) -> None:\n        self.capacity = capacity\n\n    def get(self, key: int) -> int:\n        raise NotImplementedError\n\n    def put(self, key: int, value: int) -> None:\n        raise NotImplementedError\n`,
  "test_public.py": `from solution import LRUCache\n\ndef test_basic_get_put_and_eviction() -> None:\n    cache = LRUCache(2)\n    cache.put(1, 10)\n    cache.put(2, 20)\n    assert cache.get(1) == 10\n`,
};

function SessionContent() {
  const params = useParams<{ id: string }>();
  const search = useSearchParams();
  const router = useRouter();

  const sessionId = params.id;
  const mode = search.get("mode") ?? "coding";
  const locale = (search.get("language") === "en" ? "en" : "tr") as Locale;
  const level = search.get("level") ?? "Senior";

  const handleEnd = async () => {
    await endSession(sessionId);
    router.push(`/session/${sessionId}/grading?language=${locale}`);
  };

  if (mode === "behavioral") {
    return (
      <DesktopGuard locale={locale}>
        <BehavioralWorkspace
          scenarioTitle="Teknik Liderlik & Teknik Borç"
          level={level}
          locale={locale}
          onEndSession={() => void handleEnd()}
        />
      </DesktopGuard>
    );
  }

  return (
    <DesktopGuard locale={locale}>
      <LiveCodingWorkspace
        sessionId={sessionId}
        scenarioTitle="O(1) LRU Cache Tasarımı"
        level={level}
        locale={locale}
        problemMarkdown="Sabit kapasiteli bir LRU Cache yapısını O(1) get ve put karmaşıklığı ile gerçekleyin."
        initialFiles={STARTER_FILES}
        onTelemetryEvent={(ev) => void sendClientEvent(sessionId, ev)}
        onEndSession={() => void handleEnd()}
      />
    </DesktopGuard>
  );
}

export default function SessionPage() {
  return (
    <Suspense fallback={<div className="p-8 text-sm text-muted">Oturum yükleniyor...</div>}>
      <SessionContent />
    </Suspense>
  );
}
