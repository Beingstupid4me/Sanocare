# OPS Login vs Portal Login: Complete Comparison

## 🎯 Quick Summary

| Aspect | OPS Login ✅ Works | Portal Login ❌ Broken ("No API key") |
|--------|------------------|--------------------------------------|
| **File Location** | `src/app/ops/login/page.tsx` | `src/components/portal/PortalLoginOverlay.tsx` |
| **Auth Source** | Direct Supabase client | Via `portalAuthStore` (Zustand) |
| **Import Style** | `import { supabase }` | Uses store delegation |
| **Error Handling** | Direct message pass-through | Wrapped with user-friendly messages |
| **Session Check** | Simple `getSession()` | Delegated to store |

---

## 1️⃣ THE WORKING OPS LOGIN

### File: [src/app/ops/login/page.tsx](src/app/ops/login/page.tsx)

```tsx
"use client";

import { useState, useEffect } from "react";
import { Lock, Mail, Eye, EyeOff, Loader2, AlertCircle, Shield } from "lucide-react";
import Image from "next/image";
import { useRouter } from "next/navigation";
import { supabase } from "@/lib/supabase";  // ✅ KEY: Direct import

export default function OpsLoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isCheckingSession, setIsCheckingSession] = useState(true);

  // Check if already logged in
  useEffect(() => {
    const checkSession = async () => {
      const { data: { session } } = await supabase.auth.getSession();  // ✅ Direct call
      if (session) {
        router.replace("/ops/dashboard");
      } else {
        setIsCheckingSession(false);
      }
    };
    checkSession();
  }, [router]);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      // ✅ KEY: Direct signInWithPassword call
      const { data, error: authError } = await supabase.auth.signInWithPassword({
        email,
        password,
      });

      if (authError) {
        setError(authError.message);  // ✅ Direct error message
        return;
      }

      if (data.session) {
        router.replace("/ops/dashboard");
      }
    } catch (err) {
      setError("An unexpected error occurred. Please try again.");
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  // ... UI rendering
}
```

### Key Characteristics:
1. **Direct Supabase Import**: `import { supabase } from "@/lib/supabase"`
2. **No Middleware**: Calls Supabase methods directly
3. **Sync Session Check**: Uses `supabase.auth.getSession()` on mount
4. **Direct Error Messages**: Passes `authError.message` directly to UI
5. **Simple Promise Flow**: No store, no wrapper layer

### Environment Variables Used:
```
✅ NEXT_PUBLIC_SUPABASE_URL
✅ NEXT_PUBLIC_ANON_KEY  (via supabase.ts client initialization)
```

### Supabase Client Initialization:
```ts
// src/lib/supabase.ts
import { createClient } from '@supabase/supabase-js';

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL!;
const supabaseAnonKey = process.env.NEXT_PUBLIC_ANON_KEY!;

export const supabase = createClient(supabaseUrl, supabaseAnonKey);
```

---

## 2️⃣ THE BROKEN PORTAL LOGIN

### File: [src/components/portal/PortalLoginOverlay.tsx](src/components/portal/PortalLoginOverlay.tsx)

```tsx
"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { PortalRole, usePortalAuthStore } from "@/store/portalAuthStore";  // ❌ Delegated to store

export function PortalLoginOverlay() {
  const router = useRouter();
  // ❌ Calls are delegated through store
  const { login, signup, isLoading, error: storeError, setError } = usePortalAuthStore();

  const [role, setRole] = useState<PortalRole>("patient");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setLocalError] = useState("");
  const [isSignUp, setIsSignUp] = useState(false);
  // ... more states

  const onSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setLocalError("");
    setError(null);

    if (isSignUp) {
      // ... validation
      
      // ❌ Calls store method (which calls Supabase)
      const result = await signup({
        email: signUpEmail,
        password,
        fullName: signUpName,
        role,
      });

      if (!result.ok) {
        setLocalError(result.message ?? "Unable to sign up. Please try again.");
        return;
      }
      router.push(roleRouteMap[role]);
      return;
    }

    // Login validation
    if (!email || !password) {
      setLocalError("Please enter email and password");
      return;
    }

    // ❌ Calls store method (which calls Supabase)
    const result = await login({
      email,
      password,
      role,
    });

    if (!result.ok) {
      setLocalError(result.message ?? "Login failed. Please check your credentials.");
      return;
    }

    router.push(roleRouteMap[role]);
  };

  // ... UI rendering
}
```

