from __future__ import annotations

from priorauth.models.clinical import CoverageDecision, DrugClass, PatientEvidence, PayerProfile

ASCVD_CODES = {"I25.10", "I25.2", "I63.9", "I73.9"}
FH_CODES = {"E78.01", "E78.2"}


def _count_lipid_lowering_trials(patient: PatientEvidence, needle: str) -> int:
    return sum(1 for t in patient.med_trials if needle.lower() in t.name.lower())


def _has_statin_history_or_intolerance(patient: PatientEvidence, required_trials: int) -> bool:
    statin_trials = _count_lipid_lowering_trials(patient, "statin")
    has_intolerance = any(t.intolerance_documented for t in patient.med_trials)
    return statin_trials >= required_trials or has_intolerance


def _latest_ldl_value(patient: PatientEvidence) -> float | None:
    ldl_labs = [l for l in patient.labs if "ldl" in l.name.lower()]
    if not ldl_labs:
        return None
    return max(ldl_labs, key=lambda lab: lab.observed_on).value


def evaluate_pcsk9_or_inclisiran(patient: PatientEvidence, drug_class: DrugClass, payer: PayerProfile) -> CoverageDecision:
    reasons: list[str] = []
    missing: list[str] = []
    if not any(code in ASCVD_CODES | FH_CODES for code in patient.diagnoses):
        missing.append("Document ASCVD or familial hypercholesterolemia diagnosis code")
    else:
        reasons.append("Qualifying diagnosis present")

    latest_ldl = _latest_ldl_value(patient)
    if latest_ldl is None:
        missing.append("Recent LDL-C lab")
    elif latest_ldl < payer.ldl_threshold_mg_dl:
        missing.append(f"LDL-C must be >= {payer.ldl_threshold_mg_dl} mg/dL per payer criteria")
    else:
        reasons.append(f"LDL-C elevated at {latest_ldl} mg/dL")

    if not _has_statin_history_or_intolerance(patient, payer.required_statin_trials):
        missing.append(
            f"{payer.required_statin_trials} statin trial(s) or documented intolerance required"
        )
    else:
        reasons.append("Statin requirement met")

    if payer.requires_ezetimibe_trial and _count_lipid_lowering_trials(patient, "ezetimibe") < 1:
        missing.append("Ezetimibe trial or contraindication")
    elif payer.requires_ezetimibe_trial:
        reasons.append("Ezetimibe trial documented")

    return CoverageDecision(len(missing) == 0, drug_class, reasons, missing)
