from fastapi import APIRouter

from app.api.v1.endpoints.admin import router as admin_router
from app.api.v1.endpoints.billing import router as billing_router
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.patient import router as patient_router

v1_router = APIRouter()
v1_router.include_router(health_router, tags=["health"])
v1_router.include_router(patient_router, prefix="/patient", tags=["patient"])
v1_router.include_router(admin_router, prefix="/admin", tags=["admin"])
v1_router.include_router(billing_router, prefix="/payments", tags=["billing"])
