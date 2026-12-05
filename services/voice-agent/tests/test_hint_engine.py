from pathlib import Path

import yaml

from devkit_voice_agent.hint_engine import HintEngine


def _load_scenario(slug: str) -> dict:
    repo_root = Path(__file__).resolve().parents[3]
    return yaml.safe_load((repo_root / "scenarios" / slug / "scenario.yaml").read_text("utf-8"))


def test_coding_hints_do_not_trigger_before_threshold() -> None:
    scenario = _load_scenario("coding-lru-cache-v1")
    engine = HintEngine()
    assert engine.evaluate(scenario=scenario, events=[], elapsed_minutes=5.0) is None


def test_coding_level1_triggers_and_respects_code_matches_and_used_hints() -> None:
    scenario = _load_scenario("coding-lru-cache-v1")
    engine = HintEngine()

    rule = engine.evaluate(scenario=scenario, events=[], elapsed_minutes=9.0)
    assert rule is not None
    assert rule.level == 1

    # Once candidate defines a Node class, Level 1 must NOT trigger
    events_with_node = [
        {
            "type": "code_diff",
            "payload": {"file": "solution.py", "snippet": "class Node:\n    pass"},
        }
    ]
    assert engine.evaluate(scenario=scenario, events=events_with_node, elapsed_minutes=9.0) is None

    # After Level 1 has been emitted via hint_used, it does not re-trigger; at 17m Level 2 triggers
    events_after_l1 = [{"type": "hint_used", "payload": {"level": 1}}]
    assert engine.evaluate(scenario=scenario, events=events_after_l1, elapsed_minutes=12.0) is None

    rule2 = engine.evaluate(scenario=scenario, events=events_after_l1, elapsed_minutes=17.0)
    assert rule2 is not None
    assert rule2.level == 2


def test_behavioral_star_hint_triggers_unless_action_present() -> None:
    scenario = _load_scenario("behavioral-tech-lead-v1")
    engine = HintEngine()

    rule = engine.evaluate(scenario=scenario, events=[], elapsed_minutes=9.0)
    assert rule is not None
    assert rule.level == 1

    events_with_action = [
        {
            "type": "transcript",
            "payload": {
                "speaker": "candidate",
                "text": "I designed and led the zero-downtime migration myself.",
                "star_tags": ["action"],
            },
        }
    ]
    assert (
        engine.evaluate(scenario=scenario, events=events_with_action, elapsed_minutes=9.0) is None
    )
