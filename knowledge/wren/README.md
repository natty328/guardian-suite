# UX and accessibility knowledge (Wren)

**Status: Implemented (documentation).** This folder consolidates what Wren's UX specification already says, with its recorded sources. Updated 2026-11-28 by Quill from existing files only; no new research was done and no new source was fetched. The specification (`docs/design/ux/`, files 01 to 09) was written as **Planned** on 2026-11-24. The application has since been built from it, and Forge has recorded some results (listed per note). **Nothing here is Verified.**

**Owner:** Wren, UX design and accessibility specialist. Wren is **design-specification only**: it writes specifications, not application code, tests or evidence. The direction stays **Warm & Wise**. Apple Human Interface Guidelines were used as principle names only, never as a theme.

**Status words.** *Verified* means Forge marked it, with the exact command and real output in `docs/status/`. Accessibility statements are targets ("targets WCAG 2.2 AA"), never claims. Accessibility verification is **incomplete**: the screen-reader and manual keyboard checks have not been done.

## Contents

| File | What it is | Status |
|---|---|---|
| [sources.md](sources.md) | Sources read (WR1 to WR13), with version, date checked and confidence | Implemented; mostly summary-level, marked where **[UNCONFIRMED]** |
| [docs/README.md](docs/README.md) | Index of the four notes and the list of knowledge gaps | Implemented |
| [docs/01-people-and-inclusive-design.md](docs/01-people-and-inclusive-design.md) | Who the design serves and how | Implemented (spec) |
| [docs/02-results-and-progressive-disclosure.md](docs/02-results-and-progressive-disclosure.md) | The three layers, headline rules, untrusted text | Implemented (spec); parts **Tested** |
| [docs/03-interaction-focus-and-announcements.md](docs/03-interaction-focus-and-announcements.md) | Keyboard order, focus, live regions, dialogs; what Forge recorded | Implemented (spec); **Tested, incomplete** |
| [docs/04-consent-wording-and-calm-language.md](docs/04-consent-wording-and-calm-language.md) | Save consent, wording classes, D4 status, words to avoid | Implemented (spec) |
| [examples/README.md](examples/README.md) | Index of the two examples | Implemented |
| [examples/01-wording-classes/](examples/01-wording-classes/README.md) | Real approved strings, classified | Implemented; not run |
| [examples/02-criteria-to-walkthrough/](examples/02-criteria-to-walkthrough/README.md) | How the specification's criteria map to the manual walkthrough | Implemented; the walkthrough is **Planned** |

## Where the work is

- UX specification: [docs/design/ux/](../../docs/design/ux/README.md). Open questions and the wave 2 resolution log: [09](../../docs/design/ux/09-coordination-and-open-questions.md).
- Visual specification (Sable): [docs/design/ui/](../../docs/design/ui/warm-and-wise-visual-spec.md).
- Owner wording decisions: [docs/privacy/](../../docs/privacy/d4-owner-decision-2026-11-25.md). Items P1b and P12 are **held**.
- Manual walkthrough for the owner: [docs/assignment/manual-accessibility-walkthrough.md](../../docs/assignment/manual-accessibility-walkthrough.md) (**Planned**, not yet performed).

## Skills Wren uses

From the roster ([docs/agents/roster.md](../../docs/agents/roster.md)): `design-specification`, `accessible-ui-workflows`, `safe-plain-text-rendering`, `source-recording`, `approval-and-escalation-gate`. Changes to skills are governance steps.

## Related

- Shared index: [knowledge/README.md](../README.md)
- Neighbours: [sage](../sage/README.md) (builds from these specs), [sable](../sable/README.md) (visual design)
- Decisions: [ADR-0001](../../docs/adr/0001-scamshield-mvp-architecture.md) (Accepted)

## Rules that apply here

Design specification only: no application code, no tests, no evidence files. Keep Warm & Wise. Describe signs, never verdicts. Synthetic data only. Privacy wording for users needs the owner's approval of the exact text. Record each outside source in [sources.md](sources.md) with title, URL, version and date checked.
