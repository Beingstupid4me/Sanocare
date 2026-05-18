from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


DEFAULT_FAMILIES = [
    {
        "id": "fam-self",
        "user_id": "user-dev-001",
        "full_name": "Alice Johnson",
        "relationship": "Self",
        "age": 32,
        "blood_group": "O+",
        "allergies": "Penicillin",
        "emergency_contact": "+1-555-0100",
    },
    {
        "id": "fam-father",
        "user_id": "user-dev-001",
        "full_name": "Robert Johnson",
        "relationship": "Parent",
        "age": 62,
        "blood_group": "B+",
        "allergies": "Shellfish",
        "emergency_contact": "+1-555-0101",
    },
    {
        "id": "fam-mother",
        "user_id": "user-dev-001",
        "full_name": "Marie Johnson",
        "relationship": "Parent",
        "age": 60,
        "blood_group": "A-",
        "allergies": "None",
        "emergency_contact": "+1-555-0102",
    },
]

DEFAULT_CONSULTATIONS = [
    {
        "id": "cons-self-001",
        "family_member_id": "fam-self",
        "title": "Follow-up consultation",
        "doctor_name": "Dr. Priya Sharma",
        "medic_name": "Medic Asha",
        "consultation_type": "video",
        "status": "DISPATCHED",
        "created_at": "2026-05-05T08:10:00+00:00",
        "dispatched_at": "2026-05-05T08:40:00+00:00",
        "meet_link": "https://meet.example.com/sanocare-cons-self-001",
        "summary": "Active consultation in progress with a remote doctor.",
        "vitals": None,
        "doctor_notes": None,
        "prescription_url": None,
        "base_cost": 0,
        "time_cost": 0,
        "distance_cost": 0,
        "total_cost": 0,
    },
    {
        "id": "cons-self-002",
        "family_member_id": "fam-self",
        "title": "Annual health review",
        "doctor_name": "Dr. R. Mehta",
        "medic_name": "Medic Asha",
        "consultation_type": "in-person",
        "status": "CLOSED",
        "created_at": "2026-04-19T18:20:00+00:00",
        "dispatched_at": "2026-04-19T18:30:00+00:00",
        "meet_link": "https://meet.example.com/annual-review",
        "summary": "Cardiac screening, medication review, and wellness guidance.",
        "vitals": {
            "bp": "122/80",
            "temperature": "98.1°F",
            "spo2": "99%",
            "heart_rate": "71 bpm",
            "blood_sugar": "96 mg/dL",
        },
        "doctor_notes": "Stable vitals. Continue the current lifestyle plan and monitor blood pressure weekly.",
        "prescription_url": "https://example.com/prescription-annual-review.pdf",
        "base_cost": 499,
        "time_cost": 600,
        "distance_cost": 50,
        "total_cost": 1149,
    },
    {
        "id": "cons-mother-001",
        "family_member_id": "fam-mother",
        "title": "Blood pressure review",
        "doctor_name": "Dr. N. Kapoor",
        "medic_name": "Medic Rohan",
        "consultation_type": "video",
        "status": "CLOSED",
        "created_at": "2026-04-27T10:00:00+00:00",
        "dispatched_at": "2026-04-27T10:15:00+00:00",
        "meet_link": "https://meet.example.com/bp-review",
        "summary": "Routine hypertension follow-up with diet guidance.",
        "vitals": {
            "bp": "134/86",
            "temperature": "98.2°F",
            "spo2": "97%",
            "heart_rate": "76 bpm",
            "blood_sugar": "118 mg/dL",
        },
        "doctor_notes": "BP slightly elevated. Keep monitoring and reduce sodium intake.",
        "prescription_url": "https://example.com/prescription-bp-review.pdf",
        "base_cost": 499,
        "time_cost": 400,
        "distance_cost": 30,
        "total_cost": 929,
    },
]


