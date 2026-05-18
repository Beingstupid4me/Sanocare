-- WARNING: This schema is for context only and is not meant to be run.
-- Table order and constraints may not be valid for execution.

CREATE TABLE public.bookings (
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  created_at timestamp with time zone DEFAULT now(),
  patient_name text NOT NULL,
  phone text NOT NULL,
  service_category text NOT NULL,
  specific_ailment text,
  manual_address text NOT NULL,
  gps_location jsonb,
  status text DEFAULT 'PENDING'::text,
  amount numeric DEFAULT 0,
  assigned_paramedic text,
  assigned_paramedic_id uuid,
  dispatched_at timestamp with time zone,
  CONSTRAINT bookings_pkey PRIMARY KEY (id),
  CONSTRAINT bookings_assigned_paramedic_id_fkey FOREIGN KEY (assigned_paramedic_id) REFERENCES public.paramedics(id)
);
CREATE TABLE public.consultations (
  id uuid NOT NULL DEFAULT uuid_generate_v4(),
  patient_id uuid NOT NULL,
  medic_id uuid,
  doctor_id uuid,
  status USER-DEFINED DEFAULT 'pending'::consult_status,
  patient_location USER-DEFINED,
  address_line text,
  cost_total numeric DEFAULT 0,
  created_at timestamp with time zone DEFAULT now(),
  closed_at timestamp with time zone,
  CONSTRAINT consultations_pkey PRIMARY KEY (id),
  CONSTRAINT consultations_patient_id_fkey FOREIGN KEY (patient_id) REFERENCES public.profiles(id),
  CONSTRAINT consultations_medic_id_fkey FOREIGN KEY (medic_id) REFERENCES public.profiles(id),
  CONSTRAINT consultations_doctor_id_fkey FOREIGN KEY (doctor_id) REFERENCES public.profiles(id)
);
CREATE TABLE public.paramedics (
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  created_at timestamp with time zone DEFAULT now(),
  name text NOT NULL,
  phone text NOT NULL UNIQUE,
  specialty text DEFAULT 'General'::text,
  is_active boolean DEFAULT true,
  CONSTRAINT paramedics_pkey PRIMARY KEY (id)
);
CREATE TABLE public.profiles (
  id uuid NOT NULL,
  full_name text NOT NULL,
  phone text NOT NULL UNIQUE,
  role USER-DEFINED DEFAULT 'patient'::user_role,
  live_location USER-DEFINED,
  is_online boolean DEFAULT false,
  created_at timestamp with time zone DEFAULT now(),
  CONSTRAINT profiles_pkey PRIMARY KEY (id),
  CONSTRAINT profiles_id_fkey FOREIGN KEY (id) REFERENCES auth.users(id)
);
CREATE TABLE public.spatial_ref_sys (
  srid integer NOT NULL CHECK (srid > 0 AND srid <= 998999),
  auth_name character varying,
  auth_srid integer,
  srtext character varying,
  proj4text character varying,
  CONSTRAINT spatial_ref_sys_pkey PRIMARY KEY (srid)
);
CREATE TABLE public.vitals (
  id uuid NOT NULL DEFAULT uuid_generate_v4(),
  consultation_id uuid,
  systolic integer,
  diastolic integer,
  heart_rate integer,
  temperature numeric,
  spo2 integer,
  captured_at timestamp with time zone DEFAULT now(),
  CONSTRAINT vitals_pkey PRIMARY KEY (id),
  CONSTRAINT vitals_consultation_id_fkey FOREIGN KEY (consultation_id) REFERENCES public.consultations(id)
);

