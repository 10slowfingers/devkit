from typing import Any

from devkit_grader.models import DeterministicMetrics


def extract_deterministic_metrics(events: list[dict[str, Any]]) -> DeterministicMetrics:
    """Extract objective, non-LLM metrics from the session event stream."""
    public_passed = 0
    public_total = 0
    hidden_passed = 0
    hidden_total = 0
    terminal_count = 0
    code_diff_count = 0
    hints_used = 0
    proctoring_flags = 0

    for ev in events:
        ev_type = ev.get("type")
        payload = ev.get("payload", {})
        if ev_type == "test_run":
            passed = int(payload.get("passed", 0))
            failed = int(payload.get("failed", 0))
            suite = payload.get("suite", "public")
            if suite == "hidden":
                hidden_passed = passed
                hidden_total = passed + failed
            else:
                public_passed = passed
                public_total = passed + failed
        elif ev_type == "terminal_cmd":
            terminal_count += 1
        elif ev_type == "code_diff":
            code_diff_count += 1
        elif ev_type == "hint_used":
            hints_used += 1
        elif ev_type == "proctoring_flag":
            proctoring_flags += 1

    hidden_rate = (hidden_passed / hidden_total) if hidden_total > 0 else 0.0
    return DeterministicMetrics(
        public_tests_passed=public_passed,
        public_tests_total=public_total,
        hidden_tests_passed=hidden_passed,
        hidden_tests_total=hidden_total,
        hidden_pass_rate=hidden_rate,
        terminal_commands_count=terminal_count,
        code_diffs_count=code_diff_count,
        hints_used=hints_used,
        proctoring_flags=proctoring_flags,
    )
