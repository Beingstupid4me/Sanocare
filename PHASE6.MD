# PHASE - 6 DOCUMENT

### 1. The "Structural Gap" Analysis
| Feature | Current Production Schema | Required Change |
| :--- | :--- | :--- |
| **Family Manager** | ❌ Missing | Need a `family_members` table to allow 1 user to manage multiple people. |
| **Clinical Records** | ⚠️ Partial (`vitals` only) | Need columns in `consultations` for `doctor_notes`, `prescription_url`, and `meet_link`. |
| **CMS** | ✅ Comprehensive | Already has Announcements, Blog, Services, and Testimonials. |
| **Billing** | ⚠️ Static (`amount` only) | Need to store breakdown: `base_cost`, `time_cost`, `distance_cost`. |

---

### 2. Step 1: SQL to Hardening (Run this first)
Run this in your **Supabase SQL Editor** to bridge the gap between the CMS and the Patient Portal.

```sql
-- 1. Create Family Members Table (Multi-profile support)
CREATE TABLE public.family_members (
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  primary_user_id uuid REFERENCES public.profiles(id) ON DELETE CASCADE,
  full_name text NOT NULL,
  relationship text NOT NULL, -- 'Self', 'Spouse', 'Child', 'Parent'
  age integer,
  blood_group text,
  allergies text,
  created_at timestamp with time zone DEFAULT now(),
  CONSTRAINT family_members_pkey PRIMARY KEY (id)
);

-- 2. Add Clinical & Operational columns to Consultations
ALTER TABLE public.consultations 
ADD COLUMN family_member_id uuid REFERENCES public.family_members(id),
ADD COLUMN doctor_notes text,
ADD COLUMN prescription_url text, -- For Supabase Storage PDF links
ADD COLUMN meet_link text,       -- 3rd party Google Meet/Jitsi link
ADD COLUMN base_cost numeric DEFAULT 0,
ADD COLUMN time_cost numeric DEFAULT 0,
ADD COLUMN distance_cost numeric DEFAULT 0;

-- 3. Enable RLS for Family Members
ALTER TABLE public.family_members ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can manage their own family" 
ON public.family_members FOR ALL 
USING (auth.uid() = primary_user_id);
```

---

### 3. Step 2: UI Revamp Strategy (Patient Persona)
Since we are focusing deeply on **one persona**, the UI must feel like a "Personal Health Assistant."

**The Dashboard Structure:**
1.  **Switch Context (Top Bar):** An avatar-based switcher. *"You are currently viewing: **Mom's Records**"*
2.  **Live Card (Top):** Only visible if `status != 'closed'`.
    *   Shows: "Doctor Meet Link," "Medic ETA (30 mins)," and current status.
3.  **The Vault (Timeline):** A vertical feed of `consultations` joined with `vitals` and `cms_doctors`.
    *   *Interaction:* Click any card to expand a "Summary Sheet" showing vitals + notes + download Rx.

---

### 4. Step 3: Functional Logic (The Logic Glue)

#### **The Video Logic (3rd Party Wrapper)**
Since we aren't hosting LiveKit anymore:
*   **Backend (FastAPI):** When the Admin clicks "Dispatch," FastAPI generates a random string and creates a Jitsi link: `https://meet.jit.si/SanoCare-${randomID}`.
*   **Storage:** This link is saved to `consultations.meet_link`.
*   **Frontend:** The pulsing "Join Video" button simply does a `window.open(data.meet_link)`.

#### **The Billing Engine (Dynamic Coefficients)**
We will use your **ENV Variable approach** for the coefficients.
*   **FastAPI `CLOSE` Logic:**
    1. Read `base_weight`, `time_weight`, `dist_weight` from ENV.
    2. Fetch `consultation` timestamps and PostGIS distance.
    3. Calculate: `(TimeMins * time_weight) + (DistanceKM * dist_weight) + base_weight`.
    4. Update the three breakdown columns in Supabase.

---

### 🚀 72-Hour "Retail-Ready" Execution Guide

#### **Agent 1: The UI Specialist (Next.js)**
> "Refactor the Patient Portal.
> 1. Implement the **Family Switcher UI**. Use the `family_members` table.
> 2. Build the **Clinical Timeline**. Each item must display data from `consultations` and `vitals` tables.
> 3. Create a **Record Detail Modal** that allows users to view the 'Prescription URL' (PDF) in an iframe.
> 4. Ensure all styles match the CMS-driven theme (Manrope + Blue #2b8cee)."

#### **Agent 2: The Orchestrator (FastAPI)**
> "Finalize the Backend logic.
> 1. Implement the **Billing Proxy**: Create a function that calculates the final bill using weights from ENV and PostGIS distance math.
> 2. Implement the **Record Fetcher**: An endpoint that returns a cohesive JSON of a patient's history (Consultations + Vitals + Doctor info).
> 3. Secure all endpoints using the Supabase JWT validation logic."

---

### Final "10X" Architect Check:
*   **CMS Integration:** On the Patient Portal, use the `cms_sections` data to show "Health Tips" or "Announcements" tailored to the patient.
*   **Self-Healing:** If a patient has no family members created yet, the first login should auto-create a "Self" profile in the `family_members` table.

**Does this re-alignment look like the "Deep Integration" you want to demo?** If yes, run the SQL first, and I will prepare the specific "Family Switcher" logic for your agent.