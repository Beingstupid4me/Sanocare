from __future__ import annotations

from time import perf_counter

import pytest
from fastapi.testclient import TestClient

from app.core.store import store
from app.main import app


client = TestClient(app)


def setup_function() -> None:
    store.reset()


def get_json(path: str, **kwargs: object) -> tuple[dict, float, int]:
    started_at = perf_counter()
    response = client.get(path, **kwargs)
    elapsed = perf_counter() - started_at
    return response.json(), elapsed, response.status_code


def test_health_endpoint() -> None:
    payload, elapsed, status_code = get_json("/v1/health")

    assert status_code == 200
    assert elapsed < 1.0
    assert payload["status"] == "ok"
    assert payload["app_name"] == "Sanocare Backend"


def test_health_endpoint_is_fast_enough() -> None:
    _, elapsed, status_code = get_json("/v1/health")

    assert status_code == 200
    assert elapsed < 0.25


def test_root_endpoint_returns_ok_payload() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/json")
    assert response.json() == {"status": "ok", "service": "Sanocare Backend"}


@pytest.mark.parametrize(
    ("path", "expected_status"),
    [
        ("/v1/health", 200),
        ("/api/v1/health", 200),
        ("/v1/patient/families", 200),
        ("/api/v1/patient/families", 200),
    ],
)
def test_compatibility_routes_work(path: str, expected_status: int) -> None:
    response = client.get(path)

    assert response.status_code == expected_status


def test_patient_families_list_is_stable() -> None:
    response = client.get("/v1/patient/families")

    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 3
    assert {family["id"] for family in payload} == {"fam-self", "fam-father", "fam-mother"}
    assert payload[0]["full_name"] == "Alice Johnson"


def test_patient_families_list_is_fast() -> None:
    _, elapsed, status_code = get_json("/v1/patient/families")

    assert status_code == 200
    assert elapsed < 0.25


