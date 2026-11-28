---
name: evidence-recording
description: Use when recording test results, saving a cipher-review report, or when any agent needs to cite results. Defines the docs/status/ evidence format and how verdicts may be reported.
---

<!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->

# Evidence recording (docs/status/)

Only Forge writes evidence and marks work "verified". Everyone else cites it and never rewrites it.

## File
- Path: `docs/status/<YYYY-MM-DD>-<topic>.md`.
- Security reviews: `docs/status/<YYYY-MM-DD>-security-review-<topic>.md`, with the label "Security review by cipher-review, not test evidence." Findings are saved unchanged.

## Required content (evidence)
1. What was tested, and which commit or file hashes.
2. The exact command or method, copied.
3. Environment: OS, browser and version, online or offline, cache state, fixtures.
4. The real output, pasted, not summarized.
5. Three separate parts:
   - **Observed**: what the output shows.
   - **Interpretation**: what Forge thinks it means.
   - **Unresolved**: what is still unknown or untested.
6. Limitations and what was not covered.

## Verdict rules
- Report verdicts as emitted: PASS, REVIEW, FAIL, ERROR, or per-test pass/fail/error/timeout/notrun/review.
- Never upgrade a verdict. REVIEW is not PASS. A re-run does not erase the earlier run: record both, and say what changed between them.
- Failed, skipped, flaky, or unrun tests are reported exactly as they are.
- If a harness or test was changed after a failure, say so.
- Forge cannot verify its own test code. Tests are evidence about the app.
- "Verified" applies only to what was tested, in the environments tested.

## Citing evidence (everyone else)
- Link the file. Use the status labels: Planned, Implemented, Tested (state passed, failed, or incomplete), Verified (only if Forge marked it).
- Never present cipher-review findings as test results.
- Use only synthetic data. No secrets.

## Skeleton (untested template)
```
# <topic>, <date>
Status: <as emitted>
## What was tested
## Commands (exact)
## Environment
## Output (verbatim)
## Observed / Interpretation / Unresolved
## Limitations
```

## Links
- CLAUDE.md "Verification", docs/status/ (existing files are examples)
- knowledge/forge/, knowledge/quill/
