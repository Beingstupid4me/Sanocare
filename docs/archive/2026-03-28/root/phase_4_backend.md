# 🏥 SANO PULSE: Master Technical & Operational Blueprint (Iteration 1)

## 1. The 10x Architectural Foundation
We are building a **Hybrid Cloud System**. 
*   **The Ledger (Supabase):** Handles 90% of data. If it’s "Static" or "Human-Speed" (Profile, Booking, Vitals, History), it goes here.
*   **The Nervous System (FastAPI + Redis):** Handles 10% of data. If it’s "Machine-Speed" (GPS updates every 3s) or "Secret-Heavy" (Video Tokens), it goes here.

### Deployment Strategy
*   **Local Dev:** Docker Compose running FastAPI, Redis, and LiveKit.
*   **Phase A (Demo):** Next.js (Netlify) + FastAPI (Railway) + Redis (Railway) + Supabase Cloud.
*   **Phase B (Final):** Next.js (Netlify) + Full Docker Cluster on Hostinger VPS (KVM 2).

---

## 2. Persona Workflows & Deep Feature Requirements

### 🧑‍🦽 Persona 1: The Patient (The User)
**End Goal:** Frictionless medical aid with Amazon-style tracking visibility.
*   **[MUST] Unified Booking Flow:**
    *   Step 1: Select Service (Homecare/Teleconsult).
    *   Step 2: Geolocation capture + Manual address text.
    *   Step 3: Security Deposit (Razorpay/UPI Hold). *Note: Logic only for now.*
*   **[WOW] Live Pulse Tracker:**
    *   A full-screen map (Leaflet) that shows the medic's icon moving in real-time.
    *   Status timeline: `Searching` -> `Medic Dispatched` -> `Medic Arrived` -> `In Consult`.
*   **[MUST] The Medical Vault:**
    *   View past visit summaries and download prescriptions. (Fetched directly from Supabase).

### 🎒 Persona 2: The Field Node (The Medic)
**End Goal:** A rugged, one-handed medical execution tool.
*   **[MUST] Duty State:** Big toggle for "On/Off Duty." Updates `is_active` in Supabase.
*   **[MUST] The Dispatch Interceptor:**
    *   A high-urgency, full-screen popup using WebSockets. 
    *   Displays patient distance and ailment. Requires interaction within 60s.
*   **[WOW] Offline-First Vitals Engine:**
    *   Form for BP, SpO2, Temp, Sugar.
    *   **Logic:** Uses Zustand + IndexedDB. If `navigator.onLine` is false, save locally. Use a background listener to "Flush" the queue to Supabase once 4G returns.
*   **[MUST] The GPS Beacon:**
    *   While a job is `DISPATCHED`, use `watchPosition` to emit coordinates to FastAPI every 5s.

### 🩺 Persona 3: The Triage Node (The Doctor)
**End Goal:** A high-density clinical dashboard for rapid triage.
*   **[MUST] The Live Queue:** Real-time board showing patients in `ARRIVED` state.
*   **[WOW] The Cockpit (Split-View):**
    *   Left: WebRTC Video (LiveKit) connecting to Medic's device.
    *   Right: Real-time data cards updating as the Medic types vitals (via Supabase Realtime).
*   **[MUST] Manual Clinical Guardrails:**
    *   Doctor types SOAP notes manually.
    *   **The Hard Block:** The "Complete Case" button is disabled until a **Risk Classification** (Stable/Monitor/Escalate) is selected.

### 🏢 Persona 4/5: Command & Control (Admin/Manager)
**End Goal:** Global surveillance and manual resource allocation.
*   **[WOW] Global Heatmap:** Plots every active medic and pending patient in Delhi NCR.
*   **[MUST] Manual Dispatch Override:** If auto-dispatch fails, Admin clicks a patient, sees a list of available medics, and force-assigns.
*   **[GOOD-TO-HAVE] Roster Management:** CRUD for adding medics/doctors to the system.

---

## 3. Detailed Technical Logic (The "How")

### A. The GPS Relay (FastAPI + Redis)
*   **Protocol:** WebSockets (`python-socketio`).
*   **The Flow:**
    1.  Medic emits `location_update` {lat, lng, medic_id, consult_id}.
    2.  FastAPI receives, performs a `redis.setex` with a 30s TTL.
    3.  FastAPI emits to room `consult_{id}`.
    4.  Patient/Admin UI listens and moves the icon.
