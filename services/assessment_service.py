
"""Build a validated, non-prescriptive Digoxin assessment."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any, Iterable

from calculations.digoxin import assess_sample_timing
from calculations.digoxin_rules import (
    assess_hfref_concentration_provisional,
)
from utils.units import convert_digoxin_concentration_to_ng_ml
from utils.validation import validate_adult_age


ALLOWED_FREQUENCIES = {
    "Once daily",
    "Twice daily",
    "Other / not recorded",
}

ALLOWED_SYMPTOMS = {
    "Nausea or vomiting",
    "Loss of appetite",
    "Confusion",
    "Visual disturbance",
    "Unusual weakness",
    "Reported rhythm abnormality",
}


def positive_decimal(value: Any, field_name: str) -> Decimal:
    """Convert a value to a finite positive decimal."""

    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a valid number.")

    try:
        parsed = Decimal(str(value).strip())
    except (InvalidOperation, ValueError, AttributeError):
        raise ValueError(f"Enter a valid {field_name}.") from None

    if not parsed.is_finite() or parsed <= 0:
        raise ValueError(
            f"{field_name} must be greater than zero."
        )

    return parsed


def optional_positive_decimal(
    value: Any,
    field_name: str,
) -> str | None:
    """Validate an optional laboratory value."""

    if value is None or (
        isinstance(value, str) and not value.strip()
    ):
        return None

    return str(positive_decimal(value, field_name))


def build_digoxin_assessment(
    *,
    patient_id: str,
    age: int | float | str,
    dose_mg: Any,
    frequency: str,
    concentration: Any,
    concentration_unit: str,
    last_dose_time: datetime,
    sample_time: datetime,
    pre_dose_confirmed: bool = False,
    next_dose_time: datetime | None = None,
    potassium: Any = None,
    magnesium: Any = None,
    magnesium_unit: str = "mmol/L",
    creatinine: Any = None,
    creatinine_unit: str = "mg/dL",
    calcium: Any = None,
    calcium_unit: str = "mmol/L",
    symptoms: Iterable[str] | None = None,
    other_medications: str = "",
) -> dict[str, Any]:
    """
    Validate and prepare a Digoxin assessment.

    This function checks data quality and sample timing.
    It does not diagnose toxicity, estimate renal function,
    compare clinical targets, or recommend a dose.
    """

    if not isinstance(patient_id, str):
        raise ValueError("Enter a fictional patient ID.")

    patient_id = patient_id.strip()

    if not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9_-]{2,31}",
        patient_id,
    ):
        raise ValueError(
            "Use a fictional ID of 3-32 letters, "
            "numbers, hyphens or underscores."
        )

    validated_age = validate_adult_age(age)

    dose_value = positive_decimal(
        dose_mg, "Digoxin dose"
    )

    concentration_value = positive_decimal(
        concentration, "Digoxin concentration"
    )

    if frequency not in ALLOWED_FREQUENCIES:
        raise ValueError("Select a supported dosing frequency.")

    if not isinstance(pre_dose_confirmed, bool):
        raise ValueError("Pre-dose confirmation must be yes or no.")

    if not isinstance(last_dose_time, datetime):
        raise ValueError("Enter a valid last-dose date and time.")

    if not isinstance(sample_time, datetime):
        raise ValueError("Enter a valid sample date and time.")

    # Calculate sample timing using the existing module.
    timing = assess_sample_timing(
        last_dose_time=last_dose_time,
        sample_time=sample_time,
        sample_is_pre_dose=pre_dose_confirmed,
        next_dose_time=next_dose_time,
    )

    # Normalize concentration to ng/mL.
    normalized_concentration = (
        convert_digoxin_concentration_to_ng_ml(
            concentration_value,
            concentration_unit,
        )
    )

    # Provisional reference-range comparison.
    # This is educational only and is not Pharmacy-approved.
    concentration_assessment = (
        assess_hfref_concentration_provisional(
            concentration_ng_ml=normalized_concentration,
            indication="HFrEF",
            sample_status=timing.status,
            pre_dose_verification_confirmed=pre_dose_confirmed,
        )
    )

    # Validate units for contextual laboratory values.
    if magnesium_unit not in {"mmol/L", "mg/dL"}:
        raise ValueError("Select a supported magnesium unit.")

    if creatinine_unit not in {"mg/dL", "µmol/L"}:
        raise ValueError("Select a supported creatinine unit.")

    if calcium_unit not in {"mmol/L", "mg/dL"}:
        raise ValueError("Select a supported calcium unit.")

    # These values are recorded, not clinically interpreted.
    potassium_value = optional_positive_decimal(
        potassium, "potassium"
    )

    magnesium_value = optional_positive_decimal(
        magnesium, "magnesium"
    )

    creatinine_value = optional_positive_decimal(
        creatinine, "serum creatinine"
    )

    calcium_value = optional_positive_decimal(
        calcium, "calcium"
    )

    selected_symptoms = list(symptoms or [])

    unknown_symptoms = (
        set(selected_symptoms) - ALLOWED_SYMPTOMS
    )

    if unknown_symptoms:
        raise ValueError(
            "One or more symptom selections are unsupported."
        )

    if not isinstance(other_medications, str):
        raise ValueError("Medication information must be text.")

    if len(other_medications) > 1000:
        raise ValueError(
            "Medication notes must be 1000 characters or fewer."
        )

    return {
        "patient_id": patient_id,
        "age_years": validated_age,
        "indication": (
            "Heart failure with reduced ejection fraction (HFrEF)"
        ),
        "route": "Oral",
        "dose_mg": str(dose_value),
        "frequency": frequency,

        "concentration_input": str(concentration_value),
        "concentration_unit_input": concentration_unit,
        "concentration_ng_ml": str(normalized_concentration),

        "last_dose_time": last_dose_time.isoformat(sep=" "),
        "sample_time": sample_time.isoformat(sep=" "),

        "hours_since_last_dose": timing.hours_since_last_dose,
        "timing_status": timing.status,
        "timing_message": timing.message,
        "minimum_interval_met": timing.minimum_interval_met,
        "within_preferred_window": timing.within_preferred_window,
        "pre_dose_sample_reported": timing.pre_dose_sample_reported,

        "potassium": potassium_value,
        "potassium_unit": "mmol/L",

        "magnesium": magnesium_value,
        "magnesium_unit": magnesium_unit,

        "creatinine": creatinine_value,
        "creatinine_unit": creatinine_unit,

        "calcium": calcium_value,
        "calcium_unit": calcium_unit,

        "symptoms": selected_symptoms,
        "other_medications": other_medications.strip(),

        "clinical_interpretation": concentration_assessment.status,
        "clinical_interpretation_message": concentration_assessment.message,
        "clinical_interpretation_source": concentration_assessment.source,
        "clinical_interpretation_approval": "Pending Pharmacy approval",

        "dose_recommendation": "Not provided.",

        "created_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
    }
