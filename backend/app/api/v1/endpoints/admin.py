from fastapi import APIRouter, HTTPException

from app.core.store import store
from app.schemas.common import CloseConsultationRequest, CloseConsultationResponse, ConsultationRead, DispatchRequest

router = APIRouter()


@router.post("/dispatch", response_model=ConsultationRead)
def dispatch_consultation(payload: DispatchRequest) -> ConsultationRead:
    try:
        consultation = store.dispatch_consultation(
            consultation_id=payload.consultation_id,
            medic_name=payload.medic_name,
            doctor_name=payload.doctor_name,
            meet_link=payload.meet_link,
        )
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    return ConsultationRead.model_validate(consultation)


@router.post("/close", response_model=CloseConsultationResponse)
def close_consultation(payload: CloseConsultationRequest) -> CloseConsultationResponse:
    try:
        consultation = store.apply_closure_notes(
            consultation_id=payload.consultation_id,
            vitals=payload.vitals.model_dump(),
            doctor_notes=payload.doctor_notes,
            prescription_url=payload.prescription_url,
        )
        bill = store.calculate_bill(
            consultation_id=payload.consultation_id,
            time_minutes=payload.time_minutes,
            distance_km=payload.distance_km,
            base_weight=payload.base_weight,
        )
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    return CloseConsultationResponse(
        consultation=ConsultationRead.model_validate(consultation),
        bill=bill,
    )
