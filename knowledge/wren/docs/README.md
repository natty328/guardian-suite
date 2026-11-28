# Wren docs

Four notes consolidated from the existing UX specification (`docs/design/ux/`) and Wren's recorded sources. They summarize and link; the specification stays the authority. Written 2026-11-28 by Quill. Not test evidence.

| Note | Covers |
|---|---|
| [01-people-and-inclusive-design.md](01-people-and-inclusive-design.md) | Who the design serves; synthetic personas; one inclusive interface |
| [02-results-and-progressive-disclosure.md](02-results-and-progressive-disclosure.md) | Three layers, headline rules, untrusted text, processing stages |
| [03-interaction-focus-and-announcements.md](03-interaction-focus-and-announcements.md) | Keyboard order, focus moves, live regions, dialogs; Forge results |
| [04-consent-wording-and-calm-language.md](04-consent-wording-and-calm-language.md) | Save consent, wording classes, D4 status, words to avoid |

Related, not duplicated here: [human-factors research gaps](../../../docs/research/human-factors-research-gaps.md) (the owner asked for these to be recorded without new research) and [07 research basis](../../../docs/design/ux/07-research-basis.md).

## Knowledge gaps (named, not filled)

1. **No usability testing with real people.** Older adults, teenagers and assistive-technology users have not tested the interface or its wording. The age ranges are for design attention, not findings. Testing needs the owner's approval.
2. **No peer-reviewed HCI evidence was read** for older adults or teenagers, and no NIST publication. No decision rests on either.
3. **Apple HIG was not read** (WR1). Only principle names were used.
4. **WCAG 2.2 was read in part** (first 100,000 of about 269,700 characters, through a summarizing tool). Levels for 3.3.1, 3.3.4, 3.2.2 and 4.1.2 were not printed in the portion read: **[UNCONFIRMED]**. All other sources are summary-level.
5. **Warning-design evidence transfers by assumption.** The field study (WR11) is about browser security warnings; applying it to a results screen is an assumption, and it says nothing about habituation.
6. **The phishing-advice source is marked archived** (WR12, CISA). The "why these signs matter" text must be re-sourced to a current official page before it is called final. This is also an open item for Cipher and Quill.
7. **The Save checkbox question** (notice plus button versus acknowledgment checkbox) is a design judgment with no source read on it (R15 in 07). It is an assumption to be tested.
8. **No screen-reader or manual keyboard result exists.** Accessibility verification is incomplete. The [walkthrough](../../../docs/assignment/manual-accessibility-walkthrough.md) is prepared for the owner.
9. **The attempted WCAG supplemental page returned HTTP 404** (WR13) and was not used.