def test_patient_home_returns_active_consultation() -> None:
    response = client.get("/v1/patient/home", params={"family_member_id": "fam-self"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["selected_family"]["id"] == "fam-self"
    assert payload["active_consultation"]["status"] == "DISPATCHED"
    assert payload["stats"]["consultations"] == 2


def test_patient_home_for_mother_family_is_filtered() -> None:
    response = client.get("/v1/patient/home", params={"family_member_id": "fam-mother"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["selected_family"]["id"] == "fam-mother"
    assert payload["stats"]["consultations"] == 1
    assert payload["stats"]["completed"] == 1
    assert payload["stats"]["pending_prescriptions"] == 0
    assert payload["active_consultation"] is None


def test_patient_home_default_request_uses_first_family() -> None:
    response = client.get("/v1/patient/home")

    assert response.status_code == 200
    payload = response.json()
    assert payload["selected_family"]["id"] == "fam-self"


def test_patient_home_is_fast() -> None:
    _, elapsed, status_code = get_json("/v1/patient/home", params={"family_member_id": "fam-self"})

    assert status_code == 200
    assert elapsed < 0.35


def test_patient_timeline_is_sorted_descending() -> None:
    response = client.get("/v1/patient/timeline", params={"family_member_id": "fam-self"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["family_member_id"] == "fam-self"
    consultation_ids = [item["id"] for item in payload["consultations"]]
    assert consultation_ids == ["cons-self-001", "cons-self-002"]


def test_patient_timeline_for_missing_family_returns_404() -> None:
    response = client.get("/v1/patient/timeline", params={"family_member_id": "missing-family"})

    assert response.status_code == 404


def test_consultation_detail_returns_expected_record() -> None:
    response = client.get("/v1/patient/consultations/cons-self-002")

    assert response.status_code == 200
    payload = response.json()
    assert payload["id"] == "cons-self-002"
    assert payload["status"] == "CLOSED"
    assert payload["prescription_url"] == "https://example.com/prescription-annual-review.pdf"


def test_unknown_consultation_returns_404() -> None:
    response = client.get("/v1/patient/consultations/unknown-consultation")

    assert response.status_code == 404


def test_dispatch_and_close_flow() -> None:
    dispatch_response = client.post(
        "/v1/admin/dispatch",
        json={
            "consultation_id": "cons-self-001",
            "medic_name": "Medic Joy",
            "doctor_name": "Dr. Priya Sharma",
            "meet_link": "https://meet.example.com/new-link",
        },
    )

    assert dispatch_response.status_code == 200
    assert dispatch_response.json()["status"] == "DISPATCHED"
    assert dispatch_response.json()["doctor_name"] == "Dr. Priya Sharma"
    assert dispatch_response.json()["meet_link"] == "https://meet.example.com/new-link"

    close_response = client.post(
        "/v1/admin/close",
        json={
            "consultation_id": "cons-self-001",
            "vitals": {
                "bp": "120/80",
                "temperature": "98.6°F",
                "spo2": "98%",
                "heart_rate": "72 bpm",
                "blood_sugar": "110 mg/dL",
            },
            "doctor_notes": "Patient is stable and advised rest.",
            "prescription_url": "https://example.com/prescription.pdf",
            "time_minutes": 30,
            "distance_km": 5,
            "base_weight": 499,
        },
    )

    assert close_response.status_code == 200
    payload = close_response.json()
    assert payload["consultation"]["status"] == "CLOSED"
    assert payload["bill"]["total"] == 1149.0
    assert payload["consultation"]["doctor_notes"] == "Patient is stable and advised rest."
    assert payload["consultation"]["prescription_url"] == "https://example.com/prescription.pdf"


def test_dispatch_of_missing_consultation_returns_404() -> None:
    response = client.post(
        "/v1/admin/dispatch",
        json={
            "consultation_id": "missing-consultation",
            "medic_name": "Medic Joy",
            "doctor_name": "Dr. Priya Sharma",
            "meet_link": "https://meet.example.com/new-link",
        },
    )

    assert response.status_code == 404


def test_close_of_missing_consultation_returns_404() -> None:
    response = client.post(
        "/v1/admin/close",
        json={
            "consultation_id": "missing-consultation",
            "vitals": {
                "bp": "120/80",
                "temperature": "98.6°F",
                "spo2": "98%",
                "heart_rate": "72 bpm",
                "blood_sugar": "110 mg/dL",
            },
            "doctor_notes": "Patient is stable and advised rest.",
            "prescription_url": "https://example.com/prescription.pdf",
            "time_minutes": 30,
            "distance_km": 5,
            "base_weight": 499,
        },
    )

    assert response.status_code == 404


def test_calculate_bill_endpoint() -> None:
    response = client.post(
        "/v1/payments/calculate-bill",
        json={
            "consultation_id": "cons-self-002",
            "time_minutes": 30,
            "distance_km": 5,
            "base_weight": 499,
        },
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1149.0


def test_calculate_bill_handles_zero_values() -> None:
    response = client.post( 
        "/v1/payments/calculate-bill",
        json={
            "consultation_id": "cons-self-002",
            "time_minutes": 0,
            "distance_km": 0,
            "base_weight": 499,
        },
    )

    assert response.status_code == 200
    assert response.json()["total"] == 499.0


def test_calculate_bill_negative_values_are_rejected() -> None:
    response = client.post(
        "/v1/payments/calculate-bill",
        json={
            "consultation_id": "cons-self-002",
            "time_minutes": -1,
            "distance_km": 0,
            "base_weight": 499,
        },
    )

    assert response.status_code == 422


def test_unknown_payment_consultation_returns_404() -> None:
    response = client.post(
        "/v1/payments/calculate-bill",
        json={
            "consultation_id": "missing-consultation",
            "time_minutes": 30,
            "distance_km": 5,
            "base_weight": 499,
        },
    )

    assert response.status_code == 404


def test_store_reset_restores_defaults() -> None:
    store.dispatch_consultation(
        consultation_id="cons-self-001",
        medic_name="Medic Test",
        doctor_name="Dr. Test",
        meet_link="https://meet.example.com/test-link",
    )

    assert store.get_consultation("cons-self-001")["doctor_name"] == "Dr. Test"

    store.reset()

    assert store.get_consultation("cons-self-001")["doctor_name"] == "Dr. Priya Sharma"
