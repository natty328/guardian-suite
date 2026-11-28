# 03 Brand mark and design assets

Consolidated 2026-11-28 by Quill from the branding addendum (section 13) of the [visual specification](../../../docs/design/ui/warm-and-wise-visual-spec.md) and from [sources.md](../sources.md) (SB7 to SB9). Status: **Implemented** (the SVG files exist and the app uses copies). **Not rendered or checked by Sable**; shapes were verified only by hand arithmetic.

## The owner's four decisions (2026-11-24)

1. The navy background in the reference logo was conceptual, not a brand requirement. No navy anywhere. Keep the G-shield identity, adapted to light and dark. Keep the original reference file untouched.
2. A faithful, clean vector adaptation is approved (a refinement, not a redesign).
3. An optional decorative illustration is approved if sophisticated, understated and cohesive: no generic AI look, heavy gradients, glow, stereotypical cybersecurity imagery or complexity.
4. Keep the sun and moon icon beside the visible "Appearance" label if compatible with the accessibility specification.

These are quoted by Orion in the task and recorded as SB7; the owner's own words are the authority.

## What the mark keeps and changes

Kept: the shield silhouette (centred apex, slanted shoulders), the open mouth on the right with the crossbar, a second smaller G inside, and the proportions. Changed (refinements only): no navy field, no glow, one flat colour instead of a bevel, a solid geometric inner G instead of a hairline, and the wordmark as live text in one colour instead of a two-tone image. The original is `docs/design/branding/guardian-suite-logo-original.jpeg`; it is an owner reference and carries C2PA provenance data. The AI-assisted origin of the original belongs in the academic acknowledgments (the README does this in general terms; the owner will confirm the details).

## Usage rules (summary of spec 13.3 and 13.4)

- Light, dark and mono variants from 24px high upward; the small variant for the favicon and anything under 24px, never above 48px.
- Clear space of one quarter of the mark's height on every side.
- Not allowed: the light variant on dark surfaces or the reverse, gradients, recolouring, rotating, stretching, shadow or glow.
- In the header the mark is decorative (`aria-hidden`), followed by the live text "GUARDIAN SUITE"; the link's accessible name is "Guardian Suite, home".

## The eleven asset files

All are hand-written plain SVG in `docs/design/ui/assets/`: no raster, script, style element, metadata or external reference. See the [examples index](../examples/02-brand-assets/README.md) for the list.

## Illustrations and icons

Two small flat illustrations in two places only (the home hero and the empty My assessments list). They are static, decorative, and show no results, scores, check marks, padlocks or "protected" imagery. Appearance icons (sun, moon, half-filled circle for "Match my device") are Sable's own drawings, not copied from an icon set.

## Open questions recorded in the spec (13.8)

- Whether the owner wants the two-tone "GU" wordmark of the original.
- Favicon raster fallbacks (a tool or export decision, not Sable's).
- The owner comparing the rendered mark with the original.

## Forge checks that apply

Criteria 46 to 52 in the spec (original unchanged, no navy, plain-text SVG with no metadata, small file size, no network requests). The Forge evidence read for this note records an **intake check** of the design assets ([2026-11-24-design-assets-intake-check.md](../../../docs/status/2026-11-24-design-assets-intake-check.md)); Quill has not confirmed that all of criteria 46 to 52 were run, so they are listed here as **Planned** checks until a report says otherwise. The 2026-11-28 publication verification will also check embedded image metadata.
