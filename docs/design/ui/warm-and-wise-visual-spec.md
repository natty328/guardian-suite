# Warm & Wise visual design specification (Guardian Suite shell and ScamShield)

Owner: Sable (UI). Date: 2026-11-24. Milestone: `docs/milestones/2026-11-24-guardian-suite-scamshield-implementation-brief.md` (wave 1, reconciled in wave 2).
**Status: Planned.** This is a specification. Nothing here is built, tested or Verified. "Targets WCAG 2.2 AA" means a design goal that only Forge's recorded evidence can confirm.
Companion: Wren's UX specification in `docs/design/ux/` (flows, hierarchy, interaction, wording). Sable owns tokens and visual components; Wren owns flows and interaction. This file does not edit Wren's files.
**Wave 2 (2026-11-24):** reconciled with Wren's UX files 01 to 06 and 09. Wren's answers are adopted (section 9.1). Remaining conflicts are in section 9.3. Where this file and the UX spec disagree on behavior, Wren's text wins until Orion decides.

---

## 1. Purpose and people served

This file tells Sage how Guardian Suite and ScamShield should look, so the result is recognisably the approved Warm & Wise identity in light and dark appearances.

People considered (from the brief, section 5): older adults (large readable text, predictable layout, generous targets), teenagers (modern, uncluttered, not patronising, not "monitoring"), busy adults (result understood at a glance), technically curious users and the academic evaluator (inspectable Layer 3). One inclusive interface; no age-specific variants. Ability ranges considered: low vision and zoom users (up to 200 percent, and reflow down to 320 CSS px), colour-vision differences, keyboard-only and switch users, screen reader users (meaning is never carried by visuals alone), users sensitive to motion, and people with reduced dexterity (large targets). No claim is made that this design has been proven better for any group; user testing is future work.

## 2. Scope and what is not covered

Covered: visual identity, design tokens (light and dark), typography, spacing, radius, elevation, focus indicator, severity treatments, components, responsive behaviour, zoom, reduced motion, small-size logo treatment, reference mapping and deviations, and the reconciliation with the UX spec.

Not covered (other owners): HTML/CSS/JS (Sage); flows, hierarchy, live-region wording, focus order, dialog focus rules, accessibility behaviour (Wren); exact user-facing copy (Wren/Quill; privacy copy needs Natty, D4); tests and evidence (Forge); security rules for untrusted text (Cipher); QR Guardian, PrivacyLens and RedactRight functionality (out of scope; shown only as "Coming soon").

Rules applied: Apple HIG used as principles only (clarity, consistency, user control); no Apple fonts, icons or Liquid Glass styling. No remote fonts, icon sets, CDNs or embeds. Describes signs, never verdicts. Illustrative CSS is labelled "untested" and is not application code.

## 3. Design tokens

Naming is semantic. The `--gs-` prefix is a suggestion (Sage may choose otherwise). The existing `public/css/base.css` is an interim blue palette (`--accent: #0b57a4`) and is replaced by these tokens; it is not Warm & Wise.

### 3.1 Approved primary palette (unchanged)

| Role | Light | Dark |
|---|---|---|
| Page background | Warm Alabaster `#FAF8F5` | Deep Charcoal `#121417` |
| Text / ink | Soft Charcoal `#1E201E` | (derived) `#EDF1EE` |
| Brand | Forest Green `#1B4D3E` | Soft Mint `#A8D9C2` |
| Accent | Soft Mint `#A8D9C2` | Muted Forest `#23372F` (brand surface) |

Soft Mint on Alabaster is only 1.48:1, so in the light theme mint is a fill and decoration colour only, never text, icon or boundary on the page background.

### 3.2 Colour tokens

Supporting colours are Sable's refinements (brief section 6 allows this). All hex values are proposals; the contrast table in 3.3 is the evidence base.

| Token | Light | Dark | Use |
|---|---|---|---|
| `bg-page` | `#FAF8F5` | `#121417` | page |
| `bg-surface` | `#FFFFFF` | `#1A1E22` | cards, dialogs, skip link |
| `bg-brand-subtle` | `#E8F3ED` | `#23372F` | available module card, notes, next-step card, saved confirmation, hover fill |
| `bg-brand-muted` | `#D3EADD` | `#23372F` | hero, active nav pill (dark reuses Muted Forest) |
| `bg-neutral` | `#ECEFED` | `#222926` | evidence blocks, neutral badges (dark badge `#2C3531`), "unable" and QR status surfaces, neutral notices |
| `text-primary` | `#1E201E` | `#EDF1EE` | body, headings |
| `text-secondary` | `#4B544F` | `#B7C2BB` | meta, captions, descriptions |
| `text-brand` | `#1B4D3E` | `#A8D9C2` | links, question lines, brand headings |
| `text-on-brand` | `#FFFFFF` | `#121417` | text on primary button fill |
| `brand-fill` | `#1B4D3E` | `#A8D9C2` | primary button, "Available" badge, done-step dot |
| `brand-fill-hover` | `#153E32` | `#BCE5D0` | primary hover |
| `brand-fill-pressed` | `#10322A` | `#94C9AF` | primary pressed |
| `accent-mint` | `#A8D9C2` | `#A8D9C2` | decoration, hero circles (light: fill only) |
| `border-subtle` | `#CBD5CF` | `#34403A` | decorative card and divider lines (never the only cue) |
| `border-strong` | `#6B7770` | `#7E8C84` | control boundaries, level pips, disabled-state outline |
| `focus-ring` | `#1B4D3E` | `#A8D9C2` | focus indicator |
| `sev-strong-fg` / `-bg` | `#8E2F22` / `#FBE9E5` | `#F4B9AD` / `#3A1E1A` | Strong warning signs, errors (alias `error-*`), destructive |
| `sev-worth-fg` / `-bg` | `#6B4A00` / `#FBF0D9` | `#EFD08F` / `#35290F` | Worth a closer look |
| `sev-neutral-fg` / `-bg` | `#4B544F` / `#ECEFED` | `#B7C2BB` / `#222926` | Unable to assess, No specific warning signs identified, QR notice, neutral notices |
| `overlay` | `rgba(30,32,30,.55)` | `rgba(0,0,0,.65)` | dialog backdrop (never the only cue that a dialog is open) |

Colour intent: Strong uses a muted brick, not a bright alarm red; Worth uses a dark amber; neutral states stay grey-green. No green is used for any assessment state, so no result can look like a "safe" signal.

### 3.3 Computed contrast ratios (targets WCAG 2.2 AA)

