# Visual design knowledge (Sable)

**Status: Implemented (documentation).** This folder consolidates what Sable's visual specification already says, with its recorded sources. Updated 2026-11-28 by Quill from existing files only; no new research was done and no new source was fetched. The specification it summarizes was written as **Planned** on 2026-11-24. The application has since been built from it. Forge has recorded some results (listed per note). **Nothing here is Verified.**

**Owner:** Sable, UI and visual design specialist. Sable is **design-specification only**: it writes specifications in `docs/design/ui/`, not application code, tests or evidence. The visual direction stays **Warm & Wise**. Apple Human Interface Guidelines were used as principle names only, never as a theme.

**Status words.** *Verified* means Forge marked it, with the exact command and real output in `docs/status/`. Nothing in this folder is verified. Accessibility statements are targets ("targets WCAG 2.2 AA"), never claims.

## Contents

| File | What it is | Status |
|---|---|---|
| [sources.md](sources.md) | Sources actually consulted, with version, date checked and confidence. Includes what was **not** read | Implemented; WCAG entry is summary-level, **[UNCONFIRMED]** |
| [docs/README.md](docs/README.md) | Index of the three notes and the list of knowledge gaps | Implemented |
| [docs/01-warm-and-wise-design-system.md](docs/01-warm-and-wise-design-system.md) | Palette, tokens, type, spacing, severity treatment, theme rules | Implemented (spec); parts **Tested** |
| [docs/02-contrast-focus-targets-and-motion.md](docs/02-contrast-focus-targets-and-motion.md) | How contrast was computed, focus ring, target size, motion, and what Forge recorded | Implemented (spec); **Tested, mixed** |
| [docs/03-brand-mark-and-assets.md](docs/03-brand-mark-and-assets.md) | Logo adaptation, the eleven design-asset SVGs, decisions and open questions | Implemented (assets); not rendered or checked by Sable |
| [examples/README.md](examples/README.md) | Index of the two examples | Implemented |
| [examples/01-tokens-and-focus-css/](examples/01-tokens-and-focus-css/README.md) | The specification's own illustrative CSS, copied unchanged | **Untested** |
| [examples/02-brand-assets/](examples/02-brand-assets/README.md) | Index of the real SVG assets, linked in place | Implemented; not rendered by Sable |

## Where the work is

- Visual specification: [docs/design/ui/warm-and-wise-visual-spec.md](../../docs/design/ui/warm-and-wise-visual-spec.md)
- Design assets: [docs/design/ui/assets/](../../docs/design/ui/assets/)
- Owner design references and the original logo: `docs/design/references/`, `docs/design/branding/` (owner-supplied; mockups are references, not requirements)
- Wren's companion UX specification (flows, interaction, wording): [docs/design/ux/](../../docs/design/ux/README.md)

## Skills Sable uses

From the roster ([docs/agents/roster.md](../../docs/agents/roster.md)): `design-specification`, `accessible-ui-workflows`, `safe-plain-text-rendering`, `source-recording`, `approval-and-escalation-gate`. Changes to skills are governance steps.

## Related

- Shared index: [knowledge/README.md](../README.md)
- Neighbours: [sage](../sage/README.md) (builds from these specs), [wren](../wren/README.md) (UX and accessibility)
- Decisions: [ADR-0001](../../docs/adr/0001-scamshield-mvp-architecture.md) (Accepted)

## Rules that apply here

Design specification only: no application code, no tests, no evidence files. Keep Warm & Wise. Describe signs, never verdicts. Synthetic data only. No external fonts, assets or services without the owner's approval; the specification uses system font stacks and local SVGs only. Record each outside source in [sources.md](sources.md) with title, URL, version and date checked.
