# CardioAuth AI

CardioAuth AI is a specialty prior authorization platform for cardiology drugs (PCSK9 mAbs and inclisiran).

## Current production-enablement scope

- Clinical correctness with deterministic and explainable rules
- Real connectivity scaffolds for Epic SMART-on-FHIR query templates and ePA transport envelopes
- Operational workflow queue and case packet generation
- Security/compliance surface with audit-event logging + HIPAA/SOC2 control checklist
- Revenue and billing event rating
- Production reliability SLO computation and health metadata

## APIs
- `GET /health`
- `POST /v1/evaluations`
- `POST /v1/submissions` (supports idempotency key)
- `POST /v1/decisions/webhook`
- `POST /v1/appeals/draft`
- `GET /v1/workqueue`
- `POST /v1/billing/events`
- `GET /v1/compliance/checklist`
- `GET /v1/reliability/slo`
- `GET /v1/metrics/kpis`


## Database runtime
- Default local runtime uses SQLite: `sqlite:///priorauth.db`.
- For production, set `DATABASE_URL` to PostgreSQL (e.g. `postgresql://user:pass@host:5432/db`) and apply SQL migrations from `migrations/`.
- If using PostgreSQL runtime, install `psycopg[binary]`.


## Frontend runtime
- Copy `frontend/.env.example` to `frontend/.env.local` and set API base URL and key.
- Frontend uses a centralized API client (`frontend/lib/api.js`) that injects `x-api-key` and normalizes errors.
- Pages include loading and error UI states and support case detail routing via `case_id` query param.


## Integration env vars
- Epic: `EPIC_FHIR_BASE_URL`, `EPIC_TOKEN_URL`, `EPIC_CLIENT_ID`, `EPIC_CLIENT_SECRET`
- Payer ePA: `PAYER_EPA_BASE_URL`, `PAYER_EPA_API_KEY`
- Runtime connectors now include live OAuth token fetch and HTTP transaction methods.


## Security controls
- API keys and roles are configured via `CARDIOAUTH_API_KEYS` (format: `key:role,key2:role2`).
- RBAC enforced per endpoint (`admin`, `ops`, `clinician`).
- Audit events are stored with immutable hash-chain envelopes (`AUDIT_POLICY_VERSION`).
- Redaction helper masks PHI keys before event logging.


## Operational metrics
- KPI endpoint exposes first-pass approval rate, decisioned count, appeal rate, abandonment rate, and estimated decision TAT.


## Backup & restore runbook (PostgreSQL)
- Back up daily: `pg_dump "$DATABASE_URL" > backup_$(date +%F).sql`
- Verify restore weekly on staging: `psql "$STAGING_DATABASE_URL" < backup_YYYY-MM-DD.sql`
- Keep at least 30 daily + 12 monthly snapshots.
- Run migrations in order: `001_init_postgres.sql`, then `002_indexes_and_retention.sql`.
- Use `GET /v1/maintenance/retention-plan` to inspect retention policy cutoffs.


## Connector delivery retries
- Submissions now attempt payer dispatch with retry persistence.
- Delivery attempts are stored in `connector_delivery_attempts` (status, retry_count, error_message).
- Inspect per-submission delivery via `GET /v1/submissions/{submission_id}/delivery`.


## Role-aware frontend
- Set `NEXT_PUBLIC_USER_ROLE` to `admin`, `ops`, or `clinician` for UI route gating.
- Admin dashboard now consumes `/v1/metrics/kpis` and renders KPI bar charts.
