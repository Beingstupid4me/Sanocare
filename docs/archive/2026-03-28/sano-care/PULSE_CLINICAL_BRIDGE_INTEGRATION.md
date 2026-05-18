/**
 * PULSE_CLINICAL_BRIDGE_INTEGRATION.md
 *
 * Complete Integration Guide for Real-Time GPS Map (Pulse)
 * and Video Consultation (Clinical Bridge) Features
 *
 * Last Updated: Phase 2 - Final Implementation
 * Status: ✅ COMPLETE - All components created and documented
 */

# Pulse & Clinical Bridge Integration Guide

## Overview

This guide explains how to integrate two Grade-A USP features into the Sanocare Pulse platform:

1. **Pulse (Real-Time GPS Map)** - Uber-style medic tracking for patients
2. **Clinical Bridge (Video Consultation)** - LiveKit-based video call system

## Component Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Consultation Lifecycle                 │
└─────────────────────────────────────────────────────────┘

1. BOOKED
   ├─ Status: 'booked'
   └─ Visibility: Payment popup, Confirmation message

2. ASSIGNED
   ├─ Status: 'assigned' 
   ├─ Medic: MedicMapBeacon active (sends GPS via WebSocket)
   ├─ Patient: LivePulseMap active (shows medic location)
   └─ Components: GPS tracking begins

3. IN_TRANSIT
   ├─ Status: 'in_transit'
   ├─ Medic: MedicMapBeacon still active (sends GPS)
   ├─ Patient: LivePulseMap still active (distance + ETA)
   └─ Video: Not yet available

4. ARRIVED
   ├─ Status: 'arrived'
   ├─ Medic: Can start vitals capture
   ├─ Video: Ready to connect
   └─ Components: Video enabled

5. VITALS_CAPTURED
   ├─ Status: 'vitals_captured'
   ├─ Doctor: Can join video call
   ├─ Video: Video call available
   └─ Components: Patient + Medic + Doctor in LiveKit room

6. CLOSED
   ├─ Status: 'closed'
   └─ Components: All hidden, show invoice
```

## Component Usage

### 1. MedicMapBeacon (Field Node Side)

**Purpose:** Tracks medic's GPS location and sends to backend

**When to Show:** Status = 'assigned' OR 'in_transit'

**Usage:**

```typescript
import { MedicMapBeacon } from '@/components/shared';

