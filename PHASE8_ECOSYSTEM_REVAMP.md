# Phase 8: Complete Ecosystem Revamp Guide (Patient + Admin)

## Strategic Objective

Deliver a production-ready, retail-grade ecosystem with **two complementary high-performance hubs**:

1. **Patient Health Vault** — A personal health assistant focused on bookings, active consultations, and a rich timeline of all clinical records.
2. **Admin Command Center** — A "God View" for business operations where admins dispatch medics, manage consultations, collect clinical data, and control CMS content.

**The Architecture:** Doctors and Medics have no dedicated portal. They work via WhatsApp links. Admins become the clinical data proxy, entering vitals and notes on behalf of clinical staff. The patient's phone becomes the shared handshake point for remote consultations.

**Legacy Scope:** Any older portal surfaces, persona-specific dashboards, or partial workflow screens are considered retired and should be treated as archived reference only. The active build is the new two-hub ecosystem.

---

# PART I: PATIENT HEALTH VAULT

## Overview

The patient portal is a **read-heavy, personal health assistant**. It focuses on the patient's experience without exposing operational or multi-personnel complexity.

### Build Order for Patient Portal

1. **Login screen first** - temporary hardcoded dev login only. Hook auth later.
2. **Landing Home Page** - redesign using the attached reference and our design system.
3. **Next Patient Pages** - timeline, visit detail, profile, and supporting screens.
4. **Workflow completion** - make every patient page complete, cohesive, and interactable.
5. **No extra features** - if a need is not required for the patient journey, do not add it.

### Core Principles

1. **Family-first:** One user account can switch between family members (self, spouse, child, parent).
2. **Status-first:** Active consultations are prominently displayed with a countdown timer and "Join Call" button.
3. **Timeline-second:** All past visits are available in a vertical feed with drilldown to vitals, notes, and prescriptions.
4. **Self-healing:** On first login, if no family member exists, auto-create a "Self" record.

## Visual Design

