
"""Deterministic report formatting for Digoxin assessments."""

from typing import Any


def display_value(value: Any, fallback: str = "Not provided") -> str:
    """Format optional values consistently for the report."""

    if value is None:
        return fallback

    if isinstance(value, str) and not value.strip():
        return fallback

    return str(value)


def format_digoxin_report(
    assessment: dict[str, Any],
) -> str:
    """
    Create a plain-text report from a validated assessment.

    Missing optional fields are displayed as Not provided.
    This report does not make clinical decisions.
    """

    symptoms = assessment.get("symptoms") or []

    symptoms_text = (
        ", ".join(symptoms)
        if symptoms
        else "None reported"
    )

    crcl_value = assessment.get("estimated_crcl_ml_min")
    crcl_status = assessment.get("crcl_status")
    crcl_formula = assessment.get("crcl_formula")
    crcl_message = assessment.get("crcl_message")

    if crcl_value is not None:
        crcl_display = f"{crcl_value} mL/min"
    else:
        crcl_display = "Not calculated"

    lines = [
        "TDM HELPER — DIGOXIN ASSESSMENT REPORT",
        "=" * 46,
        "EDUCATIONAL PROTOTYPE — FICTIONAL DATA ONLY",
        "Not an approved clinical prescribing system.",
        "",
        "1. PATIENT INFORMATION",
        f"Fictional patient ID: "
        f"{display_value(assessment.get('patient_id'))}",
        f"Age: {display_value(assessment.get('age_years'))} years",
        f"Weight: {display_value(assessment.get('weight_kg'))} kg",
        f"Sex for Cockcroft-Gault calculation: "
        f"{display_value(assessment.get('sex_for_cockcroft_gault'))}",
        f"Indication: {display_value(assessment.get('indication'))}",
        "",
        "2. MEDICATION INFORMATION",
        "Medication: Digoxin",
        f"Route: {display_value(assessment.get('route'))}",
        f"Entered dose: "
        f"{display_value(assessment.get('dose_input'))} "
        f"{display_value(assessment.get('dose_unit_input'), '')}",
        f"Normalized dose: "
        f"{display_value(assessment.get('dose_mg'))} mg",
        f"Frequency: {display_value(assessment.get('frequency'))}",
        f"Dosage form: {display_value(assessment.get('dosage_form'))}",
        f"Treatment start date: "
        f"{display_value(assessment.get('treatment_start_date'))}",
        f"Missed doses: "
        f"{display_value(assessment.get('missed_doses'))}",
        f"Recent dose change: "
        f"{display_value(assessment.get('recent_dose_change'))}",
        "",
        "3. SAMPLE AND TIMING INFORMATION",
        f"Entered concentration: "
        f"{display_value(assessment.get('concentration_input'))} "
        f"{display_value(assessment.get('concentration_unit_input'), '')}",
        f"Normalized concentration: "
        f"{display_value(assessment.get('concentration_ng_ml'))} ng/mL",
        f"Last dose: {display_value(assessment.get('last_dose_time'))}",
        f"Sample collected: {display_value(assessment.get('sample_time'))}",
        f"Next scheduled dose: "
        f"{display_value(assessment.get('next_dose_time'))}",
        f"Pre-dose sample reported: "
        f"{display_value(assessment.get('pre_dose_sample_reported'))}",
        f"Elapsed time since last dose: "
        f"{display_value(assessment.get('hours_since_last_dose'))} hours",
        f"Timing status: {display_value(assessment.get('timing_status'))}",
        f"Timing note: {display_value(assessment.get('timing_message'))}",
        "",
        "4. LABORATORY INFORMATION",
        f"Potassium: {display_value(assessment.get('potassium'))} "
        f"{display_value(assessment.get('potassium_unit'), '')}",
        f"Magnesium: {display_value(assessment.get('magnesium'))} "
        f"{display_value(assessment.get('magnesium_unit'), '')}",
        f"Serum creatinine: "
        f"{display_value(assessment.get('creatinine'))} "
        f"{display_value(assessment.get('creatinine_unit'), '')}",
        f"Calcium: {display_value(assessment.get('calcium'))} "
        f"{display_value(assessment.get('calcium_unit'), '')}",
        f"Laboratory collection date: "
        f"{display_value(assessment.get('lab_collection_date'))}",
        "",
        "5. RENAL FUNCTION ESTIMATE",
        f"Estimated creatinine clearance (CrCl): {crcl_display}",
        f"Calculation formula: {display_value(crcl_formula)}",
        f"Calculation status: {display_value(crcl_status)}",
        f"Calculation note: {display_value(crcl_message)}",
        "CrCl is an estimate, not a direct measurement of kidney function.",
        "Weight selection and clinical suitability require Pharmacy review.",
        "",
        "6. CLINICAL OBSERVATIONS",
        f"Heart rate: {display_value(assessment.get('heart_rate'))} "
        f"beats per minute",
        f"Blood pressure: "
        f"{display_value(assessment.get('blood_pressure'))}",
        f"ECG findings: "
        f"{display_value(assessment.get('ecg_findings'))}",
        f"Symptoms: {symptoms_text}",
        f"Symptom severity: "
        f"{display_value(assessment.get('symptom_severity'))}",
        f"Symptom onset: "
        f"{display_value(assessment.get('symptom_onset'))}",
        "",
        "7. MEDICAL HISTORY AND OTHER MEDICATIONS",
        f"Medical history: "
        f"{display_value(assessment.get('medical_history'))}",
        f"Other medications: "
        f"{display_value(assessment.get('other_medications'))}",
        "",
        "8. INTERPRETATION AND LIMITATIONS",
        "This report organizes recorded information and calculated estimates.",
        "No toxicity diagnosis was generated.",
        "CrCl is estimated using Cockcroft-Gault when required inputs are available.",
        "No automated drug-interaction check was performed.",
        "No dose recommendation was generated.",
        "Any provisional concentration comparison is not approved "
        "for clinical use.",
        "The timing check does not establish clinical safety.",
        "Clinical review is required before treatment decisions.",
        "Clinical rules and interpretation are pending Pharmacy approval.",
        "",
        f"Assessment created (UTC): "
        f"{display_value(assessment.get('created_at_utc'))}",
    ]

    return "\n".join(lines)
