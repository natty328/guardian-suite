---
name: design-specification
description: Use when writing or reviewing a UI or UX design specification in docs/design/ for Sage to implement and Forge to verify. Defines the required sections, states, accessibility targets and wording rules. Specifications only, no application code.
---

# Design specification (docs/design/)

Sable (UI) and Wren (UX and accessibility) write specifications. Sage implements. Forge verifies. A specification is Planned until it is built. It is never Verified.

## Principles
- Preserve the approved Warm & Wise visual identity. Never replace it with an Apple-themed interface.
- Apple Human Interface Guidelines are principles to learn from (clarity, consistency, user control), not a theme. Do not copy Apple fonts, icons or components.
- Target WCAG 2.2 AA and follow W3C WAI guidance. Say "targets", never "meets", until Forge has verified it.
- Calm, plain wording. Signs, not verdicts. No alarmist color or urgency.
- No remote fonts, icon sets, CDNs or embeds. Use system fonts or assets already in the project. Anything else goes to Orion for Natty.

## Required sections
1. Purpose, and the people it serves (name the age and ability ranges considered).
2. Scope, and what is not covered.
3. Every screen or component, with every state: empty, loading, success, partial (what succeeded, what failed, and that the check is incomplete), error, disabled.
4. Exact wording. Privacy wording is a draft until Natty approves it. Do not say images stay on the device until Forge has verified it.
5. Layout and responsive behavior from small phone to desktop.
6. Visual details by reference to the design system (tokens, spacing, type scale). Add new tokens to the design system specification, not per screen.
7. Interaction: keyboard order, focus behavior, announcements (live regions), touch target size, reduced motion.
8. Accessibility targets: the WCAG 2.2 criteria that apply (for example 2.5.7 Dragging Movements for drag-and-drop upload, 2.5.8 Target Size (Minimum), 2.4.11 Focus Not Obscured (Minimum)). Confirm each number against the official WCAG 2.2 text and record the source in your sources.md.
9. Acceptance criteria: numbered, observable, checkable by Forge (automated or manual). None may depend on judgment alone.
10. Open questions for Orion or Natty.

## Rules
- Write only in docs/design/ (Sable: ui/, Wren: ux/).
- Example code or CSS is illustrative, labeled "untested", and is not application code.
- Synthetic example data only.
- Record every source in knowledge/<your-agent-id>/sources.md.

## Handoff
Orion passes the finished specification to Sage. Forge checks the acceptance criteria. Report any mismatch between specification and code to Orion.
