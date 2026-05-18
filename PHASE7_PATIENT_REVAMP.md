# Phase 7: Patient Portal Revamp Guide

## What Changed

The product direction has shifted from a multi-persona clinical workflow to a patient-first portal. The goal is now to make the patient experience complete, coherent, and demo-ready without carrying unnecessary doctor or medic-facing complexity inside the patient UI.

The two biggest blockers have been removed from the patient workflow:

1. Video handling will use a third-party meeting solution instead of hosting our own room infrastructure.
2. Arrival and dispatch tracking will be simplified to a generic 30-minute status timer instead of location-based Uber-style tracking.

## What We Are Keeping

The patient portal still needs to support the full lifecycle of a patient’s experience:

- Sign in and profile access
- Booking and appointment confirmation
- Viewing current consultation status
- Joining the meeting link when available
- Seeing health records and consultation history
- Viewing prescriptions, notes, and visit summaries
- Switching between family members where needed

## What We Are Removing From This Scope

These are no longer primary patient-portal concerns:

- Separate doctor and medic persona flows inside the patient UI
- Custom video room hosting or token orchestration for the portal experience
- Live GPS or driver-style location tracking
- Heavy multi-portal coordination inside the patient-facing screens

## Product Direction

The patient portal should feel like a personal health assistant, not a generic admin dashboard.

Design priorities:

- Clear, calm, premium visual hierarchy
- CMS-aligned styling with the new mockup as the visual reference
- A polished mobile-first layout that still works on desktop
- Fewer screens, but each screen should feel complete and intentional
- Strong emphasis on timeline, status, and record visibility

## Main Patient Experience

The core portal flow should become:

1. Open the home dashboard.
2. See the currently selected family member or self profile.
3. See the active consultation card, if one exists.
4. Check the appointment timer and meeting link.
5. Review timeline records and consultation history.
6. Open a record detail view for notes, vitals, and prescription output.

## Structural Direction

The portal should be organized around these concepts:

- Family context first
- Active consultation second
- Clinical timeline third
- Historical records and downloads fourth

The family-switching model is important because it lets one account represent multiple people cleanly without forcing separate login flows.

## UI Direction

The attached mockup is the visual baseline, not just inspiration. The rebuilt interface should aim for the same level of polish and realism in structure, spacing, and presentation.

Design cues to carry forward:

- Soft blue medical palette
- Manrope-style modern UI typography
- Card-based hierarchy with strong top-level status blocks
- Smooth, restrained motion
- A polished mobile app feel even when rendered in browser form

## Implementation Order

The work should proceed in this order:

1. Lock the patient-only scope and remove obsolete persona assumptions.
2. Define the data model required for family members and patient history.
3. Build the patient home dashboard and family switcher.
4. Build the consultation timeline and record detail views.
5. Wire the meeting link and appointment status display.
6. Refine the UI to match the mockup closely.
7. Only after the patient flow is stable, revisit any backend gaps needed to support it.

## Success Criteria

The revamp is successful when:

- A patient can complete the core journey without needing doctor or medic portal context.
- The portal feels visually close to the provided mockup.
- Active and historical consultations are easy to understand at a glance.
- Meeting access is simple and externalized.
- The portal remains focused, maintainable, and believable as a real patient product.

## Working Rule

If a feature does not improve the patient experience directly, it should not be part of the first-pass patient portal rebuild.
