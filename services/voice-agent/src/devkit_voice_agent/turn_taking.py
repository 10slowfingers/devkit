from dataclasses import dataclass
from typing import Any


@dataclass
class TurnTakingPolicy:
    """Activity-aware turn-taking policy extending silence wait while candidate types."""

    base_silence_ms: int = 1200
    typing_silence_ms: int = 5500
    typing_window_ms: int = 4000
    _last_typing_ms: int | None = None

    def record_activity(self, *, now_ms: int, keystrokes_last_4s: int) -> None:
        if keystrokes_last_4s > 0:
            self._last_typing_ms = now_ms

    def is_typing_active(self, now_ms: int) -> bool:
        if self._last_typing_ms is None:
            return False
        return (now_ms - self._last_typing_ms) <= self.typing_window_ms

    def current_threshold_ms(self, now_ms: int) -> int:
        return self.typing_silence_ms if self.is_typing_active(now_ms) else self.base_silence_ms

    def agent_state(self, now_ms: int) -> str:
        return "waiting_typing" if self.is_typing_active(now_ms) else "listening"

    def classify_critical_event(self, event: dict[str, Any]) -> str | None:
        ev_type = event.get("type")
        payload = event.get("payload", {})

        if ev_type == "test_run" and int(payload.get("failed", 0)) > 0:
            excerpt = str(payload.get("stderr_excerpt", ""))[:200]
            return f"Test çalıştırmasında {payload.get('failed')} hata görüldü: {excerpt}"

        if ev_type == "terminal_cmd" and int(payload.get("exit_code", 0)) != 0:
            return (
                f"Terminal komutu ({payload.get('cmd', '')}) "
                f"{payload.get('exit_code')} çıkış koduyla sonlandı."
            )

        if ev_type == "proctoring_flag" and payload.get("kind") == "large_paste":
            target_file = payload.get("file", "editor")
            return (
                f"Aday {target_file} dosyasına yeni bir blok ekledi; "
                "çalışma mantığını ve sınır durumlarını kendi sözleriyle açıklamasını iste."
            )

        return None
