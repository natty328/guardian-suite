# Guardian Suite UX and accessibility specification (Wren)

**Status: Planned.** This is a design specification. Nothing here is built, and nothing is Verified. Only Forge's recorded evidence in `docs/status/` can verify anything. Accessibility statements say "targets WCAG 2.2 AA", never "meets".

Owner: Wren. Date written: 2026-11-24. Milestone: `docs/milestones/2026-11-24-guardian-suite-scamshield-implementation-brief.md` (wave 1, runs in parallel with Sable). Sable owns tokens and visual components (`docs/design/ui/`). Wren owns flows, information hierarchy and interaction. Wren writes no application code.

## 1. Purpose and the people it serves

Help a person who has seen a suspicious message understand what the check found, what it could not determine, and what they can do next, without pressure, blame or jargon. Give them clear choices (save, delete, start again, stop) and make deleting no harder than saving.

Ranges considered (one inclusive interface, no age-specific modes, as the brief requires):

| Group | What the design pays attention to |
|---|---|
| Teenagers (about 13 to 17) | Private by default, no lecturing, no "monitoring" feel, efficient steps, plain non-patronizing words |
| Adults 18 to 64, including busy or tired people | Result and next step in the first screen of content, few steps, optional depth |
| Older adults (about 65 and over) | Large readable text, large targets, predictable navigation, clear recovery from mistakes, no jargon, no implication of incapability |
| Blind and low-vision people (screen reader, magnification, 200% zoom, high contrast) | Semantic structure, focus management, live regions, text alternatives, reflow |
| Keyboard-only, switch and voice users; people with tremor or limited dexterity | Full keyboard operation, large well-spaced targets, no drag-only actions |
| People with cognitive or learning differences, and anxious or stressed users | One main task per screen, plain words, no time pressure, consequences stated before actions, easy undo |

Synthetic personas used for scenarios only (not real people, no real users recruited): Margaret, 72, uses a large-text setting on a tablet; Dev, 16, on a phone, privacy-minded; Priya, 38, busy, quick glance on a laptop; Tomas, 29, screen-reader user with keyboard. Nothing in this specification claims the design is proven better for any age group. That needs usability testing with representative people, which needs Natty's approval (see `09-coordination-and-open-questions.md`).

## 2. Scope

Covered: flows and states from Home to ScamShield (upload, preview, processing, results), save consent, My assessments (list, record detail, delete one, delete all), New scan, error and recovery paths, About, How it works, Resources; progressive disclosure layers 1 to 3; interaction, focus, live regions, targets, zoom, motion; the save-consent checkbox question; handling of untrusted text; proposed wording; numbered acceptance criteria.

Not covered: visual tokens, colors, type scale, icons, component styling (Sable); application code (Sage); storage code or schema (Nexus; this spec stays inside the approved 10-field allow-list); engine behavior (frozen); test execution and evidence (Forge); security rules (Cipher); final user documentation (Quill); QR Guardian, PrivacyLens and RedactRight beyond a "Coming soon" card.

## 3. Files

| File | Contents |
|---|---|
| [01-flows-and-states.md](01-flows-and-states.md) | Flow map, every screen and state, pages (About, How it works, Resources) |
| [02-results-and-disclosure.md](02-results-and-disclosure.md) | Layers 1 to 3 per engine state and QR status, headline mapping, untrusted vs trusted text |
| [03-processing-and-errors.md](03-processing-and-errors.md) | Real pipeline stages, cancel, error and partial states |
| [04-save-and-my-assessments.md](04-save-and-my-assessments.md) | Save consent, checkbox recommendation, history, delete one, Reset app data |
| [05-interaction-and-accessibility.md](05-interaction-and-accessibility.md) | Keyboard, focus, live regions, names, targets, zoom, motion, WCAG 2.2 criteria |
| [06-proposed-wording.md](06-proposed-wording.md) | All wording with status. Privacy wording is PROPOSED, pending Natty (D4) |
| [07-research-basis.md](07-research-basis.md) | Short evidence table with labels |
| [08-acceptance-criteria.md](08-acceptance-criteria.md) | Numbered criteria for Forge, plus manual check list |
| [09-coordination-and-open-questions.md](09-coordination-and-open-questions.md) | Notes for Orion and Sable, open questions |

## 4. Conventions used in these files

Each design point carries one label: **[REQ]** requirement (a standard, the brief, a Natty decision or a frozen contract), **[EMP]** empirical finding from published research, **[GUIDE]** established design guidance, **[PREF]** Wren's design preference, **[ASSUME]** assumption needing future human validation.

Wording classes: **E** frozen engine output, shown verbatim, never reworded. **A** wording Natty already approved (storage proposal sections 6 and 7), shown verbatim. **P** privacy or storage wording, "PROPOSED — pending Natty approval (D4)", not to be shipped until approved. **C** ordinary interface copy proposed by Wren for Sage, reviewed by Quill; it makes no privacy claim.

## 5. Precedence

When sources conflict, the brief's order applies: (1) security, privacy and frozen-engine correctness, (2) accessibility and usability, (3) actual functional behavior, (4) fidelity to the visual direction, (5) cross-module consistency, (6) convenience. Mockups are references, not requirements. Where this spec departs from a mockup, `09-coordination-and-open-questions.md` lists it.