### The Store Layer: [src/store/portalAuthStore.ts](src/store/portalAuthStore.ts)

```ts
export const usePortalAuthStore = create<PortalAuthState>()(
  persist(
    (set) => ({
      // ... state initial values

      login: async ({ email, password, role }) => {
        try {
          set({ isLoading: true, error: null });

          if (!email || !password) {
            throw new Error("Email and password are required");
          }

          // This is where Supabase is called
          const { data, error: authError } = await supabase.auth.signInWithPassword({
            email,
            password,
          });

          if (authError) {
            if (authError.message.includes("Invalid login credentials")) {
              throw new Error("Invalid email or password");
            }
            throw authError;
          }

          if (!data.user || !data.session) {
            throw new Error("Login failed - no session");
          }

          // ✅ This part works fine
          const userRole = data.user.user_metadata?.role || role;

          set({
            session: {
              authenticated: true,
              role: userRole as PortalRole,
              userId: data.user.id,
              email: data.user.email,
              token: data.session.access_token,
            },
            isLoading: false,
          });

          return { ok: true };
        } catch (err) {
          const message = err instanceof Error ? err.message : "Login failed";
          set({ error: message, isLoading: false });
          return { ok: false, message };
        }
      },
    }),
    // persist middleware...
  )
);
```

### Key Characteristics:
1. **Layer of Indirection**: Component calls store, store calls Supabase
2. **Zustand Store**: State management layer adds complexity
3. **Error Wrapping**: Errors go: Supabase → Store catch → Return object
4. **Message Transformation**: Error messages bundled in return object

---

## 🔍 SIDE-BY-SIDE COMPARISON

### Authentication Call Stack

```
OPS LOGIN (WORKING):
┌─────────────────────────────────────────┐
│ OpsLoginPage Component                  │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│ supabase.auth.signInWithPassword()      │ ← Direct call
└────────────────┬────────────────────────┘
                 │
                 ▼
        Supabase Auth Service
        Returns { data, error }


PORTAL LOGIN (BROKEN):
┌─────────────────────────────────────────┐
│ PortalLoginOverlay Component            │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│ usePortalAuthStore.login()              │ ← Zustand store method
└────────────────┬────────────────────────┘
                 │
                 ▼
        Store's try/catch block
                 │
                 ▼
┌─────────────────────────────────────────┐
│ supabase.auth.signInWithPassword()      │ ← Called inside store
└────────────────┬────────────────────────┘
                 │
                 ▼
        Supabase Auth Service
        Returns { data, error }
                 │
                 ▼
        Store wraps in { ok, message }
                 │
                 ▼
        Returns to component
```

### Error Handling Comparison

```
OPS (Direct):
authError → setError(authError.message) → UI shows: "Invalid login credentials"

PORTAL (Wrapped):
authError → catch block → Error object → message property → return { ok: false, message } → setLocalError(message) → UI shows message
```

---

## 🎪 ROOT CAUSE: Why Portal Login Gets "No API key"

### The Problem
When the Portal's Zustand store executes `supabase.auth.signInWithPassword()`, the Supabase client might not have:
1. **Correct environment variables loaded** at store initialization time
2. **Supabase client properly initialized** when store is first accessed

### Why OPS Login Works
1. **File-based import** ensures Supabase is initialized before component renders
2. **Page component** ensures environment is loaded before useEffect runs
3. **Direct initialization** = no async dependencies in store

### Why Portal Login Fails
1. **Store initialization** happens at module load time
2. **Component uses store** before checking if initialization is complete
3. **"No API key" error** means `supabaseAnonKey` is undefined when `createClient()` runs

---

## ✅ EXACT CODE DIFFERENCES

### 1. Import Statement
```tsx
// OPS LOGIN ✅
import { supabase } from "@/lib/supabase";

// PORTAL LOGIN ❌
import { usePortalAuthStore } from "@/store/portalAuthStore";
const { login } = usePortalAuthStore();
```

### 2. Session Check
```tsx
// OPS LOGIN ✅ - Direct and synchronous
useEffect(() => {
  const checkSession = async () => {
    const { data: { session } } = await supabase.auth.getSession();
    if (session) router.replace("/ops/dashboard");
    else setIsCheckingSession(false);
  };
  checkSession();
}, [router]);

// PORTAL LOGIN ❌ - Through store (not explicitly in component, happens at mount)
// No explicit session check in PortalLoginOverlay!
// It relies on store state from usePortalAuthStore
```

