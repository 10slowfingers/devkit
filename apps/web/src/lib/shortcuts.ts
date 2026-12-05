export type ShortcutAction =
  | "run_tests"
  | "toggle_mic"
  | "toggle_captions"
  | "focus_terminal"
  | "show_last_hint";

export interface ShortcutKeyLike {
  key: string;
  ctrlKey: boolean;
  metaKey: boolean;
  shiftKey: boolean;
}

/** Match DESIGN.md session shortcuts while avoiding Monaco/xterm conflicts. */
export function matchShortcut(e: ShortcutKeyLike): ShortcutAction | null {
  const mod = e.ctrlKey || e.metaKey;
  if (!mod) {
    return null;
  }
  const lower = e.key.toLowerCase();
  if (lower === "enter" && !e.shiftKey) {
    return "run_tests";
  }
  if (e.key === "`" && !e.shiftKey) {
    return "focus_terminal";
  }
  if (e.shiftKey && lower === "m") {
    return "toggle_mic";
  }
  if (e.shiftKey && lower === "c") {
    return "toggle_captions";
  }
  if (e.shiftKey && lower === "h") {
    return "show_last_hint";
  }
  return null;
}
