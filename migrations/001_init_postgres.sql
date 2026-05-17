CREATE TABLE IF NOT EXISTS submissions (
  submission_id UUID PRIMARY KEY,
  case_id TEXT NOT NULL,
  patient_id TEXT NOT NULL,
  payer_id TEXT NOT NULL,
  drug_class TEXT NOT NULL,
  status TEXT NOT NULL,
  approved BOOLEAN,
  reason TEXT,
  idempotency_key TEXT UNIQUE,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS audit_events (
  event_id BIGSERIAL PRIMARY KEY,
  event_type TEXT NOT NULL,
  entity_id TEXT,
  payload JSONB,
  created_at TIMESTAMPTZ DEFAULT now()
);
