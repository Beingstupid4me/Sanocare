from fastapi import APIRouter, HTTPException

from app.core.store import store
from app.schemas.common import BillRequest, BillResult

router = APIRouter()


@router.post("/calculate-bill", response_model=BillResult)
def calculate_bill(payload: BillRequest) -> BillResult:
    try:
        bill = store.calculate_bill(
            consultation_id=payload.consultation_id,
            time_minutes=payload.time_minutes,
            distance_km=payload.distance_km,
            base_weight=payload.base_weight,
        )
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    return BillResult.model_validate(bill)
