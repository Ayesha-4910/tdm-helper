
import json
from dataclasses import asdict, is_dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Any

import streamlit as st
from groq import Groq


GROQ_MODEL = "openai/gpt-oss-20b"


class GroqServiceError(Exception):
    """Raised when the Groq interpretation service fails."""


def _json_serializer(value: Any):
    """Convert Python values into JSON-compatible values."""

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, Decimal):
        return float(value)

    if hasattr(value, "value"):
        return value.value

    raise TypeError(
        f"Object of type {type(value).__name__} "
        "is not JSON serializable"
    )


def _to_dictionary(data: Any) -> dict:
    """Convert a dataclass or dictionary into a dictionary."""

    if is_dataclass(data) and not isinstance(data, type):
        return asdict(data)

    if isinstance(data, dict):
        return data.copy()

    raise TypeError(
        "Assessment data must be a dataclass or dictionary."
    )


def _remove_patient_identifiers(data: Any):
    """
    Remove patient identifiers while preserving medication names
    and other clinically relevant information.
    """

    sensitive_fields = {
        "patient_id",
        "patient_name",
        "patient_phone",
        "patient_email",
        "patient_address",
        "phone_number",
        "email_address",
    }

    if isinstance(data, dict):
        safe_data = {}

        for key, value in data.items():

            if key.lower() in sensitive_fields:
                safe_data[key] = "[REDACTED]"
            else:
                safe_data[key] = _remove_patient_identifiers(value)

        return safe_data

    if isinstance(data, list):
        return [
            _remove_patient_identifiers(item)
            for item in data
        ]

    return data


def _get_pre_dose_status(
    structured_assessment: dict,
    calculation_findings: dict,
) -> bool:
    """
    Determine whether the supplied assessment reports a pre-dose
    sample. This does not independently verify the sample.
    """

    sample = structured_assessment.get("sample", {})

    if isinstance(sample, dict):
        return bool(sample.get("pre_dose_confirmed", False))

    return bool(
        calculation_findings.get(
            "pre_dose_sample_reported",
            False,
        )
    )


