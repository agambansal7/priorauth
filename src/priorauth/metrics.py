from __future__ import annotations

from priorauth.db import get_conn


def operational_kpis() -> dict:
    with get_conn() as conn:
        total = conn.execute("SELECT COUNT(*) FROM submissions").fetchone()[0]
        approved = conn.execute("SELECT COUNT(*) FROM submissions WHERE approved=1").fetchone()[0]
        decisioned = conn.execute("SELECT COUNT(*) FROM submissions WHERE status='decision_received'").fetchone()[0]
        appealed = conn.execute("SELECT COUNT(*) FROM submissions WHERE status='appeal_drafted'").fetchone()[0]
        avg_hours_row = conn.execute(
            """
            SELECT AVG((julianday(a.created_at)-julianday(s.created_at))*24.0)
            FROM submissions s
            JOIN audit_events a ON a.entity_id = s.submission_id
            WHERE a.event_type='decision_received'
            """
        ).fetchone()[0]

    first_pass = (approved / decisioned * 100.0) if decisioned else 0.0
    appeal_rate = (appealed / total * 100.0) if total else 0.0
    abandonment_rate = ((total - decisioned) / total * 100.0) if total else 0.0

    return {
        "total_submissions": total,
        "decisioned_submissions": decisioned,
        "approved_submissions": approved,
        "first_pass_approval_rate_pct": round(first_pass, 2),
        "appeal_rate_pct": round(appeal_rate, 2),
        "abandonment_rate_pct": round(abandonment_rate, 2),
        "median_decision_tat_hours_estimate": round(avg_hours_row or 0.0, 2),
    }