function FieldNodeScreen({ consultationId, status }) {
  return (
    <div>
      {/* GPS beacon - invisible, just tracks location */}
      {(status === 'assigned' || status === 'in_transit') && (
        <MedicMapBeacon
          consultationId={consultationId}
          isActive={status === 'assigned' || status === 'in_transit'}
        />
      )}

      {/* Show vitals capture UI after arrived */}
      {status === 'arrived' && (
        <VitalsCaptureForm consultationId={consultationId} />
      )}

      {/* Show video call when vitals captured */}
      {status === 'vitals_captured' && (
        <ClinicalVideoContainer
          consultationId={consultationId}
          userRole="medic"
          isActive={true}
          onCallEnd={() => markConsultationClosed(consultationId)}
        />
      )}
    </div>
  );
}
```

**Key Points:**

- Invisible component (renders nothing, just watches GPS)
- Sends WebSocket messages every 10 seconds
- Only active when `isActive=true`
- Auto-stops when component unmounts
- Requires HTTPS for production (Geolocation API)

**Data Sent:**

```json
{
  "type": "gps_update",
  "lat": 19.0760,
  "lng": 72.8777,
  "accuracy": 15,
  "consultationId": "uuid-here",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

---

### 2. LivePulseMap (Patient Side)

**Purpose:** Shows real-time medic location on map with distance & ETA

**When to Show:** Status = 'assigned' OR 'in_transit'

**Usage:**

```typescript
import { LivePulseMap } from '@/components/shared';

function PatientScreen({ consultationId, status, patientLocation }) {
  return (
    <div className="space-y-4">
      {/* Show map while medic is en route */}
      {(status === 'assigned' || status === 'in_transit') && (
        <LivePulseMap
          consultationId={consultationId}
          patientLatitude={patientLocation.lat}
          patientLongitude={patientLocation.lng}
          isActive={true}
        />
      )}

      {/* Show consultation details */}
      <ConsultationDetails
        consultationId={consultationId}
        status={status}
      />

      {/* Show video when vitals captured */}
      {status === 'vitals_captured' && (
        <ClinicalVideoContainer
          consultationId={consultationId}
          userRole="patient" // Patient can view/listen only
          isActive={true}
          onCallEnd={() => goBackToHome()}
        />
      )}
    </div>
  );
}
```

**Key Points:**

- Leaflet map with OpenStreetMap tiles
- Shows:
  - Red pin = Patient's location
  - Ambulance icon = Medic's location
  - Distance (km) calculated via Haversine formula
  - ETA assuming 50 km/h average speed
- Auto-updates when medic location changes (WebSocket)
- Info panel shows status and timing

**Features:**

```typescript
// Within LivePulseMap:
- Distance Calculation: Haversine formula (precise)
- ETA Calculation: distance / 50 km/h (avg medic speed)
- Smooth Animation: CSS-based gliding to new position
- Custom Icons: Emoji ambulance with shadow effect
- Responsive: Adapts to phone/tablet screens
```

---

### 3. ClinicalVideoContainer (Doctor + Medic)

**Purpose:** LiveKit video conference room for doctor-medic-patient interaction

**When to Show:** Status = 'vitals_captured'

**Status Requirements:**

- Medic view: Only shown when `status = 'vitals_captured'` or `'in_consultation'`
- Doctor view: Only joins when medic sends photo/vitals
- Patient can listen during video (future)

**Usage - Medic View:**

```typescript
import { ClinicalVideoContainer } from '@/components/shared';

function FieldNodeScreen({ consultationId, status }) {
  return (
    <div className="space-y-4">
      {/* After vitals captured, show video */}
      {status === 'vitals_captured' && (
        <ClinicalVideoContainer
          consultationId={consultationId}
          userRole="medic"
          isActive={true}
          onCallEnd={async () => {
            // Mark consultation as closed
            await supabase
              .from('consultations')
              .update({ status: 'closed' })
              .eq('id', consultationId);
            goBackToDashboard();
          }}
        />
      )}
    </div>
  );
}
```

**Usage - Doctor View:**

```typescript
function DoctorScreen({ consultationId, status }) {
  return (
    <div>
      {/* Doctor joins video when vitals are captured */}
      {status === 'vitals_captured' && (
        <ClinicalVideoContainer
          consultationId={consultationId}
          userRole="doctor"
          isActive={true}
          onCallEnd={() => markComplete(consultationId)}
        />
      )}
    </div>
  );
}
```

**Key Points:**

- **Room Name:** `sanocare-{consultationId}` (hardcoded in backend)
- **Token Endpoint:** `POST /api/v1/video/token`
- **Participants:** Medic + Doctor (+ Optional: Patient audio only)
- **Duration:** Automatic cleanup on disconnect
- **Status:** Connected indicator shows participant count

**Video Controls (MediaControls):**

```typescript
// All buttons available depending on role:
- Camera Toggle (blue=on, red=off)
- Microphone Toggle (blue=on, red=off)
- Camera Facing (Front/Back) - Medic only
- Screen Share - Doctor only (future)
- End Call (pulsing red)
- Status Indicator (Connected/Disconnected)
```

---

## State Machine Reference

### Patient Consultation Workflow

```
1. Booked (Waiting for medic assignment)
   ├─ Show: Payment confirmation
   └─ Action: Wait for matching

2. Assigned (Medic is coming)
   ├─ Show: LivePulseMap (distance + ETA)
   ├─ Show: Status "Medic en route"
   └─ Action: Wait for arrival

3. In Transit (Medic has accepted, moving)
   ├─ Show: LivePulseMap (updated every 10s)
   ├─ Show: Distance is decreasing
   └─ Action: Continue waiting

4. Arrived (Medic at location)
   ├─ Show: Notification "Medic has arrived"
   ├─ Hide: LivePulseMap
   ├─ Show: Vitals being captured
   └─ Action: Prepare for video

5. Vitals Captured (Doctor joins)
   ├─ Show: ClinicalVideoContainer
   ├─ Participants: Medic + Doctor + Patient (audio)
   └─ Action: Medical consultation

6. Closed (Consultation complete)
   ├─ Show: Invoice summary
   ├─ Show: Bill breakdown
   └─ Action: Rate and review
```

### Medic Consultation Workflow

```
1. Assigned
   ├─ Show: GPS beacon (invisible, tracks location)
   ├─ Show: Customer location on map
   └─ Action: Start navigation

2. In Transit
   ├─ Show: GPS beacon still active
   ├─ Show: Navigation to destination
   └─ Action: Keep moving

3. Arrived
   ├─ Hide: GPS beacon
   ├─ Show: Vitals form (BP, Temp, O2, etc.)
   └─ Action: Capture patient vitals

4. Vitals Captured
   ├─ Show: ClinicalVideoContainer
   ├─ Show: Send photo/vitals to doctor
   ├─ Participants: Medic + Doctor
   └─ Action: Medical consultation with doctor

5. Closed
   ├─ Hide: Video
   ├─ Show: Invoice + tip request
   └─ Action: Complete consultation
```

### Doctor Consultation Workflow

```
1. Standby (Waiting for medic vitals)
   ├─ Show: Queue of waiting consultations
   └─ Action: Review patient history

2. Vitals Received
   ├─ Show: Alert "Vitals ready"
   ├─ Show: Patient photo + vitals
   └─ Action: Prepare for video

3. Video Call
   ├─ Show: ClinicalVideoContainer
   ├─ Show: Medic video + patient vitals alongside
   ├─ Show: Medical notes editor
   └─ Action: Provide consultation

4. Closed
   ├─ Show: Case summary
   ├─ Show: Prescription editor
   └─ Action: End consultation
```

---

## Backend Integration Points

### 1. WebSocket GPS Relay

**Endpoint:** `WS /v1/ws/location?token=JWT`

**Flow:**
1. Medic runs `MedicMapBeacon` component
2. Component sends GPS every 10 seconds
3. Backend receives and stores in Redis
4. Patient's `LivePulseMap` subscribes and receives updates

**Message Format (from medic):**

```json
{
  "type": "gps_update",
  "lat": 19.0760,
  "lng": 72.8777,
  "accuracy": 15,
  "consultationId": "abc-123",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**Message Format (to patient):**

```json
{
  "type": "medic_location_updated",
  "medicId": "medic-456",
  "consultationId": "abc-123",
  "lat": 19.0765,
  "lng": 72.8785,
  "accuracy": 15,
  "timestamp": "2024-01-15T10:30:10Z"
}
```

### 2. LiveKit Token Generation

**Endpoint:** `GET /api/v1/video/token?consultation_id={id}`

**Request:**

```bash
curl -H "Authorization: Bearer {JWT}" \
  http://localhost:8000/api/v1/video/token?consultation_id=abc-123
```

**Response:**

```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "livekitUrl": "ws://localhost:7880"
}
```

**Token Claims:**

```json
{
  "identity": "user-123",
  "name": "Dr. Sharma",
  "video": {
    "canPublish": true,
    "canPublishData": true,
    "canSubscribe": true
  },
  "room": "sanocare-abc-123",
  "roomJoin": true
}
```

---

## Database Schema Reference

### consultations Table

```sql
CREATE TABLE consultations (
  id UUID PRIMARY KEY,
  patient_id UUID NOT NULL,
  medic_id UUID,
  doctor_id UUID,
  
  -- Status state machine
  status TEXT CHECK (status IN (
    'booked', 'assigned', 'in_transit', 
    'arrived', 'vitals_captured', 'closed'
  )),
  
  -- Timestamps
  booked_at TIMESTAMP,
  assigned_at TIMESTAMP,
  arrived_at TIMESTAMP,
  vitals_captured_at TIMESTAMP,
  closed_at TIMESTAMP,
  
  -- Location
  patient_latitude DECIMAL(10,8),
  patient_longitude DECIMAL(11,8),
  
  -- Billing
  base_price DECIMAL(10,2),
  distance_km DECIMAL(10,2),
  duration_minutes INTEGER,
  total_price DECIMAL(10,2),
  
  -- Vitals (captured by medic)
  vitals_json JSONB, -- {"bp": "120/80", "temp": 98.6, "o2": 98}
  
  FOREIGN KEY (patient_id) REFERENCES users(id),
  FOREIGN KEY (medic_id) REFERENCES users(id),
  FOREIGN KEY (doctor_id) REFERENCES users(id)
);
```

### Real-time Subscriptions

```typescript
// Subscribe to medic location in LivePulseMap
const channel = supabase
  .channel(`medic-location:${medicId}`)
  .on('postgres_changes', {
    event: '*',
    schema: 'public',
    table: 'medic_locations',
    filter: `medic_id=eq.${medicId}`,
  }, (payload) => {
    // Update map with new location
  })
  .subscribe();
