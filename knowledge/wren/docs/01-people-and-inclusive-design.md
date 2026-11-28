# 01 People and inclusive design

Consolidated 2026-11-28 by Quill from [UX README sections 1 and 2](../../../docs/design/ux/README.md) and [07 research basis](../../../docs/design/ux/07-research-basis.md). Status: **Implemented** (the build follows the spec); no user testing exists.

## The purpose

Help a person who has seen a suspicious message understand what the check found, what it could not determine, and what they can do next, without pressure, blame or jargon. Give clear choices (save, delete, start again, stop) and make deleting no harder than saving.

## One interface, many people

The brief requires one inclusive interface and no age-specific modes. The spec pays attention to these ranges:

| Group | What the design attends to |
|---|---|
| Teenagers (about 13 to 17) | Private by default, no lecturing, no monitoring feel, efficient steps |
| Adults, including busy or tired people | Result and next step in the first screen of content, few steps, optional depth |
| Older adults (about 65 and over) | Large readable text, large targets, predictable navigation, clear recovery, no jargon, no implication of incapability |
| Blind and low-vision people | Semantic structure, focus management, live regions, text alternatives, reflow, zoom |
| Keyboard-only, switch and voice users; people with tremor | Full keyboard operation, large well-spaced targets, no drag-only actions |
| People with cognitive or learning differences, anxious or stressed users | One main task per screen, plain words, no time pressure, consequences stated before actions, easy undo |

**These are ranges for design attention, not findings.** The spec states that nothing shows the design is better for any age group; that needs usability testing with representative people, which needs the owner's approval.

## Synthetic personas (scenarios only, not real people)

Margaret, 72, uses a large-text setting on a tablet. Dev, 16, on a phone, privacy-minded. Priya, 38, busy, a quick glance on a laptop. Tomas, 29, a screen-reader user with a keyboard. No real users were recruited.

## Design points that follow

- No countdowns, urgency or blame; calm first-person voice where the owner approved it ("We couldn't ...").
- Targets of at least 44 by 44 CSS px as a design target; WCAG 2.2's 24 px minimum is the floor.
- A single-pointer alternative to dragging (WCAG 2.5.7): the file picker is a real button.
- Consequences are stated before actions (cognitive guidance, WR7, a Working Group Note, not a requirement).
- Age-related changes overlap with disability needs, and WCAG covers most of them (WR3, summary-level).

## What is and is not known

Known from sources (summary-level, see [sources.md](../sources.md)): the WCAG criteria above, W3C's note on older users, and the cognitive-accessibility note. Not known: whether this particular interface suits any group. See [the gap list](README.md).
