This is the final blueprint for **Phase 3: The Sano Command Center**. 

### Phase 2 Guide (The Command Center)

#### 1. Identity & Access Control
*   **The Master Admin:** Identify one email (e.g., `shivank@sanocare.in`) as the "Super User."
*   **The Auth Gate:** Every `/ops/*` route must check for a valid Supabase session. If not found, redirect to `/ops/login`.
*   **The "Add Admin" Feature:** Visible **only** to the Master Admin. It allows the creation of new staff accounts directly within the dashboard using `supabase.auth.admin.createUser`.

#### 2. Tab 1: Live Pulse Monitor (The Heart)
*   **Real-time Stream:** Use Supabase Realtime (`.on('postgres_changes')`) so new bookings "pop" at the top of the table without a page refresh.
*   **The Table Columns:**
    *   **Alert:** A pulse icon for "Pending" requests.
    *   **Patient Info:** Name + Phone + Service Type.
    *   **Location:** The "Address" text + a "📍 View Map" button (which opens the Google Maps deep link).
    *   **Status:** Labels (Pending, Dispatched, Completed).
    *   **Action:** The **"Dispatch"** button.

#### 3. Tab 2: Field Force (Staff Directory)
*   **Management:** A simple interface to Register, Edit, or Remove paramedics.
*   **Status Toggle:** Ability to mark a paramedic as "Inactive" if they are unavailable, so they don't appear in the dispatch list.

#### 4. The "Intelligent Dispatch" Modal
When the Admin clicks "Dispatch" on a booking, a modal appears:
1.  **Summary:** Briefly shows the Patient's ailment and location.
2.  **Paramedic Selector:** A dropdown fetching all `is_active` paramedics.
3.  **Confirm Button:** Triggers the "Dispatch Handshake."

#### 5. The "WhatsApp Dispatch" Logic
This is the bridge between the digital dashboard and the physical world.

**The Message Template:**
```text
🚨 *SANO CARE DISPATCH*
--------------------------
👤 *Patient:* [Name]
📞 *Contact:* [Phone]
🏥 *Service:* [Service Type]
🏠 *Address:* [Manual Text Address]

📍 *GPS NAVIGATION:* 
https://www.google.com/maps/search/?api=1&query=[Lat],[Lng]

✅ *Please reply 'ACK' to confirm arrival.*
```

**The Functionality:**
*   Once "Confirm" is clicked in the modal, the system builds the URL: `https://wa.me/[Paramedic_Phone]?text=[Template]`.
*   It opens in a new tab.
*   The database is updated: `status = 'DISPATCHED'`, `assigned_paramedic_id = [ID]`.

#### 6. Persistence & Safety
*   **Admin Session:** Keep the admin logged in for 24 hours to avoid friction.
*   **Refetch Logic:** If the browser tab is hidden and then reopened, the dashboard should auto-refresh to ensure no bookings were missed while the screen was off.

---

### Part 3: Instructions to Follow Before Building

1.  **Manual User Creation:** Before writing the login code, go to your Supabase Auth dashboard and **manually create one user** (yourself). You cannot "Sign Up" through the UI yet.
2.  **Service Account Warning:** The "Add Admin" feature (creating users for others) requires the **Service Role Key**. This key is powerful. **Never** use it in a `page.tsx` (Client Component). Only use it in a `route.ts` (Server API) to keep it safe.
3.  **WhatsApp Formatting:** Ensure the WhatsApp link uses `encodeURIComponent()` for the text, otherwise, the spaces and the Google Maps URL will break the link.
4.  **Audio Alert:** (Recommended) Add a simple `.play()` audio trigger when a new row is added via Realtime. This ensures the admin hears a "ping" if they are looking at another tab.

**Phase 3 is the bridge to the future.** Once this is done, the business is "live." You can now hand this plan to your Agent to begin the build.