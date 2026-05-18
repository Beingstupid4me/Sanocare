# Design System Specification: The Clinical Atelier

## 1. Overview & Creative North Star: "The Empathetic Authority"
This design system rejects the sterile, "template" aesthetic of legacy healthcare platforms. Our Creative North Star is **"The Empathetic Authority."** We aim to balance the clinical precision of a high-end laboratory with the welcoming, tactile warmth of a boutique medical atelier. 

To achieve this, the system breaks the traditional rigid grid. We utilize **intentional asymmetry**—such as off-center display headings and overlapping "glass" containers—to create a sense of bespoke care. We treat white space not as "empty room," but as a functional luxury that allows the user’s mind to breathe during high-stakes medical decisions.

## 2. Color & Surface Architecture
Our palette uses a spectrum of `primary` (Medical Blue) and `secondary` (Deep Slate) to establish trust, while leveraging a nuanced grayscale for spatial depth.

### The "No-Line" Rule
Standard 1px borders are strictly prohibited for sectioning. Structural boundaries must be defined exclusively through background shifts.
*   **Implementation:** A section requiring distinction should move from `surface` to `surface-container-low`. For deeper focus, use `surface-container-high`.
*   **Nesting:** Treat the UI as physical layers. An appointment card (`surface-container-lowest`) should sit atop a consultation module (`surface-container-low`), which in turn sits on the global `background`.

### Glass & Gradient Signature
To move beyond a "flat" digital feel, floating elements (modals, navigation bars, and hovered states) must use **Glassmorphism**.
*   **Token Usage:** Apply `surface` at 70% opacity with a `backdrop-blur` of 20px. 
*   **Gradients:** Use subtle linear transitions from `primary` to `primary_container` for hero actions. This prevents the "flat-blue" look and adds a shimmering, high-end polish.

## 3. Typography: The Editorial Scale
We pair a sophisticated serif for intellectual authority with a high-legibility sans-serif for clinical data.

*   **Display & Headlines (Noto Serif):** These are our "Voice." Use `display-lg` and `headline-md` with generous tracking and intentional line heights to create a sense of calm. 
*   **UI & Metadata (Manrope):** Our "Function." `body-md` and `label-sm` are optimized for high-density medical information, ensuring clarity in prescriptions and lab results.
*   **The Hierarchy Shift:** Unlike standard apps, we encourage "Over-Scaling." A `display-lg` headline should often be paired directly with a `body-md` description, creating a high-contrast editorial look that feels like a premium health journal.

## 4. Elevation & Depth: Tonal Layering
We do not use shadows to "lift" objects; we use light and tone to "reveal" them.

*   **Ambient Shadows:** For high-priority floating elements, use a shadow with a blur radius of `24px` and an opacity of `6%`. The shadow color must be a tinted version of `on-surface` (#191c1e) to mimic natural light, never a neutral gray.
*   **The "Ghost Border" Fallback:** If a layout requires a hard boundary for accessibility, use the `outline_variant` token at **15% opacity**. A 100% opaque border is considered a design failure.
*   **The Layering Principle:** 
    1.  **Level 0 (Base):** `surface`
    2.  **Level 1 (Section):** `surface-container-low`
    3.  **Level 2 (Interaction):** `surface-container-lowest` (pure white)

## 5. Components & Interface Patterns

### Buttons (The Precision Actuators)
*   **Primary:** `primary` background with `on-primary` text. Use `rounded-md` (0.375rem) to maintain a professional, architectural feel—avoid pill shapes for primary actions as they feel too "consumer-tech."
*   **Secondary:** Glass-style. `surface` at 20% opacity with a `ghost border`.
*   **Tertiary:** `on-surface` text with no container; use `primary` color only for the hover state.

### Input Fields & Cards
*   **The Borderless Card:** Cards must never have borders. Use `surface-container-low` with a subtle `8%` ambient shadow on hover.
*   **Inputs:** Use `surface-container-highest` as the field background. The focus state is indicated by a 2px `primary` underline rather than a full-box stroke.
*   **Lists:** Forbid divider lines. Use `spacing-4` (1.4rem) to separate list items. If separation is visually required, use alternating backgrounds between `surface` and `surface-container-lowest`.

### Specialty Components: The "Health-Check" Chip
*   **Selection Chips:** Use `secondary_fixed` for inactive and `primary` for active. These should utilize the `full` roundedness scale (9999px) to contrast against the more architectural squareness of the main containers.

## 6. Do’s and Don’ts

### Do:
*   **Do** use `spacing-12` and `spacing-16` for page margins to enforce a "High-End" feel.
*   **Do** overlap elements. A medical illustration can "break" the container of a `surface-container-low` section to create depth.
*   **Do** use `tertiary` (Warm Gold/Tan) sparingly for "human" moments, like patient success stories or wellness tips.

### Don’t:
*   **Don't** use 1px solid lines to separate content. It creates "visual noise" that increases patient anxiety.
*   **Don't** use pure black (#000000). Always use `on-surface` (#191c1e) for text to maintain a softer, premium contrast.
*   **Don't** crowd the interface. If you can't fit it with `spacing-4` between elements, the information architecture needs to be simplified.