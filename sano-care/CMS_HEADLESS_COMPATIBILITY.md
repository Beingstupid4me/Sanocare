# CMS Compatibility Assessment - Headless CMS Migration

**Assessment Date:** May 2026  
**Current CMS Status:** Primitive/Basic Supabase-based implementation  
**Migration Target:** Headless CMS platforms (Prismic, Contentful, Strapi, etc.)

---

## Executive Summary

**Current State:** The SanoCare frontend has a **primitive but well-architected CMS layer** built directly on Supabase tables. The CMS is intentionally isolated from transactional logic, making it **highly compatible** with migration to professional headless CMS platforms.

**Migration Readiness:** ✅ **Ready for Headless CMS** - With ~20-30 hours of engineering work, the platform can seamlessly integrate with Prismic, Contentful, or Strapi.

**Recommendation:** **Migrate to Prismic CMS** for rapid deployment with managed hosting, or **Contentful** for maximum flexibility and enterprise features.

---

## Current CMS Implementation Analysis

### ✅ What's Working Well

#### 1. **Complete Isolation**
```
Current Architecture:
✓ CMS services in: /src/services/cms/
✓ CMS content loaded via: CmsContentServerService.ts
✓ Zero dependencies on /doctor, /patient, /admin logic
✓ Content consumed by public website only
✓ No CMS data in transactional queries
```

**Impact:** This isolation is **golden** - it means any headless CMS can slot in as a drop-in replacement.

#### 2. **Data Schema is Normalized**
```
Current Tables:
- cms_site_globals → Global metadata (1 row)
- cms_page_registry → Page definitions + SEO
- cms_sections → Modular blocks per page
- cms_collections → Reusable content lists
- cms_services_catalog → Service definitions
- cms_media_assets → Image management

This is essentially a "generic content structure" that most headless CMS platforms use.
```

#### 3. **Server Components (Next.js Best Practice)**
```typescript
// Already doing this correctly:
export async function HeroSection() {
  const cms = new CmsContentServerService();
  const snapshot = await cms.getPageSnapshot('home');
  // No useEffect, no client-side hydration waste
  // Perfect for static generation + ISR
}
```

#### 4. **ISR + Webhook Pattern Ready**
```
- API route exists: /api/cms-update
- Environment variable for webhook secret: ✓
- revalidatePath() usage: ✓
- This is literally the Prismic/Contentful pattern
```

### ⚠️ Current Limitations

#### 1. **No Rich Text Editor UI**
- Currently using Supabase Studio (spreadsheet-style)
- No visual editing experience
- Headless CMS provides this out-of-the-box

#### 2. **Manual Media Management**
- Image URLs stored in database
- No optimization/CDN handling
- Headless CMS handles this automatically

#### 3. **No Draft/Publish Workflow**
- Basic status enum exists (`draft`, `published`, etc.)
- No approval workflow or versioning
- Headless CMS has this built-in

#### 4. **No Scheduling**
- Cannot schedule content go-live
- Headless CMS handles this

#### 5. **Limited Content Modeling Flexibility**
- Custom fields require database changes
- Headless CMS allows dynamic field definitions

---

## Headless CMS Platform Comparison

### 🏆 PRISMIC CMS (RECOMMENDED)

| Feature | Rating | Notes |
|---------|--------|-------|
| **Next.js Integration** | ⭐⭐⭐⭐⭐ | Native support, community-built |
| **Learning Curve** | ⭐⭐⭐⭐⭐ | Very intuitive UI |
| **Setup Time** | ⭐⭐⭐⭐⭐ | 1-2 hours for full integration |
| **Pricing** | ⭐⭐⭐⭐ | Free tier generous, $50/mo pro |
| **Rich Text Editor** | ⭐⭐⭐⭐⭐ | Excellent WYSIWYG |
| **Media Management** | ⭐⭐⭐⭐⭐ | Auto-CDN, optimization |
| **API Performance** | ⭐⭐⭐⭐⭐ | Fast REST + GraphQL |
| **Webhook Support** | ⭐⭐⭐⭐⭐ | Perfect for ISR |
| **Team Collaboration** | ⭐⭐⭐⭐ | Good roles & permissions |

