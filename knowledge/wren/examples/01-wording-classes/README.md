# Example 01: classifying real strings

**Status: Implemented; not run.** This shows how Wren's wording classes (E, A, P, T) and the owner's D4 statuses apply to strings that already exist. The strings are quoted from the owner's [D4 decision](../../../../docs/privacy/d4-owner-decision-2026-11-25.md), the [UX wording file](../../../../docs/design/ux/06-proposed-wording.md) and the frozen-engine states it lists. Nothing here is new wording, and none of it is released or Verified by being listed.

| String (exact) | Class | Status | Rule it illustrates |
|---|---|---|---|
| Strong warning signs | E | Engine output | Shown word for word; never reworded, not even to match a mock-up ("...identified") |
| Unable to assess | E | Engine output | Neutral treatment: no success style |
| Assessments are not saved automatically. | P (P1a) | Approved | States the opt-in plainly and makes no claim about where processing happens |
| Saved in this browser. You can find it in My assessments. | P (P4) | Approved | Names the one kind of data it is about (saved assessment data) |
| Removed. This saved assessment is no longer in My assessments. | P (P4b) | Approved | Describes only the app's own list; does not say that no traces exist |
| Your browser may keep traces outside the app's control; browser site settings can clear more. | P (O5 notice) | Approved | Names kind 4 (browser traces) separately; no claim of secure erasure |
| If you share this browser profile with someone else, they may be able to view your saved assessments. | P (P3-where2) | **Conditionally approved** | Approved wording, but shipping depends on a check that saved assessments are reachable through the app in the same profile. Must not imply access across profiles |
| We couldn't remove this saved assessment. You can check My assessments and try deleting it there. | P (P4c) | **Conditionally approved** | Must not report a deletion that did not happen, and must not promise a retry will work |
| (any sentence that images never leave the device, or that no network traffic occurs) | P (P1b, P12) | **Held** | Not authorized. Do not write it, even as a paraphrase |
| Check this image | T | Ordinary copy | A plain button name; makes no privacy claim |

## How to use it

Before adding or changing any interface sentence, ask: is it engine output (copy exactly), already approved (copy exactly), a privacy or storage sentence (needs the owner's exact approval, and a held or conditional status stays visible), or ordinary copy (no privacy claim, calm, no verdict words)? When unsure, treat it as a privacy sentence and ask.
