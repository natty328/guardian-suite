# Sable docs

Three notes consolidated from the existing specification (`docs/design/ui/warm-and-wise-visual-spec.md`) and Sable's recorded sources. They summarize and link; the specification stays the authority. Written 2026-11-28 by Quill. Not test evidence.

| Note | Covers |
|---|---|
| [01-warm-and-wise-design-system.md](01-warm-and-wise-design-system.md) | Palette, colour tokens, type, spacing, severity treatment, themes |
| [02-contrast-focus-targets-and-motion.md](02-contrast-focus-targets-and-motion.md) | Contrast method, focus indicator, target size, reduced motion; what Forge recorded |
| [03-brand-mark-and-assets.md](03-brand-mark-and-assets.md) | The G-shield adaptation, usage rules, illustrations, appearance icons |

## Knowledge gaps (named, not filled)

These are things the existing material does not establish. No note invents them.

1. **No official source has been read in full.** The WCAG 2.2 entry (SB2) was read through a summarizing fetch tool; about the last 20,000 of roughly 270,000 characters were not read. Apple HIG (SB1) and W3C WAI guidance (SB3) were not consulted. Criteria numbers and levels in these notes are **[UNCONFIRMED]** until read directly. SB6 (SC 3.2.6) is unconfirmed.
2. **Contrast ratios were first computed by hand.** Forge later recomputed 57 listed pairs from the built stylesheet (recorded as PASS, 2026-11-25). Forge did **not** run the focus-ring contrast against adjacent colours (NOTRUN). The mark and illustration ratios in the branding addendum have no Forge recomputation in the files Quill read for this consolidation (Quill did not search every report).
3. **The SVG assets were never rendered by Sable** (no renderer available). The shapes were checked only by hand arithmetic. The owner has not recorded a side-by-side comparison with the original logo.
4. **No user testing.** Nothing shows the design suits any age group. The spec says so itself.
5. **Pipeline facts in the spec** (stage ids, previews, no real progress fractions) came second-hand from Vera and Atlas by code reading (SB5, **[UNCONFIRMED]**, not tested by Sable).
6. **No design-system documentation beyond the spec.** There is no separate component library, token file for designers, or illustration process note. The built tokens live in `public/css/tokens.css`, owned by Sage.
7. **Favicon fallbacks (PNG, touch icon)** and SVG favicon browser coverage: open question 13.8 in the spec.
8. **Origin details of the original logo** (AI-assisted) are for the owner to confirm; Quill has not verified them.
