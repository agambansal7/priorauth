from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

from priorauth.db import get_conn


AUDIT_POLICY_VERSION = "1.0-immutable-hash-chain"


def _last_hash() -> str:
    with get_conn() as conn:
        row = conn.execute("SELECT payload FROM audit_events ORDER BY event_id DESC LIMIT 1").fetchone()
        if not row:
            return ""
        payload = row[0] if not isinstance(row, dict) else row.get("payload", "")
        return hashlib.sha256(str(payload).encode("utf-8")).hexdigest()


def log_event(event_type: str, entity_id: str | None, payload: dict) -> None:
    prev_hash = _last_hash()
    envelope = {
        "policy": AUDIT_POLICY_VERSION,
        "event_type": event_type,
        "entity_id": entity_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "payload": payload,
        "prev_hash": prev_hash,
    }
    envelope["hash"] = hashlib.sha256(json.dumps(envelope, sort_keys=True).encode("utf-8")).hexdigest()
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO audit_events(event_type, entity_id, payload) VALUES (?, ?, ?)",
            (event_type, entity_id, json.dumps(envelope)),
        )
