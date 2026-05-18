-- 1. Create the bookings table
CREATE TABLE bookings (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  
  -- Patient Details
  patient_name TEXT NOT NULL,
  phone TEXT NOT NULL,
  
  -- Service Details (Matches your website content)
  service_category TEXT NOT NULL, -- e.g., 'Teleconsultation', 'Home Care'
  specific_ailment TEXT,          -- e.g., 'Piles', 'Vitals Check'
  
  -- The "Pulse" Data (Location)
  manual_address TEXT NOT NULL,   -- What user types
  gps_location JSONB,             -- { lat: number, lng: number, accuracy: number }
  
  -- Operations Data
  status TEXT DEFAULT 'PENDING',  -- 'PENDING', 'PAID', 'DISPATCHED', 'COMPLETED'
  amount NUMERIC DEFAULT 0,
  assigned_paramedic TEXT
);

-- 2. Security (Row Level Security)
ALTER TABLE bookings ENABLE ROW LEVEL SECURITY;

-- 3. Policy: Allow Public (Guest Users) to Insert
CREATE POLICY "Enable insert for everyone" 
ON bookings FOR INSERT 
TO anon 
WITH CHECK (true);

-- 4. Policy: Allow Admin to View/Edit
CREATE POLICY "Enable all for authenticated" 
ON bookings FOR ALL 
TO authenticated 
USING (true);

CREATE TABLE paramedics (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  name TEXT NOT NULL,
  phone TEXT NOT NULL UNIQUE, -- MUST include country code, e.g., +91...
  specialty TEXT DEFAULT 'General', -- Nurse, Physician, Pediatrician
  is_active BOOLEAN DEFAULT true
);

ALTER TABLE bookings 
ADD COLUMN assigned_paramedic_id UUID REFERENCES paramedics(id),
ADD COLUMN dispatched_at TIMESTAMPTZ;

-- Enable RLS on Paramedics
ALTER TABLE paramedics ENABLE ROW LEVEL SECURITY;

-- Only Logged-in Admins can see/edit paramedics
CREATE POLICY "Admins can manage paramedics" 
ON paramedics FOR ALL 
TO authenticated 
USING (true);

-- Ensure Admins can see all bookings
CREATE POLICY "Admins can view all bookings" 
ON bookings FOR SELECT 
TO authenticated 
USING (true);