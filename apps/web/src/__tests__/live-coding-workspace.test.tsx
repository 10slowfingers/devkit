import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { DesktopGuard } from "@/components/DesktopGuard";
import { LiveCodingWorkspace } from "@/components/LiveCodingWorkspace";

describe("DesktopGuard & LiveCodingWorkspace invariants", () => {
  it("blocks active interview workspace below 1280px and renders above", () => {
    const { rerender } = render(
      <DesktopGuard viewportWidth={1024} locale="tr">
        <div data-testid="ws-child">workspace</div>
      </DesktopGuard>,
    );
    expect(screen.queryByTestId("ws-child")).toBeNull();
    expect(screen.getByText(/1280 px/i)).toBeInTheDocument();

    rerender(
      <DesktopGuard viewportWidth={1440} locale="tr">
        <div data-testid="ws-child">workspace</div>
      </DesktopGuard>,
    );
    expect(screen.getByTestId("ws-child")).toBeInTheDocument();
  });

  it("hides scores, enters waiting_typing on typing, emits silent paste telemetry, and displays hints", () => {
    const onTelemetryEvent = vi.fn();
    const onEnd = vi.fn();
    const { container } = render(
      <LiveCodingWorkspace
        sessionId="sess-ui-1"
        scenarioTitle="LRU Cache"
        level="Senior"
        locale="tr"
        problemMarkdown="Sabit kapasiteli bir **LRU Cache** gerçekleyin."
        initialFiles={{
          "solution.py": "class LRUCache:\n    pass\n",
          "test_public.py": "def test_basic():\n    assert True\n",
        }}
        activeHint={{ level: 1, nudge: "Hash map ile çift yönlü liste kullanmayı düşündün mü?" }}
        onTelemetryEvent={onTelemetryEvent}
        onEndSession={onEnd}
      />,
    );

    // No scores or hiring decisions may be shown during active interview
    const text = container.textContent ?? "";
    expect(text).not.toMatch(/Overall Score|\/ 5\.0|Strong Hire|No Hire/i);

    // Hint count in top bar + assertive toast
    expect(screen.getByText(/İpucu 1\/3/i)).toBeInTheDocument();
    const toast = screen.getByRole("status");
    expect(toast).toHaveTextContent(/Hash map ile çift yönlü liste/i);

    // Typing updates InterviewerPresence to waiting_typing
    const editor = screen.getByLabelText(/kod editörü/i);
    fireEvent.change(editor, { target: { value: "class LRUCache:\n    def get(self, k): return -1" } });
    expect(screen.getByText(/Yazmanı bekliyor/i)).toBeInTheDocument();

    // Large paste (>80 chars) emits client proctoring_flag silently with zero accusatory UI
    const pasted = "a".repeat(120);
    fireEvent.paste(editor, {
      clipboardData: { getData: () => pasted },
    });
    expect(onTelemetryEvent).toHaveBeenCalledWith(
      expect.objectContaining({
        type: "proctoring_flag",
        payload: expect.objectContaining({ kind: "large_paste", chars: 120 }),
      }),
    );
    expect(container.textContent).not.toMatch(/kopya|hile|yasak|ihlal/i);
  });
});
