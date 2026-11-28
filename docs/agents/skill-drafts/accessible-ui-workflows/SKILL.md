---
name: accessible-ui-workflows
description: Use when building, reviewing, testing, or documenting UI screens (upload, progress, results, errors, Processing steps panel, Saved results, Reset). Targets WCAG 2.2 AA.
---

<!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->

# Accessible UI workflows (target: WCAG 2.2 AA)

Say "targets WCAG 2.2 AA", never "meets", until Forge has verified it with automated and manual checks.

## Build checklist (Sage)
- [ ] Semantic HTML: landmarks, headings in order, real buttons and inputs.
- [ ] Every control has an accessible name. Form fields have visible labels.
- [ ] Everything works by keyboard alone: file picker, drag-and-drop alternative, Save, Delete, Reset, Clear.
- [ ] Visible focus indicator. Logical tab order. No keyboard traps.
- [ ] Focus moves on purpose: to results when ready, to the error message when it appears, back to a sensible place after a dialog closes.
- [ ] Live regions: progress and completion in a polite region, errors in an assertive region (or `role="alert"`). Messages are short and plain.
- [ ] Each canvas in the Processing steps panel has a text alternative. Name the step ("grayscale version") and say what it shows. A QR outline is described in text.
- [ ] Color is never the only signal. Check contrast. Respect `prefers-reduced-motion`.
- [ ] Touch targets are large enough on small phones. Layout works from phone to desktop.
- [ ] Confirm dialog for "Reset app data" is keyboard and screen reader friendly.
- [ ] Partial results state clearly what succeeded, what failed, and that the check is incomplete.
- [ ] OCR/QR text is shown with `textContent` (see safe-plain-text-rendering).
- [ ] Calm wording. Signs, not verdicts. No alarmist urgency.

## Test plan (Forge)
- Automated: an accessibility checker (for example axe-core) needs Natty's approval before it is added.
- Manual keyboard pass: all workflows, no mouse.
- Manual screen reader pass: name the reader, browser, and OS.
- For each manual check, record who did it, the method, and the observed result. If a required check was not done, mark accessibility verification incomplete and list what is missing.

## Docs (Quill)
User docs and in-app text must agree. Every accessibility claim links Forge's evidence, or is labeled a target.

## Inputs and outputs
- In: a screen or component. Out: checklist result, or a Forge evidence file.

## Links
- ADR-0001 checkpoints 5, 9; knowledge/sage/, knowledge/forge/, knowledge/quill/
