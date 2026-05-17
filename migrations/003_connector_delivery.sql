CREATE TABLE IF NOT EXISTS connector_delivery_attempts (
  attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
  submission_id TEXT NOT NULL,
  connector TEXT NOT NULL,
  status TEXT NOT NULL,
  retry_count INTEGER NOT NULL DEFAULT 0,
  error_message TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_cda_submission_id ON connector_delivery_attempts(submission_id);
CREATE INDEX IF NOT EXISTS idx_cda_status ON connector_delivery_attempts(status);
