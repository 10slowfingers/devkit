import { describe, expect, it } from "vitest";
import {
  CLIENT_ALLOWED_EVENT_TYPES,
  NON_PERSISTED_EVENT_TYPES,
  SERVER_AUTHORITATIVE_EVENT_TYPES,
  isClientAllowedEventType,
  shouldPersistEventType,
  validateEventEnvelope,
} from "./index.js";

describe("event-envelope schema & trust boundaries", () => {
  it("accepts a valid sandbox test_run envelope", () => {
    const valid = {
      session_id: "01JFA9X2M7Q8V3K9P1R4W6Z8YB",
      seq: 1,
      server_ts_ms: 1796452841205,
      client_ts_ms: 1796452841120,
      source: "sandbox",
      type: "test_run",
      payload: {
        suite: "public",
        passed: 14,
        failed: 2,
      },
    };

    const result = validateEventEnvelope(valid);
    expect(result.valid).toBe(true);
    expect(result.errors).toHaveLength(0);
  });

  it("rejects seq < 1 or missing server_ts_ms", () => {
    const invalidSeq = validateEventEnvelope({
      session_id: "sess-1",
      seq: 0,
      server_ts_ms: 1000,
      source: "sandbox",
      type: "test_run",
      payload: {},
    });
    expect(invalidSeq.valid).toBe(false);

    const missingTs = validateEventEnvelope({
      session_id: "sess-1",
      seq: 1,
      source: "sandbox",
      type: "test_run",
      payload: {},
    });
    expect(missingTs.valid).toBe(false);
  });

  it("rejects unknown event type or unknown source", () => {
    const unknownType = validateEventEnvelope({
      session_id: "sess-1",
      seq: 1,
      server_ts_ms: 1000,
      source: "sandbox",
      type: "magic_event",
      payload: {},
    });
    expect(unknownType.valid).toBe(false);

    const unknownSource = validateEventEnvelope({
      session_id: "sess-1",
      seq: 1,
      server_ts_ms: 1000,
      source: "browser_plugin",
      type: "diagram_diff",
      payload: {},
    });
    expect(unknownSource.valid).toBe(false);
  });

  it("enforces trust boundaries for client-allowed event types", () => {
    expect(CLIENT_ALLOWED_EVENT_TYPES).toEqual(["diagram_diff", "activity", "proctoring_flag"]);
    expect(SERVER_AUTHORITATIVE_EVENT_TYPES).toEqual([
      "code_diff",
      "code_snapshot",
      "test_run",
      "terminal_cmd",
      "transcript",
      "hint_used",
      "session_state",
    ]);

    for (const t of CLIENT_ALLOWED_EVENT_TYPES) {
      expect(isClientAllowedEventType(t)).toBe(true);
    }

    for (const t of SERVER_AUTHORITATIVE_EVENT_TYPES) {
      expect(isClientAllowedEventType(t)).toBe(false);
    }

    expect(isClientAllowedEventType("unknown_event")).toBe(false);
  });

  it("marks only activity as non-persisted", () => {
    expect(NON_PERSISTED_EVENT_TYPES).toEqual(["activity"]);
    expect(shouldPersistEventType("activity")).toBe(false);

    const persistedTypes = [
      "code_diff",
      "code_snapshot",
      "test_run",
      "terminal_cmd",
      "diagram_diff",
      "proctoring_flag",
      "transcript",
      "hint_used",
      "session_state",
    ] as const;

    for (const t of persistedTypes) {
      expect(shouldPersistEventType(t)).toBe(true);
    }
  });
});
