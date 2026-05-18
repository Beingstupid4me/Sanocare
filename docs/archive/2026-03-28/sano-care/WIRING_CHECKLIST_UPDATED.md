# SUPABASE COMPONENT WIRING CHECKLIST

## Overview
This is a complete breakdown of all components that need to be wired to real Supabase functions. The work is organized by:
- **Portal Role** (Doctor, FieldNode/Medic, Patient, Admin)
- **Component Priority** (High→Medium)
- **Estimated time per component**
- **Exact changes needed**

---

## ✅ SETUP PREREQUISITES (MUST DO FIRST)

- [ ] **Database Schema Migrated**
  - Run `backend_migration.sql` in Supabase SQL Editor
  - Verify 8 tables exist (profiles, consultations, vitals, soap_notes, prescriptions, dispatch_queue, gps_trail, offline_sync_queue)
  - Check RLS policies are active

- [ ] **Custom Hooks Created**
  - ✅ `/src/lib/supabaseServices.ts` (all service functions)
  - ✅ `/src/hooks/useSupabaseIntegration.ts` (all React hooks)
  - Verify imports work: `npm run dev` should not error

- [ ] **Environment Variables Updated**
  - Copy `.env.local.example` → `.env.local`
  - Fill in NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_ANON_KEY

- [ ] **Test Connection**
  - Open DevTools Console
  - Run: `const { data } = await supabase.from('profiles').select().limit(1); console.log(data);`
  - Should return profile data or empty array

---

## 🔴 DOCTOR PORTAL (HIGH PRIORITY - 2-3 hours)

### 1. DoctorScaffold.tsx - Auth Logout
**File:** `src/components/doctor/DoctorScaffold.tsx`
**Priority:** 🔴 HIGH
**Est. Time:** 15 mins
**Current Issue:** Logout button has placeholder click
**Required Change:**
```typescript
import { useLogout } from "@/hooks/useSupabaseIntegration";

export function DoctorShell({ children }: { children: React.ReactNode }) {
  const { logout: handleLogout, loading } = useLogout();
  
  const handleClick = async () => {
    await handleLogout();
    router.replace("/portal");
  };
  
  // Wire button:
  <button
    type="button"
    onClick={handleClick}
    disabled={loading}
    className="..."
  >
    {loading ? 'Logging out...' : 'Logout'}
  </button>
}
```

---

### 2. Queue Page - Fetch Real Cases
**File:** `src/app/portal/doctor/queue/page.tsx`
**Priority:** 🔴 HIGH (BLOCKING)
**Est. Time:** 30 mins
**Current Issue:** Hardcoded 6 dummy cases
**Required Changes:**
1. Import hook: `import { useDoctorQueue } from "@/hooks/useSupabaseIntegration";`
2. Call hook: `const { loading, error } = useDoctorQueue();`
3. Transform data from Supabase schema:
```typescript
// Database returns: { id, patient_id, profiles:{full_name}, status, created_at, ... }
// Store expects: { id, patientName, severity, patientCode, column, ... }

// Add transformer function:
const transformCaseData = (dbCase: any) => ({
  id: dbCase.id,
  patientName: dbCase.profiles?.full_name || 'Unknown',
  severity: dbCase.status === 'critical' ? 'critical' : 'routine', // Map to severity
  patientCode: dbCase.id.split('-')[0].toUpperCase().slice(0, 8),
  column: mapStatusToColumn(dbCase.status),
  waitingLabel: calculateWaitTime(dbCase.created_at),
  note: dbCase.notes || 'Awaiting vitals...',
});
```
4. Handle loading/error states

---

### 3. Cockpit Page - Real Vitals
**File:** `src/app/portal/doctor/page.tsx`
**Priority:** 🔴 HIGH
**Est. Time:** 30 mins
**Current Issue:** Vitals are hardcoded (72 HR, 118/74 BP, etc.)
**Required Changes:**
1. Import: `import { useDoctorVitals, useSaveSOAPNotes } from "@/hooks/useSupabaseIntegration";`
2. Fetch vitals: `const { vitals, loading: vitalsLoading } = useDoctorVitals(selectedCaseId);`
3. Display latest:
```typescript
const latestVitals = vitals[0] || {};
// Use latestVitals.heart_rate, latestVitals.systolic, etc.
```
4. Auto-save SOAP notes: `const { saveNotes, loading: saving } = useSaveSOAPNotes();`
5. Add onBlur handler to textareas:
```typescript
onBlur={() => saveNotes(selectedCaseId, soap)}
```

