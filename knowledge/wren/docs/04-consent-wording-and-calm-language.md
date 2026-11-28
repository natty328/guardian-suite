# 04 Consent, wording classes and calm language

Consolidated 2026-11-28 by Quill from [UX 04](../../../docs/design/ux/04-save-and-my-assessments.md), [UX 06](../../../docs/design/ux/06-proposed-wording.md) and the owner's [D4 decision](../../../docs/privacy/d4-owner-decision-2026-11-25.md). Status: **Implemented** (spec built). This note does not approve or release any wording. **Only the owner's exact approval counts, and approval is not verification.**

## Save consent

Nothing is saved until the person chooses Save assessment and then Save locally. The dialog says what is kept, what is not kept, where it is stored, and how to delete it. Deleting one saved assessment is designed to take the same number of steps as saving one (two); a manual check of this is not recorded. A saved record has ten fixed fields and no image, file name, text read or link contents (Nexus's schema; the spec stays inside it).

Wren recommended against an acknowledgment checkbox: for local, deletable records a clear notice plus a button was judged to add less friction. That is a design preference with no source read on the specific question (R15), so it is an assumption to be tested.

## Four kinds of data, never blurred

Every privacy sentence names only the kind it is about: (1) saved assessment data, only after Save; (2) the appearance preference (`guardian-suite.appearance`), separate from saved data and kept by Reset; (3) temporary processing data held in memory while the page is in use; (4) browser-level traces that the app does not control.

## Wording classes

| Class | Meaning |
|---|---|
| E | Engine output, shown verbatim, never reworded |
| A | Already approved by the owner, shown verbatim |
| P | Privacy or storage wording: **Approved**, **Conditionally approved** (verification pending) or **Held** |
| T | Ordinary interface copy; makes no privacy claim |

## D4 status (from the owner's decision, 2026-11-25 and 2026-11-26)

- **Approved:** for example P1a ("Assessments are not saved automatically."), the Save dialog title and introduction, P4, P4b, P5, P8, the Reset helper text and the QR caption.
- **Conditionally approved** (wording approved; shipping depends on a named verification): P3-where2 (shared browser profiles), P14 (Reset waiting for other copies), P11-3 (temporary data cleared on new scan), P9blocked, P4c (failed Undo), P9b (history cannot be opened), Res-intro (non-clickable addresses and the curated-links statement). Forge recorded targeted results for several of these in the 2026-11-26 report (P14, P9blocked, P4c and P9b rows passed in the scenarios run). Whether each is **released** is the owner's decision; this note does not mark any as released.
- **Held:** **P1b and P12**, the processing-location and network statements. No absolute claim that images never leave the device, that no network traffic occurs, or that all processing-location guarantees are established may appear.

## Calm, plain language

- Describe **signs**, never verdicts. Words that must not appear in interface text are listed in 06, section 7. Do not use "safe" or "fraud" as a verdict.
- No urgency, countdowns or blame. First person ("We couldn't ...") is acceptable where approved.
- Explain, don't lecture. State consequences before an action (cognitive guidance, WR7).
- Browser-level limits are stated plainly: "Your browser may keep traces outside the app's control; browser site settings can clear more." No claim of secure erasure.

## Known limits recorded in this area

- A Reset that must wait for another open copy keeps its waiting state in memory only. After a full reload, the person sees the more general "may be preventing access" message instead (D-1 in the 2026-11-26 report, **accepted by the owner as a v1 limitation**).
- If a save cannot be confirmed, the message says so and asks the person to check My assessments first; saving again could create a duplicate.
