-- ENABLE EXTENSIONS
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- CREATE ENUMS FOR STATE MACHINE
CREATE TYPE user_role AS ENUM ('patient', 'medic', 'doctor', 'admin');
CREATE TYPE consult_status AS ENUM ('pending', 'assigned', 'in_transit', 'arrived', 'vitals_captured', 'in_consultation', 'closed', 'cancelled');
CREATE TYPE risk_level AS ENUM ('stable', 'monitor', 'escalate');

-- 1. PROFILES TABLE
CREATE TABLE profiles (
  id UUID REFERENCES auth.users ON DELETE CASCADE PRIMARY KEY,
  full_name TEXT NOT NULL,
  phone TEXT UNIQUE NOT NULL,
  role user_role DEFAULT 'patient',
  live_location geography(POINT, 4326),
  is_online BOOLEAN DEFAULT false,
  created_at TIMESTAMPTZ DEFAULT now()
);

-- 2. CONSULTATIONS TABLE
CREATE TABLE consultations (
  id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
  patient_id UUID REFERENCES profiles(id) NOT NULL,
  medic_id UUID REFERENCES profiles(id),
  doctor_id UUID REFERENCES profiles(id),
  status consult_status DEFAULT 'pending',
  patient_location geography(POINT, 4326),
  address_line TEXT,
  cost_total DECIMAL(10,2) DEFAULT 0,
  created_at TIMESTAMPTZ DEFAULT now(),
  closed_at TIMESTAMPTZ
);

-- 3. VITALS TABLE (Append-only)
CREATE TABLE vitals (
  id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
  consultation_id UUID REFERENCES consultations(id) ON DELETE CASCADE,
  systolic INT,
  diastolic INT,
  heart_rate INT,
  temperature DECIMAL(5,2),
  spo2 INT,
  captured_at TIMESTAMPTZ DEFAULT now()
);

-- 4. REAL-TIME ENABLEMENT
ALTER publication supabase_realtime ADD TABLE consultations;
ALTER publication supabase_realtime ADD TABLE vitals;

-- 5. RLS POLICIES (Simplified for Sprint)
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Public profiles are viewable by everyone" ON profiles FOR SELECT USING (true);
CREATE POLICY "Users can update own profile" ON profiles FOR UPDATE USING (auth.uid() = id);

ALTER TABLE consultations ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Patients see own bookings" ON consultations FOR SELECT USING (auth.uid() = patient_id);
CREATE POLICY "Medics see assigned" ON consultations FOR SELECT USING (auth.uid() = medic_id);
CREATE POLICY "Admins see all" ON consultations FOR SELECT TO authenticated USING (true);


-- AUTO-SYNC AUTH.USERS TO PUBLIC.PROFILES
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS trigger AS $$
BEGIN
  INSERT INTO public.profiles (id, full_name, phone, role)
  VALUES (new.id, new.raw_user_meta_data->>'full_name', new.phone, 'patient');
  RETURN new;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

CREATE TRIGGER on_auth_user_created
  AFTER INSERT ON auth.users
  FOR EACH ROW EXECUTE PROCEDURE public.handle_new_user();