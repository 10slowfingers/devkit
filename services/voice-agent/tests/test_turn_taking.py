from devkit_voice_agent.turn_taking import TurnTakingPolicy


def test_typing_activity_extends_silence_threshold_for_4_seconds() -> None:
    policy = TurnTakingPolicy()

    assert policy.current_threshold_ms(now_ms=10_000) == 1200
    assert policy.agent_state(now_ms=10_000) == "listening"

    policy.record_activity(now_ms=10_500, keystrokes_last_4s=12)
    assert policy.current_threshold_ms(now_ms=12_000) == 5500
    assert policy.agent_state(now_ms=12_000) == "waiting_typing"

    # After >4s of no typing activity, threshold reverts to normal 1200ms
    assert policy.current_threshold_ms(now_ms=14_600) == 1200
    assert policy.agent_state(now_ms=14_600) == "listening"


def test_critical_events_trigger_natural_non_accusatory_followups() -> None:
    policy = TurnTakingPolicy()

    test_fail_note = policy.classify_critical_event(
        {
            "type": "test_run",
            "source": "sandbox",
            "payload": {
                "suite": "public",
                "passed": 1,
                "failed": 1,
                "stderr_excerpt": "AssertionError",
            },
        }
    )
    assert test_fail_note is not None

    paste_note = policy.classify_critical_event(
        {
            "type": "proctoring_flag",
            "source": "client",
            "payload": {"kind": "large_paste", "chars": 640, "file": "solution.py"},
        }
    )
    assert paste_note is not None
    lowered = paste_note.lower()
    for banned in ("cheat", "kopya", "violation", "ihlal"):
        assert banned not in lowered
