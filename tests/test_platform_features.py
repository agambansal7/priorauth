from priorauth.billing.revenue import calculate_invoice
from priorauth.reliability.slo import compute_slo
from priorauth.security.compliance import compliance_checklist
from priorauth.ux.workqueue import summarize_workqueue


def test_billing_invoice():
    out = calculate_invoice([{"type": "submission_created"}, {"type": "approval_received"}, {"type": "submission_created"}])
    assert out["submitted_count"] == 2
    assert out["amount_usd"] == 36.0


def test_reliability_slo():
    out = compute_slo(1000, 1)
    assert out["availability"] == 99.9
    assert out["met"] is True


def test_compliance_controls():
    out = compliance_checklist()
    assert "hipaa" in out and "soc2" in out


def test_workqueue_summary():
    out = summarize_workqueue([
        {"workflow_status": "ready"},
        {"workflow_status": "draft"},
        {"workflow_status": "ready"},
    ])
    assert out["total"] == 3
    assert out["ready"] == 2
