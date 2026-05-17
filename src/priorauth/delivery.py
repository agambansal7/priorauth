from __future__ import annotations

from priorauth.connectors.payer_gateway import submit_epa_transaction
from priorauth.db import get_conn


def _record_attempt(submission_id: str, status: str, retry_count: int, error_message: str | None = None) -> None:
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO connector_delivery_attempts (submission_id, connector, status, retry_count, error_message) VALUES (?, ?, ?, ?, ?)",
            (submission_id, "payer_epa", status, retry_count, error_message),
        )


def submit_with_retry(submission_id: str, case_id: str, payer_id: str, payload: dict, max_retries: int = 3) -> dict:
    last_error = None
    for i in range(max_retries + 1):
        try:
            response = submit_epa_transaction(case_id, payer_id, payload)
            _record_attempt(submission_id, "success", i, None)
            return {"status": "success", "attempt": i, "response": response}
        except Exception as exc:  # noqa: BLE001
            last_error = str(exc)
            _record_attempt(submission_id, "failed", i, last_error)
    return {"status": "failed", "attempt": max_retries, "error": last_error}


def delivery_status(submission_id: str) -> dict:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT status, retry_count, error_message, created_at FROM connector_delivery_attempts WHERE submission_id=? ORDER BY attempt_id ASC",
            (submission_id,),
        ).fetchall()
    items = [dict(r) for r in rows]
    final = items[-1]["status"] if items else "not_started"
    return {"submission_id": submission_id, "final_status": final, "attempts": items}
