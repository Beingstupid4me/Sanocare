# 🏗️ SANO PULSE: Frontend Architecture & Feature Blueprint

## 0. GLOBAL MODULES (Shared Infrastructure)
*These features apply to the entire PWA and must be built first.*

*   **PWA Shell (`next-pwa`):** `manifest.json`, offline fallback page, and "Add to Home Screen" prompt.
*   **Authentication Engine (Supabase):** 
    *   Phone number OTP login UI (Mocked with static OTPs for MVP, ready for real SMS API).
    *   Role-Based Routing Middleware: Intercepts login, reads `role` from the `profiles` table, and redirects to the correct Persona Dashboard.
*   **Persistent State (Zustand):** Global store for user session and role data to prevent layout flashing on refresh.

---

## 🧑‍🦽 MODULE 1: THE PATIENT & FAMILY PERSONA (The Vault)
**Directory:** `/app/(patient)/...`
**Vibe:** Reassuring, Consumer-friendly, Transparent.

### Workflow 1.1: Profile & Family Management
*   **My Profile:** View/Edit personal details (Name, Age, Blood Group, Allergies).
*   **Family Linked Profiles:** 
    *   *Feature:* "Add Family Member" button (Spouse, Child, Parent).
    *   *Data:* Captures their basic medical context.
    *   *Logic:* When booking a service, the first step is always: *"Who is this for? [Myself] [Mother] [Child]"*.

### Workflow 1.2: The Booking Engine (Sanocare NOW & CareHub)
*   **Service Selector:** Choose between "Doorstep Homecare", "Teleconsultation", "Diagnostics", etc.
*   **Address/Hub Selector:** 
    *   If Sanocare NOW: Capture GPS (high accuracy) + Manual Flat/Street text.
    *   If CareHub: Select their Gated Society from a dropdown (bypasses GPS).
*   **Payment Authorization:** 
    *   UI displaying: *"₹499 for 15 mins + ₹100/5 mins thereafter."*
    *   Integration with Razorpay/UPI Mandate for security deposit hold.

### Workflow 1.3: Live "Uber-Style" Tracking
*   **Active State UI:** Triggered when status shifts to `DISPATCHED`.
*   **Map View:** Integrates Leaflet.js/Google Maps. Subscribes to Redis/Supabase Realtime to plot the Medic's moving car icon.
*   **Medic Profile Card:** Shows Medic Name, Photo, ETA, and a "Call Medic" button (masked GSM call).

### Workflow 1.4: Digital Health Vault (Generational Records)
*   **History List:** A timeline of all past consultations for the user and their family members.
*   **Consultation Detail View:** 
    *   Displays captured Vitals (BP, Sugar, etc.).
    *   Displays the Doctor's SOAP notes and AI Summary.
    *   **Digital Prescription:** A UI rendering of the Rx with a "Download PDF" button.

---

## 🎒 MODULE 2: THE MEDIC PERSONA (The Field Node)
**Directory:** `/app/(medic)/...`
**Vibe:** High-contrast, Thumb-friendly, Offline-Resilient.

### Workflow 2.1: Shift & Queue Management
*   **Duty Toggle:** A massive "Go On Duty / Off Duty" toggle. (Updates DB so the dispatch algorithm knows they are available).
*   **The Dispatch Alert (Ring 1):** 
    *   A high-urgency, full-screen modal interrupting the UI. 
    *   Shows: Patient Distance, Ailment, Timer (60 seconds ticking down).
    *   Buttons: `[ACCEPT JOB]` (Green) / `[PASS]` (Red).
*   **My Queue:** List of accepted, active jobs.

### Workflow 2.2: Field Execution & Navigation
*   **Navigation Trigger:** "Start Travel" button -> Opens native Google Maps app via deep link `google.com/maps/dir/?api=1&destination=lat,lng`.
*   **Arrival Handshake:** A **"Slide to Arrive"** component (prevents accidental pocket taps). Updates DB status to `ARRIVED`.

