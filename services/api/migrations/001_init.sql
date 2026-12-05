-- DevKit PostgreSQL Schema (v2 — ARCHITECTURE.md §10)

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS organizations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  org_type TEXT NOT NULL CHECK (org_type IN ('personal', 'company')),
  plan_tier TEXT NOT NULL DEFAULT 'free',
  sso_config_enc BYTEA,
  retention_days INT NOT NULL DEFAULT 90,
  vpc_mode BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email TEXT NOT NULL UNIQUE,
  auth_provider TEXT NOT NULL DEFAULT 'local',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS org_memberships (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role TEXT NOT NULL CHECK (role IN ('candidate', 'recruiter', 'interviewer', 'admin')),
  UNIQUE (org_id, user_id)
);

CREATE TABLE IF NOT EXISTS rubrics (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
  slug TEXT NOT NULL,
  mode TEXT NOT NULL CHECK (mode IN ('behavioral', 'coding', 'system_design', 'incident')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS rubric_versions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  rubric_id UUID NOT NULL REFERENCES rubrics(id) ON DELETE CASCADE,
  version TEXT NOT NULL,
  dimensions_jsonb JSONB NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (rubric_id, version)
);

CREATE TABLE IF NOT EXISTS scenarios (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
  slug TEXT NOT NULL,
  mode TEXT NOT NULL CHECK (mode IN ('behavioral', 'coding', 'system_design', 'incident')),
  language_support TEXT[] NOT NULL DEFAULT ARRAY['tr', 'en'],
  is_verified BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS scenario_versions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  scenario_id UUID NOT NULL REFERENCES scenarios(id) ON DELETE CASCADE,
  version TEXT NOT NULL,
  manifest_yaml TEXT NOT NULL,
  infra_image_ref TEXT,
  rubric_id UUID REFERENCES rubrics(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (scenario_id, version)
);

CREATE TABLE IF NOT EXISTS interview_sessions (
  id TEXT PRIMARY KEY,
  org_id UUID NOT NULL REFERENCES organizations(id),
  candidate_id UUID REFERENCES users(id),
  scenario_version_id TEXT NOT NULL,
  mode TEXT NOT NULL CHECK (mode IN ('behavioral', 'coding', 'system_design', 'incident')),
  language TEXT NOT NULL CHECK (language IN ('tr', 'en')),
  status TEXT NOT NULL CHECK (status IN ('provisioning', 'active', 'reconnecting', 'grading', 'completed', 'aborted')),
  proctoring_level TEXT NOT NULL DEFAULT 'basic',
  sandbox_pod_ref TEXT,
  livekit_room_name TEXT NOT NULL,
  egress_recording_uri TEXT,
  started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  ended_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS session_events (
  id UUID DEFAULT gen_random_uuid(),
  session_id TEXT NOT NULL REFERENCES interview_sessions(id) ON DELETE CASCADE,
  seq BIGINT NOT NULL,
  source TEXT NOT NULL CHECK (source IN ('client', 'sandbox', 'agent', 'system')),
  server_ts_ms BIGINT NOT NULL,
  client_ts_ms BIGINT,
  event_type TEXT NOT NULL CHECK (
    event_type IN (
      'code_diff', 'code_snapshot', 'test_run', 'terminal_cmd',
      'diagram_diff', 'proctoring_flag', 'transcript', 'hint_used', 'session_state'
    )
  ),
  payload_jsonb JSONB NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (id, created_at),
  UNIQUE (session_id, seq, created_at)
) PARTITION BY RANGE (created_at);

CREATE TABLE IF NOT EXISTS session_events_default
  PARTITION OF session_events DEFAULT;

CREATE TABLE IF NOT EXISTS session_artifacts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id TEXT NOT NULL REFERENCES interview_sessions(id) ON DELETE CASCADE,
  kind TEXT NOT NULL CHECK (kind IN ('code_snapshot', 'diagram_snapshot', 'hidden_test_report', 'recording')),
  seq BIGINT NOT NULL,
  s3_uri TEXT NOT NULL,
  sha256 TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS transcript_segments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id TEXT NOT NULL REFERENCES interview_sessions(id) ON DELETE CASCADE,
  speaker TEXT NOT NULL CHECK (speaker IN ('candidate', 'interviewer')),
  start_ms BIGINT NOT NULL,
  end_ms BIGINT NOT NULL,
  text TEXT NOT NULL,
  language_detected TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS evaluation_reports (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id TEXT NOT NULL UNIQUE REFERENCES interview_sessions(id) ON DELETE CASCADE,
  overall_score NUMERIC(4, 2) NOT NULL,
  recommendation TEXT CHECK (recommendation IN ('strong_hire', 'hire', 'lean_hire', 'lean_no_hire', 'no_hire')),
  confidence NUMERIC(4, 3) NOT NULL DEFAULT 1.0,
  needs_human_review BOOLEAN NOT NULL DEFAULT FALSE,
  deterministic_metrics_jsonb JSONB NOT NULL DEFAULT '{}'::jsonb,
  summary_md TEXT NOT NULL,
  human_override_decision TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS rubric_scores (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  report_id UUID NOT NULL REFERENCES evaluation_reports(id) ON DELETE CASCADE,
  dimension TEXT NOT NULL,
  score NUMERIC(3, 2) NOT NULL,
  evidence_refs JSONB NOT NULL DEFAULT '[]'::jsonb
);

CREATE TABLE IF NOT EXISTS credit_ledger (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  owner_type TEXT NOT NULL CHECK (owner_type IN ('user', 'org')),
  owner_id UUID NOT NULL,
  entry_type TEXT NOT NULL CHECK (entry_type IN ('grant', 'purchase', 'reserve', 'capture', 'release')),
  delta NUMERIC(10, 2) NOT NULL,
  idempotency_key TEXT NOT NULL UNIQUE,
  reason TEXT NOT NULL,
  session_id TEXT REFERENCES interview_sessions(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS grading_jobs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id TEXT NOT NULL UNIQUE REFERENCES interview_sessions(id) ON DELETE CASCADE,
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'running', 'completed', 'failed')),
  attempts INT NOT NULL DEFAULT 0,
  run_after TIMESTAMPTZ NOT NULL DEFAULT now(),
  last_error TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS ats_integrations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
  provider TEXT NOT NULL,
  config_enc BYTEA NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS audit_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id UUID NOT NULL REFERENCES organizations(id),
  actor_id UUID,
  action TEXT NOT NULL,
  payload_jsonb JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Tenant Row-Level Security (RLS)
ALTER TABLE interview_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE org_memberships ENABLE ROW LEVEL SECURITY;
ALTER TABLE ats_integrations ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation_sessions ON interview_sessions
  USING (org_id = NULLIF(current_setting('app.current_org_id', true), '')::uuid);

CREATE POLICY tenant_isolation_memberships ON org_memberships
  USING (org_id = NULLIF(current_setting('app.current_org_id', true), '')::uuid);

CREATE POLICY tenant_isolation_ats ON ats_integrations
  USING (org_id = NULLIF(current_setting('app.current_org_id', true), '')::uuid);

CREATE POLICY tenant_isolation_audit ON audit_logs
  USING (org_id = NULLIF(current_setting('app.current_org_id', true), '')::uuid);
