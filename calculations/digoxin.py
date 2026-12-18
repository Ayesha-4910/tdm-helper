
"""Basic Digoxin sampling-time calculations."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class SampleTimingAssessment:
    """Result of a Digoxin sample-timing assessment."""

    hours_since_last_dose: float
    status: str
    minimum_interval_met: bool
    within_preferred_window: bool
    pre_dose_sample_reported: bool
    message: str


def calculate_elapsed_hours(
    last_dose_time: datetime,
    sample_time: datetime,
) -> float:
    """Calculate hours between the last dose and blood collection."""

    if not isinstance(last_dose_time, datetime):
        raise ValueError("Last dose time must be a valid date and time.")

    if not isinstance(sample_time, datetime):
        raise ValueError("Sample time must be a valid date and time.")

    last_offset = last_dose_time.utcoffset()
    sample_offset = sample_time.utcoffset()

    if (last_offset is None) != (sample_offset is None):
        raise ValueError("Timezone information must be consistent.")

    elapsed_seconds = (
        sample_time - last_dose_time
    ).total_seconds()

    if elapsed_seconds < 0:
        raise ValueError(
            "Blood collection cannot occur before the last dose."
        )

    return elapsed_seconds / 3600


def assess_sample_timing(
    last_dose_time: datetime,
    sample_time: datetime,
    sample_is_pre_dose: bool = False,
) -> SampleTimingAssessment:
    """Assess timing without diagnosing toxicity or safety."""

    elapsed = calculate_elapsed_hours(last_dose_time, sample_time)

    if sample_is_pre_dose:
        return SampleTimingAssessment(
            hours_since_last_dose=round(elapsed, 2),
            status="reported_pre_dose",
            minimum_interval_met=False,
            within_preferred_window=False,
            pre_dose_sample_reported=True,
            message=(
                "A pre-dose sample has been reported. "
                "Verify that collection occurred immediately "
                "before the next scheduled dose."
            ),
        )

    if elapsed < 6:
        return SampleTimingAssessment(
            hours_since_last_dose=round(elapsed, 2),
            status="too_early",
            minimum_interval_met=False,
            within_preferred_window=False,
            pre_dose_sample_reported=False,
            message=(
                "The sample was collected less than 6 hours "
                "after the last dose. Do not use it for routine "
                "concentration interpretation."
            ),
        )

    if elapsed < 8:
        return SampleTimingAssessment(
            hours_since_last_dose=round(elapsed, 2),
            status="minimum_interval_met",
            minimum_interval_met=True,
            within_preferred_window=False,
            pre_dose_sample_reported=False,
            message=(
                "The minimum 6-hour interval has been met, "
                "but the preferred 8-12-hour window has not."
            ),
        )

    if elapsed <= 12:
        return SampleTimingAssessment(
            hours_since_last_dose=round(elapsed, 2),
            status="preferred_window",
            minimum_interval_met=True,
            within_preferred_window=True,
            pre_dose_sample_reported=False,
            message=(
                "The sample falls within the preferred "
                "8-12-hour post-dose window. Clinical context "
                "is still required."
            ),
        )

    return SampleTimingAssessment(
        hours_since_last_dose=round(elapsed, 2),
        status="outside_preferred_window",
        minimum_interval_met=True,
        within_preferred_window=False,
        pre_dose_sample_reported=False,
        message=(
            "The sample is outside the preferred 8-12-hour window. "
            "Check the prescribed dosing schedule and sample timing."
        ),
    )