*   **Why Redis?** To prevent thousands of useless database writes for temporary location data.

### B. The Video Signaling (FastAPI + LiveKit)
*   **The Secret:** Keep `LIVEKIT_API_SECRET` on FastAPI.
*   **The Flow:**
    1.  Frontend calls `GET /api/video/token?room=consult_123`.
    2.  FastAPI validates the user's Supabase JWT.
    3.  FastAPI generates a signed LiveKit JWT and returns it.
    4.  Frontend uses the token to join the room via `livekit-client` SDK.

### C. Offline Data Integrity (Zustand + Persistence)
*   **The Config:** Use `zustand/middleware` with `persist` and a custom `storage` engine pointing to `IndexedDB`.
*   **The Workflow:**
    *   `saveVitals()` -> If Offline -> Add to `pending_sync` array.
    *   Global `window.onLine` event -> Iterate `pending_sync` -> `supabase.from('vitals').insert()` -> Clear array.

---

## 4. Operational Tips for the Agent

### 🛡️ The "Immune System" (Security)
*   **Server Side:** FastAPI must have a `@require_auth` decorator that decodes the Supabase JWT using the `JWT_SECRET` found in your Supabase settings.
*   **Client Side:** Next.js `middleware.ts` must prevent a `PATIENT` from accessing `/portal/doctor` by checking the `role` field in the JWT.

### 🎨 The "Sano" Aesthetic
*   **Components:** Use "Glassmorphism" for all floating widgets (`backdrop-blur-md`, `bg-white/70`).
*   **Animations:** Use Framer Motion `layoutId` for smooth transitions between "Accept Job" modals and the "Active Job" view.
*   **Feedback:** Every state change (Syncing, Arrived, Dispatched) needs a clear, animated toast notification.

### 🚀 The "Wow" Factor Additions (Pre-Demo)
*   **Haptic Feedback:** Trigger a phone vibration on the Medic's device when a new dispatch alert arrives.
*   **Audio Pulse:** Use the "Soft Bubble Pop" sound when a new row hits the Admin Monitor.
*   **Map Polylining:** On the Patient map, draw a blue line from the Medic's current location to the Patient's home.

---

## 5. Master Prompt for Backend Build (GPT Codex 5.3)

> "Role: Lead Backend Architect.
> Task: Build the Sano Pulse Backend using **FastAPI**.
> Requirements:
> 1. Setup a Dockerized environment with **FastAPI**, **Redis**, and **LiveKit SFU**.
> 2. Implement a JWT middleware that validates Supabase Auth tokens.
> 3. Create a WebSocket hub for GPS tracking. Medics stream coordinates to FastAPI; FastAPI stores in Redis and broadcasts to specific rooms for Patients/Admins.
> 4. Create a token provisioning endpoint for LiveKit video sessions.
> 5. Create a 'Case Closure' endpoint that performs a transaction: Validates Risk Classification -> Updates Supabase Status -> Triggers a (mock) Payment Capture.
> 
> Guidance: Use asynchronous Python (`async def`), Pydantic models for validation, and provide a clean `docker-compose.yml` for local testing."

## 6. Master Prompt for Frontend Build (Claude Haiku 4.5)

> "Role: Lead Frontend Engineer.
> Task: Build the Sano Pulse PWA interfaces in **Next.js**.
> Context: Use the established Brand Identity (Playfair Display/Manrope, Blue #2b8cee, Glassmorphism).
> Requirements:
> 1. Implement Role-Based Routing (Patient, Medic, Doctor, Admin) via Next.js Middleware.
> 2. Build the Medic 'Field Node' UI: Duty toggle, High-urgency Dispatch Modal, 'Slide to Arrive' button, and an Offline-First Vitals Form using Zustand + IndexedDB.
> 3. Build the Patient 'Vault': Live Map tracking using Leaflet.js (connecting to FastAPI WebSockets) and a Historical Records timeline.
> 4. Build the Doctor 'Cockpit': Split-screen layout with LiveKit video and live-updating vitals cards.
> 
> Guidance: Prioritize UX 'liveliness' with Framer Motion. Ensure the app is PWA-ready with a manifest and service worker."
