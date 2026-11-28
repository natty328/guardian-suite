# 01 The Warm & Wise design system

Consolidated 2026-11-28 by Quill from [the visual specification](../../../docs/design/ui/warm-and-wise-visual-spec.md), sections 1 to 3, 5, 8 and 9. The specification is the authority; this note is a reading aid. Status: **Implemented** (the built interface follows it); not Verified.

## What it is

A visual identity for Guardian Suite and ScamShield in light and dark appearances. It is built for one inclusive interface (older adults, teenagers, busy adults, technically curious users, evaluators), with no age-specific variants. The spec states that no claim is made that it works better for any group; user testing is future work.

## The approved palette (unchanged by Sable)

| Role | Light | Dark |
|---|---|---|
| Page background | Warm Alabaster `#FAF8F5` | Deep Charcoal `#121417` |
| Text | Soft Charcoal `#1E201E` | derived `#EDF1EE` |
| Brand | Forest Green `#1B4D3E` | Soft Mint `#A8D9C2` |
| Accent | Soft Mint `#A8D9C2` | Muted Forest `#23372F` |

Soft Mint on Alabaster is only about 1.48:1, so in the light theme it is a fill or decoration colour, never text, icon or boundary.

## Tokens

Semantic names (suggested prefix `--gs-`): page and surface backgrounds, brand-subtle and brand-muted fills, neutral fill, primary and secondary text, brand text, brand fill with hover and pressed states, subtle and strong borders, focus ring, and three severity pairs (strong, worth, neutral). The full table is spec section 3.2. The built version is `public/css/tokens.css` (Sage's file).

**Severity colour intent.** "Strong warning signs" uses a muted brick, not alarm red. "Worth a closer look" uses dark amber. "Unable to assess" and "No specific warning signs identified" use neutral grey-green. **No green is used for any assessment state**, so nothing can look like a success or "safe" signal. Colour is never the only cue: each state also has text and a distinct icon shape.

## Typography, spacing, shape

- System font stacks only. No remote fonts. Root size is the browser default so user text-size settings are respected; sizes in `rem`. Body 17px, minimum anywhere 14px.
- Spacing on a 4px base. Container up to 70rem; reading pages up to a 45rem text column.
- Radius scale from 6px (tiny) to pill. Elevation is light: borders carry structure, and shadows never carry meaning.
- Both themes are complete designs, not inversions. User screenshots are never recoloured or dimmed by the theme.

## Components the spec covers

Buttons and links, header and navigation, footer, module cards, hero, page title and breadcrumb, upload area, privacy note pattern, image preview, processing stages, result headline per state, QR status row, findings and next steps, the two disclosures, incomplete-check notice, errors, dialogs and inline confirmation, the history list, and About, How it works and Resources pages. Section numbers 5.1 to 5.21 of the spec.

## Reference mapping and deliberate deviations

Spec section 8 maps each owner reference image to a component and lists where the build departs from it, with the reason. Examples of the kind of departure: the headline uses the engine's exact state string; the mock-up percentage bar and "just a few seconds" are not used; a cloud glyph on upload was replaced because it suggests remote upload; a check-mark style was avoided because it can read as "safe"; privacy sentences from the mock-ups were not copied (all privacy wording needs the owner's approval). Mock-ups are references, not requirements.

## What Wren decided that Sable adopted

Wave 2 reconciliation (spec section 9): three-choice Appearance control, flat disclosure layers, five real processing stages with text states, no animation in Processing, evidence labels, and the "Reset app data" button. Where the two specifications disagree on behaviour, Wren's text wins.

## What Forge recorded (2026-11-25 to 2026-11-26)

- **Tested, passed:** token contrast for 57 listed pairs, recomputed from the built stylesheet; reduced motion (no transitions or animations when reduced); static pages reflow at 1280, 640 and 320 px.
- **Tested, passed (automated only):** axe-core scan, 0 violations in 40 page, state and theme runs.
- **Tested, FAIL as emitted:** one target-size row (a breadcrumb "Home" link measured 41 by 44 px; it meets the 24 px WCAG minimum but not the 44 px design target).
- **NOTRUN:** focus-ring contrast against adjacent colours; screen reader. Accessibility verification is **incomplete**.

Sources: [combined verification, section 2.7](../../../docs/status/2026-11-25-combined-verification.md); [targeted verification, section 4](../../../docs/status/2026-11-26-targeted-verification.md). Forge notes that some product files changed after earlier runs, so earlier rows may describe an earlier state.
