-- Operational indexes for high-frequency query paths
CREATE INDEX IF NOT EXISTS idx_submissions_status ON submissions(status);
CREATE INDEX IF NOT EXISTS idx_submissions_created_at ON submissions(created_at);
CREATE INDEX IF NOT EXISTS idx_submissions_payer_id ON submissions(payer_id);
CREATE INDEX IF NOT EXISTS idx_submissions_submission_id ON submissions(submission_id);
CREATE INDEX IF NOT EXISTS idx_audit_events_entity_id ON audit_events(entity_id);
CREATE INDEX IF NOT EXISTS idx_audit_events_created_at ON audit_events(created_at);

-- Retention helper table for policy-driven archival/purge jobs
CREATE TABLE IF NOT EXISTS retention_policies (
  policy_name TEXT PRIMARY KEY,
  table_name TEXT NOT NULL,
  retention_days INTEGER NOT NULL,
  archive_enabled BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ DEFAULT now()
);

INSERT INTO retention_policies(policy_name, table_name, retention_days, archive_enabled)
VALUES
  ('audit_events_default', 'audit_events', 2555, TRUE),
  ('submissions_default', 'submissions', 2555, TRUE)
ON CONFLICT (policy_name) DO NOTHING;
