from dataclasses import dataclass, field
from typing import Any


@dataclass
class RollingContext:
    last_code_snippet: str = ""
    last_test_summary: str = ""
    recent_terminal_cmds: list[str] = field(default_factory=list)
    used_hint_levels: list[int] = field(default_factory=list)
    recent_transcripts: list[str] = field(default_factory=list)
    pending_followup_notes: list[str] = field(default_factory=list)


def rehydrate_context(events: list[dict[str, Any]]) -> RollingContext:
    """Rebuild compressed workspace context deterministically from session event stream."""
    ctx = RollingContext()
    for ev in events:
        ev_type = ev.get("type")
        payload = ev.get("payload", {})
        if ev_type in ("code_diff", "code_snapshot"):
            snippet = payload.get("snippet") or payload.get("content") or ""
            if snippet:
                ctx.last_code_snippet = str(snippet)[:1000]
        elif ev_type == "test_run":
            ctx.last_test_summary = (
                f"suite={payload.get('suite', 'public')} "
                f"passed={payload.get('passed', 0)} failed={payload.get('failed', 0)}"
            )
        elif ev_type == "terminal_cmd":
            cmd = str(payload.get("cmd", ""))
            if cmd:
                ctx.recent_terminal_cmds = (ctx.recent_terminal_cmds + [cmd])[-5:]
        elif ev_type == "hint_used":
            lvl = int(payload.get("level", 0))
            if lvl and lvl not in ctx.used_hint_levels:
                ctx.used_hint_levels.append(lvl)
        elif ev_type == "transcript":
            line = f"{payload.get('speaker', 'unknown')}: {payload.get('text', '')}"
            ctx.recent_transcripts = (ctx.recent_transcripts + [line])[-10:]
    return ctx


def build_persona_system_prompt(
    scenario: dict[str, Any],
    ctx: RollingContext,
    language: str,
) -> str:
    """Build interviewer persona prompt without ever reading or leaking reference_solution_ref."""
    persona = scenario.get("persona", {})
    title = scenario.get("title", {}).get(language) or scenario.get("id", "Interview")
    summary = scenario.get("summary", {}).get(language) or ""

    parts = [
        f"Role: {persona.get('role', 'Senior Engineer')} (tone: {persona.get('tone', 'analytical')}).",
        f"Language: {language}. Scenario: {title}.",
        f"Problem Summary: {summary}",
        (
            "Guardrails: Never reveal or write out the full solution. "
            "Only voice hints when triggered via give_hint(level)."
        ),
    ]
    if ctx.last_test_summary:
        parts.append(f"Latest Test Result: {ctx.last_test_summary}")
    if ctx.last_code_snippet:
        parts.append(f"Latest Code Excerpt:\n{ctx.last_code_snippet[:400]}")
    if ctx.recent_terminal_cmds:
        parts.append(f"Recent Terminal Commands: {', '.join(ctx.recent_terminal_cmds)}")
    if ctx.used_hint_levels:
        parts.append(f"Hints Already Used: {ctx.used_hint_levels}")
    if ctx.pending_followup_notes:
        parts.append(f"Follow-up Notes: {' | '.join(ctx.pending_followup_notes[-3:])}")
    return "\n".join(parts)
