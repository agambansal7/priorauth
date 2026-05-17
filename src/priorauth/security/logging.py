from __future__ import annotations

REDACT_KEYS = {"patient_id", "name", "dob", "ssn"}


def redact_payload(payload: dict) -> dict:
    return {k: ("***" if k in REDACT_KEYS else v) for k, v in payload.items()}
