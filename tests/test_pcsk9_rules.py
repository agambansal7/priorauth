import json
from pathlib import Path

from priorauth.config.payer_profiles import DEFAULT_PROFILES
from priorauth.integrations.epic.fhir_mapper import map_epic_fhir_payload
from priorauth.models.clinical import DrugClass
from priorauth.rules.pcsk9 import evaluate_pcsk9_or_inclisiran


def test_eligible_patient_for_pcsk9_with_payer_profile():
    payload = {
        "patient": {"id": "123"},
        "conditions": [{"code": "I25.10"}],
        "observations": [{"type": "lab", "name": "LDL-C", "value": 120, "unit": "mg/dL", "date": "2026-05-01"}],
        "medications": [{"name": "High intensity statin"}, {"name": "Ezetimibe"}],
    }
    patient = map_epic_fhir_payload(payload)
    decision = evaluate_pcsk9_or_inclisiran(patient, DrugClass.PCSK9_MAB, DEFAULT_PROFILES["demo_payer"])
    assert decision.eligible is True


def test_uses_latest_ldl_not_max_value():
    payload = json.loads(Path("tests/fixtures/epic_fhir_sample.json").read_text())
    patient = map_epic_fhir_payload(payload)
    decision = evaluate_pcsk9_or_inclisiran(patient, DrugClass.INCLISIRAN, DEFAULT_PROFILES["strict_payer"])
    assert decision.eligible is False
    assert any("LDL-C must be >= 100" in m for m in decision.missing_evidence)


def test_strict_payer_requires_two_statin_trials_without_intolerance():
    payload = {
        "patient": {"id": "777"},
        "conditions": [{"code": "I25.10"}],
        "observations": [{"type": "lab", "name": "LDL-C", "value": 140, "unit": "mg/dL", "date": "2026-05-01"}],
        "medications": [{"name": "High intensity statin"}, {"name": "Ezetimibe"}],
    }
    patient = map_epic_fhir_payload(payload)
    decision = evaluate_pcsk9_or_inclisiran(patient, DrugClass.PCSK9_MAB, DEFAULT_PROFILES["strict_payer"])
    assert decision.eligible is False
    assert any("2 statin trial(s)" in m for m in decision.missing_evidence)
