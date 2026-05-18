# Sanocare Pulse: Local Setup & Deployment Guide

This guide covers setting up the entire Sanocare Pulse system locally for testing.

## System Requirements

- Node.js 18+
- Python 3.11+
- Docker & Docker Compose
- PostgreSQL (via Supabase)
- Redis (containerized)
- LiveKit Server (optional for full media testing)

## Architecture Overview

```
┌──────────────────┐
│  Next.js PWA     │
│  (Port 3000)     │
└────────┬─────────┘
         │
         ├──→ Supabase (Cloud) - 90% of data ops
         │
         └──→ FastAPI (Port 8000) - Auth, Video, Billing, WebSocket
              ├─→ Redis (Port 6379) - GPS cache
              └─→ LiveKit (Port 7880) - Video SFU
```

## Part 1: Backend Setup

### Step 1: Configure Environment Variables

Create `backend/.env`:

```bash
# App Config
APP_NAME=Sanocare Backend
APP_ENV=dev
APP_PORT=8000
APP_LOG_LEVEL=INFO

# Supabase (from your Supabase project)
SUPABASE_URL=https://YOUR_PROJECT_ID.supabase.co
SUPABASE_ANON_KEY=your_anon_key_here
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key_here
SUPABASE_JWT_SECRET=your_jwt_secret_here

# Redis
REDIS_URL=redis://redis:6379/0

# LiveKit (dev credentials)
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=devsecret
LIVEKIT_WS_URL=ws://localhost:7880

# Security
ALLOWED_ROLES=patient,doctor,medic,admin
```

### Step 2: Start Backend Services

```bash
cd backend

# With Docker Compose (recommended)
docker-compose up --build

# Without Docker (manual):
# 1. Start Redis: redis-server
# 2. Install deps: pip install -r requirements.txt
# 3. Run server: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Verify:**
- API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health
- Redis: http://localhost:6379

## Part 2: Frontend Setup

### Step 1: Configure Environment Variables

Create `sano-care/.env.local`:

```bash
# Supabase (same as backend)
NEXT_PUBLIC_SUPABASE_URL=https://YOUR_PROJECT_ID.supabase.co
NEXT_PUBLIC_ANON_KEY=your_anon_key_here

# Backend API
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000/v1/ws

# Optional: For production builds only
# NEXT_PUBLIC_API_URL=https://api.sanocare.in
# NEXT_PUBLIC_WS_URL=wss://api.sanocare.in/v1/ws

# LiveKit
NEXT_PUBLIC_LIVEKIT_URL=ws://localhost:7880
```

### Step 2: Install Dependencies

```bash
cd sano-care
npm install
```

### Step 3: Start Frontend

```bash
# Development server (with hot reload)
npm run dev

# Build for production (optional)
npm run build
npm start
```

**Verify:** http://localhost:3000

## Part 3: Supabase Setup

### Prerequisites

1. Create account at https://supabase.com
2. Create new project
3. Get credentials from: **Project Settings > API > Copy credentials**

### Database Tables (Auto-created via Migrations)

Run these migrations in Supabase SQL editor:

```sql
-- Create profiles table
CREATE TABLE profiles (
  id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  email TEXT NOT NULL UNIQUE,
  full_name TEXT,
  phone TEXT NOT NULL UNIQUE,
  role TEXT NOT NULL CHECK (role IN ('patient', 'doctor', 'medic', 'admin')),
  is_active BOOLEAN DEFAULT true,
  live_location GEOGRAPHY(POINT, 4326),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

-- Create consultations table
CREATE TABLE consultations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  patient_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
  medic_id UUID REFERENCES profiles(id) ON DELETE SET NULL,
  doctor_id UUID REFERENCES profiles(id) ON DELETE SET NULL,
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN (
    'pending', 'searching', 'assigned', 'in_transit', 
    'arrived', 'vitals_captured', 'in_consultation', 'closed'
  )),
  patient_location GEOGRAPHY(POINT, 4326),
  address_line TEXT,
  complaint_description TEXT,
  payment_status TEXT DEFAULT 'pending',
  created_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
  arrived_at TIMESTAMP WITH TIME ZONE,
  closed_at TIMESTAMP WITH TIME ZONE,
  distance_traveled_km NUMERIC
);

-- Create vitals table
CREATE TABLE vitals (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  consultation_id UUID NOT NULL REFERENCES consultations(id) ON DELETE CASCADE,
  medic_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
  blood_pressure_systolic INTEGER,
  blood_pressure_diastolic INTEGER,
  heart_rate INTEGER,
  spo2 NUMERIC,
  temperature NUMERIC,
  blood_sugar NUMERIC,
  notes TEXT,
  captured_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

-- Create soap_notes table
CREATE TABLE soap_notes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  consultation_id UUID NOT NULL UNIQUE REFERENCES consultations(id) ON DELETE CASCADE,
  doctor_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
  subjective TEXT,
  objective TEXT,
  assessment TEXT,
  plan TEXT,
  risk_tag TEXT CHECK (risk_tag IN ('stable', 'monitor', 'escalate')),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

-- Enable PostGIS (if not already enabled)
CREATE EXTENSION IF NOT EXISTS postgis;

-- Create indexes for performance
CREATE INDEX idx_consultations_patient_id ON consultations(patient_id);
CREATE INDEX idx_consultations_medic_id ON consultations(medic_id);
CREATE INDEX idx_consultations_doctor_id ON consultations(doctor_id);
CREATE INDEX idx_vitals_consultation_id ON vitals(consultation_id);

-- Enable Realtime for these tables
ALTER TABLE consultations REPLICA IDENTITY FULL;
ALTER TABLE vitals REPLICA IDENTITY FULL;
ALTER TABLE soap_notes REPLICA IDENTITY FULL;
```

### Enable Realtime in Supabase Dashboard

1. Go to **Realtime Management** (or Database Settings)
2. Enable realtime for: `consultations`, `vitals`, `soap_notes`, `profiles`

### Set Up RLS (Row-Level Security)

**Patients can only see their own consultations:**

```sql
CREATE POLICY "Patients see own consultations"
  ON consultations FOR SELECT
  USING (
    auth.uid() = patient_id OR 
    auth.uid() = medic_id OR 
    auth.uid() = doctor_id OR
    (SELECT role FROM profiles WHERE id = auth.uid()) = 'admin'
  );
```

## Testing the Integration

### Test 1: Authentication Flow

```bash
# Test signup
curl -X POST http://localhost:8000/v1/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "TestPass123!",
    "full_name": "Test Medic",
    "phone": "9876543210",
    "role": "medic"
  }'

