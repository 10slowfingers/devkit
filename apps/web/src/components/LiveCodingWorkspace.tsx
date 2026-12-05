"use client";

import { useEffect, useRef, useState, type ClipboardEvent } from "react";
import { CheckCircle2, ChevronDown, ChevronRight, FileCode2, Play, Terminal } from "lucide-react";
import { HintToast, type ActiveHint } from "@/components/HintToast";
import { InterviewerPresence, type AgentVisualState } from "@/components/InterviewerPresence";
import { SessionTopBar } from "@/components/SessionTopBar";
import { t, type Locale } from "@/lib/i18n";
import { matchShortcut } from "@/lib/shortcuts";

export interface ClientTelemetryEvent {
  type: "activity" | "proctoring_flag";
  payload: Record<string, unknown>;
}

export interface LiveCodingWorkspaceProps {
  sessionId: string;
  scenarioTitle: string;
  level: string;
  locale: Locale;
  problemMarkdown: string;
  initialFiles: Record<string, string>;
  activeHint?: ActiveHint | null;
  onTelemetryEvent?: (event: ClientTelemetryEvent) => void;
  onEndSession: () => void;
}

export function LiveCodingWorkspace({
  scenarioTitle,
  level,
  locale,
  problemMarkdown,
  initialFiles,
  activeHint = null,
  onTelemetryEvent,
  onEndSession,
}: LiveCodingWorkspaceProps) {
  const fileNames = Object.keys(initialFiles);
  const [activeFile, setActiveFile] = useState(fileNames[0] ?? "solution.py");
  const [files, setFiles] = useState<Record<string, string>>(initialFiles);
  const [agentState, setAgentState] = useState<AgentVisualState>("listening");
  const [micMuted, setMicMuted] = useState(false);
  const [captionsOpen, setCaptionsOpen] = useState(true);
  const [problemOpen, setProblemOpen] = useState(true);
  const [bottomTab, setBottomTab] = useState<"terminal" | "tests" | "output">("tests");
  const [terminalOutput, setTerminalOutput] = useState("$ pytest -q\n2 passed in 0.04s");
  const [hint, setHint] = useState<ActiveHint | null>(activeHint);
  const terminalInputRef = useRef<HTMLInputElement | null>(null);
  const typingTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    setHint(activeHint);
  }, [activeHint]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const action = matchShortcut(e);
      if (!action) return;
      e.preventDefault();
      if (action === "run_tests") {
        setBottomTab("tests");
        setTerminalOutput("$ pytest -q\n2 passed in 0.04s");
      } else if (action === "toggle_mic") {
        setMicMuted((m) => !m);
      } else if (action === "toggle_captions") {
        setCaptionsOpen((c) => !c);
      } else if (action === "focus_terminal") {
        setBottomTab("terminal");
        terminalInputRef.current?.focus();
      } else if (action === "show_last_hint" && activeHint) {
        setHint(activeHint);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [activeHint]);

  const handleCodeChange = (nextCode: string) => {
    setFiles((prev) => ({ ...prev, [activeFile]: nextCode }));
    setAgentState("waiting_typing");
    onTelemetryEvent?.({ type: "activity", payload: { keystrokes_last_4s: 1 } });

    if (typingTimerRef.current) clearTimeout(typingTimerRef.current);
    typingTimerRef.current = setTimeout(() => {
      setAgentState(micMuted ? "muted" : "listening");
    }, 4000);
  };

  const handlePaste = (e: ClipboardEvent<HTMLTextAreaElement>) => {
    const pasted = e.clipboardData?.getData("text") ?? "";
    if (pasted.length > 80) {
      // Server/worker turns this into a natural verbal follow-up without accusing the candidate in UI.
      onTelemetryEvent?.({
        type: "proctoring_flag",
        payload: { kind: "large_paste", chars: pasted.length, file: activeFile },
      });
    }
  };

  const toggleMic = () => {
    setMicMuted((prev) => {
      const next = !prev;
      setAgentState(next ? "muted" : "listening");
      return next;
    });
  };

  const currentContent = files[activeFile] ?? "";
  const lineCount = Math.max(currentContent.split("\n").length, 1);

  return (
    <div className="flex h-screen flex-col overflow-hidden bg-canvas text-primary">
      <SessionTopBar
        modeLabel="Live Coding"
        scenarioTitle={scenarioTitle}
        level={level}
        remainingLabel="42:15"
        hintCount={hint ? hint.level : 0}
        locale={locale}
        onEndSession={onEndSession}
      />

      <main className="grid flex-1 grid-cols-[200px_1fr_290px] overflow-hidden">
        {/* Left FileTree */}
        <aside className="border-r border-subtle bg-surface p-3">
          <h2 className="mb-2 text-xs font-semibold uppercase tracking-wide text-muted">
            {t(locale, "files")}
          </h2>
          <ul className="space-y-1 text-sm">
            {fileNames.map((name) => (
              <li key={name}>
                <button
                  type="button"
                  onClick={() => setActiveFile(name)}
                  className={`flex w-full items-center gap-2 rounded-sm px-2 py-1 text-left font-mono text-xs ${
                    name === activeFile
                      ? "bg-surface-elevated text-primary"
                      : "text-muted hover:text-primary"
                  }`}
                >
                  <FileCode2 className="h-3.5 w-3.5 text-accent" aria-hidden="true" />
                  <span>{name}</span>
                </button>
              </li>
            ))}
          </ul>
        </aside>

        {/* Center IDE + Bottom Terminal/Tests (>75% with FileTree) */}
        <section className="flex flex-col overflow-hidden">
          <div className="flex items-center justify-between border-b border-subtle bg-surface px-3 py-1.5 text-xs">
            <span className="font-mono text-primary">{activeFile}</span>
          </div>

          {/* ponytail: Upgrade textarea editor to @monaco-editor/react while keeping WSS /fs sync and paste telemetry. */}
          <div className="flex flex-1 overflow-auto bg-canvas font-mono text-sm">
            <div
              aria-hidden="true"
              className="select-none border-r border-subtle bg-surface px-3 py-3 text-right text-xs leading-6 text-muted tabular-nums"
            >
              {Array.from({ length: lineCount }, (_, i) => (
                <div key={i}>{i + 1}</div>
              ))}
            </div>
            <textarea
              aria-label="Kod Editörü"
              value={currentContent}
              onChange={(e) => handleCodeChange(e.target.value)}
              onPaste={handlePaste}
              spellCheck={false}
              className="h-full w-full resize-none bg-canvas p-3 font-mono text-sm leading-6 text-primary outline-none"
            />
          </div>

          <div className="h-44 border-t border-subtle bg-surface">
            <div className="flex items-center justify-between border-b border-subtle px-3 py-1.5 text-xs">
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => setBottomTab("terminal")}
                  className={`flex items-center gap-1 rounded-sm px-2 py-1 ${
                    bottomTab === "terminal" ? "bg-surface-elevated text-primary" : "text-muted"
                  }`}
                >
                  <Terminal className="h-3.5 w-3.5" aria-hidden="true" />
                  <span>{t(locale, "terminal")}</span>
                </button>
                <button
                  type="button"
                  onClick={() => setBottomTab("tests")}
                  className={`flex items-center gap-1 rounded-sm px-2 py-1 ${
                    bottomTab === "tests" ? "bg-surface-elevated text-primary" : "text-muted"
                  }`}
                >
                  <CheckCircle2 className="h-3.5 w-3.5 text-status-success" aria-hidden="true" />
                  <span>{t(locale, "tests")} 2/2</span>
                </button>
                <button
                  type="button"
                  onClick={() => setBottomTab("output")}
                  className={`rounded-sm px-2 py-1 ${
                    bottomTab === "output" ? "bg-surface-elevated text-primary" : "text-muted"
                  }`}
                >
                  {t(locale, "output")}
                </button>
              </div>
              <button
                type="button"
                onClick={() => {
                  setBottomTab("tests");
                  setTerminalOutput("$ pytest -q\n2 passed in 0.04s");
                }}
                className="flex items-center gap-1 rounded-sm bg-accent/20 px-2.5 py-1 text-accent hover:bg-accent/30"
              >
                <Play className="h-3 w-3" aria-hidden="true" />
                <span>Ctrl+Enter · {t(locale, "runTests")}</span>
              </button>
            </div>
            <div className="p-3 font-mono text-xs text-primary">
              <pre className="whitespace-pre-wrap text-muted">{terminalOutput}</pre>
              {bottomTab === "terminal" ? (
                <input
                  ref={terminalInputRef}
                  aria-label="Terminal komutu"
                  placeholder="$ pytest -q"
                  className="mt-2 w-full bg-transparent text-primary outline-none"
                />
              ) : null}
            </div>
          </div>
        </section>

        {/* Right Interviewer PiP + Problem + Captions */}
        <aside className="flex flex-col gap-3 overflow-y-auto border-l border-subtle bg-surface p-3">
          <InterviewerPresence
            state={agentState}
            locale={locale}
            micMuted={micMuted}
            captionsOpen={captionsOpen}
            onToggleMic={toggleMic}
            onToggleCaptions={() => setCaptionsOpen((c) => !c)}
          />

          <div className="rounded-md border border-subtle bg-canvas p-3">
            <button
              type="button"
              onClick={() => setProblemOpen((o) => !o)}
              className="flex w-full items-center justify-between text-xs font-semibold text-primary"
            >
              <span>{t(locale, "problem")}</span>
              {problemOpen ? (
                <ChevronDown className="h-3.5 w-3.5" aria-hidden="true" />
              ) : (
                <ChevronRight className="h-3.5 w-3.5" aria-hidden="true" />
              )}
            </button>
            {problemOpen ? (
              <p className="mt-2 text-xs leading-relaxed text-muted">{problemMarkdown}</p>
            ) : null}
          </div>

          {captionsOpen ? (
            <div className="rounded-md border border-subtle bg-canvas p-3 text-xs">
              <div className="mb-1 font-semibold text-muted">{t(locale, "captions")}</div>
              <p className="leading-relaxed text-primary">
                <span className="font-medium text-accent">Mülakatçı:</span>{" "}
                {locale === "tr"
                  ? "Veri yapını seçerken O(1) karmaşıklığı nasıl koruyacağını sesli paylaşabilirsin."
                  : "Feel free to walk through how you keep both get and put at O(1)."}
              </p>
            </div>
          ) : null}
        </aside>
      </main>

      <HintToast hint={hint} locale={locale} onDismiss={() => setHint(null)} />
    </div>
  );
}
