
"""TDM Helper - educational Digoxin assessment prototype."""

from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

from services.assessment_service import build_digoxin_assessment
from services.report_service import format_digoxin_report


# --------------------------------------------------
# 1. APPLICATION CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="TDM Helper",
    page_icon="💊",
    layout="wide",
)

APP_TIMEZONE = ZoneInfo("Asia/Karachi")

local_now = datetime.now(APP_TIMEZONE)
last_dose_default = local_now - timedelta(hours=10)


# --------------------------------------------------
# 2. SESSION STATE INITIALIZATION
# --------------------------------------------------

if "assessment_history" not in st.session_state:
    st.session_state.assessment_history = []

if "latest_assessment" not in st.session_state:
    st.session_state.latest_assessment = None

if "assessment_error" not in st.session_state:
    st.session_state.assessment_error = None


# --------------------------------------------------
# 3. HOME PAGE
# --------------------------------------------------

def render_home() -> None:

    st.title("💊 TDM Helper")

    st.subheader(
        "AI-Assisted Therapeutic Drug Monitoring "
        "and Dose Support System"
    )

    st.write(
        "An educational prototype that organizes "
        "fictional patient information, checks "
        "Digoxin sample timing, and prepares "
        "assessment reports."
    )

    st.warning(
        "EDUCATIONAL HACKATHON PROTOTYPE. "
        "Use fictional patient information only. "
        "This is not an approved clinical "
        "prescribing system."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Initial drug", "Digoxin")
    col2.metric("Initial population", "Adults 18+")
    col3.metric("Indication", "HFrEF only")

    st.markdown("### What this version can do")

    st.markdown(
        "- Validate basic patient information.\n"
        "- Normalize supported Digoxin concentration units.\n"
        "- Calculate elapsed time between the last dose "
        "and blood collection.\n"
        "- Flag sample timing requiring review.\n"
        "- Maintain fictional assessment history "
        "during the current session.\n"
        "- Generate downloadable reports."
    )

    st.markdown("### What this version cannot do")

    st.markdown(
        "- Diagnose Digoxin toxicity.\n"
        "- Determine whether a patient is clinically safe.\n"
        "- Estimate kidney function.\n"
        "- Compare concentrations against a clinical target "
        "until Pharmacy approval.\n"
        "- Recommend or prescribe a dose."
    )


# --------------------------------------------------
# 4. PATIENT ASSESSMENT PAGE
# --------------------------------------------------

def render_assessment() -> None:

    st.title("Patient Assessment")

    st.caption(
        "Digoxin | Adult HFrEF | Chronic oral therapy"
    )

    st.info(
        "This form currently validates information "
        "and sample timing. Clinical concentration "
        "interpretation is disabled pending Pharmacy approval."
    )

    with st.form("digoxin_assessment_form", border=True):

        # Patient information
        st.subheader("1. Patient Information")

        patient_col, age_col = st.columns(2)

        with patient_col:

            patient_id = st.text_input(
                "Fictional patient ID",
                placeholder="DEMO-001",
                help=(
                    "Do not enter real patient names, "
                    "hospital numbers or identity numbers."
                ),
            )

        with age_col:

            age = st.number_input(
                "Age (years)",
                min_value=0,
                max_value=120,
                value=18,
                step=1,
            )

        st.text_input(
            "Clinical indication",
            value="Heart failure with reduced ejection fraction (HFrEF)",
            disabled=True,
        )

        st.text_input(
            "Route of administration",
            value="Oral",
            disabled=True,
        )

        st.divider()

        # Medication information
        st.subheader("2. Medication Information")

        dose_col, frequency_col = st.columns(2)

        with dose_col:

            dose_mg = st.text_input(
                "Current Digoxin dose (mg)",
                placeholder="Example: 0.125",
                help=(
                    "Recorded for context only. "
                    "No dose calculation is performed."
                ),
            )

        with frequency_col:

            frequency = st.selectbox(
                "Dosing frequency",
                [
                    "Once daily",
                    "Twice daily",
                    "Other / not recorded",
                ],
            )

        st.divider()

        # Dose and blood sample timing
        st.subheader("3. Dose and Sample Timing")

        dose_date_col, dose_time_col = st.columns(2)

        with dose_date_col:

            last_dose_date = st.date_input(
                "Date of last dose",
                value=last_dose_default.date(),
                max_value=local_now.date(),
                format="DD/MM/YYYY",
            )

        with dose_time_col:

            last_dose_clock = st.time_input(
                "Time of last dose",
                value=last_dose_default.time().replace(
                    tzinfo=None,
                    second=0,
                    microsecond=0,
                ),
                step=timedelta(minutes=1),
                format="24h",
            )

        sample_date_col, sample_time_col = st.columns(2)

        with sample_date_col:

            sample_date = st.date_input(
                "Blood sample date",
                value=local_now.date(),
                max_value=local_now.date(),
                format="DD/MM/YYYY",
            )

        with sample_time_col:

            sample_clock = st.time_input(
                "Blood sample time",
                value=local_now.time().replace(
                    tzinfo=None,
                    second=0,
                    microsecond=0,
                ),
                step=timedelta(minutes=1),
                format="24h",
            )

        pre_dose_confirmed = st.checkbox(
            "A clinician has confirmed this sample "
            "was collected immediately before the next "
            "scheduled dose.",
            help=(
                "Only select this when pre-dose timing "
                "has actually been confirmed."
            ),
        )

        next_dose_time_input = st.text_input(
            "Next scheduled dose date and time",
            placeholder="YYYY-MM-DD HH:MM",
            help=(
                "Required only when the pre-dose checkbox is selected. "
                "Use 24-hour time, for example: 2026-12-20 08:00."
            ),
        )

        st.divider()

        # Concentration information
        st.subheader("4. Laboratory Information")

        concentration_col, unit_col = st.columns(2)

        with concentration_col:

            concentration = st.text_input(
                "Measured Digoxin concentration",
                placeholder="Example: 0.7",
            )

        with unit_col:

            concentration_unit = st.selectbox(
                "Concentration unit",
                ["ng/mL", "µg/L", "mcg/L"],
            )

        st.caption(
            "The following laboratory values are recorded "
            "as clinical context only. This version does "
            "not interpret them or apply thresholds."
        )

        potassium_col, magnesium_col = st.columns(2)

        with potassium_col:

            potassium = st.text_input(
                "Potassium (mmol/L)",
                placeholder="Optional",
            )

        with magnesium_col:

            magnesium = st.text_input(
                "Magnesium",
                placeholder="Optional",
            )

            magnesium_unit = st.selectbox(
                "Magnesium unit",
                ["mmol/L", "mg/dL"],
                key="magnesium_unit",
            )

        creatinine_col, calcium_col = st.columns(2)

        with creatinine_col:

            creatinine = st.text_input(
                "Serum creatinine",
                placeholder="Optional",
            )

            creatinine_unit = st.selectbox(
                "Creatinine unit",
                ["mg/dL", "µmol/L"],
                key="creatinine_unit",
            )

        with calcium_col:

            calcium = st.text_input(
                "Calcium",
                placeholder="Optional",
            )

            calcium_unit = st.selectbox(
                "Calcium unit",
                ["mmol/L", "mg/dL"],
                key="calcium_unit",
            )

        st.divider()

        # Clinical context
        st.subheader("5. Clinical Context")

        symptoms = st.multiselect(
            "Reported symptoms (select all that apply)",
            [
                "Nausea or vomiting",
                "Loss of appetite",
                "Confusion",
                "Visual disturbance",
                "Unusual weakness",
                "Reported rhythm abnormality",
            ],
        )

        other_medications = st.text_area(
            "Other medications / interaction notes",
            placeholder=(
                "Record relevant medicines for pharmacist "
                "review. This version does not run an "
                "interaction checker."
            ),
            max_chars=1000,
        )

        submitted = st.form_submit_button(
            "Validate Assessment",
            type="primary",
            width="stretch",
        )

    # --------------------------------------------------
    # PROCESS SUBMITTED FORM
    # --------------------------------------------------

    if submitted:

        last_dose_datetime = datetime.combine(
            last_dose_date,
            last_dose_clock,
        )

        sample_datetime = datetime.combine(
            sample_date,
            sample_clock,
        )

        try:

            next_dose_datetime = None

            if pre_dose_confirmed:

                if not next_dose_time_input.strip():
                    raise ValueError(
                        "Enter the next scheduled dose date and time "
                        "for pre-dose verification."
                    )

                try:
                    next_dose_datetime = datetime.strptime(
                        next_dose_time_input.strip(),
                        "%Y-%m-%d %H:%M",
                    )
                except ValueError:
                    raise ValueError(
                        "Enter the next scheduled dose time "
                        "in YYYY-MM-DD HH:MM format."
                    ) from None

            result = build_digoxin_assessment(
                patient_id=patient_id,
                age=age,
                dose_mg=dose_mg,
                frequency=frequency,
                concentration=concentration,
                concentration_unit=concentration_unit,
                last_dose_time=last_dose_datetime,
                sample_time=sample_datetime,
                pre_dose_confirmed=pre_dose_confirmed,
                next_dose_time=next_dose_datetime,
                potassium=potassium,
                magnesium=magnesium,
                magnesium_unit=magnesium_unit,
                creatinine=creatinine,
                creatinine_unit=creatinine_unit,
                calcium=calcium,
                calcium_unit=calcium_unit,
                symptoms=symptoms,
                other_medications=other_medications,
            )

        except ValueError as exc:

            st.session_state.assessment_error = str(exc)
            st.session_state.latest_assessment = None

        else:

            st.session_state.assessment_error = None
            st.session_state.latest_assessment = result

            st.session_state.assessment_history.insert(
                0,
                result,
            )

            st.success(
                "Input validation completed. "
                "Review the timing results below."
            )

    if st.session_state.assessment_error:

        st.error(st.session_state.assessment_error)

    # --------------------------------------------------
    # DISPLAY RESULTS
    # --------------------------------------------------

    latest = st.session_state.latest_assessment

    if latest:

        st.divider()
        st.header("Assessment Results")
        with st.expander("Debug: Values used in this assessment"):
            st.write("Dose:", latest["dose_mg"], "mg")
            st.write("Last dose time:", latest["last_dose_time"])
            st.write("Sample time:", latest["sample_time"])
            st.write(
                "Calculated hours:",
                latest["hours_since_last_dose"],
            )

        st.caption(
            "These are data-validation and sample-timing "
            "results, not a clinical diagnosis."
        )

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric(
            "Normalized concentration",
            f"{latest['concentration_ng_ml']} ng/mL",
        )

        metric2.metric(
            "Hours since last dose",
            f"{latest['hours_since_last_dose']:.2f}",
        )

        metric3.metric(
            "Timing status",
            latest["timing_status"].replace(
                "_", " "
            ).title(),
        )

        if latest["timing_status"] == "too_early":

            st.error(latest["timing_message"])

        elif latest["timing_status"] == "preferred_window":

            st.info(
                latest["timing_message"]
                + " This is a timing result only, "
                + "not clinical clearance."
            )

        else:

            #st.warning(latest["timing_message"])

            st.subheader("Provisional Concentration Comparison")

        status = latest["clinical_interpretation"]

        status_labels = {
            "provisional_below_reference_target":
                "Below proposed reference range",

            "provisional_within_reference_target":
                "Within proposed reference range",

            "provisional_at_or_above_reference_upper_boundary":
                "At or above proposed upper boundary",

            "sampling_not_eligible":
                "Comparison blocked — sample too early",

            "pre_dose_verification_required":
                "Pre-dose verification required",

            "unsupported_indication":
                "Unsupported clinical indication",
        }

        label = status_labels.get(
            status,
            "Comparison unavailable",
        )

        if status == "provisional_within_reference_target":
            st.success(label)

        elif status in {
            "provisional_below_reference_target",
            "provisional_at_or_above_reference_upper_boundary",
        }:
            st.warning(label)

        else:
            st.error(label)

        st.write(latest["clinical_interpretation_message"])

        st.info(
            "Provisional educational comparison only. "
            "Proposed HFrEF reference range: 0.5 to less "
            "than 0.9 ng/mL. This rule is pending Pharmacy "
            "approval and has not been clinically validated "
            "for automated decision-making."
        )

        st.caption(
            "Source: " + latest["clinical_interpretation_source"]
        )

        st.warning(
            "This comparison does not diagnose Digoxin toxicity, "
            "establish patient safety, or recommend a dose change. "
            "Clinical assessment by a qualified healthcare "
            "professional remains necessary."
        )

        with st.expander("View recorded clinical context"):

            st.write({
                "Potassium": latest["potassium"],
                "Magnesium": latest["magnesium"],
                "Serum creatinine": latest["creatinine"],
                "Calcium": latest["calcium"],
                "Symptoms": latest["symptoms"],
                "Other medications": latest["other_medications"],
            })

        report = format_digoxin_report(latest)

        st.download_button(
            "Download Assessment Report (.txt)",
            data=report.encode("utf-8"),
            file_name=(
                f"{latest['patient_id']}_digoxin_assessment.txt"
            ),
            mime="text/plain",
            type="primary",
            width="stretch",
            on_click="ignore",
        )


# --------------------------------------------------
# 5. HISTORY AND DOWNLOADS PAGE
# --------------------------------------------------

def render_history() -> None:

    st.title("Assessment History")

    st.caption(
        "Records are stored only in the current browser session."
    )

    history = st.session_state.assessment_history

    if not history:

        st.info(
            "No assessments have been submitted "
            "in this session yet."
        )

        return

    display_columns = [
        "patient_id",
        "age_years",
        "concentration_ng_ml",
        "hours_since_last_dose",
        "timing_status",
        "created_at_utc",
    ]

    frame = pd.DataFrame(history)

    st.dataframe(
        frame[display_columns],
        width="stretch",
        hide_index=True,
    )

    csv_data = frame[display_columns].to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download History (.csv)",
        data=csv_data,
        file_name="tdm_helper_fictional_assessment_history.csv",
        mime="text/csv",
        width="stretch",
        on_click="ignore",
    )

    if st.button("Clear Current Session History"):

        st.session_state.assessment_history = []
        st.session_state.latest_assessment = None

        st.rerun()