**Migration Path:**
```
Prismic (as drop-in replacement for current Supabase CMS)
├─ Define document types matching current schema
├─ Map cms_sections → Prismic Slices
├─ Map cms_collections → Prismic collections
├─ Keep current API surface (CmsContentServerService)
└─ Webhook → revalidatePath('/') on publish
```

**Estimated Effort:** 20-24 hours

---

### CONTENTFUL

| Feature | Rating | Notes |
|---------|--------|-------|
| **Next.js Integration** | ⭐⭐⭐⭐ | Excellent, official SDK |
| **Learning Curve** | ⭐⭐⭐ | Steeper than Prismic |
| **Setup Time** | ⭐⭐⭐⭐ | 2-3 hours |
| **Pricing** | ⭐⭐⭐ | $489/mo minimum (steep) |
| **Rich Text Editor** | ⭐⭐⭐⭐⭐ | Best-in-class |
| **Media Management** | ⭐⭐⭐⭐⭐ | Imgix integration |
| **API Performance** | ⭐⭐⭐⭐⭐ | Excellent |
| **Webhook Support** | ⭐⭐⭐⭐⭐ | Perfect |
| **Team Collaboration** | ⭐⭐⭐⭐⭐ | Best in class |

**Good for:** Enterprise teams, large content volumes, complex workflows  
**Estimated Effort:** 24-28 hours

---

### STRAPI (Self-Hosted)

| Feature | Rating | Notes |
|---------|--------|-------|
| **Next.js Integration** | ⭐⭐⭐⭐ | Works well |
| **Learning Curve** | ⭐⭐⭐⭐ | Moderate |
| **Setup Time** | ⭐⭐⭐ | 3-4 hours |
| **Pricing** | ⭐⭐⭐⭐⭐ | Open source (hosting cost) |
| **Rich Text Editor** | ⭐⭐⭐⭐ | Good, not as polished |
| **Media Management** | ⭐⭐⭐⭐ | Good |
| **API Performance** | ⭐⭐⭐⭐ | Solid |
| **Webhook Support** | ⭐⭐⭐⭐⭐ | Excellent |
| **Team Collaboration** | ⭐⭐⭐⭐ | Good |

**Good for:** Maximum control, cost optimization, custom workflows  
**Hosting:** $12-50/mo on Render, Railway, etc.  
**Estimated Effort:** 28-32 hours

---

## Migration Strategy: Supabase → Prismic

### Phase 1: Current State Mapping (4 hours)

**Inventory existing content:**
```bash
1. Export all rows from:
   - cms_site_globals
   - cms_page_registry
   - cms_sections
   - cms_collections
   - cms_services_catalog
   - cms_media_assets

2. Map field names to Prismic equivalents:
   - Boolean fields → Prismic "Check"
   - JSON fields → Prismic "JSON"
   - JSONB → Prismic custom types
   - Timestamps → Prismic metadata
```

### Phase 2: Prismic Setup (3 hours)

**Create document types:**
```
1. SiteGlobals
   ├─ company_name (Text)
   ├─ tagline (Text)
   ├─ phone_primary (Text)
   ├─ social_links (JSON)
   └─ logo (Image)

2. PageRegistry
   ├─ slug (UID - unique identifier)
   ├─ title (Text)
   ├─ seo_title (Text)
   ├─ seo_description (Text)
   └─ og_image (Image)

3. ContentSection
   ├─ page (Link to PageRegistry)
   ├─ section_key (Text)
   ├─ heading (Text)
   ├─ content (Rich Text)
   └─ cta_button (Link)

4. ServiceItem
   ├─ title (Text)
   ├─ slug (UID)
   ├─ description (Rich Text)
   ├─ icon (Select)
   ├─ price (Number)
   └─ features (Multiple)
```

### Phase 3: API Service Refactor (8 hours)

**Current:**
```typescript
// src/services/cms/CmsContentServerService.ts
async getPageSnapshot(slug: string) {
  const data = await supabase
    .from('cms_page_registry')
    .select('*');
  // ... transform data
}
```

**After Migration:**
```typescript
// src/services/cms/CmsContentServerService.ts
async getPageSnapshot(slug: string) {
  const data = await prismic.getByUID('page', slug);
  // Identical interface, different backend
}
```

**Key Points:**
- Keep `CmsContentServerService` interface **identical**
- Only change the internal fetch implementation
- Components remain **completely unaware** of source
- Fallback to hardcoded defaults still works