```

---

## Environment Variables Required

### .env.local (Frontend)

```bash
# Supabase
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key

# Backend API
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000

# LiveKit (populated by backend)
NEXT_PUBLIC_LIVEKIT_URL=ws://localhost:7880
```

### .env (Backend)

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost/sanocare

# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key

# LiveKit
LIVEKIT_API_KEY=your-api-key
LIVEKIT_API_SECRET=your-api-secret
LIVEKIT_URL=ws://localhost:7880

# Redis
REDIS_URL=redis://localhost:6379

# JWT
JWT_SECRET=your-secret-key
```

---

## Testing Checklist

### Smoke Test 1: GPS Tracking (Medic → Patient)

```
[ ] Medic starts consultation (status='assigned')
[ ] Patient sees LivePulseMap loaded
[ ] Medic GPS beacon starts sending updates
[ ] Patient map updates every 10s with new position
[ ] Distance decreases as medic approaches
[ ] ETA updates correctly
[ ] Medic arrives, GPS beacon stops
[ ] LivePulseMap hides
```

### Smoke Test 2: Video Call (Medic + Doctor)

```
[ ] Vitals captured (status='vitals_captured')
[ ] Medic sees ClinicalVideoContainer loads
[ ] Doctor receives notification and joins
[ ] Medic can see doctor's feed
[ ] Doctor can see medic's video
[ ] Camera toggle works (blue/red)
[ ] Microphone toggle works
[ ] Audio and video sync
[ ] End call button closes properly
[ ] Consultation marked as 'closed'
```

