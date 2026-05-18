# 🚀 Supabase Integration Checklist & Next Steps

**Status:** ✅ Backend foundation complete  
**Date:** March 22, 2026  
**You are here:** Frontend ↔ Supabase wired. Waiting for FastAPI backend.

---

## ✅ What's Been Done (Frontend Side)

### Database & Schema
- [x] Production-grade database schema created (8 tables)
- [x] Row-level security (RLS) policies configured
- [x] PostGIS extension enabled for spatial queries
- [x] Automatic billing calculation triggers
- [x] Sample test data inserted

**Location:** `supabase/migrations/001_create_sanocare_schema.sql`

### TypeScript Types
- [x] Complete type definitions for all entities
- [x] Request/response types aligned with CONTRACT.md
- [x] Service factory interfaces defined
- [x] Error codes and enumerations

**Location:** `src/lib/supabase-types.ts`

### Custom React Hooks
- [x] `useAuth()` - Authentication (login, logout, session)
- [x] `useConsultations()` - Booking lifecycle
- [x] `useMedicServices()` - Dispatch, vitals, GPS
- [x] `useDoctorServices()` - Queue, SOAP notes, video
- [x] `usePatientServices()` - Health records
- [x] `useAdminServices()` - Case management
- [x] `useRealtimeSubscriptions()` - Real-time updates

**Location:** `src/hooks/useSupabase.ts`

### Documentation
- [x] Step-by-step setup guide (Supabase project creation)
- [x] Integration examples for all portal modules
- [x] Environment variables template
- [x] Troubleshooting guide

**Locations:**
- Setup: `SUPABASE_SETUP_GUIDE.md`
- Examples: `src/lib/INTEGRATION_GUIDE.md`
- Env: `.env.local.example`

---

## 🎯 Next Steps: Wire Up Portal Components

### Phase 1: Authentication (Day 1)
**What to do:**
1. Update `src/app/portal/login/page.tsx` to use `useAuth()`
2. Replace dummy password check with real Supabase auth
3. Store JWT token in Zustand with persist middleware
4. Test login with real user from database

**Expected outcome:**
- Real login that talks to Supabase
- Session persists across page refreshes
- Can logout properly

**Estimated time:** 1-2 hours

### Phase 2: Patient Module (Day 2-3)
**Files to update:**
1. `src/app/portal/patient/booking/page.tsx`
   - Use `useConsultations().createBooking()`
   - Add geolocation capture
   - Show booking status

2. `src/app/portal/patient/tracking/page.tsx`
   - Subscribe to real-time GPS updates
   - Display medic location on map
   - Show ETA countdown

3. `src/app/portal/patient/vault/page.tsx`
   - Use `usePatientServices().getHealthRecords()`
   - Show past cases, prescriptions
   - Download PDF of medical history

**Expected outcome:**
- Patients can create real bookings
- See real medic location updates
- Access their complete medical history

**Estimated time:** 2-3 hours per page

### Phase 3: Medic Module (Day 4-5)
**Files to update:**
1. `src/app/portal/field-node/page.tsx`
   - High-urgency dispatch modal using `useMedicServices().getDispatchQueue()`
   - Accept/reject case logic
   - "On Duty" toggle with location

2. `src/app/portal/field-node/vitals/page.tsx`
   - Form to submit vitals using `submitVitals()`
   - Offline support with IndexedDB queue
   - Realtime vitals stream to doctor

3. GPS tracking (background)
   - `useGeolocation()` hook for continuous updates
   - Call `updateGPS()` every 15-30 seconds
   - Auto-updates medic position for dispatch algorithm

**Expected outcome:**
- Real dispatch queue system
- Vitals submission wired to database
- Live GPS streaming to patient + admin

**Estimated time:** 3-4 hours

### Phase 4: Doctor Module (Day 6)
**Files to update:**
1. `src/app/portal/doctor/page.tsx`
   - Real-time queue of cases using `useDoctorServices().getQueue()`
   - Auto-refresh every 5 seconds

