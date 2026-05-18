# Phase 5 Status (Single Source)

Last updated: 2026-03-28
Owner: Fullstack hardening pass

## Done

### Auth and role security
- Backend now supports `POST /v1/auth/register` as canonical alias to signup.
- Backend signup now uses Supabase Admin API with service role key to create Auth users.
- Backend `GET /v1/auth/me` now resolves role from `profiles` for authoritative role responses.
- Frontend auth flows in core portal layers are moved to backend proxy (`backendApi`):
	- `portalAuthStore`
	- `PortalLoginOverlay`
	- `authServices` in `supabaseServices`
- Added route guard middleware using auth cookies (`sc_token`, `sc_role`) for `/portal/*` role sections.

### GPS relay hardening
- Redis GPS cache TTL reduced from 3600s to 60s.
- Active backend websocket relay (`endpoints/websockets.py`) now uses `consultation:{id}` rooms.
- Patient tracking subscription updated to subscribe by `consultationId` (not `medicId`).

### Clinical gatekeeping (video)
- `GET /v1/video/token` now enforces:
	- Consultation status is `arrived` or `in_consultation`.
	- Requesting user is assigned medic/doctor for that consultation.
- Legacy `doctor-initiate` and `medic-join` endpoints now require authenticated identity matching.

### Offline vitals and idempotency path
- Added Dexie offline queue (`offline_vitals`) in frontend.
- Added global `SyncManager` to replay queued vitals on `online` events.
- Vitals page now:
	- Queues vitals locally while offline.
	- Uses backend endpoint when online.
- Added backend endpoint:
	- `POST /v1/consultation/{id}/vitals`
	- Supports idempotency via `syncKey`.

### Database hardening migration
- Added `sano-care/supabase/migrations/006_phase5_auth_vitals_hardening.sql`:
	- Adds `vitals.sync_key`.
	- Adds unique index `(consultation_id, sync_key)` where sync key exists.
	- Adds trigger to lock `profiles.role` updates after registration.

## In Progress / Next

1. Complete remaining direct Supabase auth call removals in legacy/secondary auth hooks.
2. Add backend close-case enhancement to persist `risk_tag` in consultation closure path if schema supports it.
3. Add integration smoke tests for:
	 - Role middleware redirects
	 - Video token reject/allow rules
	 - Offline vitals replay duplicate handling
4. Verify migration `006` applied in target Supabase project and run end-to-end check.

## Validation Checklist

1. Apply migrations in order through `006`.
2. Start backend and frontend.
3. Test role login via portal and confirm route redirects by role.
4. Confirm patient tracking receives websocket updates while medic publishes GPS.
5. Confirm video token endpoint denies unauthorized consultation access.
6. Disable network on field-node vitals page, enter vitals, re-enable network, verify replay + no duplicate insert by same `syncKey`.
