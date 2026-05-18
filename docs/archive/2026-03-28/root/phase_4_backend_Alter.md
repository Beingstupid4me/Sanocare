# 🛰️ SANO PULSE: THE SOVEREIGN ARCHITECTURAL MASTER PLAN (v2.0)
### Full Integration: PostGIS, WebSockets, LiveKit, and Offline-Resilience

## I. THE DATA ENGINE (Supabase + PostGIS)
*The system's "Memory" and "Spatial Intelligence."*

### 1. The Spatial Ledger (PostgreSQL)
*   **PostGIS Activation:** Enable the `postgis` extension.
*   **Table: `profiles`**: Add a `live_location` column of type `geography(POINT, 4326)`. This is where the Medic’s latest coordinate is stored for radius queries.
*   **Table: `consultations`**: Add `patient_location` column of type `geography(POINT, 4326)`.
*   **The Intelligence (SQL Function):** Create a database function `find_available_medics(patient_loc, radius_meters)` that returns a list of medics sorted by distance.

### 2. Security (RLS)
*   **Dynamic Policies:** Write policies that only allow a Medic to see a `consultation` if they are the one the algorithm assigned.
*   **Privacy:** Ensure `live_location` of medics is only visible to Admins and the specific Patient they are currently serving.

---

## II. THE NERVOUS SYSTEM (FastAPI + Redis + LiveKit)
*The system's "Reflexes" and "Communication."*

### 1. The Real-Time GPS Relay (WebSockets)
*   **Medic Stream:** Medics emit GPS pulses to FastAPI `/ws/location`.
*   **Dual-Write Logic:** 
    1.  FastAPI writes to **Redis** (High-speed, ephemeral) for the "Smooth Glide" map animation.
    2.  FastAPI writes to **Supabase** (Persistent) every 30-60 seconds or on state change (e.g., "Arrived") for audit logs.
*   **Broadcaster:** FastAPI pushes coordinates to the Patient's room via Socket.io.

### 2. The Video SFU (LiveKit)
*   **Signaling:** FastAPI generates the signed JWT tokens for room entry.
*   **Media:** LiveKit handles the video packets, ensuring 100% connectivity even behind strict Indian ISP firewalls.

### 3. The Transactional API
*   **State Machine:** Strictly validate every transition (`ARRIVED` can only happen after `DISPATCHED`).
*   **Billing:** On case closure, calculate the delta between `consultation_start` and `now`. Apply the B-Plan logic (₹499 + ₹100/5m).

---

## III. PERSONA WORKFLOWS: THE DEEP DIVE

### 🧑‍🦽 Persona 1: The Patient & Family
*   **Workflow:**
    1.  **Identity:** Login via Phone OTP. View Family Profiles.
    2.  **Booking:** Select "Medic Home Visit." The UI captures high-accuracy GPS.
    3.  **The "Ring 1" Wait:** UI shows "Finding best medic near you..."
    4.  **Live Pulse:** Once assigned, the map opens. The icon moves smoothly.
    5.  **Triage:** Joins the Video call. Views live vitals shared by the Medic.
    6.  **Vault:** Case ends; digital Rx and bill appear in the timeline.

### 🎒 Persona 2: The Field Node (The Medic)
*   **Workflow:**
    1.  **Identity:** Login, massive toggle: **"GO ON DUTY."**
    2.  **The Dispatch Interceptor:** WebSocket fires. Phone vibrates. High-urgency alert pops up showing: *Patient Location, Distance (calc via PostGIS), and "Accept" button.*
    3.  **Navigation:** One-tap to open Google Maps navigation.
    4.  **The Basement Mode (Offline):** 
        *   Clicks "Slide to Arrive." 
        *   Fills Vitals (BP, HR, SpO2). 
        *   If no signal, **Dexie.js (IndexedDB)** holds the data. 
        *   Background worker syncs once signal returns.
    5.  **Tele-Triage:** Points camera at patient. Watches the Doctor’s PIP (Picture-in-Picture).

### 🩺 Persona 3: The Clinical Node (The Doctor)
*   **Workflow:**
    1.  **Queue Management:** Real-time board of "Arrived" patients.
    2.  **Consultation Cockpit:** 
        *   **Visuals:** Full-screen Medic video + Real-time vitals sidebar.
        *   **Action:** Types SOAP notes manually.
    3.  **The Compliance Wall:** Ends visit. Must select "Risk: Stable/Referral" before the "Save" button activates.

### 🏢 Persona 4/5: Admin & Manager (HQ)
*   **Workflow:**
    1.  **The Heatmap:** Global view of the city. Hover over a Medic to see their battery level, speed, and current job.
    2.  **Manual Override:** If the PostGIS auto-dispatch isn't accepted within 2 minutes, the Admin manually drags a "Pending" patient onto an "Available" Medic.
    3.  **Staffing:** Register new Medics and Doctors.

---

## IV. "WOW" FEATURES (The Grade-A Polishing)
*   **Haptic Dispatch:** Medic’s phone uses the Vibration API for incoming jobs.
*   **Interpolated Mapping:** The car icon on the map doesn't teleport; it uses `L.Marker.movingMarker` or CSS transitions to glide between GPS points.
*   **Audio Alerts:** High-frequency "Soft Pop" for every new patient booking.
*   **Battery Sync:** Medic's battery percentage is sent with GPS. If it's <15%, the dispatch engine stops sending them new jobs.

---

## V. THE 10X AGENT GUIDANCE (Technical Specs)

### 1. Next.js PWA Implementation
*   **Middleware:** Strictly check `profiles.role` in the JWT. Redirect `/portal/doctor` attempts by patients.
*   **State:** Use `zustand/persist` with `IDBStorage` for the Medic's vitals queue.
*   **Real-time:** Subscribe to `consultations` table changes to trigger UI state shifts.

### 2. FastAPI Backend Implementation
*   **Dependency Injection:** A `get_current_active_user` function that verifies the Supabase JWT.
*   **Redis Integration:** Use `redis-py` for the GPS buffer.
*   **LiveKit SDK:** Use `livekit-server-sdk` for token generation.
*   **PostGIS Logic:** (Example)
    ```sql
    -- The core SQL logic for the Agent to implement
    SELECT * FROM profiles 
    WHERE role = 'MEDIC' AND is_online = true 
    ORDER BY live_location <-> ST_SetSRID(ST_MakePoint(:lng, :lat), 4326) 
    LIMIT 5;
    ```

---

**The AI part can wait for April. Everything else—The Uber tracking, the Video calling, the Automated PostGIS dispatch—is happening NOW.**
