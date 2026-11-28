# Keeping the academic requirements checklist

Process note for Quill. Written 2026-11-24. Source: the implementation brief, section 18 ([brief](../../../docs/milestones/2026-11-24-guardian-suite-scamshield-implementation-brief.md)), and CLAUDE.md "Verification". No outside research. The checklist itself is [docs/assignment/requirements-checklist.md](../../../docs/assignment/requirements-checklist.md). Status: process note, unverified.

## Rule that comes first

The professor's actual assignment requirements take precedence over assumptions drawn from his worked example (brief, section 18). If the actual text has not been read in full, say so in the checklist and mark each affected row as sourced only from the brief or from a summary.

## The five categories (brief, section 18)

| Category | Meaning |
|---|---|
| Explicit assignment requirements | Stated in the assignment itself. |
| Instructor clarifications | Said by the instructor later, as relayed by Natty. Record who relayed it and when. |
| Worked-example suggestions | Appear in the professor's example project. We may adapt them. Do not treat as required. |
| Guardian Suite product requirements | Decided for this product (brief, ADRs, Natty's decisions). |
| Optional enhancements | Nice to have, for example a polished presentation after the required parts are secure. |

Every row belongs to exactly one category and names its source.

## Status values for checklist rows

Not started, In progress, Implemented, Verified (with a link to a file in `docs/status/`). A row is **Verified** only when Forge's file says so for the thing the row claims. A row may add "Tested: passed / failed / incomplete" when Forge has results but has not marked verified. When unsure, use the lower status.

## Things not to do

- Do not score the project or predict a grade. Weights are the rubric's, not our result.
- Do not call a row done because an agent said so. Link the evidence.
- Do not claim privacy or accessibility facts. Those stay targets until Forge verifies them and (for privacy wording shown to users) Natty approves the exact words.
- Do not hide a gap. List it as open, with who decides.

## Related

- Skills used: `evidence-recording` (citing only), `source-recording`.
- The guide's address and how it was read are recorded in [sources.md](../sources.md) (Q4, held back from commit; leave that row as is).
