### 📘 Phase 5: The Hardening Roadmap (Mar 29 – Apr 2)

#### 1. Identity & Auth Proxy Migration (The "Immune System")
**Criticality: High | Goal: Authoritative Role Security.**
*   **Backend:** Standardize `/v1/auth/register`. Ensure the `SUPABASE_SERVICE_ROLE_KEY` is used to:
    1. Create the user in Auth.
    2. Create a row in the `profiles` table with a **read-only role** (Locked via DB Trigger).
*   **Frontend:** Remove `@supabase/auth-helpers` or direct Supabase Auth calls. Use your custom `apiClient` to hit FastAPI for every login/signup action.
*   **Middleware:** Re-verify `middleware.ts`. It must now block routes based on the role returned by the FastAPI `/me` endpoint or the JWT payload, redirecting immediately.

#### 2. Consultation-Centric GPS Relay (The "Nervous System")
**Criticality: Medium | Goal: Accurate, ephemeral tracking.**
*   **Redis Correction:** Change TTL from 3600s to **60s**. In a real-time system, location data is "stale" after 1 minute.
*   **WebSocket Refactor:** Move from `medic:{id}` rooms to `consultation:{id}` rooms. 
    *   *Why:* The Patient doesn't need to track the Medic's entire day; they only need to track the Medic **during their specific consultation**.
*   **Broadcaster:** When FastAPI receives a coordinate from the Medic, it must broadcast to the `consultation:{id}` room. Both the Patient and the Admin Dashboard should join this specific room.

#### 3. Clinical Gatekeeping (The "Safe" Bridge)
**Criticality: High | Goal: Data Privacy & HIPAA Alignment.**
*   **Token Security:** Update `GET /v1/video/token`. 
*   **The Logic:** Before returning a LiveKit token, the backend must check:
    1. Is the `consultation_id` in status `arrived` or `in_consultation`?
    2. Is the `current_user.id` either the `assigned_medic_id` or `assigned_doctor_id` for that case?
    *   *Result:* Rejects access if a random doctor tries to join another doctor's room.

#### 4. PostGIS Billing & Atomic Closure (The "Ledger")
**Criticality: High | Goal: Zero-error Billing.**
*   **SQL Migration:** Create/Verify the SQL function `calculate_consultation_distance(consult_id)`. Use `ST_DistanceSphere` between `profiles.live_location` (snapshot at arrival) and `consultations.patient_location`.
*   **The `CLOSE` Transaction:** In FastAPI, wrap the closure in a transaction:
    1. Calculate distance via PostGIS.
    2. Calculate time delta.
    3. Update `consultations` table with `cost_total`, `risk_tag`, and `status='closed'`.
    4. Save SOAP notes.

#### 5. Offline Vitals & Replay Logic (The "Basement" Guard)
**Criticality: Medium (Academic Grade) | Goal: Resilience.**
*   **Dexie Setup:** Define the `offline_vitals` table in IndexedDB.
*   **The "Interceptor":** In the Medic vitals form, check `navigator.onLine`. 
    *   If offline: Save to Dexie + Trigger local notification.
*   **The "Flusher":** Implement a global `SyncManager` component. When `online` fires:
    1. Iterate Dexie records.
    2. Call `POST /v1/consultation/{id}/vitals` for each.
    3. **Idempotency:** Ensure the backend ignores duplicate vitals if the sync happens twice.

---
