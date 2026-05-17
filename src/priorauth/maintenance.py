from __future__ import annotations

from datetime import datetime, timedelta, timezone

from priorauth.db import get_conn


def retention_plan_preview() -> dict:
    with get_conn() as conn:
        policies = conn.execute(
            "SELECT policy_name, table_name, retention_days, archive_enabled FROM retention_policies"
        ).fetchall()
    now = datetime.now(timezone.utc)
    items = []
    for p in policies:
        policy = dict(p) if hasattr(p, "keys") else {
            "policy_name": p[0], "table_name": p[1], "retention_days": p[2], "archive_enabled": p[3]
        }
        cutoff = now - timedelta(days=int(policy["retention_days"]))
        policy["cutoff_iso"] = cutoff.isoformat()
        items.append(policy)
    return {"generated_at": now.isoformat(), "policies": items}
