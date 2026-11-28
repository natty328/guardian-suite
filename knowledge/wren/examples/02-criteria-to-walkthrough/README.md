# Example 02: from acceptance criteria to a manual walkthrough

**Status: Implemented; not run.** Wren's [acceptance criteria](../../../../docs/design/ux/08-acceptance-criteria.md) mark each check as A (automatable) or M (manual). Section 11 of that file lists seven manual walk-throughs. The [prepared walkthrough](../../../../docs/assignment/manual-accessibility-walkthrough.md) turns the keyboard and screen-reader ones into a checklist for the owner. It is **Planned** and has not been performed. This table shows the mapping so a reader can see where each manual criterion lands. Criterion ids are Wren's.

| Criteria (08) | What they check | Walkthrough section |
|---|---|---|
| UX-001, UX-140, UX-141 | Skip link first, Tab order, visible focus, no trap outside dialogs | A1 |
| UX-010, UX-012, UX-014 | Choosing an image by keyboard, preview before processing, rejection messages | A3 |
| UX-034, UX-035 | Cancel works; focus lands on the result headline | A3 |
| UX-081, UX-084, UX-085 | Save dialog focus, containment, Escape, confirmation, Undo | A4 |
| UX-102, UX-104, UX-105, UX-108 | Row buttons, inline delete focus, Reset dialog focus | A4 |
| UX-143 | 200% zoom and 320 px width | A5 |
| UX-033, UX-148 | Step announcements, no repeated messages, live regions | B2 |
| UX-070, UX-149 | Text alternatives for processed images and decorative icons | B1, B2 |
| UX-062, UX-060 | Untrusted text blocks are labelled and are not links | A3, B2 |

## Gaps

- Walk-throughs 4 to 7 in 08 section 11 (each engine state with fixtures, failure paths, hostile strings, both appearances) are only partly covered by the prepared sheet. Automated runs cover some of them (see Forge's reports); no manual run is recorded.
- Criterion UX-003 (footer contains How it works, Resources and About) differs from the built footers, which show two links; Forge recorded this as O-3 in the combined verification. The walkthrough asks the tester to record what they see.
