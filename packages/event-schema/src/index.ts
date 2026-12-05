import { readFileSync } from "node:fs";
import { Ajv } from "ajv";

export type EventSource = "client" | "sandbox" | "agent" | "system";

export const CLIENT_ALLOWED_EVENT_TYPES = [
  "diagram_diff",
  "activity",
  "proctoring_flag",
] as const;

export const SERVER_AUTHORITATIVE_EVENT_TYPES = [
  "code_diff",
  "code_snapshot",
  "test_run",
  "terminal_cmd",
  "transcript",
  "hint_used",
  "session_state",
] as const;

export const NON_PERSISTED_EVENT_TYPES = ["activity"] as const;

export type ClientAllowedEventType = (typeof CLIENT_ALLOWED_EVENT_TYPES)[number];
export type ServerAuthoritativeEventType = (typeof SERVER_AUTHORITATIVE_EVENT_TYPES)[number];
export type EventType = ClientAllowedEventType | ServerAuthoritativeEventType;

export interface SessionEventEnvelope {
  session_id: string;
  seq: number;
  server_ts_ms: number;
  client_ts_ms?: number;
  source: EventSource;
  type: EventType;
  payload: Record<string, unknown>;
}

export interface ValidationResult {
  valid: boolean;
  errors: string[];
}

const schemaJson = JSON.parse(
  readFileSync(new URL("../schemas/event-envelope.schema.json", import.meta.url), "utf8"),
) as Record<string, unknown>;

const ajv = new Ajv({ allErrors: true, strict: false });
const validateFn = ajv.compile<SessionEventEnvelope>(schemaJson);

const clientAllowedSet: ReadonlySet<string> = new Set(CLIENT_ALLOWED_EVENT_TYPES);
const nonPersistedSet: ReadonlySet<string> = new Set(NON_PERSISTED_EVENT_TYPES);

/** Validate an event envelope against the canonical JSON Schema. */
export function validateEventEnvelope(data: unknown): ValidationResult {
  const valid = validateFn(data);
  if (valid) {
    return { valid: true, errors: [] };
  }
  const errors = (validateFn.errors ?? []).map(
    (err) => `${err.instancePath || "/"}: ${err.message ?? "invalid"}`,
  );
  return { valid: false, errors };
}

/** Return true only for event types accepted from browser clients. */
export function isClientAllowedEventType(eventType: string): eventType is ClientAllowedEventType {
  return clientAllowedSet.has(eventType);
}

/** Return true if the event type should be persisted to PostgreSQL/S3. */
export function shouldPersistEventType(eventType: EventType): boolean {
  return !nonPersistedSet.has(eventType);
}