- **Palette:** Soft medical blues (#1565C0, #42A5F5), clean whites, minimal accent colors.
- **Typography:** Manrope for UI, serif accents for headlines.
- **Layout:** Mobile-first, card-based hierarchy, no visual clutter.
- **Motion:** Smooth, purposeful animations (staggered timeline entries, success pulses).
- **Reference:** The provided `SanocarePulse_UX_Mockup.html` is the visual baseline.

## Patient Portal: Core Screens

### 1. Home Dashboard
**Purpose:** Status-first overview of the selected family member.

**Role in the build:** This is the main landing page after login and must be treated as the primary patient experience surface.

**Layout:**
- Top banner: Family member switcher (avatar + name).
- **Active Consultation Card** (conditional):
  - Visible only if `status != 'closed'`.
  - Shows doctor name, appointment time, appointment status.
  - **Countdown Timer:** Displays `ETA: ~[X] Mins`. Formula: `(dispatched_at + 30 mins) - current_time`.
  - **"Join Call" Button:** Pulsing blue button. Opens `meet_link` in a new tab. Only visible when `meet_link` is not null.
  - Subtext for medic: *"Use this button to start the consultation with the Doctor."*
- **Quick Stats:** Number of consultations, last visit date, pending prescriptions.
- **Timeline Section:** Most recent 3–5 consultations as small cards (compact view).
- **CTA:** "View All Records" link to the Timeline screen.

### 2. Timeline Screen
**Purpose:** Complete history of all consultations for the selected family member.

**Layout:**
- Vertical feed of consultations, newest first.
- Each card shows:
  - Doctor name, date, consultation type (in-person/video).
  - Status badge (completed, cancelled, etc.).
  - Small preview of vitals (BP, Temp, SpO2).
- Clicking any card opens the **Visit Summary Modal**.

### 3. Visit Summary Modal (Detail View)
**Purpose:** Deep view into a single consultation.

**Sections:**
- **Header:** Doctor name, date/time, consultation type, status.
- **Vitals:** Display all vitals from the `vitals` table (BP, Temperature, SpO2, Heart Rate, Blood Sugar).
- **Clinical Notes:** Display `consultations.doctor_notes` (plain text or rich text).
- **Prescription Section:** 
  - If `prescription_url` exists, show a "Download Prescription" button.
  - Button links directly to the PDF file.
  - If no URL, show "Pending" state.
- **Close Button:** Dismiss the modal.

### 4. Profile Screen
**Purpose:** User account and family management.

**Sections:**
- **User Info:** Avatar, name, email, phone.
- **Family Members List:**
  - Show all family members with relationship.
  - "Add Family Member" button to create a new profile.
  - Tapping a family member switches the home dashboard context.
- **Health Settings:** Blood group, allergies, emergency contact.
- **Account Settings:** Logout, delete account, notification preferences.

### 5. Login Screen
**Purpose:** Minimal dev-only entry point for the phase 8 patient portal.

**Rules:**
- Hardcode credentials for the development phase.
- Keep the UI clean and focused.
- Do not add auth complexity until the portal flow is stable.
- Once the portal is complete, this can be replaced with real auth.

## Patient Portal: Key Features

### Family Member Switcher
- **Logic:** On page load, check if `family_members` table has any records for `auth.uid()`.
- **If empty:** Auto-create a record with `relationship = 'Self'` using `profiles.full_name`.
- **If exists:** Show a dropdown/carousel of family members at the top of the home screen.
- **Persistence:** Store selected family member in `localStorage` or URL query param.
- **Effect:** Filtering all consultations and vitals to the selected family member.

### Active Consultation Card
- **Condition:** Only render if `status IN ('PENDING', 'DISPATCHED', 'IN_CONSULTATION')`.
- **Countdown Logic:**
  ```
  if (dispatched_at) {
    const eta = new Date(dispatched_at).getTime() + (30 * 60 * 1000);
    const mins = Math.floor((eta - Date.now()) / 60000);
    display = `ETA: ~${mins} Mins`;
    if (mins <= 0) display = "Medic arriving any moment.";
  }
  ```
- **"Join Call" Button:**
  - Visible only when `meet_link` is not null and status allows it.
  - `onClick` → `window.open(meet_link)`.
  - No token generation, no complex handshake.

### Timeline Rendering
- **Data Source:** Query `consultations` table filtered by `family_member_id` AND `auth.uid()`, ordered by `created_at DESC`.
- **Joins:** Include doctor name from CMS or `profiles` table.
- **Animation:** Staggered entry (each card fades in 100ms apart).

---

# PART II: ADMIN COMMAND CENTER

## Overview

The admin portal is a **write-heavy business operations hub**. Admins dispatch medics, enter clinical data (vitals, notes, prescriptions), and manage website content.

The admin portal is built after the patient portal foundation is complete. It should support the operational workflow without spilling complexity back into the patient experience.

**Key Insight:** Doctors and Medics have NO separate portal. They communicate via WhatsApp. The Admin is the data entry clerk for clinical information.

### Core Responsibilities

1. **Dispatch Management:** Assign medic + doctor to incoming bookings, generate meeting links, send WhatsApp instructions.
2. **Clinical Closure:** Manually enter vitals and doctor notes, upload prescriptions, trigger billing.
3. **Content Management:** Redirect to CMS admin for updating services, pricing, alerts.

## Visual Design

- **Palette:** High-contrast, data-dense. Dark mode friendly.
- **Layout:** Data grids, modal workflows, real-time status updates.
- **Motion:** Minimal, functional (success confirmations only).

## Admin Portal: Core Screens

### 1. Live Case Monitor (Dashboard)
**Purpose:** Real-time view of all incoming and active bookings.

**Layout:**
- **Data Table:** Columns:
  - Booking ID
  - Patient Name
  - Family Member (if applicable)
  - Doctor Name
  - Medic Name (if assigned)
  - Status (PENDING, DISPATCHED, IN_CONSULTATION, CLOSED)
  - Created At
  - Actions
- **Status Color Coding:** 
  - PENDING = Yellow/Orange
  - DISPATCHED = Blue
  - IN_CONSULTATION = Green
  - CLOSED = Gray
- **Real-time Updates:** Use Supabase subscriptions to auto-refresh.
- **Action Buttons per Row:**
  - "Dispatch" (for PENDING)
  - "End Visit" (for IN_CONSULTATION)
  - "View Details" (all statuses)

### 2. Dispatch Modal
**Purpose:** Assign medic, doctor, and meeting link to a consultation.

**Fields:**
- **Consultation Summary:** Read-only display of patient name, symptoms, booking time.
- **Select Medic:** Dropdown (filtered from `paramedics` or `profiles` table where `role = 'medic'`).
- **Select Doctor:** Dropdown (filtered from `cms_doctors` or `profiles` table where `role = 'doctor'`).
- **Meet Link Input:** Text field. Admin pastes a Google Meet or Jitsi link.
- **Action Buttons:**
  - `Send Medic Instructions (WhatsApp)` → Generates a WhatsApp link with patient address, symptoms, meet link.
  - `Send Doctor Instructions (WhatsApp)` → Generates a WhatsApp link with consultation details and meet link.
  - `Confirm & Dispatch` → Updates `consultations` table: sets `status = 'DISPATCHED'`, `dispatched_at = now()`, `meet_link = input_value`, `assigned_medic_id`, `assigned_doctor_id`.

### 3. End Visit / Closure Modal
**Purpose:** Manually collect clinical data and close the consultation.

**Sections:**
- **Consultation Summary:** Patient name, medic, doctor, start time.
- **Vitals Input:**
  - BP (systolic/diastolic, e.g., "120/80")
  - Temperature (e.g., "98.6°F")
  - SpO2 (e.g., "98%")
  - Heart Rate (e.g., "72 bpm")
  - Blood Sugar (optional, e.g., "120 mg/dL")
- **Doctor Notes:** Large text area. Admin types the doctor's verbal summary.
- **Prescription Upload:** Drag-and-drop or file picker. Uploads PDF to Supabase Storage. Stores the URL in `prescription_url`.
- **Action Buttons:**
  - `Save & Close` → 
    1. Insert vitals into `vitals` table.
    2. Update `consultations`: set `doctor_notes`, `prescription_url`, `status = 'CLOSED'`.
    3. Trigger FastAPI endpoint `POST /v1/payments/calculate-bill` to compute final costs.
    4. Show success confirmation.

### 4. CMS Content Redirect
**Purpose:** Quick access to website content management.

**UI:**
- A button or link: `"Manage Website Content"` or `"Edit CMS"`.
- `onClick` → Redirect to `/cms-admin` (which already exists and is fully functional).
- No rebuild needed; this is just a convenience navigation link.

## Admin Portal: Key Features

### WhatsApp Link Generation
**Medic Instructions Link:**
```
https://wa.me/[MEDIC_PHONE]?text=Patient:%20[NAME]%20Address:%20[ADDR]%20Symptoms:%20[SYM]%20Meet:%20[LINK]
```

**Doctor Instructions Link:**
```
https://wa.me/[DOCTOR_PHONE]?text=Consultation:%20[PATIENT_NAME]%20Medic:%20[MEDIC_NAME]%20Join:%20[LINK]
```

### Billing Integration
**Trigger Point:** When "Save & Close" is clicked in the Closure Modal.

**Endpoint:** `POST /v1/payments/calculate-bill`
**Payload:**
```json
{
  "consultation_id": "uuid",
  "time_minutes": integer,
  "distance_km": float,
  "base_weight": float (from ENV)
}
```

**Response:** Returns `{ base_cost, time_cost, distance_cost, total }`.

**Update:** Admin receives confirmation. The `consultations` row is updated with these values. Status moves to `CLOSED`.

---

# SHARED DATA SCHEMA

## SQL Setup (Run in Supabase)

```sql
-- 1. Family Members Table
CREATE TABLE IF NOT EXISTS public.family_members (
  id uuid NOT NULL DEFAULT gen_random_uuid() PRIMARY KEY,
  user_id uuid NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
  full_name text NOT NULL,
  relationship text NOT NULL, -- 'Self', 'Spouse', 'Parent', 'Child'
  age integer,
  blood_group text,
  allergies text,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now()
);

-- 2. Extend Consultations Table
ALTER TABLE public.consultations 
ADD COLUMN IF NOT EXISTS family_member_id uuid REFERENCES public.family_members(id) ON DELETE SET NULL,
ADD COLUMN IF NOT EXISTS meet_link text,
ADD COLUMN IF NOT EXISTS doctor_notes text,
ADD COLUMN IF NOT EXISTS prescription_url text,
ADD COLUMN IF NOT EXISTS base_cost numeric DEFAULT 0,
ADD COLUMN IF NOT EXISTS time_cost numeric DEFAULT 0,
ADD COLUMN IF NOT EXISTS distance_cost numeric DEFAULT 0,
ADD COLUMN IF NOT EXISTS dispatched_at TIMESTAMPTZ,
ADD COLUMN IF NOT EXISTS arrived_at TIMESTAMPTZ;

-- 3. System Configuration (for billing weights)
CREATE TABLE IF NOT EXISTS public.system_configs (
  key text PRIMARY KEY,
  value numeric NOT NULL,
  description text,
  updated_at TIMESTAMPTZ DEFAULT now()
);

-- Insert default billing weights
INSERT INTO public.system_configs (key, value, description) VALUES
('base_cost_weight', 499, 'Base consultation cost in INR'),
('time_cost_weight', 20, 'Cost per minute in INR'),
('distance_cost_weight', 10, 'Cost per kilometer in INR')
ON CONFLICT (key) DO NOTHING;

-- 4. Enable RLS for Family Members
ALTER TABLE public.family_members ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can view and manage their own family"
ON public.family_members
USING (auth.uid() = user_id)
WITH CHECK (auth.uid() = user_id);

-- 5. Update consultations RLS to respect family_member_id
ALTER TABLE public.consultations ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Patients can view their family's consultations"
ON public.consultations
USING (
  auth.uid() IN (
    SELECT user_id FROM public.family_members 
    WHERE id = consultations.family_member_id
  ) OR auth.uid() = patient_id -- fallback for direct patient consultations
);
```

---

# INTEGRATED 6-STEP WORKFLOW

## Step 1: The Intake (Patient)
- Patient books appointment via website form.
- Data lands in `consultations` table with `status = 'PENDING'`.
- Admin sees it in the **Live Monitor**.

## Step 2: The Dispatch (Admin)
- Admin clicks "Dispatch" on a PENDING booking.
- **Dispatch Modal** opens.
- Admin selects a medic and doctor from dropdowns.
- Admin pastes a pre-generated Google Meet or Jitsi link into the **Meet Link** field.
- Admin clicks `Send Medic Instructions (WhatsApp)` → Opens WhatsApp with patient address and symptoms.
- Admin clicks `Send Doctor Instructions (WhatsApp)` → Opens WhatsApp with meet link.
- Admin clicks `Confirm & Dispatch`.
- **Backend updates:**
  - `status = 'DISPATCHED'`
  - `dispatched_at = now()`
  - `meet_link = [input]`
  - `assigned_medic_id`, `assigned_doctor_id`

## Step 3: The Visit (Medic & Patient)
- Medic arrives at patient's home.
- Patient opens their **Patient Portal** on their phone.
- Patient sees the **Active Consultation Card** with the pulsing **"Join Call"** button.
- Medic taps the button on the patient's phone.
- Button opens the `meet_link` (Google Meet or Jitsi) in a browser tab.
- Medic and patient consult together with the remote doctor.

## Step 4: The Clinical Handover (Medic to Admin)
- After the consultation ends, the medic sends the vitals and doctor's verbal summary to the admin via WhatsApp.
- (No portal interaction for the medic; everything is async via chat.)

## Step 5: The Closure (Admin)
- Admin sees the consultation in the **Live Monitor** (status still DISPATCHED or IN_CONSULTATION).
- Admin clicks "End Visit".
- **Closure Modal** opens.
- Admin manually enters:
  - Vitals (BP, Temp, SpO2, HR, Sugar).
  - Doctor's verbal summary in the **Doctor Notes** field.
  - Uploads the prescription PDF.
- Admin clicks `Save & Close`.
- **Backend actions:**
  1. Insert vitals into `vitals` table.
  2. Update `consultations`: `doctor_notes`, `prescription_url`, `status = 'CLOSED'`.
  3. Trigger `POST /v1/payments/calculate-bill` → Compute final costs.
  4. Update `consultations` with `base_cost`, `time_cost`, `distance_cost`, `total_cost`.

## Step 6: The Patient Vault (Patient)
- Patient receives a notification that their consultation is closed.
- Patient opens the **Timeline** screen.
- The new consultation appears with a green "Completed" badge.
- Patient clicks on it to open the **Visit Summary Modal**.
- Patient views:
  - Doctor's notes
  - Vitals (displayed beautifully)
  - "Download Prescription" button → Downloads the PDF.

---

# TECHNICAL SPECIFICATIONS FOR AGENTS

## 🤖 Backend Agent (FastAPI / Python)

### Task: Finalize Billing & Consultation Closure Logic

**File:** `backend/app/services/billing.py`

**Endpoint:** `POST /v1/payments/calculate-bill`

**Requirements:**
1. Accept `consultation_id`, `time_minutes`, `distance_km` from the Admin modal.
2. Fetch billing weights from `system_configs` table:
   - `base_cost_weight` (default 499)
   - `time_cost_weight` (default 20)
   - `distance_cost_weight` (default 10)
3. Calculate:
   ```
   base_cost = base_cost_weight
   time_cost = time_minutes * time_cost_weight
   distance_cost = distance_km * distance_cost_weight
   total_cost = base_cost + time_cost + distance_cost
   ```
4. Atomically update `consultations` table:
   - Set `base_cost`, `time_cost`, `distance_cost`.
   - Set `status = 'CLOSED'`.
   - Return success response with all values.
5. **Error Handling:** If consultation not found, return 404. If invalid time/distance, return 400.

**Test Case:**
- Base: 499, Time: 30 mins (600), Distance: 5 km (50) → Total: 1,149 INR.

---

## 🤖 Frontend Agent (Next.js / React)

### Task 1: Refactor Patient Portal for Phase 8

**Files to Create/Update:**
- `src/app/(patient)/home/page.tsx` — Home Dashboard
- `src/app/(patient)/timeline/page.tsx` — Timeline Screen
- `src/app/(patient)/records/[id]/page.tsx` — Visit Summary Modal
- `src/app/(patient)/profile/page.tsx` — Profile Screen
- `src/components/patient/FamilySwitcher.tsx` — Family Member Dropdown
- `src/components/patient/ActiveConsultationCard.tsx` — Status Card with Countdown & "Join Call"
- `src/components/patient/TimelineCard.tsx` — Individual consultation cards
- `src/components/patient/VisitSummaryModal.tsx` — Detail view modal

**Key Features:**
1. **Family Switcher:**
   - On mount, check if family members exist.
   - If empty, auto-create "Self" profile.
   - Render dropdown with avatar + name.
   - Store selected member in `localStorage`.
   
2. **Active Consultation Card:**
   - Fetch from `consultations` where `status IN ('PENDING', 'DISPATCHED', 'IN_CONSULTATION')`.
   - Display countdown: `(dispatched_at + 30 mins) - now()`.
   - Show "Join Call" button only if `meet_link` exists.
   - Button: `onClick` → `window.open(meet_link)`.

3. **Timeline:**
   - Fetch all consultations for selected family member, sorted by `created_at DESC`.
   - Render staggered cards (use Framer Motion for entry animation).
   - On click → Open Visit Summary Modal.

4. **Visit Summary Modal:**
   - Display vitals from `vitals` table (formatted nicely: BP as "120/80", Temp as "98.6°F", etc.).
   - Display `doctor_notes` as rich text.
   - "Download Prescription" button links to `prescription_url`.

---

### Task 2: Build Admin Portal for Phase 8

**Files to Create/Update:**
- `src/app/(admin)/dashboard/page.tsx` — Live Case Monitor
- `src/components/admin/DispatchModal.tsx` — Dispatch workflow
- `src/components/admin/ClosureModal.tsx` — Vitals + Rx upload
- `src/components/admin/CasesTable.tsx` — Real-time data grid
- `src/components/admin/CMSRedirectButton.tsx` — Link to `/cms-admin`

**Key Features:**
1. **Live Case Monitor:**
   - Render a data table with real-time Supabase subscription.
   - Columns: Booking ID, Patient, Doctor, Medic, Status, Created At, Actions.
   - Status color coding (pending=orange, dispatched=blue, etc.).
   - Action buttons: "Dispatch", "End Visit", "View Details".

2. **Dispatch Modal:**
   - Dropdown for Medic (fetch from paramedics table).
   - Dropdown for Doctor (fetch from cms_doctors table).
   - Text input for Meet Link.
   - Buttons:
     - "Send Medic WA" → Generate WhatsApp link, `window.open()`.
     - "Send Doctor WA" → Generate WhatsApp link, `window.open()`.
     - "Confirm & Dispatch" → `POST /v1/admin/dispatch` with payload.

3. **Closure Modal:**
   - Input fields for vitals (BP, Temp, SpO2, HR, Sugar).
   - Rich text area for doctor notes.
   - Drag-and-drop PDF uploader → Upload to Supabase Storage.
   - "Save & Close" button → 
     1. Insert vitals to DB.
     2. `POST /v1/payments/calculate-bill`.
     3. Update consultations with status=CLOSED.
     4. Show success toast.

4. **CMS Redirect:**
   - A button linking to `/cms-admin` (already exists).

---

### Task 3: Polish & Animation

**Framer Motion:**
- Patient Timeline: Stagger children, fade + slide from left.
- Admin Modal: Slide up from bottom, fade in.
- Success Confirmations: Pulse animation on checkmark icon.

**Responsive:**
- Patient portal: Mobile-first, adapts to tablet/desktop.
- Admin portal: Desktop-first, data grid responsive.

---

# IMPLEMENTATION PRIORITY

1. **Phase 1 (Days 1–2):** SQL schema + Supabase setup.
2. **Phase 2 (Days 2–3):** FastAPI billing endpoint.
3. **Phase 3 (Days 3–4):** Patient portal (home, timeline, detail views).
4. **Phase 4 (Days 4–5):** Admin portal (monitor, dispatch, closure).
5. **Phase 5 (Day 6):** Polish, animations, testing.
6. **Phase 6 (Day 7):** Demo + bug fixes.

---

# SUCCESS CRITERIA

✅ **Patient Portal:**
- Patient can book, see active consultation with countdown, join video call.
- Patient can view timeline and download prescriptions.
- Family member switching works seamlessly.

✅ **Admin Portal:**
- Admin can dispatch medic + doctor in one workflow.
- Admin can enter vitals and upload prescriptions.
- Admin sees real-time case updates.
- CMS redirect works.

✅ **Integration:**
- 6-step workflow executes end-to-end without friction.
- Billing calculates correctly.
- Status flows from PENDING → DISPATCHED → CLOSED.

✅ **Polish:**
- UI matches the mockup for patient, professional for admin.
- Animations are smooth but not distracting.
- Error handling is clear (toasts, modal confirmations).

---

# WORKING RULES

**For the Patient Portal:** If a feature doesn't directly improve the patient's health experience, it doesn't ship.

**For the Admin Portal:** If a feature doesn't reduce operational friction or improve data accuracy, it doesn't ship.
