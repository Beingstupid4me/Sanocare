This plan focuses on **Next.js + Framer Motion** to create that "lively" non-static feel.

---

# 🎨 Phase 1: High-Fidelity Frontend & UX Architecture

**Objective:** Create a pixel-perfect, animated, conversion-focused interface using Next.js.
**Design Reference:** `code_3.html` (Hero/Vibe) + `code_1.html` (Glassmorphism/Sticky Bar).
**Key Tech:** Next.js 14, Tailwind CSS, Framer Motion (for animations), Zustand (for local storage persistence).

---

## 1. The Design System (Setup)

*Agent Instruction: Configure `tailwind.config.ts` to match the HTML references exactly to ensure the "Sano Care" brand feel.*

**1.1 Fonts (Next/Font):**
*   **Serif:** `Playfair Display` (Headings, "Wellness Redefined").
*   **Sans:** `Manrope` (Body text, UI elements).

**1.2 Colors (Extend Tailwind):**
```javascript
colors: {
  primary: "#2b8cee",
  "primary-dark": "#1a6bb5",
  "surface-light": "#ffffff",
  "surface-dark": "#1e2936",
  "text-main": "#0d141b",
  "text-secondary": "#4c739a",
  glass: "rgba(255, 255, 255, 0.7)", // For the Glassmorphism
}
```

**1.3 Background Assets:**
*   Implement the **DNA Pattern** (SVG) as a reusable background component.
*   Implement the **Floating Blobs** (from `code_1.html`) using absolute positioning and CSS animations (`animate-pulse` or Framer Motion for smoother movement).

---

## 2. Component Architecture (The "Lively" Experience)

*Agent Instruction: Break the UI into these specific components. Do not build one giant page.*

### A. The "Smart" Navbar
*   **Behavior:** Transparent at the top, becomes White/Blur (Glass) when scrolled down.
*   **Animation:** Smooth transition of background opacity.

### B. The Hero Section (The "Hook")
*   **Reference:** `code_3.html`.
*   **Layout:** Split screen. Left side: Typography. Right side: **The Booking Widget**.
*   **Animation:**
    *   Text: Staggered fade-in (Title -> Subtitle -> Badges).
    *   Image/Blobs: Parallax effect (move slightly as user moves mouse).

### C. The "Glass" Booking Widget (The Conversion Engine)
*   **Reference:** The form inside `code_1.html`.
*   **Visuals:** Backdrop blur (`backdrop-blur-md`), thin white border, subtle shadow.
*   **UX - The "2-Form" Strategy (as requested):**
    *   **State 1 (The Hook):** Simple inputs (Name, Phone, Symptom). Button: "Check Availability".
    *   **State 2 (The Commitment):** Shows "3 Slots Available nearby". Button: "Book & Pay".
    *   **State 3 (Detailed):** *Only appears after payment in Phase 3.*
    *   **Persistence:** Use `zustand` with `persist` middleware. If the user reloads, their Name/Phone is still typed in.

### D. The Sticky Mobile Bar (The "Screen 1" Requirement)
*   **Visibility:** `hidden lg:hidden` (Mobile only).
*   **Position:** `fixed bottom-0 z-50`.
*   **Content:**
    *   Left: "Consultation: ₹499" (Price Anchor).
    *   Right: "Book Now" (Primary Action).
*   **Interaction:** Clicking "Book Now" smooth-scrolls back up to the Hero Booking Widget.

### E. The "Journey" Section
*   **Reference:** `code_2.html` (The Timeline/Steps).
*   **Animation:** As the user scrolls down, the line connects the dots (`ScrollTrigger`). The cards fade in one by one.

---

## 3. The "Lively" Interactions (Framer Motion)

*Agent Instruction: Use `framer-motion` for all interactions. Avoid static CSS hover states where possible.*

1.  **Scroll Reveal:** All sections (Stats, Testimonials, Doctors) should not just "exist." They should slide up and fade in as they enter the viewport.
    ```jsx
    <motion.div initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }}>
    ```
2.  **Button Micro-interactions:**
    *   Hover: Scale up slightly (1.05).
    *   Tap: Scale down (0.95).
    *   Glow effect on the "Book Now" primary button.
3.  **Page Transitions:** Smooth fade-in when navigating between pages (if you add separate pages for "About" or "Contact").

---

## 4. The Data Persistence Strategy (Frontend Side)

Since we are doing the "Two Form" approach and want to be safe against refreshes:

**File:** `src/store/bookingStore.ts`
```typescript
import { create } from 'zustand'
import { persist } from 'zustand/middleware'

type BookingState = {
  // Step 1 Details
  name: string
  phone: string
  symptom: string
  // Step 2 Details (Post-Payment)
  history: string
  
  setDetails: (details: Partial<BookingState>) => void
}

export const useBookingStore = create<BookingState>()(
  persist(
    (set) => ({
      name: '',
      phone: '',
      symptom: '',
      history: '',
      setDetails: (details) => set((state) => ({ ...state, ...details })),
    }),
    { name: 'sano-booking-storage' } // This saves to localStorage automatically
  )
)
```
*Why:* If the user fills the form, loses internet, and comes back 10 minutes later, their data is still there. This is a premium UX feature.

---

## 5. Development Checklist for Agent

1.  **Setup:**
    *   [ ] `npx create-next-app@latest sano-care --typescript --tailwind --eslint`
    *   [ ] Install `framer-motion`, `lucide-react`, `zustand`, `clsx`, `tailwind-merge`.
2.  **Assets:**
    *   [ ] Create `components/ui/DNABackground.tsx` (SVG pattern).
    *   [ ] Create `components/ui/GlassCard.tsx` (Reusable blur container).
3.  **Hero Implementation:**
    *   [ ] Build the Split Layout.
    *   [ ] Implement `BookingForm` with the Zustand store.
4.  **Mobile Optimization:**
    *   [ ] Implement the `StickyBottomBar`.
    *   [ ] Ensure the Navbar collapses into a Hamburger menu on mobile.
5.  **Polish:**
    *   [ ] Add `viewport` meta tag for proper mobile scaling.
    *   [ ] Verify the "Blue" color matches the brand exactly (`#2b8cee`).

This plan ensures you deliver a **Visually Stunning** Phase 1 that looks like a high-budget app, solving the client's immediate need for a "Website that converts," while quietly handling the state management needed for the complex logic in Phase 2.