---

### 4. Case Close Page - Risk Tag + Save
**File:** `src/app/portal/doctor/case-close/page.tsx`
**Priority:** 🔴 HIGH
**Est. Time:** 30 mins
**Current Issue:** Risk selection doesn't save to database, prescriptions are hardcoded
**Required Changes:**
1. Import: `import { useCloseCase } from "@/hooks/useSupabaseIntegration";`
2. Get hook: `const { closeCase, loading } = useCloseCase();`
3. Wire "Finalize and Sign" button:
```typescript
<button
  onClick={async () => {
    const result = await closeCase(selectedCaseId, riskTag);
    if (result.success) {
      router.push("/portal/doctor/queue");
      toast.success("Case closed successfully");
    }
  }}
  disabled={loading}
  className="..."
>
  {loading ? 'Finalizing...' : 'Finalize and Sign'}
</button>
```

---

## 🔴 FIELD NODE / MEDIC PORTAL (HIGH PRIORITY - 2-3 hours)

### 5. Dispatch Queue - Fetch + Accept Cases
**File:** `src/app/portal/field-node/page.tsx`
**Priority:** 🔴 HIGH (BLOCKING)
**Est. Time:** 30 mins
**Current Issue:** 3 dummy cases, accept button doesn't save
**Required Changes:**
1. Import: `import { useDispatchQueue, useAcceptCase } from "@/hooks/useSupabaseIntegration";`
2. Fetch queue: `const { loading } = useDispatchQueue();`
3. Accept handler:
```typescript
const { acceptCase } = useAcceptCase();

const handleAccept = async (consultationId: string) => {
  const result = await acceptCase(consultationId);
  if (result.success) {
    storeAcceptCase(consultationId); // Update Zustand
    toast.success("Case accepted");
  }
};
```
4. Display queue from store (already updated by hook)

---

### 6. Vitals Submission - Form → Database
**File:** `src/app/portal/field-node/vitals/page.tsx`
**Priority:** 🔴 HIGH
**Est. Time:** 30 mins
**Current Issue:** Vitals form values don't save to database
**Required Changes:**
1. Import: `import { useSubmitVitals } from "@/hooks/useSupabaseIntegration";`
2. Get hook: `const { submitVitals, loading } = useSubmitVitals();`
3. Wire form submit:
```typescript
const handleSubmitVitals = async () => {
  const result = await submitVitals(activeCaseId, {
    systolic: parseInt(vitals.systolic),
    diastolic: parseInt(vitals.diastolic),
    heart_rate: parseInt(vitals.heartRate),
    temperature: parseFloat(vitals.temperature),
    spo2: parseInt(vitals.spo2),
    blood_sugar: parseInt(vitals.bloodSugar),
  });
  
  if (result.success) {
    clearVitals();
    toast.success("Vitals submitted");
  }
};
```

---

### 7. GPS Tracking - Auto-Update Location
**File:** `src/app/portal/field-node/page.tsx` (or layout)
**Priority:** 🟡 MEDIUM
**Est. Time:** 20 mins
**Current Issue:** GPS location is not tracked anywhere
**Required Changes:**
1. Import: `import { useGPSTracking } from "@/hooks/useSupabaseIntegration";`
2. Auto-start tracking: `const { loading } = useGPSTracking(activeCaseId);`
3. Hook handles browser geolocation automatically (watchPosition)
4. Updates dual-path: profiles.live_location + gps_trail

---

### 8. Video Call Alert - Real-Time Subscriptions
**File:** `src/app/portal/field-node/video-call/page.tsx`
**Priority:** 🟢 MEDIUM
**Est. Time:** 20 mins
**Current Issue:** Video call not initiated from doctor side
**Required Changes:**
1. Use `realtimeServices.subscribeToConsultations()` to listen for video call init
2. When subscription detects `video_initiated=true`, show modal
3. Wire answer/decline buttons to consultation update

---

## 🔴 PATIENT PORTAL (HIGH PRIORITY - 2-3 hours)

