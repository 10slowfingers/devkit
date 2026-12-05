import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { InterviewerPresence, type AgentVisualState } from "@/components/InterviewerPresence";

describe("InterviewerPresence", () => {
  it.each<[AgentVisualState, string]>([
    ["listening", "Dinliyor"],
    ["thinking", "Düşünüyor"],
    ["speaking", "Konuşuyor"],
    ["waiting_typing", "Yazmanı bekliyor"],
    ["muted", "Sessizde"],
  ])("renders icon + text label and aria-live region for state %s", (state, label) => {
    const { container } = render(
      <InterviewerPresence
        state={state}
        locale="tr"
        micMuted={state === "muted"}
        captionsOpen={true}
        onToggleMic={vi.fn()}
        onToggleCaptions={vi.fn()}
      />,
    );

    const live = container.querySelector('[aria-live="polite"]');
    expect(live).not.toBeNull();
    expect(live?.textContent).toContain(label);
    const svg = container.querySelector('svg[aria-hidden="true"]');
    expect(svg).not.toBeNull();
  });

  it("toggles microphone and captions buttons with aria-pressed", () => {
    const onToggleMic = vi.fn();
    const onToggleCaptions = vi.fn();
    render(
      <InterviewerPresence
        state="listening"
        locale="tr"
        micMuted={false}
        captionsOpen={true}
        onToggleMic={onToggleMic}
        onToggleCaptions={onToggleCaptions}
      />,
    );

    const micBtn = screen.getByRole("button", { name: /mikrofon/i });
    const ccBtn = screen.getByRole("button", { name: /altyazı/i });

    expect(micBtn).toHaveAttribute("aria-pressed", "false");
    expect(ccBtn).toHaveAttribute("aria-pressed", "true");

    fireEvent.click(micBtn);
    fireEvent.click(ccBtn);
    expect(onToggleMic).toHaveBeenCalledTimes(1);
    expect(onToggleCaptions).toHaveBeenCalledTimes(1);
  });
});
