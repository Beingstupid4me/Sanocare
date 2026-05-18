-- Optional refinement script
-- Goal: migrate legacy bookings data into consultations and remove duplication.
-- Review carefully before execution in production.

BEGIN;

-- 1) Ensure required columns exist in consultations for imported legacy context.
ALTER TABLE public.consultations
  ADD COLUMN IF NOT EXISTS service_type text,
  ADD COLUMN IF NOT EXISTS assigned_at timestamp with time zone,
  ADD COLUMN IF NOT EXISTS notes text;

-- 2) Migrate rows from bookings -> consultations where not already migrated.
-- Mapping notes:
-- - bookings.id -> consultations.id
-- - bookings.assigned_paramedic_id -> consultations.medic_id
-- - bookings.amount -> consultations.cost_total
-- - bookings.manual_address -> consultations.address_line
-- - bookings.dispatched_at -> consultations.assigned_at
-- - bookings.specific_ailment + service_category packed into notes

INSERT INTO public.consultations (
  id,
  patient_id,
  medic_id,
  status,
  address_line,
  cost_total,
  created_at,
  service_type,
  assigned_at,
  notes
)
SELECT
  b.id,
  p.id AS patient_id,
  b.assigned_paramedic_id AS medic_id,
  LOWER(COALESCE(b.status, 'pending')) AS status,
  b.manual_address,
  COALESCE(b.amount, 0),
  COALESCE(b.created_at, now()),
  COALESCE(b.service_category, 'homecare') AS service_type,
  b.dispatched_at,
  CONCAT('legacy_booking_migration ailment=', COALESCE(b.specific_ailment, ''), '; patient_name=', b.patient_name)
FROM public.bookings b
JOIN public.profiles p ON p.phone = b.phone
WHERE NOT EXISTS (
  SELECT 1 FROM public.consultations c WHERE c.id = b.id
);

-- 3) Optional cleanup. Uncomment only after validation.
-- DROP TABLE public.bookings;

COMMIT;