### 9. Booking Form - Create Consultation
**File:** `src/app/portal/patient/booking/page.tsx` (or wherever booking form is)
**Priority:** 🔴 HIGH (BLOCKING)
**Est. Time:** 30 mins
**Current Issue:** Form submits nowhere
**Required Changes:**
1. Import: `import { useCreateBooking } from "@/hooks/useSupabaseIntegration";`
2. Get hook: `const { createBooking, loading, error } = useCreateBooking();`
3. Capture location via `navigator.geolocation.getCurrentPosition()`
4. Wire form submit:
```typescript
const handleCreateBooking = async () => {
  const result = await createBooking({
    service_type: bookingDraft.serviceType,
    patient_location: {
      lat: bookingDraft.gpsLatitude,
      lng: bookingDraft.gpsLongitude,
    },
    address_line: bookingDraft.addressLine,
  });
  
  if (result.success) {
    toast.success("Booking created");
    setBookingId(result.data.id);
    router.push(`/portal/patient/tracking?id=${result.data.id}`);
  }
};
```

---

### 10. Booking Status / Tracking
**File:** `src/app/portal/patient/tracking/page.tsx` (or dispatch display)
**Priority:** 🔴 HIGH
**Est. Time:** 20 mins
**Current Issue:** Dispatch status (medic name, ETA, location) is hardcoded
**Required Changes:**
1. Import: `import { useBookingStatus } from "@/hooks/useSupabaseIntegration";`
2. Get consultation ID from URL: `const consultationId = searchParams.get('id');`
3. Fetch status: `const { booking, loading } = useBookingStatus(consultationId);`
4. Display real data:
```typescript
if (booking) {
  // Show medic name from booking.medics.full_name
  // Show status: assigned, in_transit, arrived, vitals_captured, in_consultation
  // Show ETA calculation based on gps_trail latest distance
}
```

---

### 11. Health Records / Vault
**File:** `src/app/portal/patient/vault/page.tsx`
**Priority:** 🟡 MEDIUM
**Est. Time:** 20 mins
**Current Issue:** Health records are hardcoded dummy data
**Required Changes:**
1. Import: `import { useHealthRecords } from "@/hooks/useSupabaseIntegration";`
2. Fetch records: `const { records, loading, hasMore } = useHealthRecords();`
3. Display records with pagination:
```typescript
{records.map((record) => (
  <div key={record.id}>
    <h3>{record.created_at}</h3>
    {/* Display vitals, SOAP notes */}
  </div>
))}

{hasMore && <button onClick={() => fetchRecords()}>Load More</button>}
```

---

### 12. Patient Profile / Linked Profiles
**File:** `src/app/portal/patient/profile/page.tsx`
**Priority:** 🟢 MEDIUM
**Est. Time:** 15 mins
**Current Issue:** Family members/linked profiles may be hardcoded
**Required Changes:**
1. Import: `import { useLinkedProfiles } from "@/hooks/useSupabaseIntegration";`
2. Fetch: `const { profiles, loading } = useLinkedProfiles();`
3. Display in selector dropdown

---

## 🟢 ADMIN PORTAL (MEDIUM PRIORITY - 1-2 hours)

### 13. Heatmap - Live Case Locations
**File:** `src/app/portal/admin/page.tsx`
**Priority:** 🟡 MEDIUM
**Est. Time:** 30 mins
**Current Issue:** Map shows dummy markers
**Required Changes:**
1. Fetch heatmap data: `const { data } = await adminServices.getHeatmapData();`
2. Parse geography coordinates:
```typescript
// patient_location: "geography" → extract lat/lng
const [lng, lat] = parseGeography(consultation.patient_location);
```
3. Plot on map with status color coding
4. Real-time subscribe: `subscribeToConsultations()` refetch on changes

---

### 14. Operations - Case Management
**File:** `src/app/portal/admin/operations/page.tsx`
**Priority:** 🟡 MEDIUM
**Est. Time:** 30 mins
**Current Issue:** Cases list and filters don't load real data
**Required Changes:**
1. Import: `import { useAllCases } from "@/hooks/useSupabaseIntegration";`
2. Fetch: `const { cases, total, fetchCases } = useAllCases();`
3. Wire filters:
```typescript
const handleFilter = (status: string) => {
  fetchCases({ status });
};
```
4. Display with status badges and actions

---