### Phase 4: Content Migration (4 hours)

```bash
1. Export Supabase data as JSON
2. Create Prismic API script to batch-create documents
3. Upload media assets to Prismic CDN
4. Validate all content appears correctly
5. Set up webhook: Prismic → Next.js /api/cms-update
```

### Phase 5: Testing & Verification (2 hours)

```typescript
✓ All pages render correctly
✓ Images load from Prismic CDN
✓ Links resolve properly
✓ Webhook triggers on publish
✓ ISR revalidation works
✓ No console errors
```

---

## Implementation: Prismic Integration Example

### Step 1: Install Prismic

```bash
npm install @prismicio/client
```

### Step 2: Environment Variables

```env
NEXT_PUBLIC_PRISMIC_REPO_NAME=sanocare-cms
PRISMIC_ACCESS_TOKEN=your_access_token
PRISMIC_WEBHOOK_SECRET=your_webhook_secret
```

### Step 3: Create Prismic Client

```typescript
// src/lib/prismic.ts
import { createClient } from '@prismicio/client';

export const prismic = createClient(
  process.env.NEXT_PUBLIC_PRISMIC_REPO_NAME,
  {
    accessToken: process.env.PRISMIC_ACCESS_TOKEN,
    fetch,
  }
);
```

### Step 4: Refactor CMS Service

```typescript
// src/services/cms/CmsContentServerService.ts (Prismic version)
import { prismic } from '@/lib/prismic';
import { FALLBACK_SNAPSHOT } from './defaults';

export class CmsContentServerService {
  async getPageSnapshot(slug: string): Promise<CmsPreloadSnapshot> {
    try {
      const page = await prismic.getByUID('page', slug);
      const sections = await prismic.getByType('section', {
        filters: prismic.filter.at('my.section.page', page.id),
      });

      return this.transformToSnapshot(page, sections);
    } catch (error) {
      console.warn(`Failed to load CMS data for ${slug}, using fallback`);
      return FALLBACK_SNAPSHOT;
    }
  }

  private transformToSnapshot(page: any, sections: any): CmsPreloadSnapshot {
    // Transform Prismic format to existing interface
    // Components never know this transformation happened
    return {
      page: {
        title: page.data.title,
        slug: page.uid,
        seo: { ... },
      },
      sections: sections.map(s => ({
        key: s.data.section_key,
        heading: s.data.heading,
        content: s.data.content,
      })),
    };
  }
}
```

### Step 5: Webhook Handler

```typescript
// src/app/api/cms-update/route.ts
import { revalidatePath, revalidateTag } from 'next/cache';
import crypto from 'crypto';

export async function POST(req: Request) {
  // Verify webhook signature
  const signature = req.headers.get('x-prismic-signature');
  const secret = process.env.PRISMIC_WEBHOOK_SECRET;
  const body = await req.text();
  
  const digest = crypto
    .createHmac('sha256', secret)
    .update(body)
    .digest('base64');

  if (signature !== digest) {
    return new Response('Unauthorized', { status: 401 });
  }

  // Revalidate affected paths
  revalidatePath('/', 'layout');
  revalidateTag('cms');

  return Response.json({ revalidated: true });
}
```

### Step 6: Usage in Components

```typescript
// No changes needed in components!
export async function HeroSection() {
  const cms = new CmsContentServerService();
  const snapshot = await cms.getPageSnapshot('home');
  
  // Prismic data, but same interface
  return (
    <section>
      <h1>{snapshot.sections.hero.heading}</h1>
      <p>{snapshot.sections.hero.subheading}</p>
    </section>
  );
}
```

---

## Data Migration Checklist

### Pre-Migration
- [ ] Export all Supabase CMS tables to JSON
- [ ] Inventory all media assets (count, sizes, URLs)
- [ ] Document all content relationships
- [ ] Identify custom field requirements
- [ ] List all users/editors

### Prismic Setup
- [ ] Create Prismic project
- [ ] Define all document types
- [ ] Configure roles & permissions
- [ ] Set up API tokens
- [ ] Configure webhook

### Migration Execution
- [ ] Batch-import content to Prismic
- [ ] Upload/migrate media assets
- [ ] Update CMS service layer
- [ ] Update environment variables
- [ ] Deploy to staging