# Should return: { "success": true, "data": { "token": "...", "refreshToken": "..." } }
```

### Test 2: Video Token Generation

```bash
# Get LiveKit token (requires auth)
curl -X GET "http://localhost:8000/v1/video/token?consultation_id=test-123" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# Should return: { "success": true, "data": { "token": "...", "roomId": "..." } }
```

### Test 3: Billing Calculation

```bash
curl -X POST http://localhost:8000/v1/payments/calculate-bill \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "arrived_at": "2026-03-25T10:30:00Z",
    "closed_at": "2026-03-25T10:36:00Z",
    "distance_km": 2.5
  }'

# Expected output (6 min consultation, 2.5 km distance):
# {
#   "base_rate": 499,
#   "time_duration_minutes": 6,
#   "overtime_intervals": 1,
#   "overtime_charge": 100,
#   "distance_km": 2.5,
#   "distance_charge": 25,
#   "total": 624
# }
```

### Test 4: WebSocket GPS Tracking

```bash
# Connect to WebSocket (requires token)
wscat -c "ws://localhost:8000/v1/ws/location?token=YOUR_JWT_TOKEN"

# Send GPS update
{ "type": "gps_update", "lat": 28.7041, "lng": 77.1025, "consultationId": "test-123" }

# Subscribe to medic
{ "type": "subscribe", "medicId": "medic-id-here" }
```

## Troubleshooting

### Backend Issues

| Problem | Solution |
|---------|----------|
| Port 8000 already in use | `lsof -i :8000` and kill, or change `APP_PORT` |
| Redis connection error | Ensure Redis is running (check Docker: `docker ps`) |
| Import errors | Run `pip install -r requirements.txt` |
| Supabase auth fails | Check `SUPABASE_JWT_SECRET` matches Supabase settings |

### Frontend Issues

| Problem | Solution |
|---------|----------|
| Can't connect to backend | Check `NEXT_PUBLIC_API_URL` in `.env.local` |
| WebSocket disconnects | Ensure backend is running, check firewall |
| Auth doesn't work | Check Supabase credentials in `.env.local` |

### Docker Issues

```bash
# Clean up everything and start fresh
docker-compose down -v
docker-compose up --build

# View logs
docker-compose logs -f api

# Access backend shell
docker-compose exec api /bin/bash
```

## Production Deployment

### Environment Variables

Update for production:

```bash
# Backend (.env on production server)
APP_ENV=production
SUPABASE_URL=https://YOUR_PROD_PROJECT.supabase.co
LIVEKIT_WS_URL=wss://livekit.sanocare.in

# Frontend (.env on hosting platform like Netlify/Vercel)
NEXT_PUBLIC_API_URL=https://api.sanocare.in
NEXT_PUBLIC_WS_URL=wss://api.sanocare.in/v1/ws
```

### Deployment Platforms

**Backend:** Railway, Heroku, or VPS
- Must support Python/FastAPI
- Must support WebSockets
- Need Redis add-on

**Frontend:** Netlify, Vercel, or Static Hosting
- Each build requires fresh env vars
- Supports PWA out of the box

## Monitoring & Logs

```bash
# View backend logs (local)
docker-compose logs -f api

# View specific service
docker-compose logs -f redis
docker-compose logs -f livekit

# Tail logs with timestamps
docker-compose logs -f --timestamps
```

## Performance Optimization

### Caching Strategy

- Redis: GPS locations (TTL: 1 hour)
- Browser Cache: PWA app shell (ServiceWorker)
- Supabase Cache: RLS policies (enforced server-side)

### Load Testing

```bash
# Test WebSocket connections (install: npm install -g autocannon)
autocannon http://localhost:3000 -c 100 -d 30

# Test backend API
ab -n 1000 -c 50 http://localhost:8000/health
```

## Security Checklist

- [ ] SSL/TLS configured on all domains
- [ ] CORS properly configured on FastAPI
- [ ] Rate limiting enabled
- [ ] RLS policies enforced in Supabase
- [ ] JWT secrets not exposed in frontend code
- [ ] Service role key only used in backend
- [ ] Environment variables never committed to git
- [ ] API keys rotated regularly

## Quick Reference Commands

```bash
# Start everything
docker-compose up --build && cd ../sano-care && npm run dev

# Stop everything
docker-compose down

# Reset database
docker-compose down -v
# Re-run SQL migrations in Supabase

# View API docs
open http://localhost:8000/docs

# View frontend
open http://localhost:3000
```

## Next Steps

1. ✅ Configure Supabase database
2. ✅ Start backend services (Docker Compose)
3. ✅ Configure frontend env variables
4. ✅ Start frontend (npm run dev)
5. ✅ Run integration tests
6. ✅ Deploy to staging
7. ✅ Run load tests
8. ✅ Deploy to production
