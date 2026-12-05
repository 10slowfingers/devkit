import re
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class HintRule:
    level: int
    nudge: str


class HintEngine:
    """Deterministic hint rule evaluator over the session event stream."""

    def evaluate(
        self,
        *,
        scenario: dict[str, Any],
        events: list[dict[str, Any]],
        elapsed_minutes: float,
    ) -> HintRule | None:
        used_levels = {
            int(ev.get("payload", {}).get("level", 0))
            for ev in events
            if ev.get("type") == "hint_used"
        }
        ladder = sorted(scenario.get("hint_ladder", []), key=lambda item: int(item["level"]))
        for entry in ladder:
            level = int(entry["level"])
            if level in used_levels:
                continue
            trigger = entry.get("trigger", {})
            after_minutes = float(trigger.get("after_minutes", 0))
            if elapsed_minutes < after_minutes:
                continue
            unless_any = trigger.get("unless_any", [])
            if any(self._condition_met(cond, events) for cond in unless_any):
                continue
            return HintRule(level=level, nudge=str(entry["nudge"]))
        return None

    def _condition_met(self, condition: dict[str, Any], events: list[dict[str, Any]]) -> bool:
        if "code_matches" in condition:
            pattern = str(condition["code_matches"])
            for ev in events:
                if ev.get("type") in ("code_diff", "code_snapshot"):
                    payload = ev.get("payload", {})
                    text = f"{payload.get('snippet', '')}\n{payload.get('content', '')}"
                    if re.search(pattern, text):
                        return True
            return False

        if "test_run_failed_count_gte" in condition:
            threshold = int(condition["test_run_failed_count_gte"])
            failed_runs = sum(
                1
                for ev in events
                if ev.get("type") == "test_run" and int(ev.get("payload", {}).get("failed", 0)) > 0
            )
            return failed_runs >= threshold

        if "test_run_passed_all" in condition:
            want = bool(condition["test_run_passed_all"])
            passed_all = any(
                ev.get("type") == "test_run"
                and int(ev.get("payload", {}).get("passed", 0)) > 0
                and int(ev.get("payload", {}).get("failed", 0)) == 0
                for ev in events
            )
            return passed_all == want

        if "terminal_cmd_matches" in condition:
            pattern = str(condition["terminal_cmd_matches"])
            return any(
                ev.get("type") == "terminal_cmd"
                and bool(re.search(pattern, str(ev.get("payload", {}).get("cmd", ""))))
                for ev in events
            )

        if "dashboard_panel_opened" in condition:
            panel = str(condition["dashboard_panel_opened"])
            return any(ev.get("payload", {}).get("panel") == panel for ev in events)

        if "transcript_mentions_star" in condition:
            target_dim = str(condition["transcript_mentions_star"]).lower()
            for ev in events:
                if ev.get("type") == "transcript":
                    payload = ev.get("payload", {})
                    tags = [str(t).lower() for t in payload.get("star_tags", [])]
                    if target_dim in tags:
                        return True
            return False

        return False
