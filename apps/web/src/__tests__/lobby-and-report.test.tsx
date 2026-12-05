import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { CoachingReportView, type CoachingReportData } from "@/components/CoachingReportView";
import { LobbyView } from "@/components/LobbyView";

describe("LobbyView & CoachingReportView", () => {
  it("keeps start button disabled until KVKK consent and device check pass", () => {
    const onStart = vi.fn();
    render(
      <LobbyView
        locale="tr"
        scenarioTitle="O(1) LRU Cache Tasarımı"
        mode="coding"
        level="senior"
        durationMinutes={45}
        onStart={onStart}
      />,
    );

    const startBtn = screen.getByRole("button", { name: /Mülakata Başla/i });
    expect(startBtn).toBeDisabled();

    fireEvent.click(screen.getByRole("button", { name: /Mikrofonu Doğrula/i }));
    expect(startBtn).toBeDisabled();

    fireEvent.click(screen.getByRole("checkbox"));
    expect(startBtn).toBeEnabled();

    fireEvent.click(startBtn);
    expect(onStart).toHaveBeenCalledTimes(1);
  });

  it("renders 5-axis RubricRadar and reveals verbatim quote on EvidenceChip click", () => {
    const report: CoachingReportData = {
      sessionId: "sess-rep-1",
      scenarioTitle: "LRU Cache",
      level: "Senior",
      overallScore: 4.2,
      summaryMd: "O(1) erişim ve güncelleme doğru kurgulandı.",
      dimensions: [
        { key: "problem_decomposition", label: "Problem Ayrıştırma", score: 4.5 },
        { key: "implementation_quality", label: "Kod & Doğrulama", score: 4.1 },
        { key: "tradeoffs_scalability", label: "Trade-off", score: 4.3 },
        { key: "debugging_rca", label: "Hata Ayıklama", score: 4.0 },
        { key: "communication_hints", label: "İletişim", score: 4.1 },
      ],
      moments: [
        {
          timestampLabel: "04:12",
          title: "Kapasite netleştirmesi",
          chipLabel: "Ses 04:12",
          evidenceType: "transcript_segment_id",
          evidenceId: "seg-1",
          quote: "Sıfır kapasite geldiğinde ValueError fırlatmalıyız.",
        },
        {
          timestampLabel: "27:40",
          title: "Edge case yakalama",
          chipLabel: "Kod #42",
          evidenceType: "code_snapshot",
          evidenceId: "snap-42",
          quote: "if capacity <= 0: raise ValueError",
        },
      ],
      missedEdgeCases: ["Eşzamanlı erişimde kilit stratejisi belirtilmedi."],
      referenceComparison: "Dummy head/tail sentinel düğümleri kodu sadeleştirir.",
      nextPractice: ["Concurrent Rate Limiter", "Distributed Lock"],
    };

    render(<CoachingReportView report={report} locale="tr" />);

    expect(screen.getByLabelText(/Yetkinlik Radarı/i)).toBeInTheDocument();
    expect(screen.getByText(/Problem Ayrıştırma/i)).toBeInTheDocument();
    expect(screen.getByText(/Kod & Doğrulama/i)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Kod #42/i }));
    expect(screen.getByText(/if capacity <= 0: raise ValueError/i)).toBeInTheDocument();
  });
});
