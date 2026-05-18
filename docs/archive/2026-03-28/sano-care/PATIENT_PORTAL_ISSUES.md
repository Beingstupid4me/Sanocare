# Patient Portal Issues - Detailed Analysis

## Summary
Found **5 critical issues** across the patient portal pages that need fixing:
1. Hook name mismatch in vault page
2. Incorrect function parameters passed to hook
3. Filter buttons with no implementation
4. Consultation ID handling in tracking page
5. Authorization error handling in booking page

---

## Issue #1: useHealthRecords Hook Name Mismatch

### Location
[src/app/portal/patient/vault/page.tsx](src/app/portal/patient/vault/page.tsx#L27)

### Problem
The hook destructuring expects `getHealthRecords` but the hook actually exports `fetchRecords`:

```typescript
// vault/page.tsx (LINE 27) - WRONG
const { getHealthRecords } = useHealthRecords();

// Later used (LINE 47) - UNDEFINED ERROR
const result = await getHealthRecords(selectedProfileId, 0, 50);
```

### Root Cause
In [src/hooks/useSupabaseIntegration.ts](src/hooks/useSupabaseIntegration.ts#L400-L425), the hook returns:
```typescript
export const useHealthRecords = () => {
  // ...
  const fetchRecords = useCallback(async (limit = 10, offset = 0) => {
    // ...
  }, []);
  
  // ...
  return { records, loading, hasMore, fetchRecords };  // Returns fetchRecords, not getHealthRecords
};
```

### Impact
- `getHealthRecords` is `undefined` at runtime
- Results in TypeError when vault page tries to call it
- User sees blank health vault page with no records loading

### Fix Required
Change vault page to destructure the correct name:
```typescript
const { fetchRecords } = useHealthRecords();
```

---

## Issue #2: Wrong Function Parameters - getHealthRecords Called with Profile ID

### Location
[src/app/portal/patient/vault/page.tsx](src/app/portal/patient/vault/page.tsx#L47)

### Problem
The function is being called with 3 parameters, but the actual function only takes 2:

```typescript
// CURRENT (WRONG)
const result = await getHealthRecords(selectedProfileId, 0, 50);

// ACTUAL SIGNATURE
async fetchRecords(limit = 10, offset = 0)
```

### Root Cause
- The `patientServices.getHealthRecords()` doesn't take a `profileId` parameter
- It gets the user ID from the authenticated session instead
- The vault page is incorrectly assuming it needs to pass a profile ID

### Impact
- Even if hook name is fixed, the function call will receive wrong parameters
- `selectedProfileId` will be interpreted as the `limit` parameter
- `0` will be interpreted as the `offset`
- `50` will be ignored

### Fix Required
Change the call to:
```typescript
const result = await fetchRecords(50, 0);  // Or just fetchRecords() for defaults
```

However, this reveals a design issue: the `getHealthRecords` service doesn't filter by patient profile in the DB query. It uses the authenticated user's session. If you need to support multiple family profiles viewing their own records, this needs architectural changes.

---

## Issue #3: Filter Buttons Have No Implementation

### Location
[src/app/portal/patient/vault/page.tsx](src/app/portal/patient/vault/page.tsx#L96-L107)

### Problem
The filter buttons exist in the UI but don't have any functionality:

```typescript
<div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-3 md:grid-cols-1">
  <button className="rounded-lg bg-primary px-4 py-2.5 ...">All Visits</button>
  <button className="rounded-lg bg-slate-100 px-4 py-2.5 ...">Lab Results</button>
  <button className="rounded-lg bg-slate-100 px-4 py-2.5 ...">Prescriptions</button>
</div>
```

### Missing Features
- No `onClick` handlers
- No state to track selected filter
- No filtering logic applied to records
- No visual indication of which filter is active

### Data Source Issue
Looking at the `getHealthRecords` response in [src/lib/supabaseServices.ts](src/lib/supabaseServices.ts#L463-L501):
- Returns consultations with `service_type` field
- No distinction between "Lab Results" and "Prescriptions" in the data structure
- Need to add filtering logic based on `service_type` and new fields for lab/prescription data

### Fix Required
Implement filter state and logic:
```typescript
const [activeFilter, setActiveFilter] = useState<'all' | 'lab' | 'prescription'>('all');

// Add filtering logic
const displayRecords = filtered.filter(record => {
  if (activeFilter === 'lab') return record.tag === 'Lab Results';
  if (activeFilter === 'prescription') return record.tag === 'Prescriptions';
  return true;
});

// Add onClick handlers to buttons
```

---

## Issue #4: Consultation ID URL Parameter Handling in Tracking Page

### Location
[src/app/portal/patient/tracking/page.tsx](src/app/portal/patient/tracking/page.tsx#L7-L40)

### Current Implementation
The page correctly extracts and checks the consultation ID:

```typescript
const consultationId = searchParams.get("id");

useEffect(() => {
  if (consultationId) {
    loadDispatch();
  } else {
    setLoading(false);
    setError("Missing consultation id in URL");
  }
  // ...
}, [consultationId, getBookingStatus, subscribeToBookingStatus]);
```

### Problems Found

**Problem 1: Redundant Hook Parameter**
```typescript
// Passing consultationId both to hook AND in useEffect
const { booking, getBookingStatus, subscribeToBookingStatus } = useBookingStatus(consultationId);

useEffect(() => {
  const result = await getBookingStatus(consultationId);  // Redundant
```

The hook already receives `consultationId` and fetches data in its own useEffect. The page shouldn't call `getBookingStatus` again.

**Problem 2: Missing Error for Null consultationId**
```typescript
const { booking, getBookingStatus, subscribeToBookingStatus } = useBookingStatus(consultationId);
// If consultationId is null here, the hook won't fetch data
```

The hook checks `if (!consultationId) return;` but the page doesn't know the hook failed.

**Problem 3: Subscription to All Consultations**
```typescript
subscribeToBookingStatus((update) => {
  if (update && update.id === consultationId && update.assigned_medic) {
    // ... only updates if ID matches
  }
});
```

This subscribes to ALL consultation updates, then filters. More efficient to pass consultationId to the subscription.

### Fix Required
Refactor the tracking page useEffect to avoid redundant calls:
```typescript
useEffect(() => {
  if (!consultationId) {
    setError("Missing consultation id in URL");
    setLoading(false);
    return;
  }
  
  // Use the booking already fetched by the hook
  if (booking && booking.assigned_medic) {
    setDispatchData({
      medicName: booking.assigned_medic.full_name || "Medic Assigned",
      unitCode: booking.assigned_medic.unit_code || "Unit?",
      etaMinutes: booking.estimated_arrival_mins || 15,
      // ...
    });
    setError(null);
  } else if (!booking) {
    // Hook failed to fetch - show error
    setError("Unable to load dispatch information");
  }
}, [booking, consultationId]);
```

---

## Issue #5: Authorization/Authentication Error Handling in Booking Page

### Location
[src/app/portal/patient/booking/page.tsx](src/app/portal/patient/booking/page.tsx#L1-100)

### Current Implementation
The booking page has basic error display:

```typescript
const [error, setError] = useState<string | null>(null);

try {
  const result = await createBooking({...});
  if (result.success) {
    router.push("/portal/patient/tracking");
  } else {
    setError(result.error || "Failed to create booking");
  }
} catch (err) {
  setError(err instanceof Error ? err.message : "Failed to create booking");
}
```

### Missing Features

**Problem 1: No Session Check Before Submission**
The page doesn't check if user is authenticated before attempting to book. The error only appears after attempting to submit.

**Problem 2: No Specific Auth Error Handling**
When `patientServices.createBooking()` throws `"Not authenticated"`, it's treated generically. Should show specific message.

**Problem 3: No Token Expiration Handling**
If the user's authentication token expires during the booking flow, there's no refresh mechanism.

**Problem 4: No Authorization Validation**
The page doesn't check if the selected profile belongs to the authenticated user.

### Root Cause
Looking at [src/lib/supabaseServices.ts](src/lib/supabaseServices.ts#L400-L435):

```typescript
async createBooking(bookingData: any) {
  try {
    const { data: userSession } = await supabase.auth.getSession();
    if (!userSession?.session?.user?.id) throw new Error('Not authenticated');
    // ...
  } catch (err) {
    // Generic error handling
    return { success: false, error: message };
  }
}
```

The service throws authentication errors, but the page treats them all the same.

### Impact
- Users get generic error messages instead of "Please log in"
- No way to distinguish between auth errors and booking errors
- Bad user experience for expired sessions

### Fix Required
Enhance error handling:

```typescript
const onConfirm = async () => {
  // Validate auth first
  const { data: { session } } = await supabase.auth.getSession();
  if (!session) {
    setError("Please log in to continue");
    setTimeout(() => router.push("/portal/patient/login"), 2000);
    return;
  }

  // ... existing validations

  try {
    const result = await createBooking({...});
    if (result.success) {
      router.push("/portal/patient/tracking?id=" + result.data.id);
    } else {
      // Distinguish error types
      if (result.error?.includes("Not authenticated")) {
        setError("Session expired. Please log in again.");
        setTimeout(() => router.push("/portal/patient/login"), 2000);
      } else {
        setError(result.error || "Failed to create booking");
      }
    }
  } catch (err) {
    setError("An unexpected error occurred. Please try again.");
  }
};
```

---

## File Locations Summary

| Issue | File Location | Line(s) |
|-------|---------------|---------|
| #1: Hook name mismatch | `src/app/portal/patient/vault/page.tsx` | 27, 47 |
| #2: Wrong parameters | `src/app/portal/patient/vault/page.tsx` | 47 |
| #3: Filter buttons | `src/app/portal/patient/vault/page.tsx` | 96-107 |
| #4: Consultation ID handling | `src/app/portal/patient/tracking/page.tsx` | 25-80 |
| #5: Auth error handling | `src/app/portal/patient/booking/page.tsx` | 40-80 |

---

## Dependencies Map

```
useSupabaseIntegration.ts (exports hooks)
  ├── useCreateBooking → src/app/portal/patient/booking/page.tsx
  ├── useBookingStatus → src/app/portal/patient/tracking/page.tsx
  └── useHealthRecords → src/app/portal/patient/vault/page.tsx ❌ WRONG NAME

supabaseServices.ts (backend services)
  ├── doctorServices
  ├── fieldNodeServices
  ├── patientServices (used by hooks)
  └── adminServices
```

---

## Next Steps
1. Fix hook name mismatch (Issue #1)
2. Correct function parameters (Issue #2)
3. Implement filter functionality (Issue #3)
4. Refactor consultation ID handling (Issue #4)
5. Add proper auth error handling (Issue #5)
