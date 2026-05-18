# API Endpoint Reference & Testing Guide

**Backend:** FastAPI at `http://localhost:8000` (development)  
**Docs:** http://localhost:8000/docs (Swagger UI)  

---

## Authentication Endpoints

### POST /v1/auth/signup

**Create new user account**

```bash
curl -X POST http://localhost:8000/v1/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "medic@example.com",
    "password": "SecurePassword123!",
    "full_name": "Dr. Ramesh",
    "phone": "+919876543210",
    "role": "medic"
  }'
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "token": "eyJhbGci...",
    "refreshToken": "refresh_token_here",
    "expiresIn": 3600,
    "tokenType": "bearer",
    "user": { "id": "uuid", "email": "medic@example.com" }
  }
}
```

**Allowed roles:** patient, doctor, medic, admin

**Error (400):**
```json
{
  "detail": "Invalid role or email already exists"
}
```

---

### POST /v1/auth/login

**Login with existing credentials**

```bash
curl -X POST http://localhost:8000/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "medic@example.com",
    "password": "SecurePassword123!",
    "role": "medic"
  }'
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "token": "eyJhbGci...",
    "refreshToken": "...",
    "expiresIn": 3600,
    "tokenType": "bearer"
  }
}
```

**Error (401):**
```json
{
  "detail": "Invalid credentials or auth provider rejected request"
}
```

---

### POST /v1/auth/logout

**Logout current user**

```bash
curl -X POST http://localhost:8000/v1/auth/logout \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": null
}
```

---

### POST /v1/auth/refresh

**Refresh JWT token**

```bash
curl -X POST http://localhost:8000/v1/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{
    "refreshToken": "your_refresh_token_here"
  }'
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "token": "new_jwt_token",
    "refreshToken": "new_refresh_token",
    "expiresIn": 3600,
    "tokenType": "bearer"
  }
}
```

---

### GET /v1/auth/me

**Get current authenticated user info**

```bash
curl -X GET http://localhost:8000/v1/auth/me \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "userId": "uuid-here",
    "role": "medic",
    "email": "medic@example.com",
    "claims": { "aud": "authenticated", "email": "..." }
  }
}
```

---

## Video Endpoints

### GET /v1/video/token

**Get LiveKit token for video consultation**

Required Roles: doctor, medic

```bash
curl -X GET "http://localhost:8000/v1/video/token?consultation_id=consult-123" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Parameters:**
- `consultation_id` (query): UUID of consultation (required)

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "consultationId": "consult-123",
    "roomId": "sanocare-consult-123",
    "token": "eyJhbGci...",
    "role": "medic",
    "livekitUrl": "ws://localhost:7880"
  }
}
```

**Error (403):**
```json
{
  "detail": "Only doctor or medic can request video token"
}
```

---

### POST /v1/video/doctor-initiate

**Doctor initiates video session**

```bash
curl -X POST http://localhost:8000/v1/video/doctor-initiate \
  -H "Content-Type: application/json" \
  -d '{
    "consultation_id": "consult-123",
    "doctor_id": "doctor-uuid-here"
  }'
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "roomId": "sanocare-consult-123",
    "doctorToken": "eyJhbGci...",
    "livekitUrl": "ws://localhost:7880"
  }
}
```

---

### POST /v1/video/medic-join

**Medic joins video session**

```bash
curl -X POST http://localhost:8000/v1/video/medic-join \
  -H "Content-Type: application/json" \
  -d '{
    "consultation_id": "consult-123",
    "medic_id": "medic-uuid-here"
  }'
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "roomId": "sanocare-consult-123",
    "medicToken": "eyJhbGci...",
    "livekitUrl": "ws://localhost:7880"
  }
}
```

---

## Payments Endpoints

### POST /v1/payments/calculate-bill

**Calculate consultation bill based on duration and distance**

Required: Authentication

```bash
curl -X POST http://localhost:8000/v1/payments/calculate-bill \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "arrived_at": "2026-03-25T10:30:00Z",
    "closed_at": "2026-03-25T10:36:00Z",
    "distance_km": 2.5
  }'
```

**Parameters:**
- `arrived_at` (string): ISO 8601 datetime when medic arrived (required)
- `closed_at` (string): ISO 8601 datetime when consultation closed (required)
- `distance_km` (number): Distance in kilometers (optional, default: 0)

**Billing Model:**
- Base Rate: ₹499 (first 5 minutes)
- Overtime: ₹100 per 5-minute interval (after first 5 minutes)
- Distance: ₹10 per km

