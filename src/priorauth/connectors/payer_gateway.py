from __future__ import annotations

import os
from typing import Any

import httpx


PAYER_EPA_BASE_URL = os.getenv("PAYER_EPA_BASE_URL", "")
PAYER_EPA_API_KEY = os.getenv("PAYER_EPA_API_KEY", "")


def build_epa_submission(case_id: str, payer_id: str, payload: dict) -> dict:
    return {
        "case_id": case_id,
        "payer_id": payer_id,
        "transport": "epa_api",
        "retry_policy": {"max_retries": 3, "backoff_seconds": 10},
        "payload": payload,
        "status": "queued",
    }


def submit_epa_transaction(case_id: str, payer_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    if not all([PAYER_EPA_BASE_URL, PAYER_EPA_API_KEY]):
        raise RuntimeError("Payer ePA env vars are not configured")
    req = build_epa_submission(case_id, payer_id, payload)
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            f"{PAYER_EPA_BASE_URL.rstrip('/')}/submissions",
            json=req,
            headers={"Authorization": f"Bearer {PAYER_EPA_API_KEY}"},
        )
        resp.raise_for_status()
        out = resp.json()
    return {"request": req, "response": out}