### Smoke Test 3: Full Flow

```
[ ] Patient books consultation
[ ] Medic assigned and GPS tracking starts
[ ] Patient sees location on map
[ ] Medic arrives and captures vitals
[ ] Doctor joins video call
[ ] All three communicate (medic, doctor, patient audio)
[ ] Doctor prescribes treatment
[ ] Call ends and invoice shown
```

### Security Test

```
[ ] Unauthenticated users cannot get video tokens
[ ] Users cannot join other consultation rooms
[ ] Tokens expire after 1 hour
[ ] GPS data only sent for active consultations
[ ] Medic GPS hidden from other patients
```

---

## Troubleshooting

### GPS Not Updating

**Problem:** LivePulseMap shows medic once but doesn't update

**Solution:**
1. Check browser console for WebSocket errors
2. Verify JWT token is valid in backend logs
3. Check Redis is running: `redis-cli ping`
4. Verify MedicMapBeacon sending: Check browser Network tab for WS frames
5. Restart backend: `docker compose restart`

### Video Won't Connect

**Problem:** ClinicalVideoContainer shows "Initializing..." indefinitely

**Solution:**
1. Check backend is running: `curl localhost:8000/health`
2. Verify LiveKit server is running: `docker compose logs livekit`
3. Check JWT token: `curl -H "Auth: Bearer {token}" localhost:8000/api/v1/video/token`
4. Check browser console for CORS errors
5. Verify HTTPS in production (Geolocation + RTC requires it)

### Camera Permission Denied

**Problem:** Camera/mic toggles don't work

**Solution:**
1. Check browser permissions: Settings > Privacy > Camera/Mic
2. Ensure HTTPS in production
3. For local testing: Use ngrok for HTTPS tunnel
4. Check browser console for permission error
5. Prompt user to allow permissions first

### Map Tiles Not Loading

**Problem:** Map shows gray instead of streets

**Solution:**
1. Check internet connection (map tiles from OSM)
2. Try different tile provider (MapBox, Stamen)
3. Check browser DevTools Network tab
4. Clear browser cache
5. View console for Leaflet errors

---

## Performance Optimization

### GPS Updates

```typescript
// Current: 10-second throttle
const throttleMs = 10000;

// For production with 100+ medics:
// Consider: 15s throttle + batch updates
const throttleMs = 15000;

// Monitor: Memory usage in Redis
// Max: ~100KB per medic location history
```

### Live Map

```typescript
// Current: Haversine formula recalculated every update
// Optimization: Pre-calculate distance grid

// Max markers: 10 medics per patient map
// Performance: Sub-100ms update time

// Monitor: Browser memory for large consultations
```

### Video

```typescript
// LiveKit defaults: Good for small rooms (3-5 participants)
// Max participants: 10 (larger requires SFU tuning)
// Bandwidth: 1-2 Mbps per participant

// Monitor: CPU/GPU usage during video calls
// Alert: If CPU > 80%, suggest resolution reduction
```

---

## Roadmap for Future Phases

### Phase 3: Enhanced Features

- [ ] Screen share (Doctor educational mode)
- [ ] Recording consultation for later review
- [ ] Real-time vitals graph during video
- [ ] Prescription editor in video UI
- [ ] Patient audio-only fallback (for bandwidth)

### Phase 4: Scale & Reliability

- [ ] Geographic load balancing for LiveKit
- [ ] Increased medic tracking (batched updates)
- [ ] Metrics dashboard (uptime, latency, etc.)
- [ ] Automated failover for video
- [ ] Analytics for consultation patterns

---

## Conclusion

All components are now integrated and ready for testing. The system follows a clear state machine with appropriate visibility of each component based on consultation status.

**Key Success Metrics:**
- GPS updates arrive within 2 seconds of medic moving
- Video connects within 5 seconds of button click
- No duplicate GPS entries in database
- Video supports 3+ simultaneous consultations

**Deployment Checklist:**
- [ ] HTTPS enabled for production
- [ ] LiveKit server accessible
- [ ] Redis cache configured
- [ ] Supabase realtime enabled
- [ ] Backend health check passing
- [ ] All environment variables set