### Validation
- [ ] All pages render correctly
- [ ] Images display properly
- [ ] Links work
- [ ] Metadata correct
- [ ] Performance metrics stable
- [ ] Webhook integration works

### Cutover
- [ ] Update DNS/domain
- [ ] Monitor error logs
- [ ] Test user workflows
- [ ] Prepare rollback plan
- [ ] Go live

---

## Cost Comparison

### Current: Supabase (CMS only)
```
Supabase Pro: $25/mo
├─ 500GB storage
├─ Included bandwidth
└─ Basic support
```

### After Migration: Prismic

**Option A: Prismic Free Tier**
```
Prismic Free: $0/mo
├─ Up to 25,000 documents
├─ Unlimited users
├─ Community support
└─ Perfect for SanoCare
```

**Option B: Prismic Pro**
```
Prismic Pro: $50/mo
├─ 250,000+ documents
├─ Priority support
├─ Advanced analytics
└─ Not needed for current scale
```

**Recommendation:** Start with **Prismic Free**, migrate to Pro only if content grows beyond 25K items.

---

## Risk Mitigation

### ✅ Risks Addressed by Current Architecture

1. **Lock-in Risk:** ✅ Mitigated
   - CMS service layer is abstract
   - Can swap backends without touching components
   - Fallback defaults ensure site stays up

2. **Data Loss:** ✅ Mitigated
   - Full backup before migration
   - Prismic has built-in version control
   - Can roll back to Supabase if needed

3. **Performance Risk:** ✅ Mitigated
   - ISR caching reduces live API calls
   - Prismic CDN is globally distributed
   - Performance should improve

### ⚠️ Risks to Monitor

1. **Vendor Dependency**
   - Mitigation: Keep export of all content
   - Review: Quarterly

2. **API Rate Limits**
   - Prismic Free: 200 req/second
   - Not a concern for SanoCare scale
   - Monitor during traffic spikes

3. **Webhook Delays**
   - Maximum 5 second delay typical
   - Add error logging & retry logic
   - Monitor webhook success rate

---

## Comparison Matrix: Current vs. Prismic

| Aspect | Supabase CMS | Prismic | Winner |
|--------|-------------|---------|--------|
| **Setup Time** | Already done | 2 hours | Supabase |
| **Editor UX** | Spreadsheet | Visual WYSIWYG | Prismic |
| **Media Management** | Manual | Automatic CDN | Prismic |
| **Team Collaboration** | Limited | Excellent | Prismic |
| **Draft/Publish** | Basic | Advanced | Prismic |
| **Scheduling** | None | Built-in | Prismic |
| **Cost** | $25/mo | $0/mo (free tier) | Prismic |
| **Flexibility** | Very high | High | Supabase |
| **Maintenance** | Moderate | None | Prismic |

---

## Recommendation Summary

### ✅ Go with Prismic if:
- Agency/external team needs visual editor
- Want to reduce maintenance overhead
- Prefer managed hosting
- Scaling to multiple websites/brands
- Need advanced workflow (drafts, approval, scheduling)

### ✅ Keep Supabase if:
- Team comfortable with database direct access
- Need maximum flexibility for custom fields
- Already have Supabase infrastructure
- Want to minimize third-party dependencies

### ✅ Go with Strapi if:
- Want complete control and customization
- Already have self-hosted infrastructure
- Building multi-brand CMS solution
- Need advanced custom workflows

---

## Next Steps

1. **Immediate (This Week)**
   - [ ] Review this assessment with team
   - [ ] Decision: Migrate or stay?
   - [ ] If migrating: Choose Prismic/Contentful/Strapi

2. **Week 1**
   - [ ] Set up chosen CMS project
   - [ ] Create document types
   - [ ] Begin content mapping

3. **Week 2**
   - [ ] Implement CMS service changes
   - [ ] Migrate all content
   - [ ] Test in staging

4. **Week 3**
   - [ ] Performance validation
   - [ ] Team training
   - [ ] Production cutover

---

## Questions & Contact

**Technical Lead:** [Your Name]  
**Architecture:** [Your Team]  
**Timeline:** 3 weeks from decision to production

---

**Assessment Status:** Complete & Ready for Decision  
**Last Updated:** May 2026
