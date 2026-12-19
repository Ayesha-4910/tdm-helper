
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class PatientInfo:
    patient_id: str
    age: int
    weight_kg: Optional[float] = None
    sex_for_cockcroft_gault: Optional[str] = None
    indication: str = "HFrEF"


@dataclass
class DigoxinMedication:
    dose: float
    dose_unit: str
    frequency: str
    route: str = "Oral"
    dosage_form: Optional[str] = None
    treatment_start_date: Optional[datetime] = None
    last_dose_time: Optional[datetime] = None
    missed_doses: Optional[int] = None
    recent_dose_change: Optional[str] = None


@dataclass
class SampleInfo:
    concentration: float
    concentration_unit: str
    sample_time: datetime
    pre_dose_confirmed: bool
    next_scheduled_dose_time: Optional[datetime] = None


@dataclass
class LabResult:
    test_name: str
    value: float
    unit: str
    collected_at: Optional[datetime] = None


@dataclass
class ClinicalObservations:
    heart_rate: Optional[float] = None
    blood_pressure: Optional[str] = None
    ecg_findings: Optional[str] = None
    symptoms: list[str] = field(default_factory=list)
    symptom_severity: Optional[str] = None
    symptom_onset: Optional[str] = None


@dataclass
class MedicationRecord:
    name: str
    dose: Optional[str] = None
    frequency: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


@dataclass
class DigoxinAssessmentData:
    patient: PatientInfo
    medication: DigoxinMedication
    sample: SampleInfo

    laboratory_results: list[LabResult] = field(
        default_factory=list
    )

    clinical_observations: ClinicalObservations = field(
        default_factory=ClinicalObservations
    )

    other_medications: list[MedicationRecord] = field(
        default_factory=list
    )

    medical_history: Optional[str] = None

    # Estimated renal function information
    estimated_crcl_ml_min: Optional[float] = None
    crcl_formula: Optional[str] = None
    crcl_status: Optional[str] = None
    crcl_message: Optional[str] = None
