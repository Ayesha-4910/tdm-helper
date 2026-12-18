
"""Deterministic report formatting for Digoxin assessments."""

from typing import Any


def format_digoxin_report(
    assessment: dict[str, Any],
) -> str:
    """Create a plain-text report."""

    symptoms = (
        ", ".join(assessment.get("symptoms", []))
        or "None reported"
    )

    lines = [
        "TDM HELPER — DIGOXIN ASSESSMENT REPORT",
        "=" * 46,
        "EDUCATIONAL PROTOTYPE — FICTIONAL DATA ONLY",
        "Not an approved clinical prescribing system.",
        "",
        f"Fictional patient ID: {assessment['patient_id']}",
        f"Age: {assessment['age_years']} years",
        f"Indication: {assessment['indication']}",
        f"Route: {assessment['route']}",
        f"Recorded dose: {assessment['dose_mg']} mg",
        f"Frequency: {assessment['frequency']}",
        "",
        "LABORATORY AND TIMING",
        f"Entered concentration: "
        f"{assessment['concentration_input']} "
        f"{assessment['concentration_unit_input']}",
        f"Normalized concentration: "
        f"{assessment['concentration_ng_ml']} ng/mL",
        f"Last dose: {assessment['last_dose_time']}",
        f"Sample collected: {assessment['sample_time']}",
        f"Elapsed time: "
        f"{assessment['hours_since_last_dose']} hours",
        f"Timing status: {assessment['timing_status']}",
        f"Timing note: {assessment['timing_message']}",
        "",
        "RECORDED CLINICAL CONTEXT",
        "(Not interpreted by this version)",
        f"Potassium: {assessment['potassium'] or 'Not provided'} "
        f"{assessment['potassium_unit']}",
        f"Magnesium: {assessment['magnesium'] or 'Not provided'} "
        f"{assessment['magnesium_unit']}",
        f"Serum creatinine: "
        f"{assessment['creatinine'] or 'Not provided'} "
        f"{assessment['creatinine_unit']}",
        f"Calcium: {assessment['calcium'] or 'Not provided'} "
        f"{assessment['calcium_unit']}",
        f"Symptoms: {symptoms}",
        f"Other medications: "
        f"{assessment['other_medications'] or 'Not provided'}",
        "",
        "CLINICAL LIMITATIONS",
        "Clinical rules are pending Pharmacy approval.",
        "No toxicity diagnosis was generated.",
        "No renal estimate was generated.",
        "No dose recommendation was generated.",
        "The timing check does not establish clinical safety.",
        "Clinical review is required before treatment decisions.",
        "",
        f"Assessment created (UTC): "
        f"{assessment['created_at_utc']}",
    ]

    return "\n".join(lines)