class MemoryStore:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.families = deepcopy(DEFAULT_FAMILIES)
        self.consultations = deepcopy(DEFAULT_CONSULTATIONS)

    def list_families(self) -> list[dict]:
        return deepcopy(self.families)

    def get_family(self, family_member_id: str | None) -> dict:
        if family_member_id:
            for family in self.families:
                if family["id"] == family_member_id:
                    return deepcopy(family)
            raise KeyError(f"Family member '{family_member_id}' was not found.")

        if not self.families:
            raise KeyError("No family members are available.")

        return deepcopy(self.families[0])

    def list_consultations(self, family_member_id: str | None = None) -> list[dict]:
        consultations = [
            consultation
            for consultation in self.consultations
            if family_member_id is None or consultation["family_member_id"] == family_member_id
        ]
        consultations.sort(key=lambda item: item["created_at"], reverse=True)
        return deepcopy(consultations)

    def get_consultation(self, consultation_id: str) -> dict:
        for consultation in self.consultations:
            if consultation["id"] == consultation_id:
                return deepcopy(consultation)
        raise KeyError(f"Consultation '{consultation_id}' was not found.")

    def get_patient_home(self, family_member_id: str | None = None) -> dict:
        family = self.get_family(family_member_id)
        consultations = self.list_consultations(family["id"])
        active_consultation = next(
            (
                consultation
                for consultation in consultations
                if consultation["status"] in {"PENDING", "DISPATCHED", "IN_CONSULTATION"}
            ),
            None,
        )

        stats = {
            "consultations": len(consultations),
            "completed": sum(1 for consultation in consultations if consultation["status"] == "CLOSED"),
            "pending_prescriptions": sum(1 for consultation in consultations if not consultation.get("prescription_url")),
        }

        return {
            "family_members": self.list_families(),
            "selected_family": family,
            "active_consultation": deepcopy(active_consultation) if active_consultation else None,
            "stats": stats,
            "recent_consultations": consultations[:5],
        }

    def get_timeline(self, family_member_id: str | None = None) -> dict:
        family = self.get_family(family_member_id)
        return {
            "family_member_id": family["id"],
            "consultations": self.list_consultations(family["id"]),
        }

    def dispatch_consultation(self, consultation_id: str, medic_name: str, doctor_name: str, meet_link: str) -> dict:
        consultation = self._find_mutable_consultation(consultation_id)
        consultation.update(
            {
                "status": "DISPATCHED",
                "medic_name": medic_name,
                "doctor_name": doctor_name,
                "meet_link": meet_link,
                "dispatched_at": utc_now(),
            }
        )
        return deepcopy(consultation)

    def apply_closure_notes(
        self,
        consultation_id: str,
        vitals: dict,
        doctor_notes: str,
        prescription_url: str | None,
    ) -> dict:
        consultation = self._find_mutable_consultation(consultation_id)
        consultation.update(
            {
                "vitals": deepcopy(vitals),
                "doctor_notes": doctor_notes,
                "prescription_url": prescription_url,
                "status": "CLOSED",
            }
        )
        return deepcopy(consultation)

    def calculate_bill(
        self,
        consultation_id: str,
        time_minutes: int,
        distance_km: float,
        base_weight: float | None = None,
    ) -> dict:
        consultation = self._find_mutable_consultation(consultation_id)
        base_cost = float(base_weight if base_weight is not None else 499)
        time_cost = float(time_minutes) * 20.0
        distance_cost = float(distance_km) * 10.0
        total = base_cost + time_cost + distance_cost

        consultation.update(
            {
                "base_cost": base_cost,
                "time_cost": time_cost,
                "distance_cost": distance_cost,
                "total_cost": total,
                "status": "CLOSED",
            }
        )

        return {
            "consultation_id": consultation_id,
            "base_cost": base_cost,
            "time_cost": time_cost,
            "distance_cost": distance_cost,
            "total": total,
        }

    def _find_mutable_consultation(self, consultation_id: str) -> dict:
        for consultation in self.consultations:
            if consultation["id"] == consultation_id:
                return consultation
        raise KeyError(f"Consultation '{consultation_id}' was not found.")


store = MemoryStore()