Method: relative luminance and contrast ratio exactly as defined in WCAG 2.2 (formula text read at https://www.w3.org/TR/WCAG22/, 2026-11-24). **Computed by hand by Sable, with no tool run (Sable has no execution tool in this session). Treat as estimates; Forge must recompute every row with a tool and record it.** Rounded to two decimals. Thresholds: 4.5:1 normal text, 3:1 large text (18.66px bold or 24px) and non-text UI parts.

| # | Pair (foreground on background) | Ratio | Needs | Result |
|---|---|---|---|---|
| **Light** | | | | |
| L1 | text-primary `#1E201E` on page `#FAF8F5` | 15.47 | 4.5 | target met |
| L2 | text-primary on surface `#FFFFFF` | 16.40 | 4.5 | target met |
| L3 | text-primary on brand-subtle `#E8F3ED` | 14.43 | 4.5 | target met |
| L4 | text-primary on brand-muted `#D3EADD` | 12.95 | 4.5 | target met |
| L5 | text-primary on neutral `#ECEFED` | 14.16 | 4.5 | target met |
| L6 | text-secondary `#4B544F` on page / surface / brand-subtle / brand-muted / neutral | 7.39 / 7.84 / 6.89 / 6.19 / 6.77 | 4.5 | target met |
| L7 | text-brand `#1B4D3E` on page / surface / brand-subtle / brand-muted | 9.10 / 9.64 / 8.48 / 7.61 | 4.5 | target met |
| L8 | `#FFFFFF` on brand-fill `#1B4D3E` (button text) | 9.64 | 4.5 | target met |
| L9 | border-strong `#6B7770` on page / surface / brand-subtle | 4.40 / 4.67 / 4.11 | 3 | target met |
| L10 | focus-ring `#1B4D3E` on page / surface / brand-subtle / brand-muted | 9.10 / 9.64 / 8.48 / 7.61 | 3 | target met |
| L11 | Soft Mint `#A8D9C2` on page | 1.48 | n/a | fails as text/boundary; fill only |
| L12 | Soft Mint on Forest `#1B4D3E` (accent on forest) | 6.13 | 3 | target met |
| L13 | text-primary on Soft Mint (text on mint fill) | 10.44 | 4.5 | target met |
| L14 | Strong `#8E2F22` on `#FBE9E5` (own surface) / on page | 6.93 / 7.68 | 4.5 | target met |
| L15 | `#FFFFFF` on Strong fill `#8E2F22` (destructive button) | 8.14 | 4.5 | target met |
| L16 | Worth `#6B4A00` on `#FBF0D9` / on page | 7.13 / 7.60 | 4.5 | target met |
| L17 | Neutral `#4B544F` on `#ECEFED` | 6.77 | 4.5 | target met |
| **Dark** | | | | |
| D1 | text-primary `#EDF1EE` on page `#121417` / surface `#1A1E22` / brand `#23372F` / neutral `#222926` | 16.18 / 14.70 / 11.10 / 13.03 | 4.5 | target met |
| D2 | text-secondary `#B7C2BB` on page / surface / brand `#23372F` / neutral `#222926` / badge `#2C3531` | 10.06 / 9.14 / 6.90 / 8.10 / 6.89 | 4.5 | target met |
| D3 | text-brand / focus mint `#A8D9C2` on page / surface / brand `#23372F` | 11.74 / 10.67 / 8.06 | 4.5 text, 3 focus | target met |
| D4 | `#121417` on brand-fill mint (button text) | 11.74 | 4.5 | target met |
| D5 | `#121417` on pressed `#94C9AF` | 9.87 | 4.5 | target met |
| D6 | border-strong `#7E8C84` on page / surface / brand `#23372F` | 5.25 / 4.77 / 3.60 | 3 | target met |
| D7 | Strong `#F4B9AD` on `#3A1E1A` / on page | 8.97 / 10.88 | 4.5 | target met |
| D8 | `#121417` on Strong fill `#F4B9AD` (destructive button) | 10.88 | 4.5 | target met |
| D9 | Worth `#EFD08F` on `#35290F` / on page | 9.55 / 12.38 | 4.5 | target met |
| D10 | Neutral `#B7C2BB` on `#222926` / on page | 8.10 / 10.06 | 4.5 | target met |

Hover states: light primary hover/pressed are darker than the default fill, so white text contrast is higher than L8 by construction. Dark primary hover `#BCE5D0` is lighter, so contrast with `#121417` is higher than D4. Forge confirms both with a tool. Disabled controls are exempt from contrast rules by WCAG, but still use `border-strong` for the outline and are accompanied by visible explanatory text (never silently inert). The UX flows currently use no disabled controls (UX 01, 2.2 and 2.3); the disabled style is reserved for later use.

### 3.4 Typography

System font stacks only (no `@font-face`, no remote font). Sans: `system-ui, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif`. Mono (for extracted URLs and evidence, where 0/O and l/1 matter): `ui-monospace, Menlo, Consolas, "Liberation Mono", monospace`. Root size is the browser default (16px) so user text-size settings are respected; all sizes in `rem`.

| Token | Size | Line height | Weight | Use |
|---|---|---|---|---|
| `text-display` | 2.5rem (40px); 2rem below 48em | 1.15 | 700 | home hero only |
| `text-title` | 2rem (32px); 1.75rem below 48em | 1.2 | 700 | page title (H1) |
| `text-heading` | 1.5rem (24px); 1.375rem below 48em | 1.3 | 700 | stage headings (H2), result headline, dialog titles |
| `text-subheading` | 1.25rem (20px) | 1.35 | 600 | card titles, finding titles, H3 in results |
| `text-body-lg` | 1.125rem (18px) | 1.55 | 400 | lead text, result summary |
| `text-body` | 1.0625rem (17px) | 1.55 | 400 | default body (within the brief's 16-18px) |
| `text-meta` | 0.9375rem (15px) | 1.5 | 400 | dates, captions, file info, error code line |
| `text-label` | 0.875rem (14px) | 1.4 | 600 | badges, level labels, evidence labels. 14px is the minimum anywhere |
| `text-mono` | 0.9375rem | 1.5 | 400 | extracted URLs, evidence |

Rules: reading measure at most 70ch; headings use `text-wrap: balance` where supported; no all-caps except the wordmark; no italics for long text; layouts must tolerate WCAG 1.4.12 text-spacing overrides (no fixed-height text containers). Hero headline is a system-font bold, not the rounded geometric face visible in the references (see deviations).

### 3.5 Spacing, layout, radius, elevation, motion

- Spacing (4px base): `space-1` 4, `space-2` 8, `space-3` 12, `space-4` 16, `space-5` 24, `space-6` 32, `space-7` 48, `space-8` 64 (rem equivalents 0.25 to 4). Section gap 48px, 64px from 64em. Minimum gap between two adjacent targets 8px.
- Container: max 70rem; reading pages (About, How it works, Resources) max 45rem text column; flow pages (upload, preview, processing, result, history) max 60rem. Side padding 16px (below 30em), 24px (30em+), 32px (64em+).
- Radius: `r-sm` 6 (tiny blocks), `r-md` 12 (buttons, evidence block, icon tiles, inputs), `r-lg` 16 (cards, dropzone, dialogs), `r-xl` 24 (hero), `r-pill` 999 (badges, nav pill).
- Elevation: `elev-0` none (default; borders carry structure). `elev-1` light `0 1px 2px rgba(30,32,30,.06)` (cards, optional). `elev-2` light `0 8px 24px rgba(30,32,30,.12)`, dark `0 8px 24px rgba(0,0,0,.5)` plus a `border-subtle` border (dialog, skip link). In dark, elevation is shown by surface lightness and border, not shadow. Elevation never carries meaning.
- Motion: `dur-fast` 120ms, `dur-base` 200ms, `ease-standard` `cubic-bezier(.2,0,0,1)`. Colour and opacity transitions only; no parallax, no bounce, no auto-playing decoration, **no animation of any kind in the Processing stage** (UX 03 and 05). Reduced motion: see 6.2.
- Targets: every interactive control is at least 44 by 44 CSS px (design target). The 24 by 24 CSS px minimum (WCAG 2.5.8) is the floor, never the goal. In-sentence links are exempt (inline exception) and are underlined.

### 3.6 Focus indicator

One focus style for the whole suite: `outline: 3px solid var(--gs-focus-ring); outline-offset: 2px;` following the element's radius. The offset leaves a gap of page colour between control and ring, so the ring is judged against the surface around the control (ratios L10 and D3, all at or above 7.61:1). Never `outline: none` without this replacement. The header is not sticky and no fixed footer bar is used, so nothing should obscure a focused element (targets WCAG 2.4.11); Sage should still add scroll padding as Wren asks (UX 05, 2) as a safeguard. Scroll containers that clip must keep at least 6px of padding so the ring is not cut off. Use `:focus-visible`. Wren moves focus to stage headings (`tabindex="-1"`) on every stage change: those headings show no ring (they are not controls), but a heading that receives focus must still be scrolled fully into view.

### 3.7 Themes

Both appearances are complete designs, not inversions. Light is default when the user chose Light or the device prefers light; dark mirrors the same structure with the dark column of 3.2. The control offers "Match my device", "Light", "Dark" (Wren, UX 04 section 3). Theme application and the `guardian-suite.appearance` key belong to Sage and Nexus (the Reset boundary preserves it, brief 11.8). Images of the user's screenshots are never recoloured or dimmed by theme. Components must not rely on `color-scheme: light dark` alone; tokens switch explicitly.

## 4. Iconography and logo

### 4.1 Icons

No icon set may be added (gate 10 and 7). The references use generic outline icons; Sage draws a small set of inline SVG glyphs in the project (24 by 24 grid, 2px stroke, round caps and joins, `currentColor`, decorative ones `aria-hidden="true"`, shown at 20, 24 or 32px; 40px tile for finding icons). Do not copy Apple SF Symbols. Glyph inventory (all Planned):

| Glyph | Where | Shape notes |
|---|---|---|
| shield-exclamation | ScamShield module, page title, Strong result | shield outline, vertical bar and dot |
| circle-exclamation | Worth a closer look | circle, bar, dot |
| circle-question | Unable to assess | circle, question mark |
| circle-info | No specific warning signs identified; neutral notes and notices; saved confirmation | circle, "i". Not a check mark |
| qr-frame | QR Guardian module, QR status row | three corner squares and a few modules |
| eye | PrivacyLens module | eye outline with pupil |
| corner-brackets | RedactRight module, Layer 3 toggle | four corner brackets |
| key | Sensitive information finding | simple key |
| link-chain | Suspicious link finding | two links |
| clock | Urgency finding | circle, hands |
| person-shape | Impersonation finding | head and shoulders |
| arrow-right-circle | "What you can do next" | circle with arrow (not a check mark) |
| lightbulb | Layer 2 toggle | bulb outline |
| book-open | Limitations / understanding | open book |
| upload-tray | Dropzone | arrow into a tray. A cloud glyph is not used because a cloud suggests a remote upload (see deviations) |
| image | Choose an image | frame with hill |
| save-disk | Save assessment | outline |
| rotate | New scan | circular arrow |
| trash | Delete | bin outline |
| chevron-down / -right | Disclosures, breadcrumb | 2px stroke |
| sun / moon / contrast-half | Appearance control (one decorative glyph beside the visible word) | |
| check-circle | Processing stage "Done"; "What worked" list in the partial notice | used only for completed steps, never for assessments |
| x-circle | Processing stage "Couldn't finish"; "What could not be done" list; error component | |
| lock | Privacy note | only after Natty approves privacy wording (see 5.8) |

Every state that uses an icon also shows a text label (icons never stand alone for meaning, except disclosure chevrons, which sit beside a text label).

### 4.2 Logo and small-size treatment (no redesign)

The original mark (`docs/design/branding/guardian-suite-logo-original.jpeg`: white shield, neon-green outlined G, navy field, glow, "GUARDIAN SUITE" lockup) is preserved unchanged. In the app, Sable proposes theme-compatible renderings of the same shield-with-G geometry, as used already in the primary references:

- Light: shield filled `#1B4D3E`, G in `#FAF8F5` (9.10:1 between them).
- Dark: shield rim `#EDF1EE`, interior `#23372F`, G `#A8D9C2` (8.06:1 mint on interior).
- 48px and above: detail as the original, with no glow. A soft mint glow (`0 0 12px rgba(168,217,194,.35)`) is allowed only at 96px and above in the dark hero, decorative, and removed in forced-colors mode.
- 24 to 47px (header, footer): simplified, with a thicker G stroke and no glow. Never below 24px high.
- Clear space: one quarter of the mark height on all sides. Do not recolour, rotate, stretch, outline, add effects or place on busy images.
- Wordmark: live text "GUARDIAN SUITE", `text-subheading` weight 700, letter-spacing 0.04em, `text-brand` colour, beside the mark (gap 8px). It is text, not an image, so it scales with zoom. The mark carries `aria-hidden`; the link's accessible name is "Guardian Suite, home" (Wren, UX 05 section 4).
- The original navy lockup is not used inside the Warm & Wise UI. Whether it appears anywhere (for example a navy panel on About) is an open question for Natty.
- Any logo asset exported into `public/` must be created fresh and checked for embedded provenance metadata (the originals carry C2PA data; see `docs/status/2026-11-24-design-assets-intake-check.md`). The logo is AI-assisted; its origin goes in the academic acknowledgments (milestone record, section 6).
- Creating the SVG mark is new asset work (a faithful vector re-drawing of the same geometry, not a redesign). It is not done in this specification (section 12, questions for Natty).

## 5. Components

All components work in both themes, from 320 CSS px wide, and at 200 percent zoom. States are listed per component (empty, loading, success, partial, error, disabled where applicable). Copy shown here is a draft; exact text is Wren's/Quill's (UX 06), privacy text needs Natty (D4).

### 5.1 Buttons and links

| Variant | Light | Dark | Use |
|---|---|---|---|
| Primary | fill `brand-fill`, text `text-on-brand`, no border | same tokens | one per view: Check something suspicious, Choose an image, Check this image, Save assessment, Save locally |
| Secondary | transparent, 2px `text-brand` border, `text-brand` text; hover `bg-brand-subtle` | same tokens | New scan, Cancel, Try a sample image, Choose a different image, Show N more signs, Open My assessments, Try again |
| Tertiary | no border, `text-brand` text, underline on hover and focus, 44px high | same | Remove image, Undo save, Keep it, Show the text inside the QR code |
| Destructive | text and 2px border `sev-strong-fg` on transparent; confirm button filled `sev-strong-fg` with `#FFFFFF` (dark: fill `#F4B9AD`, text `#121417`) | | Delete (row), Reset app data and its confirmation, Delete assessment |

All: min height 44px, min width 44px, padding 12px 20px, radius `r-md`, `text-body` weight 600, icon 20px + 8px gap, label always visible. Pressed state moves to `brand-fill-pressed` and has no transform. Disabled style (reserved, currently unused by the UX flows): `border-strong` outline and `text-secondary`, with the reason stated nearby in text. **No busy state on "Check this image":** Wren replaces the whole stage the moment it is activated (UX 01, 2.3), so the button is never shown in a pressed-and-waiting state. Text links: `text-brand`, always underlined (2px offset 0.15em), not colour-only. Extracted links are never styled as links (see 5.13).

### 5.2 Header and primary navigation

- Layout at 48em and above: one row; brand (mark 32px + wordmark) left; nav right with exactly four items in this order: **Home, My assessments, About, Appearance**. Bottom border 1px `border-subtle`; height at least 72px; not sticky.
- Below 48em: two rows. Row 1 brand. Row 2 nav items, wrapping naturally (flex-wrap, 8px gaps), so all four stay visible with no menu button and no hidden navigation. At 320px the items may take two lines.
- Nav item: min 44px high, padding 8px 12px, `text-body` weight 600, radius `r-pill`. Current page: fill `bg-brand-muted` plus a 3px bar under the label in `brand-fill`/`text-brand` (shape cue, not colour alone), `aria-current="page"` (Sage/Wren). Hover: `bg-brand-subtle`. Focus: 3.6.
- **Appearance (Sable's choice, answering Wren's "native select or three-option radio group"):** a native `<select>` with a visible text label "Appearance" shown beside or above it, never hidden, with three options in this order: "Match my device", "Light", "Dark". It is styled as a nav item (44px high, `r-pill` outline 2px `border-strong`, `text-body` weight 600, one decorative sun/moon/contrast glyph). Reasons: one tab stop, no popover to open, close, trap or dismiss, uses the operating system's own accessible list, and fits Wren's "stays on the control" rule (UX 05, 2) with no extra interaction design. The open option list is drawn by the browser and cannot be recoloured, so it may not match the Warm & Wise colours; that is accepted for robustness (see 9.3, R12). A three-row radio group inside a disclosure panel is the fallback if Natty prefers a fully themed list. The previous popover design is withdrawn.
- How it works and Resources are not in the header (D1). They are reachable from About and from the footer.
- Skip link: first focusable element; hidden until focused, then a 44px pill at the top start with `bg-surface`, 2px `text-brand` border, `elev-2`.
- Consistent navigation and identification across pages (targets 3.2.3, 3.2.4): same items, order, labels everywhere.

### 5.3 Footer

Top border 1px `border-subtle`; padding 24px 0; row with small brand (mark 24px + wordmark in `text-body` weight 700) left and links right: **How it works**, **Resources** (D1, Wren confirms; UX 01 section 3 and UX 05 3.2.6 keep them in the same place on every page). Links are `text-brand`, underlined, 44px high touch area, 24px gaps; below 30em they stack. There is no footer "Privacy" link: Wren places privacy as a section of About (UX 09 C4). No marketing text, no claims.

### 5.4 Module cards (home)

Section heading above (for example "How can we help?"). Grid: 1 column below 48em, 2 by 2 from 48em, matching the reference. Card: `bg-surface`, 1px `border-subtle`, `r-lg`, padding 24px, `elev-0`. Inside: 40px icon tile (`bg-brand-subtle`, icon in `text-brand`), title (`text-subheading`), question line (`text-brand`, weight 600), description (`text-secondary`), and a status/action row. Order: ScamShield, QR Guardian, PrivacyLens, RedactRight.

- ScamShield (available): `bg-brand-subtle` fill, 2px `text-brand` border, "Available" badge (fill `brand-fill`, text `text-on-brand`, `text-label`, `r-pill`), and one primary button **"Check something suspicious"** with an arrow glyph (same name as the hero entry, UX 09 C9; the reference's "Start a scan" is not used). Only that button is interactive (one target per card). Hover: the border colour does not change alone; the button shows its hover state.
- Coming soon cards (QR Guardian, PrivacyLens, RedactRight): `bg-surface`, 1px `border-subtle`, a "Coming soon" badge (`bg-neutral`, `text-secondary`, `text-label`). They have no link, no button, no focus stop, no hover or pointer style, and no `href`; they are not styled as disabled buttons (UX 01, 2.1). The words "Coming soon" are real text. No fake "notify me" control or simulated function.
- At 64em and above cards may use the horizontal reference layout (icon, vertical divider, text, action at the end). Below 64em use the stacked layout.
- Empty/loading/error: not applicable (static content). If scripting is unavailable, the `noscript` message uses the neutral notice (5.21).

### 5.5 Hero (home)

Container `bg-brand-muted`, `r-xl`, padding 32px (24px below 30em). From 48em two columns: left text (headline `text-display` in `text-brand`, lead `text-body-lg` in `text-primary`, primary button "Check something suspicious" with arrow); right a decorative mark on two soft mint circles with `+` and `o` accents (`aria-hidden`, static). Below 48em the decoration is hidden. Same left-aligned layout in both themes (dark: `bg-brand-subtle` `#23372F`, headline in `text-brand` mint, 8.06:1). No gradients beyond a flat fill; the dark reference's soft wave is optional, static, at most 6 percent lightness difference from the fill, and may be omitted. Headline wording: "A little more confidence in your digital world." (brief 11.1; Wren's H1).

### 5.6 Page title and breadcrumb

Breadcrumb: **"Home > ScamShield" on every ScamShield stage** (Wren, UX 09 C8; the stage heading, not the breadcrumb, shows progress). `text-meta`, `text-secondary`; "Home" is a link in `text-brand`, underlined; chevron separator decorative; the current page ("ScamShield") is plain text. Wraps freely. Whether other pages show a breadcrumb is not specified by Wren (see 9.3, R9); until decided it appears only where the UX spec names it.

Page title row on ScamShield: 32px shield glyph tile and the H1 "ScamShield" (`text-title`). Each stage then has an H2 in `text-heading`: "Something feel suspicious?" (Upload), "Check your image" (Preview), "Checking your image" (Processing), the engine headline (Results), "We couldn't check this image" (Error). These are styles; hierarchy and focus are Wren's.

### 5.7 Upload / dropzone (ScamShield)

Container: `r-lg`, 2px dashed `text-brand`, padding 32px (24px below 30em), centred content: upload-tray glyph 40px, one-sentence instruction (UX 06 T2, `text-secondary`), **Choose an image** (primary; the real file input lives here), **Try a sample image** (secondary, bundled synthetic sample only), a line "Supported: [types]. Up to [limit]." from the validator constants (supplied by Sage/Atlas; not invented here; T4), and the advice line that a preview appears before anything is checked (T3).

| State | Treatment |
|---|---|
| Default | as above, `bg-page` |
| Hover (pointer over zone) | `bg-brand-subtle` |
| Drag-over | `bg-brand-muted`, border becomes solid, the zone text changes to "Drop to choose this image" (T5); shape and text, not colour only |
| Keyboard focus | focus ring on the buttons inside (the zone itself is not a tab stop) |
| Rejected file (wrong type, empty, more than one, too large, unreadable) | 2px solid `sev-strong-fg` border on the zone and the error message beside it (error component 5.17, small variant: glyph, plain text, no heading). The message is also announced by Wren's alert region; focus does not move (UX 03, 5); zone stays usable |
| Sample chosen | no change here; the preview names it (5.9) |
| Busy / Disabled | not used: UX 01 says no control is disabled in this stage |

Dragging is an enhancement only; the buttons are the equivalent (targets 2.5.7). A file dropped outside the zone must not make the browser open it (Wren, Sage). The privacy note below the zone uses the privacy note component (5.8) and stays empty until Natty approves wording. The optional laptop-and-leaf illustration in the reference is not required; see deviations (red warning triangle removed).

### 5.8 Privacy note (shared pattern)

A single-line or two-line strip: `bg-brand-subtle`, `r-md`, padding 12px 16px, glyph 24px, text `text-body`. **All privacy and storage sentences are "pending Natty approval (D4)".** Wren's proposed texts are P1a, P1b, P3, P4, P4b, P5, P6, P8, P9, P9b, P11, P12 and P13 in UX 06 section 3; none ships until Natty approves the exact words, and any sentence about where processing happens (P1b, P12) waits further for Forge's network test. Slots that use this strip: Upload (P1a, later P1b), Results above the actions (P5), My assessments footer (P6), saved-record detail (P8). Slot rule: until approved, the strip is omitted or holds only wording Natty has approved; the layout must not leave an empty box. Glyph: `circle-info` by default; the `lock` glyph from the references is permitted only with approved wording, because a lock visually asserts protection.

### 5.9 Image preview

Layout: image frame left and details right from 48em; stacked below. Frame: `bg-neutral`, 1px `border-subtle`, `r-md`, padding 8px, image `max-width: 100%; height: auto; object-fit: contain`, centred, never upscaled past natural size, never recoloured. **Height limit (answers Wren's request in UX 05 section 6, value is Sable's):** `max-height: 16rem` below 30em, `20rem` from 30em, `28rem` from 48em, so that at a 320 CSS px width the three actions follow the image without a long scroll (see 9.3, R3 for the test). Details: file name (`text-body` weight 600, `overflow-wrap: anywhere`), type, dimensions and size (`text-meta`; real values only; dimensions only when known). A sample is named "Sample image (a made-up example)". Actions in this order: **Check this image** (primary), **Choose a different image** (secondary), **Remove image** (tertiary), each 44px high, stacked below 30em in the same order. The image has the text alternative Wren fixes (UX 05 section 4), not a description of its content.

| State | Treatment |
|---|---|
| Loading image | frame shows `bg-neutral` and text "Loading image" |
| Ready | as above; no control is greyed out (UX 01, 2.3) |
| Check pressed | the stage is replaced by Processing at once; no busy button |
| Error (cannot display) | error component (5.17) in place of the frame; "Choose a different image" and "Remove image" stay available |
| Removed | returns to the dropzone default |

### 5.10 Processing stages

Wren specifies five stages built from real pipeline events (UX 03 section 2). Layout: from 48em two columns, thumbnail of the user's chosen image (max 16rem, frame as 5.9) left and the stage list right; stacked below 48em with the thumbnail first and no taller than 12rem. H2 "Checking your image" and the line "This can take a moment." in `text-body-lg`. One **Cancel** button (secondary) below the list; it is the only control in the stage.

Stage list: an ordered list named "Steps", vertical, 12px gap, each row = 28px status marker + stage name (`text-body` weight 600) + a status word (`text-meta`); connector line 2px `border-strong` between markers. Stage names (Wren, fixed):

1. Preparing the image (pipeline events `decode`, `plan`, `init`)
2. Improving the image for reading (`preprocess`)
3. Looking for a QR code (`qr`, `previews`)
4. Reading the text (`ocr`; fixed sub-status lines from the pipeline appear in `text-meta` under the name, as plain text)
5. Checking for warning signs (no pipeline events; the app marks it)

| Stage state | Marker | Status word |
|---|---|---|
| Waiting | hollow circle, 2px `border-strong` | Waiting |
| In progress | circle with 2px `text-brand` ring and filled centre dot, **static** | In progress |
| Done | `brand-fill` circle with white (dark: `#121417`) check | Done |
| Couldn't finish | `sev-strong-fg` circle with x glyph | Couldn't finish |

Rules: **no percentage, no progress bar, no time estimate, no layered or "scanning" illustration, no animation of any kind** (UX 03 and 05; a pulse would be extra motion and is withdrawn). The status word and the list are the progress signal. Real numeric fractions exist in the pipeline but are hard-coded and not meaningful, so no number appears in this stage except the step count in Wren's announcement "Step N of 5". A "Not needed" marker (dashed circle) is not used in this five-stage list; it exists only in Layer 3's steps list (5.15). After 10 seconds Wren adds one line, once: "Still working. You can stop at any time." (status line, 5.21). No artificial delay may be added to make stages visible. First-run initialisation of OpenCV/OCR is shown by stage 1 or the pipeline's own sub-status lines, not by an invented stage.

States: loading (above), success (all Done, then the result replaces the stage), partial (some Done, one Couldn't finish: the result shows the incomplete notice, 5.16), error (the Error stage, 5.17, with "Try again" and "Choose a different image"), cancelled (back to Preview; not an error, no error styling), disabled (n/a). Because analysis runs synchronously with no progress events, stage 5 may be visible only briefly or not painted at all; the design must not depend on it being seen (see 9.3, R2).

### 5.11 Result headline (per engine state)

The headline text is the engine's state string, unchanged (the UI must not rewrite engine output). Container: `r-lg`, padding 24px, `bg` and `fg` per state, glyph 32px at start, state label (`text-heading`, the H2 that takes focus), then content. Level markers (never colour only):

| Engine state | Colours | Glyph | Border | Start bar | Headline (largest text) |
|---|---|---|---|---|---|
| Strong warning signs | `sev-strong` | shield-exclamation | 2px solid | 8px solid | "Strong warning signs" |
| Worth a closer look | `sev-worth` | circle-exclamation | 2px solid | 4px solid | "Worth a closer look" |
| Unable to assess | `sev-neutral` | circle-question | 2px dashed | none | "Unable to assess" |
| No specific warning signs identified (qr none or examined) | `sev-neutral` | circle-info | 1px solid | none | "No specific warning signs identified" |
| No specific warning signs identified, qr unexamined | `sev-neutral` | qr-frame | 2px dashed | none | the `qrStatus` line; then second line "No specific warning signs were identified in the text." |

**Layer 1 order (Wren's, UX 02 section 3; every item visible without interaction), top to bottom:**
1. Headline (5.11 above).
2. QR status row (5.12), when `qr` is `undecoded` or `unexamined`.
3. Incomplete-check notice (5.16), only when extraction was partial.
4. Caveats (5.13).
5. Summary (`assessment.summary`, `text-body-lg`).
6. "What we noticed": warning-sign cards (5.13). Absent when none.
7. "What you can do next": recommendations (5.13). Absent when no signs.
8. "What this check cannot tell you": coverage, limitations, and the examined-QR line (5.13).
9. Privacy note P5 (5.8, pending), then the action row: Save assessment (not for a sample, see 5.21) and New scan.
10. The two disclosures: "Why these signs matter" (5.14) and "How we looked at your image" (5.15).

Rules: no green anywhere on a result; no check-mark glyph; severity colours appear only on the container, glyph, label and bars, not on body text. Strong is never visually softened relative to Worth (larger bar, shield glyph), and Worth is never rendered like Strong. The supporting sentence is the engine's `summary` and its severity note, not the mockup sentence; the word "fraud" is not used in UI chrome. For the `qrStatus` line, engine text begins `summary` too, so it can appear twice; the UI shows both unchanged unless Natty decides otherwise (UX 09 Q4). All dynamic strings are inserted as text (`textContent`), never as markup. The same visual rules apply to the saved-record detail (5.19).

### 5.12 QR status row

A row inside the result: 24px qr-frame glyph, small label "QR code" (`text-label`, `text-secondary`), and the engine's `qrStatus` line(s) verbatim (`text-body` weight 600). Surface `bg-neutral`, 1px `border-strong`, `r-md`, padding 12px 16px. It has the same prominence as a caveat and is never collapsed. Lines (from the engine): "Unable to read QR code." / "Payment QR code detected — not assessed." / "Authenticator QR code detected — not assessed." / "QR code decoded — unsupported format." The row shows decoding status only; the words "checked" or "verified" are never added by the UI. When the engine reports multiple lines, each is its own row.

### 5.13 Findings, caveats, next steps (Layer 1)

- **Finding card** (one per sign): `bg-surface`, 1px `border-subtle`, `r-lg`, padding 20px; 40px icon tile (`bg-neutral`, glyph in `text-primary`; not red-tinted so findings do not duplicate the severity colour), category text (`text-subheading`), the engine's explanation, the severity line "How much it stands out: Significant / Notable / Minor" (Wren, T10; `text-body` weight 600) with three 12px squares: 1, 2 or 3 filled in `brand-fill`/`text-brand`, the rest outlined 2px `border-strong` (4.40 and above). Text is the primary carrier; the pips are a redundant cue. Order: significant first, then notable, then minor (Wren). Minor signs are not styled as successes.
- **Evidence block:** `bg-neutral`, 4px left rule `border-strong`, `r-md`, padding 12px 16px; a visible label above it (`text-label`, `text-secondary`) and the extracted text in `text-mono`, `overflow-wrap: anywhere`, `white-space: pre-wrap`. **Labels (Wren, UX 02 section 8, T11):** "Text from your image" for OCR evidence; "Link found in your image (not clickable)" for extracted web addresses; "Text inside the QR code (not clickable)" for QR content. The mockup label "Detected evidence" is not used. Evidence with several parts (for example "Link text" and "Destination") is shown as separate labelled lines in the engine's order, each with its own block. The label is a text node linked to the content (Sage, `aria-labelledby`). Evidence is plain text: no underline, no link colour, no pointer cursor, never an anchor, and visibly different from the Resources link style.
- **"Show N more signs" / "Show fewer signs":** when there are more than 6 signs, a secondary full-width-on-phone button after the sixth card, with the exact number (Wren, UX 02 section 4). All significant signs are always among the visible cards.
- **Caveats:** list with 20px `circle-info` glyph, `text-body`, on `bg-neutral`, `r-md`; always visible.
- **"What you can do next":** `bg-brand-subtle`, `r-lg`, padding 20px, arrow-right-circle glyph in `text-brand`, heading `text-subheading`, then a list of the distinct engine recommendation strings (each shown once, in order of the most severe sign that uses it), `text-body`. Not a check mark (see deviations). Not shown for N1 or when there are no signs.
- **"What this check cannot tell you":** always visible, plain list (not a disclosure), `bg-surface`, 1px `border-subtle`, `r-lg`, book-open glyph, `text-body`; contains coverage, every limitation string, and for `examined` QR the examined line. Not shrunk to caption size (the mockup used about 12px).
- **Action row:** privacy note P5 first (pending, 5.8), then **Save assessment** (primary) and **New scan** (secondary). Two equal columns from 30em; stacked below, Save first. There is no Save on a sample result (5.21).

### 5.14 Layer 2 disclosure ("Why these signs matter")

A single card with a full-width toggle row: 48px min height, lightbulb glyph, title "Why these signs matter" (Wren's on-screen name, UX 02 section 1; `text-subheading`), chevron-down glyph at the end, `bg-surface`, 1px `border-subtle`, `r-lg`. It is a real button (Sage) placed after the action row. Collapsed: only the row. Expanded: content in `text-body` on the same card; chevron rotated to point up (instant swap under reduced motion). Open and closed are shown by chevron direction plus `aria-expanded`, never by colour. Focus stays on the button. Educational text must be sourced and reviewed (brief section 8; Wren proposes, Quill and Cipher source). Critical warnings and material limitations are never placed only here. No disclosure sits inside another disclosure (UX 02 section 1).

### 5.15 Layer 3 disclosure ("How we looked at your image")

Same toggle row pattern with a distinct glyph (corner-brackets), the title "How we looked at your image" and a one-line description. When open it holds, in this visual grammar, flat headings with no nested disclosures. Sections follow UX 02 section 9:

- **"Your image, before and after":** image comparison grid, 1 column below 48em, 2 columns from 48em (an odd last item sits alone at start). Only the previews the pipeline actually returned are shown: **Original; Grayscale; "What the text reader saw"; the QR outline view (only when a QR code was decoded)**. Each preview is at most 1280px (pipeline fact); frames use `max-width: 100%`, never upscale, and a caption never claims the preview is the full-resolution original. Each frame as in 5.9 with a visible caption below (`text-meta`) and the fixed text alternative Wren specifies; a QR outline is described in text, never with QR content. If a kind is missing, nothing is drawn, no placeholder picture.
- **"Steps applied":** a list of the preprocessing steps from the run's plan, each with a text status: "Done" (check) or "Not needed" (dashed circle) with the stored reason when skipped. For typical screenshots only the grayscale step runs. **When no step beyond the ones listed was needed, a plain line must say so** (for example "No further steps were needed."; proposed wording slot N-1 for Wren/Quill, see 9.3, R6), styled as a `bg-neutral` note, `text-body`, with `circle-info`. The UI never leaves the list looking unfinished.
- **"Text we read":** Evidence block style with the label "Text from your image"; if empty, the plain sentence Wren fixes ("No text was read.").
- **"Reading quality":** only when `ocr.confidence` exists: a definition-list row, term in `text-secondary`, value in `text-primary`, followed by Wren's sentence that it is the text reader's own estimate. The display format of the value (number, not a progress bar) is Wren's and Vera's decision (see 9.3, R7). Nothing invented; unavailable values show "Not available" or are omitted as Wren decides.
- **"QR code":** status; web addresses read from the code as non-clickable text with the label "Link found in your image (not clickable)". For payment, authenticator or other non-address content, a tertiary button "Show the text inside the QR code" (Wren, pending Cipher confirmation, UX 09 Q8); after it is pressed, an Evidence block with the label "Text inside the QR code (not clickable)" appears. It is not remembered between scans.
- **"Reading, checking and verifying":** a three-row block (UX 02 section 9): reading, checking, verifying, each with Wren's one-line definition. Label `text-label`, definition `text-body`, row separators. The UI never says a decoded QR was verified.
- **"Time taken" (optional) and "Notes":** only real values from the result; `IMAGE_DOWNSCALED` and `STEP_UNAVAILABLE` in plain words.
- **Record of the five processing stages:** UX 03 section 6 says the processing list stays in Layer 3; UX 02 section 9 does not list it. If kept, it uses the 5.10 list with text statuses and no animation (see 9.3, R5).

States: collapsed (default), expanded, partial (incomplete notice already in layer 1), error (error component, with the rest still shown), empty (a line stating no technical output was available, plus why if known).

### 5.16 Incomplete-check notice (partial)

For an incomplete run. `bg-neutral`, 2px dashed `border-strong`, `r-lg`, padding 20px. Heading "This check is incomplete" (Wren, T13; `text-subheading`) and two labelled lists: **"What worked"** (check-circle glyph plus text) and **"What could not be done"** (x-circle glyph plus text), built from real result fields (UX 02 section 6). The notice sits below the QR status row and above the caveats, in layer 1, never inside a disclosure, and never replaces or softens the engine headline.

### 5.17 Error component

`sev-strong-bg` fill, 2px solid `sev-strong-fg`, `r-lg`, padding 16px 20px, x-circle glyph 24px, heading (`text-subheading`), plain explanation and the next action as buttons. The same component serves the Error stage (H2 "We couldn't check this image"; one sentence on what happened, one on what to try, buttons "Try again" and/or "Choose a different image", then a small line "Error code: X" in `text-meta`/`text-mono`; the stage heading is the focus target, UX 03 section 4), upload rejections (small variant without heading, 5.7), storage failure inside a dialog or list, and delete failure. Use the shield-exclamation only for assessment states, never for errors. Tone: calm, no blame, no exclamation marks. Wording is Wren's (UX 03, UX 06).

### 5.18 Dialogs and inline confirmation

Modal surface (Save consent and Reset app data): `bg-surface`, `r-lg`, `elev-2`, 1px `border-subtle`, padding 24px (20px below 30em), width `min(32rem, calc(100vw - 2rem))`, `max-height: calc(100dvh - 2rem)` scrolling inside, centred; backdrop `overlay`. Title (`text-heading`), body (`text-body`), button row at the end (Cancel first in DOM and visual order at the start, confirm second; stacked full width below 30em in the same order, Cancel on top). Cancel and confirm have equal size. A click on the backdrop does nothing (Wren), so it needs no hover or pointer style. Dialog opening is not signalled by the backdrop alone.

**Save dialog** ("Save this assessment?", UX 04 section 1.1; all text pending Natty, D4): content slots in this order: title (the focus target, styled with no ring because it is not a control, but scrolled into view); a line that nothing is saved unless the person chooses; "If you save, this browser will keep:" list; "It will not keep:" list; where it is stored and that other people using the same browser profile may be able to access it; how to delete; an optional disclosure "See exactly what will be saved" (same toggle style as 5.14, inside the dialog); buttons **Cancel** (secondary) and **Save locally** (primary). Lists use plain bullets with `text-body`. **There is no acknowledgment checkbox** (Wren, UX 04 section 1.2; the checkbox style from the previous version is withdrawn). States: open; submitting ("Save locally" shows the text "Saving" and both buttons are inert); error (error component inside the dialog with P9 text and "Try again"/"Cancel"; the result stays on screen); success (dialog closes; see saved confirmation in 5.21).

**Reset app data dialog** (alert dialog, UX 04 section 2.5; the approved text is class A and is reproduced by Sage from UX 04, not here): title "Reset app data?", approved body, limit note in `text-meta`, buttons **Cancel** (secondary) first and **Reset app data** (destructive filled). Blocked state: a neutral notice (5.21, not the red error component, because waiting is not a failure) with the approved blocked sentence and buttons "Try again" and "Close"; the dialog never shows a "deleted" look while blocked. Success is shown on the page behind (status line and empty state), not in the dialog.

**Delete one (inline, not modal; Wren, UX 04 section 2.4):** directly under that row, a panel with `bg-neutral`, 1px `border-strong`, `r-md`, padding 16px, the question text in `text-body`, and two buttons: **Delete assessment** (destructive filled) and **Keep it** (secondary), equal size, 8px apart, stacked below 30em with "Keep it" first in DOM and visual order to match Wren's focus order only if Wren confirms (see 9.3, R14). It is the visual twin of the dialog button row, with no backdrop and no `elev-2`.

### 5.19 History list (My assessments)

H1 "My assessments", Wren's intro sentence (T19, pending), a row with the real count (text, `text-meta`; singular and plural from stored data; no sample count). List of items, 12px gap, newest first. **Row (Wren, UX 04 section 2.2):** card `bg-surface`, 1px `border-subtle`, `r-lg`, padding 16px 20px. It holds two separate 44px buttons, never nested: (1) the row's main disclosure button spanning the width, containing the label "Checked" with the date and time as `<time>` in `text-meta` (device locale, never sample dates), the state label with its glyph (same treatments as 5.11; label text in `text-primary` weight 600, the glyph in the state colour), and "Signs noted: N" in `text-meta`; and (2) a **Delete** button, destructive tertiary style (text and 2px `sev-strong-fg` border on transparent), visible without expanding, at the end of the row (below the main button under 30em), with at least 8px between the two. The stored summary line is not shown in the collapsed row (previous version withdrawn).

Expanded detail (UX 04 section 2.3): inside the same card, separated by `border-subtle`; only approved lookup text: state label, summary description (plus the approved disclaimers), QR line, caveat descriptions, "Warning signs noted" list, the fixed limitations note, and note P8 (pending). Never a screenshot, raw OCR text or raw QR payload (none exist in storage). No "What you can do next" section is drawn for a saved record unless Natty approves T15.

Below the list: **Reset app data** (destructive secondary, 44px, not a small red link) with the visible helper sentence "Deletes all saved assessments in this browser." (T16) beside or below it. The footer note P6 uses the privacy note strip (pending).

| State | Treatment |
|---|---|
| Empty | `bg-neutral` card with circle-info glyph, H2 "No saved assessments yet", one sentence, and a primary link-button "Check something suspicious". Reset app data is not shown (no dead controls) |
| Loading | plain text "Loading your saved assessments" in the list position (no skeleton shimmer); the empty state is never shown while loading |
| Populated | as above |
| Partial (some records unreadable) | neutral notice (5.21) above the list with the count and the P13 text (pending); the readable records are listed |
| Storage failure | error component (5.17) with "Try again" in place of the list; never the empty state |
| Deleting | the inline panel's buttons are inert while the delete runs; on success the row leaves the list and the count updates |

Do not show synthetic records as user history. Reference sample entries are illustrative only.

### 5.20 About, How it works, Resources

Text pages: single 45rem column, `text-title`, section `text-heading`, body `text-body`, 24px between blocks, 48px between sections. About shows two link cards (How it works, Resources) styled as secondary buttons or simple card links (44px+), and its privacy section as plain text (pending wording, 5.8). Resources links: real anchors with `rel="noopener noreferrer"`, underlined `text-brand`, with the text "(opens in a new tab)"; these curated links are visually distinct from extracted URLs (which are never links, 5.13). From the Results stage, links to About, How it works or Resources open in a new tab with the same indicator (Wren, UX 02 section 8). Claims about accessibility or privacy on these pages follow Quill's and Forge's rules.

### 5.21 Status lines and notices

Visual only (behaviour is Wren's). **Status line:** under the relevant heading, `text-body`, 20px glyph, on `bg-neutral`, `r-md`; used for the 10-second "Still working..." line, "Checking was stopped.", "Assessment deleted.", "Loading your saved assessments", and the sample line "This is a sample, so there is nothing to save." (T12), which replaces the Save button's place on a sample result. **Saved confirmation** (in place of the Save button after a save): `bg-brand-subtle`, `r-lg`, padding 16px 20px, `circle-info` glyph (not a check mark), the approved-pending text P4, and two buttons: **Undo save** (tertiary) and **Open My assessments** (secondary). **Neutral notice:** same surface as a status line with a heading; used for `noscript`, the unsupported-browser message that replaces the Upload stage (T20, T21), the Reset blocked state, and unreadable records. Errors always use 5.17. Messages are plain text, short, and shown as visible text as well as announced.

## 6. Responsive behaviour, zoom, motion

### 6.1 Breakpoints (use `em`, so text-size changes and zoom also trigger them)

| Name | Min width | Layout |
|---|---|---|
| base | 20em (320px) and up | one column; header two rows; stacked buttons; hero without decoration |
| sm | 30em (480px) | 24px side padding; action buttons in two columns; dialogs get desktop padding |
| md | 48em (768px) | one-row header; 2 by 2 module grid; two-column hero, preview, processing and image comparison; breadcrumb inline |
| lg | 64em (1024px) | horizontal module cards allowed; 32px side padding; 70rem max container |
| xl | 80em (1280px) | content stays centred at max width; no further layout change |

Rules: design mobile first; no horizontal scrolling of the page from 320 CSS px (targets 1.4.10; viewport 1280px at 400 percent zoom is the same test); only the evidence block and images may wrap or contain themselves (`overflow-wrap: anywhere`, `max-width: 100%`). Do not lock orientation (1.3.4). 200 percent zoom (1.4.4) at 1280px wide is a 640px viewport, so the base and sm layouts apply; nothing may truncate, overlap or be hidden (header wraps, dialogs scroll inside). No `vh`-fixed heights for text containers.

### 6.2 Reduced motion

Default transitions: colour and opacity only, `dur-fast`/`dur-base`. **The Processing stage has no animation at all, with or without the setting.** Under `prefers-reduced-motion: reduce`: remove chevron rotation and any transform; disclosure open/close, stage changes and dialog appearance are instant; smooth scrolling off. Nothing loops, nothing flashes (2.3.1), and no auto-playing animation exists (2.2.2).

### 6.3 Forced colours and contrast preferences

Borders, glyphs (`currentColor`) and the focus outline must remain visible in `forced-colors: active`; do not use `box-shadow` as the only boundary, remove the logo glow, and keep severity glyph, label and border-style cues. `prefers-contrast: more` may strengthen `border-subtle` to `border-strong` (optional).

## 7. Illustrative CSS (untested, not application code)

```css
/* untested, illustrative only */
:root{
  --gs-bg-page:#FAF8F5; --gs-bg-surface:#FFFFFF; --gs-text:#1E201E; --gs-text-2:#4B544F;
  --gs-brand:#1B4D3E; --gs-focus:#1B4D3E; --gs-border-strong:#6B7770;
}
[data-theme="dark"]{
  --gs-bg-page:#121417; --gs-bg-surface:#1A1E22; --gs-text:#EDF1EE; --gs-text-2:#B7C2BB;
  --gs-brand:#A8D9C2; --gs-focus:#A8D9C2; --gs-border-strong:#7E8C84;
}
:focus-visible{outline:3px solid var(--gs-focus);outline-offset:2px}
.result[data-state="unable"]{border:2px dashed var(--gs-text-2)}
.preview img{max-width:100%;height:auto;max-height:16rem;object-fit:contain}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
```

## 8. Reference mapping and deviations

Priority order from the brief (security/privacy, accessibility, real behaviour, then fidelity) applied. "Primary" references are matched as closely as the rules allow.

| Reference | Maps to | Deliberate deviation (reason) |
|---|---|---|
| primary/homepage-light | 3.2, 5.2 to 5.5, 5.3 | Header shows four items (Home, My assessments, About, Appearance), not How it works/Resources (D1, uncluttered nav); sun icon replaced by a labelled "Appearance" select with three options (visible label, older users, 2.5.3; Wren's three-choice rule); card button "Check something suspicious" instead of "Start a scan" (consistent identification); footer omits Privacy (Wren: a section of About); headline uses a system bold, not the rounded geometric face (no remote fonts); "Coming soon" badges are neutral pills, not mint. Hero decoration and layout kept |
| primary/homepage-dark | 3.2 dark column, 5.4, 5.5 | Hero left-aligned like light (consistent layout), not centred; glow limited to 96px+ decorative mark; same nav change as above; "Available" badge kept from this reference |
| primary/scamshield-upload | 5.6 to 5.9 | "Choose an image" is the one primary action and "Try a sample image" secondary (initial-state reference made sample primary); added accepted types and real size limit; cloud glyph replaced by an upload-tray glyph (a cloud suggests remote upload, the app does not claim so and no claim may be made before Forge verifies); red alert triangle in the illustration dropped (alarmist); privacy strip wording and lock icon pending D4; breadcrumb is "Home > ScamShield" |
| primary/scamshield-assessment | 5.11, 5.13 | Headline uses the engine's state string exactly ("Strong warning signs"), not "...identified"; mockup "not confirmation of fraud" sentence is replaced by the engine's summary and severity note (the word "fraud" is avoided); pink-red softened to brick with a thicker start bar and shield glyph; "What you can do next" uses an arrow glyph, not a check mark (a check can read as safe); limitations text full size, not 12px, in layer 1 before the actions (Wren); layer 2 and 3 follow the actions; N1 gets a neutral treatment (not drawn in the reference); "Detected evidence" is replaced by Wren's labels |
| primary/scamshield-processing | 5.10 | Dropped the percentage bar and its value, the "usually takes just a few seconds" line, the layered-shield illustration, and the fake "Messages" preview; thumbnail is the user's real image; five stage names come from the actual pipeline events; every stage has a text status; no animation; privacy sentence not copied; typo in the nav label not copied; mock stage glyph glitches ignored |
| functional/suite-module-hierarchy | 5.4 | Plain generic shield-check icon in its header is replaced by the real mark; page-frame whitespace and edge pixels are capture artefacts and are ignored; tagline copy is Wren's/Quill's |
| functional/scamshield-analysis-detail | 5.15 | Processed image must be real worker output (mock is fabricated); caption "Processed image" becomes the real step name; list of steps uses text statuses; "Analysis complete" status stays text |
| functional/scamshield-assessment-structure | 5.11, 5.13 | Placeholders are not copied; real engine text fills those slots; evidence text uses the mono, wrapped, non-link style |
| functional/save-assessment-consent | 5.18 | All wording pending Natty (D4), including the processing sentence and the shared-profile sentence; sections made explicit (kept / not kept / where / who may see / how to delete); no acknowledgment checkbox (Wren); lock glyph conditional on approved wording |
| functional/my-assessments | 5.19 | Count, dates, state labels come only from IndexedDB, never the sample three; the reference's per-row subtitles are replaced by "Signs noted: N" (Wren, UX 09 C15); "Delete all" small red text becomes the 44px "Reset app data" destructive button with a helper sentence (Wren, approved label); delete one is inline, not a modal; level markers use the same shapes as results plus text, not only colour; the footer sentence not copied until approved |
| functional/scamshield-upload-initial-state | 5.7 | See upload; the sentence about nothing being saved is not shipped until verified and approved |
| alternatives/homepage-alternative-banner | not adopted | Banner hero not used (primary wins); "Available" badge style and footer-icon idea only noted; marketing line not copied |
| alternatives/homepage-alternative-centered (D5: equals the brief's `-centered-light`) | not adopted | Centred hero not used; its shield-with-check illustration is not used because a check mark can read as safe; the "homepage concept / Light / Dark" tool chrome is not part of the product |
| alternatives/homepage-alternative-centered-dark | not adopted | Same as above; its dark tokens agree with 3.2 |
| branding/guardian-suite-logo-original.jpeg | 4.2 | Original kept untouched; in-app treatments are theme-compatible renderings of the same geometry; navy lockup not used in the UI |

Things deliberately not copied anywhere: progress percentages, "just a few seconds", sample counts and dates, placeholder text, typos from the mockups, every privacy claim (all pending D4), and the "Strong warning signs identified" sentence form.

Departures are minor accessibility and responsive adjustments within bounded autonomy; none is a material redesign. Orion should still list them for Natty in the milestone report.

## 9. Reconciliation with UX spec (2026-11-24)

Sources read: `docs/design/ux/` files 01 to 06 and 09 (read-only). Pipeline facts in 9.2 come from code reading by Vera and Atlas, relayed by Orion; they are **not tested**. No Wren file was edited.

### 9.1 Wren's answers adopted

| My open question (wave 1) | Wren's answer (source) | Where this spec changed |
|---|---|---|
| Appearance control options and form | One control named "Appearance", three choices "Match my device", "Light", "Dark" (stored `system`); a native select or radio group, Sable chooses the visual; applies at once, no confirmation, focus stays (UX 04 section 3, 05) | 3.7, 5.2: native select chosen; popover withdrawn |
| Footer links, Privacy link | Footer: How it works, Resources, same place on every page; privacy is a section of About, no footer link (UX 01, 05 3.2.6, 09 C4) | 5.3 |
| Breadcrumb | "Home > ScamShield" on all stages (09 C8) | 5.6 |
| Dialog focus | Save dialog: title; Reset dialog: Cancel; inline delete: Keep it; Escape = Cancel; click outside does nothing (05 section 2, 04) | 5.18 (visual only; focus is Wren's) |
| Acknowledgment checkbox | None (04 section 1.2) | 5.18, checkbox style removed |
| Processing motion | No animation in the stage; nothing loops (03, 05 section 7) | 3.5, 5.10, 6.2: pulse withdrawn |
| Evidence labels | "Text from your image", "Link found in your image (not clickable)", "Text inside the QR code (not clickable)" (02 section 8, 06 T11) | 5.13, 5.15 |
| Result content order | Headline, QR line, incomplete notice, caveats, summary, What we noticed, What you can do next, What this check cannot tell you, P5, actions, two disclosures (02 section 3) | 5.11, 5.13 |
| "Reset app data" button | Approved label, 44px button, helper sentence, alert dialog; not shown when empty (04 section 2.5) | 5.18, 5.19 |
| Processing stages | Five stages with fixed names, states Waiting / In progress / Done / Couldn't finish (03 section 2) | 5.10 |
| Samples saveable | No; "This is a sample, so there is nothing to save." (01 section 2.2, 04 section 1.4) | 5.7, 5.9, 5.21 |

Other Wren decisions adopted without conflict: button names "Check this image", "Choose a different image", "Remove image"; card name "Check something suspicious" (09 C9); H2 stage headings (Upload "Something feel suspicious?", Preview "Check your image", Processing "Checking your image", Error "We couldn't check this image"); layer 2 and 3 on-screen names "Why these signs matter" and "How we looked at your image"; no busy or disabled controls in the flows; "Show N more signs" after six signs; severity line "How much it stands out: ..."; incomplete notice heading and list names; history row content (date, state, "Signs noted: N") and the separate Delete button; delete one inline; saved confirmation with "Undo save" and "Open My assessments"; drag-over text "Drop to choose this image"; neutral (not success) styling for N1 and Unable (09 C14, matched by 5.11).

### 9.2 Pipeline facts (code reading, not tested) and what they mean for the UI

| Fact (from Vera and Atlas, via Orion) | Consequence in this spec |
|---|---|
| Real progress stage ids: `decode`, `plan`, `init`, `preprocess`, `qr`, `previews`, `ocr` | They map onto Wren's stages 1 to 4 exactly as UX 03 section 2 lists (no change needed to Wren's mapping). Stage names are Wren's plain words, not the ids. |
| QR runs before OCR | Matches Wren's order (QR is stage 3, text is stage 4). Layer 3 lists QR details before or with the text section as Wren orders them. |
| Analysis runs synchronously with no progress events | Stage 5 has no events and may flash by or not paint; no per-step visuals depend on it (5.10; conflict R2) |
| Previews available: `original`, `grayscale`, `qrOverlay` (only when a QR was decoded), `ocrInput`, each at most 1280px | Layer 3 grid shows only returned kinds, never upscaled, with Wren's captions; the QR outline appears only with a decoded QR (5.15) |
| No percentages may be shown (fractions are hard-coded) | No numeric progress or bar anywhere in Processing (5.10). Wren already prefers this (UX 03 section 2). Layer 3 "Reading quality" is a different value (conflict R7) |
| For typical screenshots only grayscale runs | Layer 3 "Steps applied" must say when no further steps were needed, so the list never looks unfinished (5.15; conflict R6) |

### 9.3 Remaining conflicts

Type: **Visual** = Sable decides; **Interaction** = Wren decides (this spec does not override); **Natty** = needs Natty's "yes".

| ID | Item | UI spec says | UX spec says | Suggested resolution | Type |
|---|---|---|---|---|---|
| R1 | Sticky header and scroll padding | Header is not sticky; no fixed bar (3.6, 5.2) | UX 05 section 2 asks for scroll padding "so focused items clear a sticky header" and mentions sticky chrome | Keep the header non-sticky (visual). Wren confirms nothing is meant to be sticky. Sage may still add scroll padding as a safeguard | Visual (mine); Wren to confirm |
| R2 | Stage 5 and Cancel with synchronous analysis | Stage 5 may not paint; nothing in the design depends on it (5.10) | UX 03 section 3 says the page stays operable and Cancel can be activated during the run; stage 5 "In progress" and "Step 5 of 5" are announced | If analysis blocks the main thread, Cancel cannot work during stage 5 and the "In progress" state cannot be seen. Wren decides whether Cancel is still offered then and whether the announcement still makes sense; Atlas/Orion say if the engine call can run off the main thread (that would be an architecture question, ADR first) | Interaction (Wren); engineering to Orion; Natty only if an ADR is needed |
| R3 | Preview height at 320px | Image heights 16rem, 20rem, 28rem by width (5.9) | UX 05 section 6: actions visible "without scrolling past the image" at 320px; "Sable sets the value" | Value set. The sentence cannot be literally true on a short phone, because the actions follow the image in reading order. Wren states the exact test (suggested: at 320 by 640 CSS px, "Check this image" begins within one extra screen height of scrolling; Sable's estimate, untested) | Interaction (Wren) for the test; Visual for the value |
| R4 | Optional decorative artwork in Processing | None; no scanning or layered art (5.10) | UX 03 section 2: artwork optional, static, `aria-hidden` | Not used. Any static art would be a new asset and must never suggest progress. Natty decides only if someone wants it | Natty (new asset), otherwise visual |
| R5 | Where the five-stage record lives in Layer 3 | Can show the stage list in its final state (5.15) | UX 03 section 6 says the processing list stays in Layer 3; UX 02 section 9 lists "Steps applied" (preprocessing steps) but not the five-stage record | Wren decides if both appear. Visual support exists for both | Interaction (Wren) |
| R6 | "No further steps were needed" | A plain line after the steps list (5.15) | Not specified. UX 02 section 9 says to show the plan, which steps ran and the reason for skipped steps | Wren/Quill add the exact line (proposal N-1: "No further steps were needed.") and when it shows, so the list does not look unfinished when only grayscale ran | Interaction/wording (Wren, Quill) |
| R7 | "Reading quality" value | Style only (5.15) | UX 02 section 9 shows `ocr.confidence` "as the text reader reported it" | The "no percentages" fact concerns progress fractions, not confidence, but a bare percent sign may invite misreading. Wren and Vera decide the format (number only? the unit?) and confirm the sentence. Shown only when it exists | Interaction (Wren), Vera |
| R8 | Layer names | 5.14 and 5.15 use Wren's on-screen names | The brief names layers "Help me understand" and "Show me how it works"; Wren's names are used as visible names and accessible names (UX 02 section 1, 05 section 4) | Treat the brief's names as internal layer names. Orion confirms with Natty if the brief's words were meant to be visible | Natty (if the brief's words are mandatory); otherwise Wren |
| R9 | Breadcrumb on other pages | Used only where the UX spec names it (5.6) | UX 09 C8 defines it only for ScamShield stages | Wren states whether My assessments, About, How it works and Resources have one | Interaction (Wren) |
| R10 | Reset blocked state tone | Neutral notice, not the red error component (5.18, 5.21) | Text and buttons only (UX 04 section 2.5) | Keep neutral: waiting is not a failure. Wren agrees or asks for the error style | Visual (mine) |
| R11 | Privacy slots | All privacy/storage sentences pending; strip omitted until approved (5.8) | Proposes P1a, P1b, P3, P4, P4b, P5, P6, P8, P9, P9b, P11, P12, P13 (UX 06) | No conflict in content. Layout must not leave empty boxes. P5 sits directly above the actions, so if Natty has not approved it, the actions come straight after "What this check cannot tell you" | Natty (D4) |
| R12 | Appearance select theming | Native `<select>`; the browser draws the open list (5.2) | Native select or radio group allowed (UX 04 section 3) | Accepted for robustness. Fallback: three-row radio group in a disclosure panel, fully themed. Wren confirms the select's focus and change behavior needs nothing more | Visual (mine); Wren confirms |
| R13 | Disabled and busy styles | Reserved disabled style, no busy button (5.1) | No disabled control in any stage (UX 01) | Consistent: no conflict. Listed so Forge does not expect a disabled "Check this image" | Visual (mine) |
| R14 | Inline delete button order | Not fixed in this spec; suggest the buttons follow Wren's focus order | UX 04 section 2.4 lists "Delete assessment" then "Keep it" in the text, but focus goes to "Keep it" | Wren states DOM and visual order of the two buttons (the dialog rule "Cancel first" does not obviously apply) | Interaction (Wren) |

No conflict concerns stored data or the Warm & Wise identity. Privacy wording stays pending (R11); nothing was stopped.

### 9.4 Items that need Natty

1. Exact wording of every P-class sentence in UX 06 section 3 (D4), and later P1b and P12 after Forge's network test. Includes whether the `lock` glyph may be used.
2. Accept no acknowledgment checkbox in the Save dialog (UX 09 Q2).
3. Accept that a sample result cannot be saved (UX 09 Q11), and the "Reset app data" label (Q3).
4. Optional next-step lines T14 and T15 (UX 09 Q7).
5. R8: whether the brief's layer names must be visible.
6. R4: whether any decorative artwork (a new asset) is wanted; also the navy logo lockup and the vector mark asset (section 12).
7. R2: if running analysis off the main thread requires an ADR, the architecture decision is Natty's.
8. R12: whether a fully themed appearance list matters more to Natty than using the native select.

### 9.5 Standing notes (from wave 1, still true)

- Sage replaces the interim blue palette in `public/css/base.css` with these tokens; `--note: #8a5a00` and `--accent: #0b57a4` are not part of Warm & Wise.
- The reference images look like they use a common open icon style. This spec asks Sage to draw its own glyphs rather than vendor a set (gate 7 and 10). If Natty prefers an existing set, that is a human gate.
- `knowledge/sable/` held only placeholders; nothing in it conflicts with official WCAG 2.2 text. WCAG 2.2 criteria numbers and levels were confirmed through a summarising fetch tool (see `knowledge/sable/sources.md`, SB2; summary level, not raw text).

## 10. WCAG 2.2 criteria this specification targets

1.3.4 Orientation (AA); 1.4.1 Use of Color (A); 1.4.3 Contrast (Minimum) (AA); 1.4.4 Resize Text (AA); 1.4.10 Reflow (AA, 320 CSS px); 1.4.11 Non-text Contrast (AA, 3:1); 1.4.12 Text Spacing (AA); 2.2.2 Pause, Stop, Hide (A); 2.3.1 Three Flashes (A); 2.4.7 Focus Visible (AA); 2.4.11 Focus Not Obscured (Minimum) (AA); 2.5.3 Label in Name (A); 2.5.7 Dragging Movements (AA); 2.5.8 Target Size (Minimum) (AA, 24 by 24 CSS px); 3.2.3 Consistent Navigation (AA); 3.2.4 Consistent Identification (AA); 3.2.6 Consistent Help (A, taken from Wren's list in UX 05; not re-read by Sable, **[UNCONFIRMED]** until Forge or Sable reads the W3C text). 1.4.13 Content on Hover or Focus is no longer needed because the appearance popover is withdrawn. Informative only: 2.4.13 Focus Appearance (AAA) is used as design guidance for the ring. Source and caveats in `knowledge/sable/sources.md`. None of these is claimed as met.

## 11. Acceptance criteria (for Forge; all Planned until built and recorded)

Tokens and type
1. Computed colour tokens of every item in 3.2 equal the listed hex values in both themes, and no other colours are used for text, borders or fills (Forge compares computed styles to the table).
2. Every foreground/background pair in 3.3 measures at or above its threshold when recomputed with a tool, and Forge records the tool and numbers. Any pair below its threshold is reported as a defect.
3. Body text computes to 16 to 18px at default browser settings and zoom (target 17px); no rendered text is smaller than 14px.
4. Only system font stacks are used: no `@font-face`, no `url()` font, and a network capture of a full run shows no font or icon-set request.
5. Line length of running paragraphs does not exceed 75 characters at 1280px width.

Shell
6. The header nav lists exactly Home, My assessments, About, Appearance, in that order, on every page; How it works and Resources are not in the header.
7. The footer on every page links How it works and Resources, in the same position, and has no Privacy link.
8. The header is not sticky or fixed; no fixed element covers a focused control when tabbing at 320px width and at 200 percent zoom.
9. The current nav item shows a non-colour cue (3px bar plus pill) and `aria-current="page"`.
10. The Appearance control shows the visible word "Appearance" at every width and offers exactly three options in the order "Match my device", "Light", "Dark".

Home and cards
11. Four module cards appear in the order ScamShield, QR Guardian, PrivacyLens, RedactRight.
12. ScamShield shows an "Available" badge and exactly one interactive control, named "Check something suspicious" (the same name as the hero entry); the other three show "Coming soon" text and contain no link, button or focusable element, have no pointer or hover style, and are not styled as disabled buttons.

Targets and focus
13. Every button, nav item, disclosure toggle, form control and select measures at least 44 by 44 CSS px; nothing interactive (excluding in-sentence links) is below 24 by 24; adjacent targets are at least 8px apart.
14. Tabbing through each page and dialog shows a visible focus ring of at least 2px with at least 3:1 against its adjacent colours on every focusable element, in both themes, not clipped.
15. In `forced-colors: active`, focus, borders, icons and severity cues remain visible.

Results (engine states)
16. For each engine state in 5.11 (Strong, Worth, Unable, N1 with qr none/examined, N1 with qr unexamined), the headline text equals the engine state string (or the `qrStatus` line for N1 with `qr = unexamined`), and "No specific warning signs identified" is not the sole headline in the unexamined case.
17. With the page rendered in grayscale, each of the five treatments in 5.11 is still told apart by label text, glyph shape and border style.
18. No result view uses green for an assessment state or any check-mark glyph for an assessment; "safe" and "fraud" do not appear in the UI chrome.
19. The QR status line is visible without any interaction (not inside a collapsed element) for Strong, Worth, Unable and N1 with `qr` `undecoded` or `unexamined`, and its text is at least `text-body` size.
20. Caveats appear directly below the state (and the incomplete notice, when present), not only inside the limitations list or a disclosure.
21. Extracted evidence and URLs are in the mono style, wrap within the container without horizontal page scroll, carry no underline, link colour or pointer cursor, and are not anchors.
22. Severity shows the text "How much it stands out: " plus Significant, Notable or Minor with the filled-pip count; the pips alone are not the only cue.
23. The Layer 1 order in a Strong result with two or more signs is: headline, QR line (if any), incomplete notice (if any), caveats, summary, "What we noticed", "What you can do next", "What this check cannot tell you", the actions, then the two disclosures; "What this check cannot tell you" is not inside a disclosure.
24. Evidence blocks carry exactly one of the three labels "Text from your image", "Link found in your image (not clickable)" or "Text inside the QR code (not clickable)" as visible text immediately before the block; the label "Detected evidence" does not appear.
25. With more than six signs, "Show N more signs" shows the exact remaining count and every significant sign is visible before it is pressed.

Upload, preview, processing
26. The dropzone shows distinct default, hover, drag-over (text "Drop to choose this image" and solid border) and rejected-file states, and a keyboard-operable "Choose an image" control exists. No control in the Upload stage is disabled.
27. The preview shows the actual chosen image within its container at all widths with its height at most 16rem below 30em, 20rem from 30em and 28rem from 48em; the file name, type, dimensions (when known) and size as text; and 44px "Check this image", "Choose a different image" and "Remove image" in that order. A sample is named "Sample image (a made-up example)".
28. During processing the stage list shows exactly the five names in 5.10, each with one of "Waiting", "In progress", "Done" or "Couldn't finish"; no digit appears except in the announcement "Step N of 5" (the percent sign and a progress bar are absent); no time estimate, no layered or decorative "scan" imagery appears; the user's real thumbnail is shown; "Cancel" is the only control in the stage.
29. The Processing stage has no CSS animation or transition at all, with and without `prefers-reduced-motion: reduce`; no transform animation runs for chevrons, dialogs or disclosures when the setting is on.
30. A sample result shows no Save control and shows the line "This is a sample, so there is nothing to save."
31. The Error stage shows the H2 "We couldn't check this image", one sentence on what happened, one on what to try, the buttons, and a line "Error code: X" in `text-meta`.

Dialogs, history, disclosures
32. Dialogs have width at most 32rem (and fit at 320px), a backdrop, equal-size Cancel and confirm buttons, Cancel first; the Save dialog contains no checkbox; clicking the backdrop does not close it.
33. The Reset app data confirmation uses the Destructive style and the button name "Reset app data"; the Reset control is a 44px button with the visible helper sentence and is not rendered when the list is empty.
34. Delete one opens an inline panel under the row (not a modal) with "Delete assessment" and "Keep it".
35. The history list shows only items read from storage (count and dates from stored values), a collapsed row of "Checked" date and time, state label and "Signs noted: N", an empty state, a storage-error state (not the empty state), and a separate 44px Delete button per row visible without expanding.
36. Layer 2 and Layer 3 toggles show open or closed by chevron direction and `aria-expanded`; Layer 3 images carry captions and text alternatives; only the preview kinds the pipeline returned appear (`original`, `grayscale`, `qrOverlay` only with a decoded QR, `ocrInput`); no preview is shown larger than its natural size; no placeholder picture or fabricated value appears when output is missing.
37. When only one preprocessing step ran, Layer 3 shows a plain sentence saying no further steps were needed (exact wording from Wren/Quill, R6).
38. A partial run shows the incomplete notice with the heading "This check is incomplete" and the lists "What worked" and "What could not be done", below the QR line and above the caveats.
39. The breadcrumb "Home > ScamShield" appears on every ScamShield stage, the current item is plain text.

Responsive and zoom
40. At 320 CSS px width, and at 1280px viewport with 400 percent zoom, the page does not scroll horizontally and no content overlaps or is cut off (apart from images contained within their frames).
41. At 200 percent zoom on a 1280px viewport, header, cards, result, dialogs, history and the dropzone are fully usable.
42. With the WCAG 1.4.12 text-spacing overrides applied, no text is clipped or overlaps.
43. Each page is checked in both appearances; switching appearance preserves state and leaves images unrecoloured.

Privacy wording and logo
44. Every privacy or storage sentence shown in the UI is on a list of wording Natty has approved (D4); the lock glyph appears only with approved wording; no empty privacy box is left when wording is unapproved; nothing says images stay on the device unless Forge has verified it.
45. The logo mark renders at least 24px high, uses the correct theme variant, has no glow below 48px, and the wordmark is live text; any exported logo file has been checked for embedded provenance metadata.

## 12. Open questions

For Natty
- Privacy wording for the upload note, results note, save consent, history footer, About and How it works sections (D4). Lock glyph use depends on it.
- The items in 9.4.
- Whether the original navy logo lockup should appear anywhere (for example on About), and approval of a faithful vector rendering of the mark as a project asset (also needs a fresh export and metadata check).

For Wren (details in 9.3)
- R1, R2, R3, R5, R6, R7, R9, R12, R14. Previously open items answered by Wren are closed in 9.1.

For Sage and Atlas/Vera/Nexus
- Sage: draw the glyph set in 4.1; token naming and theme attribute; supply real accepted file types and size limit for the dropzone line.
- Atlas/Vera: whether analysis can run without blocking the main thread (R2); the format of OCR confidence (R7). Stage ids are now taken from code reading (9.2) but not tested.
- Nexus: confirm the whitelisted fields shown in the history detail and the save-consent "kept / not kept" lists.

For Forge
- Recompute all of 3.3 with a tool (this table was computed by hand).

---

## 13. Branding addendum (2026-11-24)

Owner: Sable. **Status: Planned.** Added after Natty's four branding decisions (chat, 2026-11-24, milestone "I launch the milestone: yes"). Nothing here is built, tested or Verified. This section is additive: sections 1 to 12 are not restructured. **Where this addendum and an earlier sentence differ, this addendum wins** (the affected sentences are listed in 13.1). Contrast figures below were computed by hand by Sable from the WCAG 2.2 formula, with no tool run; Forge must recompute every one. Asset files are in `docs/design/ui/assets/`.

### 13.1 Decisions applied, and what they supersede

| Natty's decision | Applied as | Earlier text it supersedes or closes |
|---|---|---|
| 1. The navy background was conceptual, not a brand requirement. Omit it. Keep the G-shield identity, adapted to light and dark. Keep the original reference asset | No navy anywhere in the application. Light and dark mark variants (13.2). `docs/design/branding/guardian-suite-logo-original.jpeg` stays untouched as a reference | 4.2 sentence "The original navy lockup is not used... open question for Natty"; 9.4 item 6 and section 12 question about the navy lockup: closed (answered: not used) |
| 2. A faithful, clean vector adaptation is approved (refinement, not redesign) | Hand-written plain SVG, 13.2 | 4.2 sentence "Creating the SVG mark is new asset work... not done in this specification" and section 12 question on the vector mark: closed |
| 3. Optional decorative illustration approved, if sophisticated, understated, cohesive; avoid generic AI look, heavy gradients, glow, stereotypical cybersecurity imagery, complexity | Two small flat vector illustrations, 13.6 | **R4 (9.3) is superseded**: the "not used" resolution no longer applies to decorative art in general. The Processing stage rule is unchanged (13.6 keeps it art-free) because Wren's UX 03 and the "no animation, nothing that suggests progress" rule still hold. 9.4 item 6 about "whether any decorative artwork is wanted": closed (answered: allowed, within 13.6) |
| 4. Keep the sun/moon icon beside the visible "Appearance" label if compatible with the accessibility specification | Compatible under Wren's conditions in UX 05 section 4a; see 13.5 | Section 8 deviation row for primary/homepage-light ("sun icon replaced by a labelled Appearance select"): the icon is now **kept**, beside the visible label. The 4.1 inventory item "sun / moon / contrast-half" is now drawn by Sable (13.5) |
| (consequence) Glow | The soft mint glow allowed in 4.2 for the dark hero is **withdrawn**, in line with decision 3 (no glowing effects). The mark is flat in every use | 4.2 bullet "A soft mint glow (0 0 12px...) is allowed only at 96px and above..." |
| (consequence) Light and dark treatment | 4.2 bullets "Light: shield filled..." and "Dark: shield rim..." and "24 to 47px: simplified" are replaced by 13.2 and 13.4 | 4.2 first three bullets |

### 13.2 The mark: adaptation of the G-shield

**What the original shows** (inspected directly, 2000 by 1116 view): a flat white shield outline with a centred apex at top and bottom, slightly slanted shoulders, and a bevel (right half a little lighter); the right side of the outline is open in a gap, with a horizontal bar projecting inward below the gap, so the outline itself reads as a large letter G; inside sits a thin neon-green outlined G with a glow, on navy. The lockup is "GUARDIAN SUITE" in a geometric sans, "GU" in green.

**What the adaptation keeps:** the shield silhouette (centred top and bottom apex, slanted shoulders, rounded lower body); the open mouth on the right with the crossbar below it, so the outline still reads as a G; a second, smaller G inside; the overall proportions (width to height 100 to 120, matching the original's roughly 500 by 600); the two-tone idea of "outer shield, inner G".

**What the adaptation changes (refinements only):**

| Original | Adaptation | Reason |
|---|---|---|
| Navy field | No field. Transparent background; a tinted "plate" fills only the inside of the shield | Decision 1 |
| Glow around shield and G | None | Decision 3 and scalability |
| Two-tone bevel on the ring | One flat colour | Scalability, and works in one-colour printing and forced colours |
| G drawn as a hairline outline (about 1 percent of the mark) | G drawn as one solid geometric stroke, 8 units wide in a 100-unit-wide mark (arc of radius 17, a crossbar, open at the upper right) | Clarity and contrast; the hairline disappears below about 96px |
| Inner G overlaps the bar of the ring | Inner G sits 6 units to the left of the ring's bar, with its crossbar level with the bar's top edge | The two shapes read separately at small sizes |
| Bar about 44 units long | Bar 32 units long | Makes room for the inner G |
| Ring thickness about 11 to 13 units, straight edges, slightly bowed top | Same thickness, straight edges | Simplicity |
| Wordmark "GU" green, rest white | Live text in one colour (4.2, 13.3); the green "GU" is **not** reproduced | One colour passes contrast on every allowed background; live text scales with zoom and needs no font file. Natty may ask for the two-tone wordmark later; it would be a new decision |

The inner G is a geometric construction, not lettering from a font, so no font is needed and nothing was converted to outlines from a typeface. The original's lettering ("GUARDIAN SUITE") is not in any SVG: the wordmark is live text.

**Files (all hand-written; plain SVG; no raster, no external reference, no script, no style element, no metadata, no title, no comment):**

| File | Use | Colours |
|---|---|---|
| `assets/guardian-suite-mark-light.svg` | Light appearance; default | Ring `#1B4D3E` (Forest Green, token `brand-fill`); plate `#D3EADD` (`bg-brand-muted`); G `#1B4D3E` |
| `assets/guardian-suite-mark-dark.svg` | Dark appearance | Ring `#EDF1EE` (dark `text-primary`); plate `#23372F` (Muted Forest, `bg-brand-muted`/`bg-brand-subtle`); G `#A8D9C2` (Soft Mint, dark `brand-fill`) |
| `assets/guardian-suite-mark-mono.svg` | One-colour use: forced-colors mode, print, anywhere only one colour is possible | `currentColor` for ring and G; no plate. Only works when the SVG is inline (an `img` cannot inherit `currentColor`) |
| `assets/guardian-suite-mark-small.svg` | Favicon and anything under 24px high (13.4) | Solid Forest `#1B4D3E` shield, G and a thin rim in Warm Alabaster `#FAF8F5`; no ring, no plate, mouth closed, G bolder |

Geometry (viewBox 0 0 100 120, for Sage if the mark is inlined): ring path as written in the files; the three layers are plate, ring, G, in that order. If Sage inlines the SVG, the three colours become tokens (suggested `--gs-logo-ring`, `--gs-logo-plate`, `--gs-logo-g`, set per theme from the table above) and the paths stay unchanged. **Inline is preferred in the header and footer** because an `img` SVG does not follow forced-colors mode; in forced-colors the inline mark uses the mono structure (`fill` and `stroke` `CanvasText`, plate `Canvas`). The files are **untested**: Sable has no renderer, so the shapes were verified only by hand arithmetic (arc centres and end points). Sage must look at the rendering and report any distortion to Orion; Natty should compare it with the original.

### 13.3 Logo usage

1. **No navy background, anywhere.** The mark sits directly on the page or on a token surface (13.3 table). No box, badge or coloured field behind it other than the tinted plate that is part of the mark.
2. **Backgrounds allowed** (ratios are the ring against the background; the G on its own plate is 7.61:1 light and 8.06:1 dark):

| Variant | Background | Ring contrast (hand-computed) | Needs |
|---|---|---|---|
| Light | page `#FAF8F5` | 9.10 | 3 (non-text) |
| Light | surface `#FFFFFF` | 9.64 | 3 |
| Light | `bg-brand-subtle` `#E8F3ED` | 8.48 | 3 |
| Light | `bg-brand-muted` `#D3EADD` (hero) | 7.61 | 3 |
| Light | G `#1B4D3E` on its plate `#D3EADD` | 7.61 | 3 |
| Dark | page `#121417` | 16.18 | 3 |
| Dark | surface `#1A1E22` | 14.70 | 3 |
| Dark | `#23372F` (hero, subtle surface) | 11.10 | 3 |
| Dark | G `#A8D9C2` on its plate `#23372F` | 8.06 | 3 |
| Small | Forest `#1B4D3E` with `#FAF8F5` G, rim against a white tab `#FFFFFF` (shape Forest vs white) | 9.64 | 3 |
| Small | rim `#FAF8F5` against a dark tab such as `#121417` | 17.40 | 3 |
| Small | G `#FAF8F5` on Forest `#1B4D3E` | 9.10 | 3 |

The plate itself is **not** relied on for contrast (plate `#D3EADD` against page `#FAF8F5` is about 1.20:1; dark plate against the dark page about 1.46:1). The ring carries the shape. Browser tab strips vary, so the small variant carries its own light rim. Not allowed: the light variant on any dark surface or the dark variant on any light surface; photos; gradients; tints other than the listed tokens; recolouring; rotating, stretching, outlining or adding shadow or glow.
3. **Clear space:** one quarter of the mark's height on every side (30 units in the 120-unit height). Nothing but the page background enters it. At 32px high that is 8px.
4. **Minimum sizes:** the light, dark and mono variants are used from **24px high** upward (footer 24px, header 32px). Below 24px high (favicon, 16 and 32px tab icons) only the small variant is used. The small variant is never used above 48px. The header mark is 32px high; the hero illustration (13.6) carries the mark at 132px high when shown at its natural 320px width.
5. **Header use with the wordmark:** the header's brand link contains the mark (32px high, decorative: `aria-hidden="true"`, `focusable="false"` if inline SVG; `alt=""` if an `img`) followed by the live text "GUARDIAN SUITE" 8px to its right, as 4.2 says. The wordmark is text in `text-subheading`, weight 700, letter-spacing 0.04em, `text-brand` colour (9.10 / 9.64 / 8.48 / 7.61 on the four light backgrounds; 11.74 / 10.67 / 8.06 dark, from L7 and D3), vertically centred on the mark. The link's accessible name is "Guardian Suite, home" (UX 05), which contains the visible words (2.5.3). The footer uses the same pattern at 24px (4.2, 5.3). The wordmark is not an image and not part of any SVG. The link target is at least 44px high.
6. **Provenance and metadata:** the files in `assets/` were written by hand from the owner's reference. The original JPEG carries C2PA data (intake check `docs/status/2026-11-24-design-assets-intake-check.md`); none of that is copied. The origin of the original (AI-assisted) still goes in the academic acknowledgments (milestone record, section 6), as before.
7. **Favicon:** use the small variant. Whether PNG fallbacks or touch icons are needed is open (13.8): producing them would need a tool, which Sable cannot decide.

### 13.4 Small-size simplification (summary)

The small variant removes the ring, the plate and the mouth (a 10-unit gap becomes about 1px at 16px and would only add noise), makes the G stroke 15 units instead of 8, fills the shield solid Forest Green, and adds a thin Warm Alabaster rim so the shape stays visible on dark tab strips. It keeps the apex, the shoulders, the rounded body and the G, so it is still recognisably the same mark.

### 13.5 Appearance control with the sun/moon icon (decision 4)

Compatible with the accessibility specification under the conditions Wren recorded in UX 05 section 4a (read, not edited). Visual rules:

1. Layout (replaces only the "one decorative glyph" sentence of 5.2; the native `select`, the three options and their order are unchanged). The visible word **"Appearance"** is a real label (`text-body`, weight 600, `text-primary`) before the select, never hidden at any width. The select is a 44px-high pill with a 2px `border-strong` outline, as in 5.2. The icon sits **inside the left padding of the select pill** (select `padding-inline-start` about 40px; icon 20px, 12px from the edge), is `pointer-events: none`, so pressing it does exactly what pressing the select does (UX 05 4a condition 4). Below 48em the label and the select may stack (label above); the icon stays with the select.
2. The icon follows the current choice: **sun** for "Light", **moon** for "Dark", **half-filled circle** for "Match my device" (Wren's Q15: the neutral shape Sable supplies). It changes instantly with the value, with no animation and no announcement.
3. Files (24 by 24 grid, 2px stroke, round caps and joins, `currentColor`, already `aria-hidden="true"` and `focusable="false"`; Sage inlines them): `assets/appearance-sun.svg` (circle plus eight rays, original drawing), `assets/appearance-moon.svg` (single crescent), `assets/appearance-device.svg` (ring with the left half filled). They are Sable's own drawings, not copied from any icon set.
4. The icon is purely decorative: no title, no alt, not a tab stop, no handler. The select's accessible name is exactly "Appearance". At 200 percent zoom and 320px the icon may be hidden to save width; the label never is (UX 05 4a condition 7). In forced-colors the icon uses `currentColor` and stays visible.
5. Colour: icon `text-brand` against the pill's background (9.10 / 9.64 / 8.48 / 7.61 light, 11.74 / 10.67 / 8.06 dark; decorative, but it meets 3:1 anyway).

### 13.6 Decorative illustration (decision 3)

**Decision: yes, two small illustrations, used in two places only.** They add warmth where the design would otherwise be bare (the home hero, which the owner's primary reference already decorates, and the empty history list, which is otherwise a text card) and they help older and anxious users feel the product is calm rather than clinical. Nothing else is illustrated: stage screens, results, errors, dialogs, the dropzone and the processing stage stay free of art. Both are flat shapes in the Warm & Wise palette, with no gradients, no glow, no shadows, no animation, no text, and none of the usual security imagery (no padlock, keyhole, circuit, matrix, binary, spy, hooded figure, magnifier, radar, laptop with warning).

| Asset | Where | Content | Appearances |
|---|---|---|---|
| `assets/illustration-hero-light.svg`, `assets/illustration-hero-dark.svg` (320 by 320) | Home hero, right column from 48em (as in the primary reference); hidden below 48em, as 5.5 says | Two soft concentric circles with the brand mark in the middle and two small plus signs and two rings as quiet accents. This is the owner's own composition (primary/homepage-light), redrawn flat | Light: circles `#E2F1E9`, `#BFE0CF`, accents `#1B4D3E`; dark: circles `#2B453A`, `#34584A`, accents `#A8D9C2`. Ring contrast against the inner circle: light 6.78, dark 6.98 (hand-computed). Decorative, so no contrast is required of the circles or accents |
| `assets/illustration-empty-light.svg`, `assets/illustration-empty-dark.svg` (240 by 180) | My assessments empty state (5.19), above the H2 "No saved assessments yet", max 15rem wide, centred | A soft circle behind three stacked cards, the front one with a dashed outline (an empty slot), and the same quiet plus and ring accents. No marks, scores or lines of text on the cards | Light: circle `#E8F3ED`, back cards outline `#A8D9C2`, front card dashed `#1B4D3E`; dark: circle `#23372F`, back cards `#34403A`, front card dashed `#A8D9C2` |

Rules for both:
1. Purely decorative: inline SVG gets `aria-hidden="true"` and `focusable="false"`; an `img` gets `alt=""`. They carry no information that is not in the text beside them, and the empty state must make sense with the illustration removed.
2. **Static.** No `animate`, no CSS animation or transition on them, in every setting. Reduced motion needs no special handling, because nothing moves.
3. **They never show fabricated results or privacy symbols:** no result states, scores, check marks, ticks, warning symbols, padlocks, "protected", "safe" or "secure" imagery, no cloud, no device-with-shield image. The brand mark in the hero is the logo, not a claim. The empty-state art contains no shield at all.
4. Theme: swap the light and dark file with the appearance setting (two `img` elements, the inactive one `display: none`, or inline SVG with tokens). An illustration is never recoloured by filters.
5. Not copied from any reference illustration: the laptop and leaf, the red alert triangle, the layered scanning shield and the shield-with-check are still not used (section 8).
6. Size: never upscaled beyond their natural width (320px hero, 15rem empty); no horizontal overflow at 320px (the hero art is hidden below 48em; the empty art scales down with `max-width: 100%`).
7. Removing either illustration must not change layout meaning; the hero grid collapses to one column as in 5.5.

### 13.7 Design assets for Sage, and the check before shipping

1. These SVG files are **design assets in `docs/design/ui/assets/`**. Sage copies them into `public/` later, when building (Orion assigns it). Sable does not copy them and writes no application code.
2. **Forge checks them before they ship** (13.9, criteria 46 to 52). Cipher is not asked to review them unless they are inlined into HTML by Sage (inline SVG is markup in the page; they contain no user data and no script).
3. If Sage changes the paths, the colours or the size rules, Sable reviews the change first.

### 13.8 Open questions

For Orion or Natty:
- Does Natty want the green "GU" two-tone wordmark of the original reproduced in the header? This addendum uses a one-colour live-text wordmark (13.2).
- Favicon raster fallbacks (PNG, touch icon) would need a tool or an export step, which is a tool or dependency decision for Orion and Natty (not Sable). The SVG favicon is ready to use; browser coverage of SVG favicons is not verified here.
- Natty to look at the rendered mark next to the original. Sable could not render it.

### 13.9 Acceptance criteria for the branding addendum (for Forge; Planned until built)

46. `docs/design/branding/guardian-suite-logo-original.jpeg` is unchanged (same SHA-256 as before this milestone, recorded by Forge).
47. No navy colour (for example `#0F2040` or any hue near it) appears in the UI, any asset in `assets/`, or the shipped favicon.
48. Every SVG in `assets/` is plain SVG text: it contains none of `<image`, `<script`, `<style`, `<foreignObject`, `<animate`, `<metadata`, `<title`, `<desc`, `<!--`, `<?xml`, `<!DOCTYPE`, `href`, `url(`, `data:`, `@import`, a font reference or `<text`; its only attribute namespace is `http://www.w3.org/2000/svg`; and it has no `id` beginning with an editor prefix, no editor namespace (inkscape, sodipodi, adobe, sketch), no `generator` string and no C2PA/XMP/RDF data (Forge greps the files and opens one in a text editor).
49. Every file in `assets/` is under 2 KB and loads in a browser with no network request (network capture is empty).
50. The mark variants render with: ring, G and plate in the colours of 13.2 (computed styles or pixel sampling), a visible mouth on the right of the ring in the light, dark and mono variants, and no pixel in `#0F2040`-like navy.
51. The mono variant renders in the current text colour when inlined, and in forced-colors mode both ring and G are visible.
52. The small variant is legible at 16 by 16 and 32 by 32 CSS px on a white and on a dark tab-strip background: the G and the shield outline are distinguishable (manual check, Forge records who and how).
53. The header and footer show the mark (32px and 24px high), clear space at least one quarter of the height, followed by the live-text "GUARDIAN SUITE"; the wordmark is real text (selectable), not an image; the link name is "Guardian Suite, home".
54. The mark is `aria-hidden` (or `alt=""`) in the header and footer and is never the only content of an unlabelled control.
55. The mark appears with the light variant only in the light appearance and the dark variant only in the dark appearance; no mark is below 24px high except the favicon; no glow, filter or drop shadow is applied to any mark or illustration (computed styles have no `filter` or `box-shadow` on them).
56. Each ring-and-G pair in 13.3 measures at or above 3:1 when recomputed with a tool; Forge records the tool and numbers. Any pair below 3:1 is a defect.
57. The Appearance control keeps the visible word "Appearance" at every width; the sun, moon or half-circle icon is inside or beside the select, is `aria-hidden`, is not a tab stop, has no handler, and switches with the selected value; the select's accessible name is exactly "Appearance" (this repeats UX-141c from the UX acceptance list for the icon-specific points).
58. The hero illustration appears only in the home hero from 48em, the empty illustration only in the My assessments empty state; neither appears in Upload, Preview, Processing, Result, Error, dialogs or the populated list.
59. Neither illustration contains an animation, text, a padlock, a check mark or a score; both are `aria-hidden` or `alt=""`; with the images removed the page text still makes sense.
60. Both illustrations have a light and a dark file used in the matching appearance; with `prefers-reduced-motion: reduce` they look identical to without it.