def _build_prompt(
    structured_assessment: dict,
    calculation_findings: dict,
) -> str:
    """Build the instructions and assessment data for Groq."""

    assessment_json = json.dumps(
        structured_assessment,
        indent=2,
        default=_json_serializer,
    )

    findings_json = json.dumps(
        calculation_findings,
        indent=2,
        default=_json_serializer,
    )

    pre_dose_reported = _get_pre_dose_status(
        structured_assessment,
        calculation_findings,
    )

    if pre_dose_reported:
        sample_instruction = (
            "The supplied assessment reports a pre-dose sample. "
            "Describe it as a reported pre-dose sample. Do not "
            "claim that it has been clinically verified or "
            "automatically call it a confirmed trough."
        )
    else:
        sample_instruction = (
            "The supplied assessment does not report a pre-dose "
            "sample. Describe it as a post-dose sample when "
            "appropriate. NEVER call it a trough or trough "
            "concentration, even if it was collected 8-12 hours "
            "after the dose."
        )

    return f"""
You are assisting with an educational Digoxin Therapeutic Drug
Monitoring (TDM) software prototype.

Your task is to explain the supplied assessment information in
clear, simple, professional language.

IMPORTANT LIMITATIONS:

1. This is an educational software prototype using fictional data.
2. Do not diagnose digoxin toxicity or declare a patient safe.
3. Do not prescribe, recommend, increase, decrease, hold, or
   restart a patient-specific digoxin dose.
4. Do not invent a dose, treatment, laboratory value, reference
   range, or calculation.
5. Do not independently recalculate values that Python has
   already calculated.
6. Do not treat missing information as normal.
7. Do not assume a laboratory result is abnormal unless an
   applicable reference range or validated rule is supplied.
8. Clearly distinguish recorded facts from possible concerns.
9. If information is insufficient, say so explicitly.
10. If concerning symptoms, ECG findings, or laboratory findings
    are recorded, explain that qualified clinical assessment
    is required. Do not give treatment orders.
11. Explain that concentration comparison is provisional if
    the supplied calculation status says provisional or pending
    approval.
12. Do not use the entered dose to infer a new dose.
13. Do not treat a missing value as a negative finding.
14. Do not claim that a drug interaction has been confirmed
    merely because another medication is listed.
15. Do not describe an estimated creatinine clearance as a
    directly measured kidney function result. Explain that it
    is an estimate and requires appropriate clinical review.
16. Do not call a laboratory value low, high, abnormal, or
    normal unless a supplied reference range or validated
    application rule supports that description.
17. A recorded symptom or observation may be relevant to
    clinical review, but it does not establish a diagnosis.
18. Do not describe a concentration as toxic solely because
    it is above a provisional reference target.

SAMPLE TIMING INSTRUCTION:

{sample_instruction}

REPORT STYLE:

- Use all seven headings below.
- Use short paragraphs and bullet points where helpful.
- Be clear and specific rather than repetitive.
- Use the exact supplied values and units.
- Do not add unsupported clinical thresholds.
- Do not invent missing information.
- Keep the complete report concise enough to finish all sections.
- Always provide the Overall Summary as the final section.
- Do not create a separate Python Calculation Findings section.
- Include Python calculation results in Assessment Overview.
- Do not repeat the same calculation results in later sections.

Write the report using these headings:

## 1. Assessment Overview

Summarize the indication, recorded medication details,
concentration, and sampling information.

Include relevant Python calculation findings here, such as:

- Concentration normalization and unit conversion.
- Time elapsed between the last dose and sample collection.
- Sample timing status.
- Concentration comparison and its approval status.
- Estimated creatinine clearance, where available.

Explain provisional or pending-approval results clearly.

Do not call a post-dose sample a trough.

## 2. Laboratory and Electrolyte Review

Discuss recorded potassium, magnesium, creatinine, and
calcium results.

Do not label a result abnormal without an applicable reference
range or validated rule in the supplied information.

Explain why relevant results may need clinical review without
claiming an abnormality that has not been established.

## 3. Clinical Observations

Summarize recorded symptoms, heart rate, blood pressure, and
ECG findings.

Mention important missing information.

## 4. Potential Digoxin-Related Concerns

Identify possible concerns supported by the supplied information.

These are risk flags for further review, not a diagnosis of
digoxin toxicity.

Explain which recorded findings support each concern.

## 5. Treatment Considerations for Clinical Review

Describe general topics that a qualified clinician or pharmacist
may need to review based on the recorded findings.

Do not provide treatment orders, patient-specific instructions,
or dose changes.

## 6. Missing Information and Limitations

List important missing information, calculation limitations,
and any results that require verification or approval.

## 7. Overall Summary

Give a concise summary of what the recorded assessment shows
and what requires qualified review.

STRUCTURED ASSESSMENT:
{assessment_json}

PYTHON CALCULATION FINDINGS:
{findings_json}

Remember:
Explain only what the supplied data supports.
Do not invent clinical conclusions or dose recommendations.
"""


def generate_ai_interpretation(
    structured_assessment: Any,
    calculation_findings: dict,
) -> str:
    """
    Generate a readable interpretation of an existing assessment.

    Python remains responsible for calculations.
    Groq only explains the supplied information.
    """

    try:
        api_key = st.secrets["GROQ_API_KEY"]

    except Exception as exc:
        raise GroqServiceError(
            "Groq API key was not found. Check "
            ".streamlit/secrets.toml."
        ) from exc

    if not api_key:
        raise GroqServiceError(
            "Groq API key is empty."
        )

    try:
        assessment_dict = _to_dictionary(
            structured_assessment
        )

        safe_assessment = _remove_patient_identifiers(
            assessment_dict
        )

        safe_findings = _remove_patient_identifiers(
            calculation_findings
        )

        prompt = _build_prompt(
            safe_assessment,
            safe_findings,
        )

        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an educational TDM report "
                        "explanation assistant. Follow all "
                        "clinical safety limitations in the "
                        "user's instructions. Never invent "
                        "clinical findings or recommendations."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=0.2,
            max_completion_tokens=4000,
        )

        choice = response.choices[0]
        interpretation = choice.message.content

        if not interpretation:
            raise GroqServiceError(
                "Groq returned an empty interpretation."
            )

        interpretation = interpretation.strip()

        if choice.finish_reason == "length":
            interpretation += (
                "\n\n**Report limitation:** The AI response "
                "reached its output token limit and may be "
                "incomplete. Review the report before using "
                "it for educational demonstration."
            )

        return interpretation

    except GroqServiceError:
        raise

    except Exception as exc:
        raise GroqServiceError(
            f"Unable to generate the AI interpretation: {exc}"
        ) from exc