### Workflow 2.3: Offline-First Vitals Capture
*   **The Clinical Form:** Large input fields optimized for numbers (Blood Pressure, Heart Rate, SpO2, Temperature, Random Blood Sugar).
*   **IndexedDB Sync Logic:** 
    *   *If Offline:* Saves data to a local Zustand queue. UI shows a yellow `[Saving Locally]` badge.
    *   *If Online:* Pushes instantly to PostgreSQL. UI shows green `[Synced]` badge.

### Workflow 2.4: Tele-Triage Connection
*   **Join Room Button:** Appears after Vitals are synced.
*   **WebRTC UI:** Opens the front-facing camera (to show the patient to the doctor) with a small Picture-in-Picture (PiP) of the remote Doctor.

---

## 🩺 MODULE 3: THE DOCTOR PERSONA (The Clinical Node)
**Directory:** `/app/(doctor)/...`
**Vibe:** Data-dense, Split-screen, Analytical. (Designed for Tablets/Desktops).

### Workflow 3.1: The Triage Waiting Room
*   **Live Queue:** A Kanban-style board showing patients currently in the `ARRIVED` state (Medic is on-site waiting for the doctor).
*   *Action:* Doctor clicks "Start Consultation" to pull the patient into the Cockpit.

### Workflow 3.2: The Split-Screen Cockpit
*   **Left Hemisphere (Video):** WebRTC container connecting to the Medic.
*   **Right Hemisphere (Live Vitals):** Read-only data cards. Subscribed to Supabase Realtime so as the Medic types BP on their phone, it appears instantly on the Doctor's screen.
*   **Bottom Panel (Clinical Notes):** Text area for the Doctor to write Subjective, Objective, Assessment, and Plan (SOAP) notes.

### Workflow 3.3: Case Closure & Risk Tagging (Mandatory)
*   **End Consult Button:** Triggers a strict modal that cannot be bypassed.
*   **Mandatory Inputs:**
    1.  **Risk Classification:** Dropdown -> `[Stable][Monitor/Follow-up] [Escalate/Hospital Referral]`.
    2.  **Digital Signature:** A checkbox to sign off on the prescription.
*   *Backend Trigger:* Clicking submit finalizes the billing timer and captures the payment.

---

## 🏢 MODULE 4: THE CENTRAL ADMIN (The Command Center)
**Directory:** `/app/(admin)/...`
**Vibe:** Surveillance, Analytics, Global Control. (Desktop strictly).

### Workflow 4.1: The Global Heatmap & Ops Table
*   **Live Map:** Plots all Active Medics (Green) and Pending Patients (Red).
*   **Master Operations Table:** Real-time list of every consultation in the city. Columns: Patient, Assigned Medic, Doctor, Status, Duration.

### Workflow 4.2: Ring 3 Escalation (Manual Override)
*   **Alert System:** If a booking sits in `SEARCHING` for > 2 minutes, it flashes red on the dashboard.
*   **Override Modal:** Admin clicks the row, opens a modal showing a list of all Medics, and forcefully clicks `[Assign to Medic X]`.

### Workflow 4.3: User & Roster Management (Master Admin)
*   **Directory:** Add/Edit/Deactivate Medics and Doctors.
*   **Access Control:** Form to invite new Admins or CareHub Managers via Supabase Auth Admin APIs.

### Workflow 4.4: Financial & Performance Analytics
*   **Metrics Bar:** Avg Response Time (Target < 30m), Total Consultations Today, Revenue Generated.
*   **Export:** "Download CSV" for monthly accounting and medic payouts.

---

## 🏘️ MODULE 5: THE CAREHUB MANAGER (The Local Node)
**Directory:** `/app/(carehub)/...`
**Vibe:** Scoped, Focused, Community-centric.

### Workflow 5.1: The Society Dashboard
*   **Filtered View:** Exact same UI as the Central Admin's "Ops Table," but heavily restricted via RLS to only show rows where `carehub_id === manager.hub_id`.
*   **Local Roster:** View which medics assigned to this specific society are currently clocked in.

### Workflow 5.2: Kiosk Walk-in Management
*   **Manual Ticket Creation:** If a resident walks into the physical CareHub without using the app, the Manager has a "Create Walk-in Ticket" button to manually enter them into the Triage Queue for the remote doctor.