### 3. Error Handling
```tsx
// OPS LOGIN ✅ - Direct error from Supabase
if (authError) {
  setError(authError.message);
  return;
}

// PORTAL LOGIN ❌ - Wrapped error from store
const result = await login({ email, password, role });
if (!result.ok) {
  setLocalError(result.message ?? "Login failed. Please check your credentials.");
}
```

### 4. Return Values
```tsx
// OPS LOGIN ✅
// Returns: void
// State managed directly: setError(), setIsLoading()

// PORTAL LOGIN ❌
// Returns: { ok: boolean; message?: string }
// State managed inside store, extracted in component
```

---

## 🚀 HOW TO FIX PORTAL LOGIN

### Option 1: Copy OPS Pattern (Recommended)
Make Portal login a page component instead of a component:

```tsx
// Create: src/app/portal/login/page.tsx
"use client";

import { useState, useEffect } from "react";
import { supabase } from "@/lib/supabase";  // ✅ Direct import
import { useRouter } from "next/navigation";

export default function PortalLoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("patient");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      const { data, error: authError } = await supabase.auth.signInWithPassword({
        email,
        password,
      });

      if (authError) {
        setError(authError.message);  // ✅ Direct error
        return;
      }

      if (data.session) {
        router.replace(`/portal/${role}`);  // Or appropriate role route
      }
    } catch (err) {
      setError("An unexpected error occurred.");
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  // Rest of JSX...
}
```

### Option 2: Fix Store Initialization
If you want to keep the store pattern:

```ts
// src/store/portalAuthStore.ts - Add initialization check

const initializeAuthStore = async () => {
  const { data: { session } } = await supabase.auth.getSession();
  return {
    authenticated: !!session,
    role: session?.user?.user_metadata?.role || null,
    userId: session?.user?.id || "",
    email: session?.user?.email,
    token: session?.access_token,
  };
};

export const usePortalAuthStore = create<PortalAuthState>()(
  persist(
    (set) => ({
      // ✅ Add async initialization
      _initAsync: async () => {
        try {
          const session = await initializeAuthStore();
          set({ session, isLoading: false });
        } catch (err) {
          console.error('Auth init error:', err);
          set({ isLoading: false });
        }
      },
      // ... rest of store
    })
  )
);

// Then in portal/page.tsx:
useEffect(() => {
  const init = async () => {
    await usePortalAuthStore.getState()._initAsync();
    setHydrated(true);
  };
  init();
}, []);
```

### Option 3: Verify Environment Variables
Before trying Option 1 or 2, verify:

```bash
# In sano-care/.env
echo $NEXT_PUBLIC_SUPABASE_URL
echo $NEXT_PUBLIC_ANON_KEY

# Both should NOT be empty!
# If empty, the "No API key" error appears
```

---

## 📋 EXACT PATTERN TO COPY

From OPS Login to Portal Login:

```tsx
// ✅ COPY THIS PATTERN
import { supabase } from "@/lib/supabase";  // Direct import
import { useRouter } from "next/navigation";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  // ✅ Check session on mount
  useEffect(() => {
    const check = async () => {
      const { data: { session } } = await supabase.auth.getSession();
      if (session) router.replace("/portal/dashboard");
    };
    check();
  }, [router]);

  // ✅ Direct auth call
  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      const { data, error: authError } = await supabase.auth.signInWithPassword({
        email,
        password,
      });

      if (authError) {
        setError(authError.message);  // ✅ Direct message
        return;
      }

      if (data.session) {
        router.replace("/portal/dashboard");
      }
    } catch (err) {
      setError("Unexpected error");
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  // ... render UI with email, password, error, isLoading
}
```

---

## 🔑 KEY TAKEAWAY

| Aspect | OPS (Works) | Portal (Broken) | Issue |
|--------|-----------|-----------------|-------|
| **Layer Count** | 1 (Direct) | 2 (Component → Store) | Indirection failure |
| **Env Vars** | Loaded with page | Loaded at store init | Timing mismatch |
| **Error Flow** | Synchronous | Wrapped async | Message lost/wrapped |
| **Session Check** | On page load | Implicit in store | Missing explicit check |
| **Test Case** | Works every time | Fails with "No API key" | Auth not initialized |

**Solution**: Make Portal login mirror OPS login — remove the Zustand layer and call Supabase directly from the component.
