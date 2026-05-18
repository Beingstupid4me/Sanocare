# Sanocare Revamp Backend

Minimal FastAPI backend for the Phase 8 revamp. The old portal-specific backend has been replaced with a smaller API that serves the patient vault and admin command center workflows.

## What it provides

- Health endpoint for uptime checks.
- Patient endpoints for home, timeline, and visit detail data.
- Admin endpoints for dispatching and closing consultations.
- Billing endpoint for the simple consultation cost calculation used by closure.
- A small pytest suite to keep the API behavior covered.

## Run locally

```bash
docker compose up --build
```

Open:

- `http://localhost:8000/docs`

## Test locally

```bash
pytest
```

## API surface

- `GET /v1/health`
- `GET /v1/patient/families`
- `GET /v1/patient/home`
- `GET /v1/patient/timeline`
- `GET /v1/patient/consultations/{consultation_id}`
- `POST /v1/admin/dispatch`
- `POST /v1/admin/close`
- `POST /v1/payments/calculate-bill`

Both `/v1/*` and `/api/v1/*` are exposed for compatibility.