2. `src/app/portal/doctor/consultation/page.tsx`
   - Live vitals sidebar (from realtime subscription)
   - SOAP notes form saving to database
   - Button to initiate video call

**Expected outcome:**
- Doctors see real cases arriving
- Can document consultations
- SOAP notes saved to database

**Estimated time:** 2-3 hours

### Phase 5: Admin Module (Day 7)
**Files to update:**
1. `src/app/portal/admin/page.tsx`
   - Real-time case board for all statuses
   - Filter/search cases
   - Manual dispatch assignment

2. `src/app/portal/admin/heatmap/page.tsx`
   - Geographic visualization of active medics
   - Pending cases as markers
   - Click to assign

**Expected outcome:**
- Admin dashboard shows real dispatching
- Manual override for stuck cases
- Real-time heatmap of operations

**Estimated time:** 2-3 hours

---

## 🔄 How to Wire Components (Quick Pattern)

Every portal page follows this pattern:

```typescript
// 1️⃣ IMPORT
'use client';
import { useConsultations } from '@/hooks/useSupabase';
import { useAuth } from '@/hooks/useSupabase';
import { toast } from 'sonner';

// 2️⃣ USE HOOK
export default function BookingPage() {
  const { user } = useAuth();
  const { createBooking, loading, error } = useConsultations();

  // 3️⃣ WIRE BUTTON
  const handleSubmit = async () => {
    const result = await createBooking({...});
    if (result.success) {
      toast.success('✅ Created!');
    } else {
      toast.error(result.error);
    }
  };

  // 4️⃣ RETURN JSX
  return (
    <button onClick={handleSubmit} disabled={loading}>
      {loading ? 'Loading...' : 'Submit'}
    </button>
  );
}
```

That's it! Replace dummy data with real hooks.

---

## 🛠️ Setup Instructions

### 1. Create Supabase Project (5 mins)
```bash
# 1. Go to https://supabase.com
# 2. Create project "sanocare-portal"
# 3. Copy Project URL and Anon Key
# 4. Create .env.local (from .env.local.example)
# 5. Paste credentials
```

### 2. Run Database Migration (5 mins)
```bash
# Option A: SQL Editor
# Copy supabase/migrations/001_create_sanocare_schema.sql
# Paste into Supabase SQL Editor
# Run

# Option B: CLI
supabase link --project-ref YOUR_PROJECT_ID
supabase db push
```

### 3. Test Connection (5 mins)
```bash
npm install @supabase/supabase-js
npm run dev
# Try logging in with test credentials
```

### 4. Wire One Component (1-2 hours)
```bash
# Pick easiest page (patient booking)
# Follow INTEGRATION_GUIDE.md pattern
# Test in browser
```

---

## 📊 Wiring Priority

| Priority | Component | Complexity | Est. Time | Impact |
|----------|-----------|-----------|-----------|--------|
| 🔴 High | Auth Login | Easy | 1h | Blocks everything |
| 🔴 High | Patient Booking | Medium | 2h | Revenue flow |
| 🔴 High | Dispatch Queue | Medium | 2h | Core dispatch |
| 🟡 Medium | Vitals Form | Medium | 1.5h | Medical record |
| 🟡 Medium | Doctor Queue | Easy | 1h | Triage flow |
| 🟢 Low | Admin Heatmap | Hard | 2h | Operations tool |
| 🟢 Low | Patient Vault | Medium | 1.5h | Historical access |

**Recommended order:** Auth → Patient Booking → Medic Dispatch → Doctor Queue → Vitals → Admin

---

## 🧪 Testing Each Component

### Patient Booking Test
```typescript
// 1. Create booking
// 2. Check Supabase consultations table for new row
// 3. Verify status = 'pending'
// 4. Verify patient_location has coordinates
```

### Medic Dispatch Test
```typescript
// 1. Create test booking as patient
// 2. Go to Medic page
// 3. Should see dispatch alert
// 4. Click accept
// 5. Check consultations table: medic_id populated, status = 'assigned'
```

