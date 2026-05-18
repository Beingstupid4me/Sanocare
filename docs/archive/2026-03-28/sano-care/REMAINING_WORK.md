# Remaining Work - SanoCare Portal

## 📋 Component Wiring Checklist

### Doctor Portal ⏳
- [ ] **DoctorDashboard.tsx** - Stats, case summary, pending actions
  - Hooks: `useDoctorQueue`, Dashboard stats hook
  - Location: `src/components/doctor/`
  
- [ ] **SOAPNotes.tsx** - Vital review and medical note entry
  - Hooks: `useDoctorVitals`, `useSaveSOAPNotes`
  - Location: `src/components/doctor/`
  
- [ ] **CaseSummary.tsx** - Case completion form
  - Hooks: `useCloseCase`, Vital details hook
  - Location: `src/components/doctor/`

---

### Field Node Portal ⏳
- [ ] **FieldNodeDashboard.tsx** - Medic stats, current case, location map
  - Hooks: `useDispatchQueue`, `useGPSTracking`
  - Location: `src/components/field-node/`
  
- [ ] **VitalCapture.tsx** - Temperature, BP, SpO2, glucose input
  - Hooks: `useSubmitVitals`, Form validation hook
  - Location: `src/components/field-node/`
  
- [ ] **VideoCall.tsx** - WebRTC video with patient
  - Hooks: Custom video hook (new), `useGPSTracking`
  - Location: `src/components/field-node/`

---

### Patient Portal ⏳
- [ ] **PatientHome.tsx** - Quick actions, next appointment, health summary
  - Already has BookingModal wired
  - Hooks: `useBookingStatus`, Dashboard stats hook
  - Location: `src/components/patient/`
  
- [ ] **HealthTracking.tsx** - Real-time case location, medic info
  - Hooks: `useGPSTracking`, Case details hook
  - Location: `src/components/patient/`
  
- [ ] **HealthHistory.tsx** - Past appointments, vitals, records
  - Hooks: `useHealthRecords`, Vitals history hook
  - Location: `src/components/patient/`

---

### Admin Portal ⏳
- [ ] **AdminDashboard.tsx** - Case stats, medic workload
  - Hooks: `useAllCases`, Dashboard stats hook
  - Location: `src/components/admin/`
  
- [ ] **MedicHeatmap.tsx** - Geographic distribution of medics
  - Hooks: `useGPSTracking`, `useAvailableMedics`
  - Location: `src/components/admin/`
  
- [ ] **CaseAssignment.tsx** - Manual assignment interface
  - Hooks: `useForceAssignCase`, `useAvailableMedics`
  - Location: `src/components/admin/`
  
- [ ] **OperationsDashboard.tsx** - Performance metrics, SLAs
  - Hooks: `useAllCases`, Custom analytics hook
  - Location: `src/components/admin/`

---

## 🎨 UX Enhancements

### High Priority
- [ ] Add loading skeletons to all list components
- [ ] Implement toast notifications (hook: `useToast`)
- [ ] Add error boundaries around portal sections
- [ ] Keyboard shortcuts for common actions
- [ ] Accessibility audit (a11y)

### Medium Priority
- [ ] Implement pagination for case lists
- [ ] Add search functionality to dropdowns
- [ ] Advanced filtering (by date, location, status)
- [ ] Mobile responsive refinements
- [ ] Dark mode toggle

### Lower Priority
- [ ] Infinite scroll on activity feeds
- [ ] Export to PDF (cases, vitals, records)
- [ ] Advanced analytics charts
- [ ] History/undo functionality
- [ ] User preference settings

---

## 🧪 Testing & QA

### Unit Tests
- [ ] Test all service functions with mocked Supabase
- [ ] Test all custom hooks with `@testing-library/react`
- [ ] Test component rendering with edge cases
- [ ] Type checking with `tsc --noEmit`

### Integration Tests
- [ ] Test Supabase connection with real DB
- [ ] Test RLS policies block unauthorized access
- [ ] Test real-time subscriptions update correctly
- [ ] Test authentication flow

### E2E Tests (Playwright)
- [ ] Doctor workflow: login → view queue → open case → save notes
- [ ] Field Node workflow: accept → capture vitals → submit
- [ ] Patient workflow: book → track → view records
- [ ] Admin workflow: view cases → assign → view heatmap