**Example Response (6 min, 2.5 km):**
```json
{
  "success": true,
  "data": {
    "base_rate": 499,
    "time_duration_minutes": 6.0,
    "overtime_intervals": 1,
    "overtime_charge": 100,
    "distance_km": 2.5,
    "distance_charge": 25,
    "subtotal": 624,
    "tax": 0,
    "total": 624,
    "currency": "INR"
  }
}
```

**Error (400):**
```json
{
  "detail": "Both arrived_at and closed_at are required"
}
```

---

### POST /v1/payments/mock-success

**Mock payment success (for testing)**

```bash
curl -X POST http://localhost:8000/v1/payments/mock-success \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "consultation_id": "consult-123",
    "outcome": "paid"
  }'
```

**Parameters:**
- `consultation_id` (string): UUID of consultation (required)
- `outcome` (string): Either "paid" or "searching" (required)

**Response:**
```json
{
  "success": true,
  "data": {
    "consultationId": "consult-123",
    "outcome": "paid"
  }
}
```

---

## WebSocket Endpoints

### WS /v1/ws/location

**Real-time GPS tracking relay**

Connection requires JWT token:

```bash
# Connect to WebSocket
wscat -c "ws://localhost:8000/v1/ws/location?token=YOUR_JWT_TOKEN"

# Or with Authorization header (check backend support)
# -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Messages (from medic device):**

Subscribe to medic location updates:
```json
{
  "type": "subscribe",
  "medicId": "medic-uuid-here"
}
```

Send GPS update:
```json
{
  "type": "gps_update",
  "lat": 28.7041,
  "lng": 77.1025,
  "consultationId": "consult-123",
  "accuracy": 10,
  "timestamp": "2026-03-25T10:30:45Z"
}
```

**Messages (received from server):**

When medic location updates:
```json
{
  "type": "medic_location_updated",
  "consultationId": "consult-123",
  "medicId": "medic-uuid-here",
  "lat": 28.7041,
  "lng": 77.1025,
  "accuracy": 10,
  "timestamp": "2026-03-25T10:30:45Z"
}
```

---

## System Endpoints

### GET /health

**Health check endpoint (no auth required)**

```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "ok"
}
```

---

### GET /docs

**Swagger UI (interactive API docs)**

```bash
open http://localhost:8000/docs
```

---

## Testing Workflow

### 1. Create Test User

```bash
# Signup as medic
TOKEN=$(curl -s -X POST http://localhost:8000/v1/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "TestPass123!",
    "full_name": "Test Medic",
    "phone": "9876543210",
    "role": "medic"
  }' | jq -r '.data.token')

echo "Token: $TOKEN"
```

### 2. Get Video Token

```bash
curl -X GET "http://localhost:8000/v1/video/token?consultation_id=test-123" \
  -H "Authorization: Bearer $TOKEN"
```

### 3. Calculate Bill

```bash
curl -X POST http://localhost:8000/v1/payments/calculate-bill \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "arrived_at": "2026-03-25T10:30:00Z",
    "closed_at": "2026-03-25T10:40:30Z",
    "distance_km": 3.5
  }'
```

### 4. Mock Payment

```bash
curl -X POST http://localhost:8000/v1/payments/mock-success \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "consultation_id": "test-123",
    "outcome": "paid"
  }'
```

### 5. Connect WebSocket

```bash
wscat -c "ws://localhost:8000/v1/ws/location?token=$TOKEN"

# Send GPS update
{ "type": "gps_update", "lat": 28.7041, "lng": 77.1025, "consultationId": "test-123" }
```

---

## Error Handling

All endpoints follow standard HTTP status codes:

| Code | Meaning | Example |
|------|---------|---------|
| 200 | Success | All OK responses |
| 400 | Bad Request | Invalid parameters, validation failed |
| 401 | Unauthorized | Missing or invalid JWT token |
| 403 | Forbidden | User role not allowed for this action |
| 404 | Not Found | Resource doesn't exist |
| 500 | Server Error | Internal server error |

**Error Response Format:**
```json
{
  "detail": "Human-readable error message"
}
```

---

## Rate Limiting

**Per user:** 1000 requests/minute  
**GPS stream:** Unlimited (client-side interval throttling)  
**WebSocket:** 1 connection per user per device  

---

## Environment Variables

```bash
# API Base URL (for frontend)
NEXT_PUBLIC_API_URL=http://localhost:8000

# WebSocket URL (for frontend)
NEXT_PUBLIC_WS_URL=ws://localhost:8000/v1/ws

# For production:
# NEXT_PUBLIC_API_URL=https://api.sanocare.in
# NEXT_PUBLIC_WS_URL=wss://api.sanocare.in/v1/ws
```

---

**Last Updated:** March 25, 2026  
**API Version:** 1.0.0
