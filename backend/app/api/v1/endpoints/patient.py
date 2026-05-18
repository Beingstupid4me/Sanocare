from fastapi import APIRouter, HTTPException, Query

from app.core.store import store
from app.schemas.common import ConsultationRead, FamilyMemberRead, PatientHomeResponse, PatientTimelineResponse

router = APIRouter()


@router.get("/families", response_model=list[FamilyMemberRead])
def list_families() -> list[FamilyMemberRead]:
    return [FamilyMemberRead.model_validate(item) for item in store.list_families()]


@router.get("/home", response_model=PatientHomeResponse)
def patient_home(family_member_id: str | None = Query(default=None)) -> PatientHomeResponse:
    try:
        payload = store.get_patient_home(family_member_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    return PatientHomeResponse.model_validate(payload)


@router.get("/timeline", response_model=PatientTimelineResponse)
def timeline(family_member_id: str | None = Query(default=None)) -> PatientTimelineResponse:
    try:
        payload = store.get_timeline(family_member_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    return PatientTimelineResponse.model_validate(payload)


@router.get("/consultations/{consultation_id}", response_model=ConsultationRead)
def consultation_detail(consultation_id: str) -> ConsultationRead:
    try:
        return ConsultationRead.model_validate(store.get_consultation(consultation_id))
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