### 15. Control - Manual Assignments
**File:** `src/app/portal/admin/control/page.tsx`
**Priority:** 🟡 MEDIUM
**Est. Time:** 20 mins
**Current Issue:** Assignment functionality is placeholder
**Required Changes:**
1. Import: `import { useForceAssignCase, useAvailableMedics } from "@/hooks/useSupabaseIntegration";`
2. Fetch medics: `const { medics, loading } = useAvailableMedics();`
3. Wire assign button:
```typescript
const { assignCase } = useForceAssignCase();
const handleAssign = async (caseId: string, medicId: string) => {
  const result = await assignCase(caseId, medicId, "Manual admin assignment");
  if (result.success) toast.success("Case assigned");
};
```

---

### 16. Analytics - Case Statistics
**File:** `src/app/portal/admin/analytics/page.tsx`
**Priority:** 🟢 LOW
**Est. Time:** 30 mins
**Current Issue:** Stats are hardcoded
**Required Changes:**
1. Fetch all cases: `const { cases, total } = useAllCases();`
2. Calculate from raw data:
```typescript
const stats = {
  total: cases.length,
  active: cases.filter(c => c.status !== 'closed').length,
  completed: cases.filter(c => c.status === 'closed').length,
  cancelled: cases.filter(c => c.status === 'cancelled').length,
  averageTime: calculateAverageDuration(cases),
};
```

---

### 17. Roster - Medic Availability
**File:** `src/app/portal/admin/roster/page.tsx`
**Priority:** 🟢 LOW
**Est. Time:** 20 mins
**Current Issue:** Paramedic list may be from old `paramedics` table
**Required Changes:**
1. Fetch available medics: `const { medics } = useAvailableMedics();`
2. Show online status, battery %, active cases
3. Allow toggling online status (update `is_online` in profiles)

---

## 📋 IMPLEMENTATION SEQUENCE

### **Day 1 - Doctor Portal** (2-3 hours)
1. ✅ Setup prerequisites
2. → DoctorScaffold logout
3. → Queue page (fetch + display)
4. → Cockpit page (vitals + SOAP auto-save)
5. → Case close page (risk tag + close)

### **Day 2 - Field Node Portal** (2-3 hours)
6. → Dispatch queue (fetch + accept)
7. → Vitals submission form
8. → GPS auto-tracking
9. → Video call alert (realtime)

### **Day 3 - Patient Portal** (2-3 hours)
10. → Booking form (create)
11. → Tracking page (status + dispatch)
12. → Vault page (health records)
13. → Profile page (linked profiles)

### **Day 4 - Admin Portal** (1-2 hours)
14. → Heatmap (real locations)
15. → Operations (case list + filters)
16. → Control (manual assignments)
17. → Analytics (statistics)
18. → Roster (medic availability)

---

## ✅ COMPLETION CHECKLIST

After wiring each component, verify:
- [ ] Page loads without errors
- [ ] Real data displays (not dummy)
- [ ] Form submissions work
- [ ] Data persists in Supabase
- [ ] Real-time updates work
- [ ] Error states display properly
- [ ] Loading states show
- [ ] No console errors

---

## 🔗 KEY FILES TO REFERENCE

| File | Purpose |
|------|---------|
| `src/lib/supabaseServices.ts` | All Supabase service functions |
| `src/hooks/useSupabaseIntegration.ts` | All custom React hooks |
| `INTEGRATION_EXAMPLES.md` | Code examples for each role |
| `src/lib/supabase.ts` | Supabase client configuration |
| `src/store/*.ts` | Zustand stores (keep dummy data as fallback) |

---

## ⚠️ COMMON PITFALLS

1. **Forgetting to transform data** - Database schema different from store schema → transform in hook
2. **Not handling `null` values** - Medic not assigned yet → use `?.operator` when accessing
3. **RLS blocking admin queries** - Admins need `role='admin'` in auth metadata
4. **PostGIS coordinates** - Format is `POINT(lng lat)` not `POINT(lat lng)`
5. **Real-time not showing changes** - Need to refresh manually after insert/update
6. **Status enum values** - Use exact values: `pending`, `assigned`, `in_transit`, etc.

---

## 📞 QUICK HELP

**"Data not showing?"**
- Check Supabase SQL Editor → Table exists & has rows
- Check RLS policies → Allow SELECT
- Check auth session → `supabase.auth.getSession()`
- Check network tab → Request succeeding?

**"Real-time not working?"**
- Enable Realtime in Supabase → Database → Realtime
- Check table → Publish updates?
- Check browser console → Subscription errors?

**"Geolocation not working?"**
- HTTPS required (or localhost)
- Browser permission required
- Check navigator.permissions.query

---

**Estimated Total Time: 10-15 hours across 4 days**
