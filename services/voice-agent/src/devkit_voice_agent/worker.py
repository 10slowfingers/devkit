import json
import time
from collections import defaultdict
from typing import Any, Protocol

import redis

from devkit_voice_agent.context_builder import (
    RollingContext,
    build_persona_system_prompt,
    rehydrate_context,
)
from devkit_voice_agent.hint_engine import HintEngine, HintRule
from devkit_voice_agent.turn_taking import TurnTakingPolicy


class AgentStream(Protocol):
    def append(
        self,
        *,
        session_id: str,
        source: str,
        event_type: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]: ...

    def read_all(self, session_id: str) -> list[dict[str, Any]]: ...


class DataChannelSink(Protocol):
    def send(self, payload: dict[str, Any]) -> None: ...


class InMemoryAgentStream:
    def __init__(self) -> None:
        self._seqs: dict[str, int] = defaultdict(int)
        self._streams: dict[str, list[dict[str, Any]]] = defaultdict(list)

    def append(
        self,
        *,
        session_id: str,
        source: str,
        event_type: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        self._seqs[session_id] += 1
        env = {
            "session_id": session_id,
            "seq": self._seqs[session_id],
            "server_ts_ms": int(time.time() * 1000),
            "source": source,
            "type": event_type,
            "payload": payload,
        }
        self._streams[session_id].append(env)
        return env

    def read_all(self, session_id: str) -> list[dict[str, Any]]:
        return list(self._streams.get(session_id, []))


class RedisAgentStream:
    def __init__(self, redis_url: str) -> None:
        self._client = redis.Redis.from_url(redis_url, decode_responses=True)

    def append(
        self,
        *,
        session_id: str,
        source: str,
        event_type: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        seq = int(self._client.incr(f"session:{session_id}:seq"))
        env = {
            "session_id": session_id,
            "seq": seq,
            "server_ts_ms": int(time.time() * 1000),
            "source": source,
            "type": event_type,
            "payload": payload,
        }
        self._client.xadd(f"session:{session_id}:events", {"envelope": json.dumps(env)})
        return env

    def read_all(self, session_id: str) -> list[dict[str, Any]]:
        rows = self._client.xrange(f"session:{session_id}:events")
        return [json.loads(fields["envelope"]) for _, fields in rows]


class ListDataChannelSink:
    def __init__(self) -> None:
        self.messages: list[dict[str, Any]] = []

    def send(self, payload: dict[str, Any]) -> None:
        self.messages.append(payload)


class AgentSessionController:
    """ponytail: Wrap with LiveKit livekit-agents STT->LLM->TTS worker loop when LIVEKIT_URL and keys are configured."""

    def __init__(
        self,
        *,
        session_id: str,
        scenario: dict[str, Any],
        language: str,
        stream: AgentStream,
        data_channel: DataChannelSink,
    ) -> None:
        self.session_id = session_id
        self.scenario = scenario
        self.language = language
        self.stream = stream
        self.data_channel = data_channel
        self.hint_engine = HintEngine()
        self.turn_taking = TurnTakingPolicy()
        self.events: list[dict[str, Any]] = []
        self.context = RollingContext()

    def rehydrate(self) -> None:
        self.events = self.stream.read_all(self.session_id)
        self.context = rehydrate_context(self.events)

    def process_event(self, event: dict[str, Any], *, now_ms: int) -> None:
        ev_type = event.get("type")
        payload = event.get("payload", {})
        if ev_type == "activity":
            self.turn_taking.record_activity(
                now_ms=now_ms,
                keystrokes_last_4s=int(payload.get("keystrokes_last_4s", 0)),
            )
            self.data_channel.send(
                {"kind": "agent_state", "state": self.turn_taking.agent_state(now_ms)}
            )
            return

        self.events.append(event)
        self.context = rehydrate_context(self.events)
        note = self.turn_taking.classify_critical_event(event)
        if note is not None:
            self.context.pending_followup_notes.append(note)

    def tick_hints(self, *, elapsed_minutes: float) -> HintRule | None:
        rule = self.hint_engine.evaluate(
            scenario=self.scenario,
            events=self.events,
            elapsed_minutes=elapsed_minutes,
        )
        if rule is None:
            return None
        self.give_hint(level=rule.level, nudge=rule.nudge)
        return rule

    def give_hint(self, *, level: int, nudge: str) -> None:
        env = self.stream.append(
            session_id=self.session_id,
            source="agent",
            event_type="hint_used",
            payload={"level": level, "nudge": nudge},
        )
        self.events.append(env)
        if level not in self.context.used_hint_levels:
            self.context.used_hint_levels.append(level)
        self.data_channel.send({"kind": "hint_shown", "level": level, "nudge": nudge})

    def record_transcript(
        self,
        *,
        speaker: str,
        text: str,
        start_ms: int,
        end_ms: int,
        star_tags: list[str] | None = None,
    ) -> dict[str, Any]:
        env = self.stream.append(
            session_id=self.session_id,
            source="agent",
            event_type="transcript",
            payload={
                "speaker": speaker,
                "text": text,
                "start_ms": start_ms,
                "end_ms": end_ms,
                "language_detected": self.language,
                "star_tags": star_tags or [],
            },
        )
        self.events.append(env)
        self.context = rehydrate_context(self.events)
        return env

    def current_system_prompt(self) -> str:
        return build_persona_system_prompt(self.scenario, self.context, self.language)
