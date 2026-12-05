from pathlib import Path

import yaml

from devkit_voice_agent.context_builder import build_persona_system_prompt, rehydrate_context
from devkit_voice_agent.worker import (
    AgentSessionController,
    InMemoryAgentStream,
    ListDataChannelSink,
)


def _load_coding_scenario() -> tuple[dict, str]:
    repo_root = Path(__file__).resolve().parents[3]
    scenario = yaml.safe_load(
        (repo_root / "scenarios" / "coding-lru-cache-v1" / "scenario.yaml").read_text("utf-8")
    )
    solution_text = (
        repo_root / "scenarios" / "coding-lru-cache-v1" / "solutions" / "coding-lru-cache-v1.md"
    ).read_text("utf-8")
    return scenario, solution_text


def test_persona_prompt_never_leaks_reference_solution() -> None:
    scenario, solution_text = _load_coding_scenario()
    ctx = rehydrate_context([])
    prompt = build_persona_system_prompt(scenario, ctx, language="tr")

    assert "reference_solution_ref" not in prompt
    assert "solutions/coding-lru-cache-v1.md" not in prompt
    assert "dummy `head` and `tail` sentinel" not in prompt
    assert "sentinel nodes" not in prompt
    assert solution_text[:40] not in prompt


def test_controller_rehydrates_from_stream_and_emits_hints() -> None:
    scenario, _ = _load_coding_scenario()
    stream = InMemoryAgentStream()
    sink = ListDataChannelSink()

    # Pre-existing session events before worker restart
    stream.append(
        session_id="sess-va-1",
        source="sandbox",
        event_type="code_diff",
        payload={"file": "solution.py", "snippet": "class LRUCache:\n pass"},
    )
    stream.append(
        session_id="sess-va-1",
        source="agent",
        event_type="hint_used",
        payload={"level": 1, "nudge": "already given"},
    )

    controller = AgentSessionController(
        session_id="sess-va-1",
        scenario=scenario,
        language="tr",
        stream=stream,
        data_channel=sink,
    )
    controller.rehydrate()

    # Level 1 already used in stream, so at 9m it must NOT repeat
    assert controller.tick_hints(elapsed_minutes=9.0) is None
    # At 17m Level 2 triggers and emits hint_used + Data Channel hint_shown
    hint2 = controller.tick_hints(elapsed_minutes=17.0)
    assert hint2 is not None
    assert hint2.level == 2

    all_events = stream.read_all("sess-va-1")
    assert all_events[-1]["source"] == "agent"
    assert all_events[-1]["type"] == "hint_used"
    assert all_events[-1]["payload"]["level"] == 2

    assert any(msg.get("kind") == "hint_shown" and msg.get("level") == 2 for msg in sink.messages)