# --------------------------------------------------
# 6. SCOPE AND REFERENCES PAGE
# --------------------------------------------------

def render_scope() -> None:

    st.title("Scope, Safety and References")

    st.subheader("Current Supported Scope")

    st.write(
        "Adults aged 18 or older, chronic oral Digoxin "
        "therapy, HFrEF indication, and fictional "
        "demonstration data only."
    )

    st.subheader("Clinical Approval Status")

    st.warning(
        "The proposed HFrEF concentration reference "
        "of 0.5 to less than 0.9 ng/mL is documented "
        "for research, but automated target comparison "
        "is disabled pending Pharmacy review and approval."
    )

    st.subheader("Current Exclusions")

    st.markdown(
        "- Paediatric patients and pregnancy.\n"
        "- Dialysis or unstable kidney function.\n"
        "- Suspected acute overdose.\n"
        "- Dose calculation or prescribing.\n"
        "- Automatic drug-interaction decisions."
    )

    st.subheader("References for Pharmacy Review")

    st.markdown(
        "- [NHS Specialist Pharmacy Service — "
        "Digoxin monitoring]"
        "(https://sps.nhs.uk/monitorings/digoxin-monitoring/)\n"
        "- [2022 AHA/ACC/HFSA Heart Failure Guideline]"
        "(https://professional.heart.org/en/science-news/"
        "2022-guideline-for-the-management-of-heart-failure/)\n"
        "- [DailyMed — Digoxin prescribing information]"
        "(https://dailymed.nlm.nih.gov/dailymed/)\n"
        "- [Andrews et al. (2023) — Digoxin toxicity]"
        "(https://pmc.ncbi.nlm.nih.gov/articles/PMC10599802/)"
    )

    st.caption(
        "Educational prototype draft. "
        "Clinical rules require review before use."
    )


# --------------------------------------------------
# 7. SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.title("💊 TDM Helper")

    page = st.radio(
        "Navigation",
        [
            "Home",
            "Patient Assessment",
            "History & Downloads",
            "Scope & References",
        ],
    )

    st.divider()

    st.caption(
        "Educational prototype | Fictional data only"
    )


# --------------------------------------------------
# 8. PAGE ROUTING
# --------------------------------------------------

if page == "Home":

    render_home()

elif page == "Patient Assessment":

    render_assessment()

elif page == "History & Downloads":

    render_history()

else:

    render_scope()
