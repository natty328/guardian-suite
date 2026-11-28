# Example 02: the design asset files

**Status: Implemented.** These files exist in [docs/design/ui/assets/](../../../../docs/design/ui/assets/). They are linked here, not copied. Sable wrote them by hand from the owner's reference. Sable had no renderer, so the shapes were checked only by hand arithmetic; Quill has not rendered them either. Descriptions are from spec section 13 ([visual specification](../../../../docs/design/ui/warm-and-wise-visual-spec.md)).

| File | Use |
|---|---|
| [guardian-suite-mark-light.svg](../../../../docs/design/ui/assets/guardian-suite-mark-light.svg) | The mark in the light appearance (default) |
| [guardian-suite-mark-dark.svg](../../../../docs/design/ui/assets/guardian-suite-mark-dark.svg) | The mark in the dark appearance |
| [guardian-suite-mark-mono.svg](../../../../docs/design/ui/assets/guardian-suite-mark-mono.svg) | One-colour use (forced colours, print); works inline only, because it relies on `currentColor` |
| [guardian-suite-mark-small.svg](../../../../docs/design/ui/assets/guardian-suite-mark-small.svg) | Favicon and anything under 24px high |
| [illustration-hero-light.svg](../../../../docs/design/ui/assets/illustration-hero-light.svg), [illustration-hero-dark.svg](../../../../docs/design/ui/assets/illustration-hero-dark.svg) | Home hero art, from 48em wide; decorative |
| [illustration-empty-light.svg](../../../../docs/design/ui/assets/illustration-empty-light.svg), [illustration-empty-dark.svg](../../../../docs/design/ui/assets/illustration-empty-dark.svg) | Empty My assessments list; decorative |
| [appearance-sun.svg](../../../../docs/design/ui/assets/appearance-sun.svg), [appearance-moon.svg](../../../../docs/design/ui/assets/appearance-moon.svg), [appearance-device.svg](../../../../docs/design/ui/assets/appearance-device.svg) | Icons beside the "Appearance" label: sun for Light, moon for Dark, half-filled circle for "Match my device" |

Copies the app serves are in `public/assets/`. If a copy and its source differ, report it to Orion rather than assuming which is right.

## What a reviewer should look for (from spec 13.9, **Planned** checks)

Plain SVG text only, with no script, style element, metadata, title, comment, external reference, editor namespace or generator string; each file under 2 KB; loads with no network request. The AI-assisted origin of the original logo is recorded in the README and will be confirmed by the owner. Embedded metadata on the owner's reference images (not on these SVGs) is a separate publication-readiness item.
