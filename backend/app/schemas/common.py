from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


ConsultationStatus = Literal["PENDING", "DISPATCHED", "IN_CONSULTATION", "CLOSED"]


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str


class FamilyMemberRead(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    user_id: str
    full_name: str
    relationship: str
    age: int | None = None
    blood_group: str | None = None
    allergies: str | None = None
    emergency_contact: str | None = None


class VitalsRead(BaseModel):
    bp: str
    temperature: str
    spo2: str
    heart_rate: str
    blood_sugar: str | None = None


class ConsultationRead(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    family_member_id: str
    title: str
    doctor_name: str
    medic_name: str | None = None
    consultation_type: str
    status: ConsultationStatus
    created_at: str
    dispatched_at: str | None = None
    meet_link: str | None = None
    summary: str
    vitals: VitalsRead | None = None
    doctor_notes: str | None = None
    prescription_url: str | None = None
    base_cost: float = 0
    time_cost: float = 0
    distance_cost: float = 0
    total_cost: float = 0


class PatientHomeResponse(BaseModel):
    family_members: list[FamilyMemberRead]
    selected_family: FamilyMemberRead
    active_consultation: ConsultationRead | None = None
    stats: dict[str, int]
    recent_consultations: list[ConsultationRead]


class PatientTimelineResponse(BaseModel):
    family_member_id: str
    consultations: list[ConsultationRead]


class DispatchRequest(BaseModel):
    consultation_id: str
    medic_name: str
    doctor_name: str
    meet_link: str


class BillRequest(BaseModel):
    consultation_id: str
    time_minutes: int = Field(ge=0)
    distance_km: float = Field(ge=0)
    base_weight: float | None = Field(default=None, ge=0)


class BillResult(BaseModel):
    consultation_id: str
    base_cost: float
    time_cost: float
    distance_cost: float
    total: float


class CloseConsultationRequest(BaseModel):
    consultation_id: str
    vitals: VitalsRead
    doctor_notes: str
    prescription_url: str | None = None
    time_minutes: int = Field(ge=0)
    distance_km: float = Field(ge=0)
    base_weight: float | None = Field(default=None, ge=0)


class CloseConsultationResponse(BaseModel):
    consultation: ConsultationRead
    bill: BillResult
