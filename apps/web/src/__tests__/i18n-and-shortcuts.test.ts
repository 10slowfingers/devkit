import { describe, expect, it } from "vitest";
import { formatUpper } from "@/lib/i18n";
import { matchShortcut } from "@/lib/shortcuts";

describe("i18n locale-aware casing and keyboard shortcuts", () => {
  it("applies TR and EN locale-aware uppercase without i/I bugs", () => {
    expect(formatUpper("ipucu ve istatistik", "tr")).toBe("İPUCU VE İSTATİSTİK");
    expect(formatUpper("istanbul", "en")).toBe("ISTANBUL");
  });

  it("matches all 5 DESIGN.md session keyboard shortcuts", () => {
    expect(matchShortcut({ key: "Enter", ctrlKey: true, shiftKey: false, metaKey: false })).toBe(
      "run_tests",
    );
    expect(matchShortcut({ key: "M", ctrlKey: true, shiftKey: true, metaKey: false })).toBe(
      "toggle_mic",
    );
    expect(matchShortcut({ key: "c", ctrlKey: true, shiftKey: true, metaKey: false })).toBe(
      "toggle_captions",
    );
    expect(matchShortcut({ key: "`", ctrlKey: true, shiftKey: false, metaKey: false })).toBe(
      "focus_terminal",
    );
    expect(matchShortcut({ key: "H", ctrlKey: true, shiftKey: true, metaKey: false })).toBe(
      "show_last_hint",
    );
  });
});
