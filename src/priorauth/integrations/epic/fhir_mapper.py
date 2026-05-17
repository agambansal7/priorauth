from __future__ import annotations

from datetime import date

from priorauth.models.clinical import LabResult, MedicationTrial, PatientEvidence


def _first_code(coding: list[dict]) -> str | None:
    for item in coding:
        code = item.get("code")
        if code:
            return code
    return None


def map_epic_fhir_payload(payload: dict) -> PatientEvidence:
    patient_id = payload.get("patient", {}).get("id", "unknown")

    diagnoses: list[str] = []
    for condition in payload.get("conditions", []):
        code = _first_code(condition.get("coding", [])) or condition.get("code")
        if code:
            diagnoses.append(code)

    labs: list[LabResult] = []
    for obs in payload.get("observations", []):
        if obs.get("resourceType") not in {None, "Observation"}:
            continue
        if obs.get("category") not in {None, "laboratory"} and obs.get("type") != "lab":
            continue

        loinc = _first_code(obs.get("coding", [])) or obs.get("loinc", "")
        name = obs.get("name") or obs.get("display") or ""
        value = obs.get("value")
        unit = obs.get("unit", "")
        observed_raw = obs.get("effectiveDateTime") or obs.get("date")
        if value is None or observed_raw is None:
            continue

        labs.append(
            LabResult(
                loinc=loinc,
                name=name,
                value=float(value),
                unit=unit,
                observed_on=date.fromisoformat(observed_raw),
            )
        )

    med_trials: list[MedicationTrial] = []
    for med in payload.get("medications", []):
        name = med.get("name") or med.get("display") or ""
        if not name:
            continue
        med_trials.append(
            MedicationTrial(
                name=name,
                rxnorm_code=_first_code(med.get("coding", [])),
                started_on=med.get("started_on"),
                stopped_on=med.get("stopped_on"),
                outcome=med.get("outcome"),
                intolerance_documented=bool(med.get("intolerance_documented", False)),
            )
        )

    return PatientEvidence(patient_id=patient_id, diagnoses=diagnoses, labs=labs, med_trials=med_trials)