### Vitals Submission Test
```typescript
// 1. Medic accepts case
// 2. Fill vitals form
// 3. Submit
// 4. Check vitals table for new row
// 5. Check consultations: status updated to 'vitals_captured'
```

### Doctor Consultation Test
```typescript
// 1. Vitals submitted
// 2. Doctor sees case in queue
// 3. Opens case details
// 4. See patient info + vitals (realtime)
// 5. Type SOAP notes
// 6. Check soap_notes table
```

---

## 🚦 Status Dashboard

### Frontend Supabase Integration
- [x] Database schema
- [x] TypeScript types
- [x] React hooks (all 6)
- [x] Documentation
- [ ] Auth login wired
- [ ] Patient booking wired
- [ ] Medic dispatch wired
- [ ] Doctor queue wired
- [ ] Vitals data flow wired
- [ ] Admin features wired

### Backend (Your Turn!)
- [ ] FastAPI project setup
- [ ] Supabase Auth proxy
- [ ] WebSocket GPS stream
- [ ] PostGIS dispatch algorithm
- [ ] LiveKit token generation
- [ ] Billing calculation trigger
- [ ] Redis GPS cache
- [ ] Offline sync handler

---

## 📚 Key Files Reference

| Purpose | File | Lines |
|---------|------|-------|
| Database schema | `supabase/migrations/001_create_sanocare_schema.sql` | 500+ |
| Types | `src/lib/supabase-types.ts` | 350+ |
| Hooks | `src/hooks/useSupabase.ts` | 800+ |
| Setup guide | `SUPABASE_SETUP_GUIDE.md` | 400+ |
| Integration examples | `src/lib/INTEGRATION_GUIDE.md` | 300+ |
| Environment | `.env.local.example` | 80+ |

---

## 🎓 Learning Resources

**Supabase Docs:**
- Database: https://supabase.com/docs/guides/database
- Auth: https://supabase.com/docs/guides/auth
- Realtime: https://supabase.com/docs/guides/realtime
- PostGIS: https://supabase.com/docs/guides/database/extensions/postgis

**Next.js:**
- React Hooks: https://react.dev/reference/react/hooks
- Server/Client: https://nextjs.org/docs/getting-started/react-essentials

**Zustand:**
- Store setup: https://github.com/pmndrs/zustand

---

## 🆘 Common Issues & Fixes

### "NEXT_PUBLIC_SUPABASE_URL is undefined"
```bash
# Create .env.local from .env.local.example
cp .env.local.example .env.local
# Fill in your Supabase credentials
npm run dev  # Restart dev server
```

### "RLS policy denies access"
```sql
-- In Supabase SQL Editor:
GRANT SELECT ON profiles TO authenticated;
-- OR adjust RLS policies in the schema migration
```

### "Realtime subscriptions not working"
```
1. Supabase Dashboard → Settings → Realtime
2. Toggle ON for tables you need
3. Restart dev server
```

### "GPS coordinates format wrong"
PostGIS uses [longitude, latitude] not [latitude, longitude]
```typescript
// CORRECT:
location: { type: 'Point', coordinates: [lng, lat] }

// WRONG:
location: { type: 'Point', coordinates: [lat, lng] }
```

---

## ✨ Pro Tips

1. **Use Realtime subscriptions sparingly** - Each subscription costs bandwidth
2. **Cache frequently accessed data** - Use Zustand persist middleware
3. **Batch updates** - Don't update on every GPS pulse, batch every 30s
4. **RLS is your security** - Never bypass it. Let Supabase enforce permissions
5. **Monitor costs** - Supabase free tier is generous but charges scale

---

## 📞 Support & Questions

- **Supabase Issues:** https://github.com/supabase/supabase/issues
- **Slack Community:** https://supabase.com/slack
- **Docs:** https://supabase.com/docs

---

**Next Meeting:** Friday 10 AM  
**Backend Demo Expected:** Friday 5 PM  
**Full Integration Ready:** Next Monday  

Let's ship this! 🚀
