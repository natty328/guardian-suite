# 03 Interaction, focus and announcements

Consolidated 2026-11-28 by Quill from [UX 05](../../../docs/design/ux/05-interaction-and-accessibility.md) and [08 acceptance criteria](../../../docs/design/ux/08-acceptance-criteria.md). Status: **Implemented** (spec built); **Tested, incomplete** (see the end). The spec **targets** WCAG 2.2 AA and does not claim it is met.

## Page structure

Every page has a "Skip to main content" link first, then a header with the logo link ("Guardian Suite, home"), the main navigation, and the Appearance control, then one `main` and a `footer`. One level-1 heading per page, no skipped levels, a unique title, and a page language. Tab order matches reading order.

## Where focus goes (selected rows from 05, section 2)

| Event | Focus goes to |
|---|---|
| File chosen (Upload to Preview) | The Preview heading |
| Processing finishes | The result headline |
| Processing fails | The error heading |
| Cancel during processing | The Preview heading |
| Open the Save dialog | The dialog title |
| Cancel or Escape in the Save dialog | "Save assessment" |
| Open the Reset dialog | "Cancel" (the least destructive control) |
| Open an inline delete question | "Keep it" |
| Open or close a disclosure | Stays on its button |
| Appearance change | Stays on the control |

Stage changes replace content, so the new content's heading receives focus (`tabindex="-1"`). Focus is never lost to the page body. Nothing in the page is sticky or fixed, so a focused control should not be hidden (WCAG 2.4.11 target).

## Live regions

Two regions exist from page load: a polite one (`role="status"`) and an assertive one (`role="alert"`). Messages are short and plain, never announced twice for one event, and not sent when focus already moves to the new content (WCAG 4.1.3; WR5). Examples: "Step N of 5: ..." as each stage starts; "Checking was stopped."; file rejections as alerts; "Assessment deleted."

## Dialogs

Native modal dialogs. The Save dialog has no acknowledgment checkbox (a Wren recommendation, [PREF], untested). Reset uses an alert-dialog pattern for a hard-to-undo action, with focus on Cancel. Escape cancels. The pattern follows the WAI-ARIA Authoring Practices modal-dialog page (WR6, summary-level).

## Accessible names

The visible label is contained in the accessible name (WCAG 2.5.3). Informative images have fixed text alternatives; decorative icons are hidden from assistive technology. Each canvas in the processing-steps view has a text alternative that says what it shows.

## What Forge recorded (2026-11-25 and 2026-11-26)

- **Tested, passed:** live-region roles and the five step announcements present; the alert region on a rejected file; skip link first; focus on the result headline; Save dialog focus on its title; delete moves focus to the next row; Reset dialog focus on Cancel; Escape returns focus to the opener; axe-core automated scan with 0 violations in 40 runs.
- **Tested, FAIL as emitted:** two strict focus-trap assertions (every Tab stop inside the dialog). Forge observed that Tab also passes through the browser's own interface, which is native modal-dialog behaviour, and did not loosen the assertion. The owner decides about the assertion. No element of the page behind the dialog received focus.
- **NOTRUN:** screen reader; manual keyboard walkthrough; focus-ring contrast against adjacent colours; real browser zoom and text-only zoom; the native file picker; any browser other than Chrome.

Sources: [combined verification, section 2.7](../../../docs/status/2026-11-25-combined-verification.md); [targeted verification, section 4](../../../docs/status/2026-11-26-targeted-verification.md). Accessibility verification is **incomplete**. The prepared [walkthrough](../../../docs/assignment/manual-accessibility-walkthrough.md) is the next step and is **Planned**.