### Manual Testing
- [ ] Multi-user real-time updates
- [ ] Offline mode handling
- [ ] Error recovery (network timeout)
- [ ] Performance with large datasets (100+ cases)

---

## 📱 Mobile & Responsiveness

- [ ] Test on iPhone 12/13/14
- [ ] Test on Android (Samsung Galaxy)
- [ ] Tablet layouts (iPad)
- [ ] Touch interactions (swipe, long-press)
- [ ] Mobile keyboard handling
- [ ] Mobile dark mode

---

## 🔐 Security & Performance

### Security
- [ ] Audit all RLS policies
- [ ] Test JWT token refresh
- [ ] Check for XSS vulnerabilities
- [ ] Validate all form inputs server-side
- [ ] Test rate limiting on API endpoints
- [ ] Check environment variable exposure

### Performance
- [ ] Code splitting by portal (lazy load routes)
- [ ] Image optimization
- [ ] Database query optimization
- [ ] Implement pagination (avoid loading 1000 cases)
- [ ] Caching strategy for frequently accessed data
- [ ] Real-time subscription cleanup (unsubscribe)

---

## 🚀 Features to Implement

### New Hooks Needed
- [ ] `useDashboardStats()` - Common stats across portals
- [ ] `useFormValidation()` - Global form validation
- [ ] `useToast()` - Toast notifications
- [ ] `useVideoCall()` - WebRTC setup
- [ ] `useAnalytics()` - Advanced case analytics
- [ ] `useExportPDF()` - Export functionality

### New Services Needed
- [ ] Analytics service (case trends, medic performance)
- [ ] Notification service (push, email, SMS)
- [ ] Report generation service
- [ ] SMS/WhatsApp integration
- [ ] Video call service (Agora or Twilio)

---

## 📊 Pre-Launch Checklist

### Before Going Live
- [ ] All components wired and tested
- [ ] Comprehensive error handling
- [ ] User feedback mechanism (bug report)
- [ ] Performance baseline established
- [ ] Security audit passed
- [ ] Mobile testing complete
- [ ] Documentation updated
- [ ] Team trained
- [ ] Rollback plan documented
- [ ] Monitoring set up (Sentry, LogRocket)

---

## 🎯 Priority Order (Recommended)

### Sprint 1 (This week)
1. Wire PatientHome + BookingModal (already wired!)
2. Wire DoctorQueue (already wired!)
3. Wire FieldNodeJobAlerts (already wired!)
4. Get feedback from stakeholders

### Sprint 2 (Next week)
1. Wire DoctorDashboard
2. Wire FieldNodeDashboard
3. Add loading skeletons & error boundaries
4. Start E2E tests

### Sprint 3 (Week after)
1. Wire remaining doctor components (SOAP, Case Summary)
2. Wire remaining field node components (Vitals, Video)
3. Wire admin components
4. Performance optimization

### Sprint 4+
1. Advanced features (video calls, analytics)
2. Mobile app (React Native)
3. Analytics dashboard
4. Monitoring & observability

---

## 📞 Notes for Developers

### When Wiring a New Component
1. Check [INTEGRATION_EXAMPLES.md](./INTEGRATION_EXAMPLES.md) for the hook
2. Import the hook at top: `import { useXxx } from '@/hooks/useSupabaseIntegration'`
3. Use hook in component: `const { data, loading, error } = useXxx()`
4. Handle three states: loading, error, success
5. Add error boundary around the component
6. Test with mock Supabase data first
7. Test with real database
8. Check TypeScript errors: `npm run type-check`

### Debugging Tips
- Open [http://localhost:3000/api/debug](http://localhost:3000/api/debug) for system info
- Check browser DevTools Network tab for Supabase requests
- Look at Supabase Studio for real-time activity
- Check console for hook logs: `console.log({ data, loading, error })`
- Use React DevTools to inspect hook state

---

## 📈 Estimated Timeline

- **Week 1:** Core infrastructure ✅ (DONE)
- **Week 2:** Service layer ✅ (DONE)
- **Week 3:** Hook layer ✅ (DONE)  
- **Week 4:** 3 components wired ✅ (DONE)
- **Week 5-6:** Remaining 10+ components
- **Week 7-8:** Testing, bug fixes, optimizations
- **Week 9-10:** Polish, documentation, handoff
- **Week 11+:** Feature expansion, monitoring

---

Last Updated: November 2024  
Status: Core complete, feature expansion phase
