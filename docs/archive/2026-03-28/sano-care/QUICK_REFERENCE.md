# ⚡ QUICK REFERENCE CARD (Bookmark This!)

## 🎯 Common Tasks

### Create a New Booking
```typescript
const { createBooking } = useConsultations();
const result = await createBooking({
  profileId: user.id,
  serviceType: 'homecare',
  patientLocation: { lat: 28.7041, lng: 77.1025 },
  address: '123 Main St',
  notes: 'Optional notes'
});
```

### Accept a Dispatch (Medic)
```typescript
const { acceptCase } = useMedicServices();
const result = await acceptCase(consultationId, 'Optional notes');
```

### Submit Vitals (Medic)
```typescript
const { submitVitals } = useMedicServices();
const result = await submitVitals({
  consultationId,
  systolic: 120,
  diastolic: 80,
  heartRate: 72,
  temperature: 98.4,
  spo2: 98,
  bloodSugar: 110,
  notes: 'Patient is stable'
});
```

### Save SOAP Notes (Doctor)
```typescript
const { saveSOAPNotes } = useDoctorServices();
const result = await saveSOAPNotes({
  consultationId,
  subjective: 'Patient reports...',
  objective: 'Vitals: ...',
  assessment: 'Diagnosis: ...',
  plan: 'Treatment: ...'
});
```

### Get All Cases (Admin)
```typescript
const { getAllCases } = useAdminServices();
const result = await getAllCases({
  status: 'pending',
  limit: 50,
  offset: 0
});
```

### Force Assign Case (Admin)
```typescript
const { forceAssignCase } = useAdminServices();
const result = await forceAssignCase(
  consultationId,
  medicId,
  'Admin override: high priority'
);
```

---

## 🔐 Authentication

### Login
```typescript
const { login } = useAuth();
const result = await login(email, password);
```

### Get Current User
```typescript
const { user } = useAuth();
console.log(user.id, user.role);
```

### Logout
```typescript
const { logout } = useAuth();
await logout();
```

---

## 📡 Real-Time Subscriptions

### Subscribe to Consultation Changes
```typescript
useRealtimeSubscriptions();

const channel = supabase
  .channel(`consultation-${consultationId}`)
  .on('postgres_changes', 
    { event: '*', schema: 'public', table: 'consultations' },
    (payload) => {
      console.log('Update:', payload.new);
    }
  )
  .subscribe();

// Cleanup:
return () => supabase.removeChannel(channel);
```

---

## 📍 GPS Updates

### Send GPS (Medic)
```typescript
const { updateGPS } = useMedicServices();

navigator.geolocation.watchPosition((position) => {
  updateGPS({
    consultationId,
    latitude: position.coords.latitude,
    longitude: position.coords.longitude,
    accuracy: position.coords.accuracy,
    batteryPercent: navigator.getBattery?.level * 100
  });
});
```

---

## 🗄️ Direct Database Queries

### Get Profile
```typescript
const { data } = await supabase
  .from('profiles')
  .select('*')
  .eq('id', userId)
  .single();
```

### List Consultations
```typescript
const { data } = await supabase
  .from('consultations')
  .select('*')
  .eq('patient_id', patientId)
  .order('created_at', { ascending: false });
```

### Get Vitals for Consultation
```typescript
const { data } = await supabase
  .from('vitals')
  .select('*')
  .eq('consultation_id', consultationId)
  .order('captured_at', { ascending: false });
```

---

## ⚠️ Status Codes & Errors

### Success
```typescript
if (result.success) {
  // result.data contains the response
}
```

### Error
```typescript
if (!result.success) {
  console.error(result.error);
  toast.error(result.error);
}
```

### Error Codes
```
AUTH_001: Invalid credentials
PAT_001: Profile not found
MED_001: Case not found
DOC_001: Case not found
ADM_001: Medic not available
```

---

## 🗂️ File Locations

| Need | File |
|------|------|
| Setup instructions | `SUPABASE_SETUP_GUIDE.md` |
| Integration examples | `src/lib/INTEGRATION_GUIDE.md` |
| Wiring tasks | `WIRING_CHECKLIST.md` |
| TypeScript types | `src/lib/supabase-types.ts` |
| React hooks | `src/hooks/useSupabase.ts` |
| Database schema | `supabase/migrations/001_create_sanocare_schema.sql` |
| Environment vars | `.env.local.example` |

---

## 🧪 Testing Queries

### Check if booking was created
```typescript
// Supabase Dashboard → Table Editor → consultations
// Filter: status = 'pending'
// Should see your new booking
```

### Check if vitals were submitted
```typescript
// Dashboard → vitals table
// Filter: consultation_id = 'YOUR_ID'
// Should see vital signs
```

### Check if SOAP notes were saved
```typescript
// Dashboard → soap_notes table
// Filter: consultation_id = 'YOUR_ID'
// Should see notes
```

---

## 🚀 Environment Variables Needed

```env
NEXT_PUBLIC_SUPABASE_URL=https://xxxxx.supabase.co
NEXT_PUBLIC_ANON_KEY=your-anon-key
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000/v1/ws
```

---

## 💡 Common Patterns

### Show loading state
```typescript
const { loading } = useConsultations();

return (
  <button disabled={loading}>
    {loading ? 'Loading...' : 'Click me'}
  </button>
);
```

### Show error message
```typescript
const { error } = useConsultations();

return (
  {error && <p className="text-red-500">{error}</p>}
);
```

### Show success toast
```typescript
import { toast } from 'sonner';

if (result.success) {
  toast.success('✅ Done!');
} else {
  toast.error(result.error);
}
```

---

## 🐛 Debug Tips

### Check JWT token
```typescript
const { data } = await supabase.auth.getSession();
console.log(data.session?.access_token);
```

### Check current user
```typescript
const { data } = await supabase.auth.getUser();
console.log(data.user);
```

### Test database connection
```typescript
const { data, error } = await supabase
  .from('profiles')
  .select('count');
console.log(data, error);
```

### View RLS errors
```
Supabase Dashboard → Logs → PostgreSQL (bottom right)
Look for "policy" errors
```

---

## 📞 Quick Links

- Supabase Dashboard: https://supabase.com
- Docs: https://supabase.com/docs
- React Hooks: https://react.dev
- Issues?: Check SUPABASE_SETUP_GUIDE.md

---

**Print this page and stick it on your monitor!**
