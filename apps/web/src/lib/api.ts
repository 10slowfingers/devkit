import type { CoachingReportData } from "@/components/CoachingReportView";
import type { Locale } from "@/lib/i18n";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export interface ScenarioItem {
  id: string;
  version: string;
  mode: "coding" | "behavioral" | "system_design" | "incident";
  title: Record<string, string>;
  languages: Locale[];
  code_languages: string[];
  level: string;
  duration_minutes: number;
  summary: Record<string, string>;
}

export interface CreateSessionOutput {
  session_id: string;
  status: string;
  livekit_url: string;
  livekit_token: string;
  gateway_token: string;
  gateway_wss_url: string;
}

// ponytail: Local Phase 0 fallback allows pure UI demo when services/api is not running.
export const FALLBACK_SCENARIOS: ScenarioItem[] = [
  {
    id: "coding-lru-cache-v1",
    version: "1.0.0",
    mode: "coding",
    title: {
      tr: "O(1) LRU Cache Tasarımı ve Sınır Durumları",
      en: "O(1) LRU Cache Design & Edge Cases",
    },
    languages: ["tr", "en"],
    code_languages: ["python", "typescript"],
    level: "senior",
    duration_minutes: 45,
    summary: {
      tr: "Sabit kapasiteli bir bellek içi LRU (Least Recently Used) önbelleği O(1) get ve put karmaşıklığıyla gerçekleyin.",
      en: "Implement a fixed-capacity in-memory LRU cache with O(1) get and put time complexity.",
    },
  },
  {
    id: "behavioral-tech-lead-v1",
    version: "1.0.0",
    mode: "behavioral",
    title: {
      tr: "Teknik Liderlik, Mimari Çatışma & Teknik Borç",
      en: "Technical Leadership, Architectural Conflict & Tech Debt",
    },
    languages: ["tr", "en"],
    code_languages: [],
    level: "senior",
    duration_minutes: 30,
    summary: {
      tr: "STAR çerçevesinde karmaşık bir üretim kararını, ekip içi teknik anlaşmazlığı ve teknik borç yönetimini tartışın.",
      en: "Walk through a high-stakes technical decision, engineering disagreement, and tech-debt trade-off using STAR.",
    },
  },
];

export const FALLBACK_REPORT: CoachingReportData = {
  sessionId: "demo-session",
  scenarioTitle: "O(1) LRU Cache Tasarımı",
  level: "Senior",
  overallScore: 4.2,
  summaryMd: "Hash map ve çift yönlü bağlı liste ile O(1) karmaşıklık hedeflendi.",
  dimensions: [
    { key: "problem_decomposition", label: "Problem Ayrıştırma", score: 4.4 },
    { key: "implementation_quality", label: "Kod & Doğrulama", score: 4.1 },
    { key: "tradeoffs_scalability", label: "Trade-off", score: 4.3 },
    { key: "debugging_rca", label: "Hata Ayıklama", score: 4.0 },
    { key: "communication_hints", label: "İletişim", score: 4.2 },
  ],
  moments: [
    {
      timestampLabel: "04:12",
      title: "Gereksinim Netleştirme",
      chipLabel: "Ses 04:12",
      evidenceType: "transcript_segment_id",
      evidenceId: "seg-1",
      quote: "Kapasite <= 0 geldiğinde ValueError fırlatarak fail-fast yapmalıyız.",
    },
    {
      timestampLabel: "27:40",
      title: "O(1) Eviction Uygulaması",
      chipLabel: "Kod #42",
      evidenceType: "code_snapshot",
      evidenceId: "snap-42",
      quote: "self._remove(lru); del self.map[lru.key]",
    },
  ],
  missedEdgeCases: ["Çok iş parçacıklı erişimde RLock stratejisi belirtilmedi."],
  referenceComparison: "Dummy head/tail sentinel düğümleri edge-case dallanmalarını azaltır.",
  nextPractice: ["Concurrent Rate Limiter", "Distributed Lock"],
};

export async function fetchScenarios(): Promise<ScenarioItem[]> {
  try {
    const res = await fetch(`${API_BASE}/v1/scenarios`, { cache: "no-store" });
    if (!res.ok) return FALLBACK_SCENARIOS;
    const body = (await res.json()) as { scenarios?: ScenarioItem[] };
    return body.scenarios?.length ? body.scenarios : FALLBACK_SCENARIOS;
  } catch {
    return FALLBACK_SCENARIOS;
  }
}

export async function createSession(input: {
  scenario_version_id: string;
  mode: string;
  language: Locale;
}): Promise<CreateSessionOutput> {
  try {
    const res = await fetch(`${API_BASE}/v1/sessions`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(input),
    });
    if (res.ok) {
      return (await res.json()) as CreateSessionOutput;
    }
  } catch {
    // Fallback below when backend is offline in standalone UI mode.
  }
  const id = `local-${Date.now()}`;
  return {
    session_id: id,
    status: "active",
    livekit_url: "ws://localhost:7880",
    livekit_token: "local-demo-token",
    gateway_token: "local-gateway-token",
    gateway_wss_url: `ws://localhost:8090/ws/sessions/${id}`,
  };
}

export async function sendClientEvent(
  sessionId: string,
  event: { type: "activity" | "proctoring_flag" | "diagram_diff"; payload: Record<string, unknown> },
): Promise<void> {
  try {
    await fetch(`${API_BASE}/v1/sessions/${sessionId}/events`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...event, client_ts_ms: Date.now() }),
    });
  } catch {
    // Ignore offline telemetry failure in standalone frontend demo.
  }
}

export async function endSession(sessionId: string): Promise<void> {
  try {
    await fetch(`${API_BASE}/v1/sessions/${sessionId}/end`, { method: "POST" });
  } catch {
    // Ignore when backend offline.
  }
}

export async function fetchReport(sessionId: string): Promise<CoachingReportData | null> {
  try {
    const res = await fetch(`${API_BASE}/v1/reports/${sessionId}`, { cache: "no-store" });
    if (res.status === 202) return null;
    if (!res.ok) return { ...FALLBACK_REPORT, sessionId };
    const raw = (await res.json()) as {
      session_id: string;
      overall_score: number;
      summary_md: string;
      rubric_scores?: Array<{
        dimension: string;
        score: number;
        evidence_refs?: Array<{ type: string; id: string; quote: string }>;
      }>;
    };
    return {
      ...FALLBACK_REPORT,
      sessionId: raw.session_id,
      overallScore: raw.overall_score,
      summaryMd: raw.summary_md,
      dimensions: raw.rubric_scores?.length
        ? raw.rubric_scores.map((r) => ({
            key: r.dimension,
            label: r.dimension,
            score: r.score,
          }))
        : FALLBACK_REPORT.dimensions,
    };
  } catch {
    return { ...FALLBACK_REPORT, sessionId };
  }
}
