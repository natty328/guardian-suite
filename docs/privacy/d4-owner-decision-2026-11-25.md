# D4 — Consolidated Owner Wording Decisions (Natty, 2026-11-25)
Recorded verbatim by Quill from Natty's chat message. Owner-approved wording; conditional items are NOT release-ready until their verification conditions are met (see section 7). P1b and P12 remain HELD. Not test evidence.

# D4 — Consolidated Owner Wording Decisions

I have completed my review of `docs/privacy/d4-wording-review.md` across four batches.

The following decisions constitute my consolidated owner approval of the specified wording, subject to the verification conditions identified below.

## 1. Approval and implementation boundaries

- Preserve the exact approved wording.
- Conditional approvals authorize the wording subject to the specified verification. They do not authorize shipping an unsupported claim.
- Reuse existing evidence wherever it adequately establishes the required behavior.
- Combine outstanding targeted checks into one efficient verification batch wherever practical.
- Do not repeat full regression suites unnecessarily.
- Preserve the frozen assessment engine, approved storage schema, assessment classifications and existing security boundaries.
- Do not introduce additional functionality, dependencies or architectural changes under this approval.
- If implementation reveals a material discrepancy between approved wording and actual behavior, stop and report it rather than silently changing either.
- Existing previously approved wording outside this decision set remains unchanged.

## 2. Batch 1 — Upload, consent and Save

### P1a — Upload privacy notice

**Approved:**

Assessments are not saved automatically.

### P3-title — Save dialog heading

**Approved:**

Save this assessment?

### P3a — Save dialog introduction

**Approved:**

Assessments are not saved automatically. You choose whether to save this one.

### P3-keeps — Information retained

Retain the existing introduction and first four bullets:

- When you checked (date and time)
- The overall result
- A short summary and the kinds of warning signs noted
- Notes about anything that could not be read or checked

Replace the fifth bullet with:

- Technical information used to manage your saved assessment (a random ID, app version and data-format version).

### P3-notkeeps — Information not retained

Retain the existing list introduction and use the following three bullets:

- Your image or its file name
- The text read from your image
- Any links or QR code contents

### P3-where1 — Storage location

**Approved:**

Your saved assessment will be stored locally in this browser.

### P3-where2 — Shared browser profiles

**Conditionally approved:**

If you share this browser profile with someone else, they may be able to view your saved assessments.

**Verification condition:** Confirm that saved assessments can be accessed through Guardian Suite by another person using the same browser profile. Do not imply that assessments are accessible across separate browser profiles or that browser profiles provide an absolute security boundary.

### P3-delete — User control

**Approved:**

You can delete it at any time from My assessments.

### Save-button / Save-open — Button labels

**Approved:**

- Save assessment
- Save locally
- Cancel

Retain the existing Try again label for applicable Save failure states.

## 3. Batch 2 — History, deletion and Reset

### P4 — Successful Save

**Approved:**

Saved in this browser. You can find it in My assessments.

### P4b — Successful Undo

**Approved:**

Removed. This saved assessment is no longer in My assessments.

### P8 — Saved-record summary

**Approved:**

A saved assessment keeps a short summary only: the date and time, the overall result, the kinds of warning signs noted and any limits. It does not include your image, the text read from it, or any links or QR code contents.

### T17 — Individual deletion confirmation

**Approved:**

Delete this saved assessment? It will be removed from My assessments.

### P13 / D-2 — Unreadable saved assessments

Retain the existing application wording:

Reset app data removes both your readable and unreadable saved assessments. Your appearance setting is kept.

Preserve the existing singular/plural unreadable-item count sentence.

### P6 — My assessments footer

**Approved:**

Saved assessments are stored in this browser. You can delete individual assessments from your history, or use Reset app data to delete all saved assessments.

### T16 / D-3 — Reset helper text

**Approved:**

Deletes all saved assessments in this browser, including any that could not be read. Your appearance setting is kept.

### O5 — Browser-level data remanence

Retain the existing placements of the browser-level limitation notice and additionally place the following beneath T16:

Your browser may keep traces outside the app's control; browser site settings can clear more.

Preserve O5 as a documented browser-level data-remanence limitation. Do not imply forensic secure erasure, deletion of all device-level traces or control over browser and operating-system behavior.

### P14 — Reset waiting for other open copies

**Conditionally approved:**

Deletion is waiting for other open copies of Guardian Suite to close. Please close any other Guardian Suite tabs or windows. Saved assessments can't be shown until deletion finishes.

**Verification condition:** Perform a targeted interface check confirming the wording appears during the applicable blocked-deletion state and that the existing recovery behavior remains functional.

## 4. Batch 3 — About, appearance and browser privacy

### P11-1 — About: saved assessments

**Approved:**

Assessments are not saved automatically. If you choose to save one, this browser keeps a short summary: when you checked, the overall result, the kinds of warning signs noted and any limits.

The saved assessment does not include your image, its file name, the text read from it, or any links or QR code contents.

You can manage and delete your saved assessments in My assessments.

Preserve the three-paragraph structure.

### P11-2 / D-1 — Appearance preference

Retain the existing application wording:

Your browser remembers your appearance choice when browser storage is available. This preference is separate from your saved assessments. Reset app data keeps it.

### P11-3 — Temporary image and assessment data

**Conditionally approved:**

While you check an image, Guardian Suite temporarily uses your image preview, extracted text and processing information to display your assessment.

Starting a new scan, choosing a different image or removing the image clears the previous assessment and its associated image data from the application's active session.

**Verification condition:** Perform targeted application-state verification covering the applicable New scan, replace-image and remove-image transitions.

Confirm that:

- Previous image data is cleared from the application's active state.
- Previous extracted text is cleared.
- Previous assessment and associated processing information are cleared.
- Previously saved summaries remain unaffected.
- The information is not merely hidden from the interface while remaining in the application's active state.

This wording makes no claim of secure memory erasure, forensic deletion or control over browser-level traces.

Preserve the two-paragraph structure.

### P11-4 — About: outside the app's control

**Approved:**

Your browser may keep traces outside the app's control; browser site settings can clear more.

Guardian Suite manages its own saved assessments, but your browser and operating system may retain other information independently. Reset app data is not designed to securely erase all traces of activity from your device.

Use the expanded explanation on the About page only. Retain the shorter approved limitation notice in the Reset dialog and beneath T16.

## 5. Batch 4 — Error messages, Resources and QR visualization

### P9 — Confirmed Save failure

**Approved:**

We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen.

Retain the existing distinction between established Save failure and an unconfirmed Save outcome.

### P9c — Unconfirmed Save outcome

**Approved:**

We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again.

Retain the Open My assessments link and Try again button.

### P9blocked — Save blocked by another open copy

**Conditionally approved:**

Another open Guardian Suite tab or window may be preventing this assessment from being saved. Close any other Guardian Suite tabs or windows and try again.

**Verification condition:** Perform a targeted interface check confirming that this message appears in the applicable blocked-Save state.

### P4c — Failed Undo

**Conditionally approved:**

We couldn't remove this saved assessment. You can check My assessments and try deleting it there.

**Verification condition:** Perform targeted failed-Undo verification, confirming that the application does not incorrectly report successful deletion and that the approved message appears.

Do not imply that a subsequent deletion attempt is guaranteed to succeed.

### P5-1 / P5-2 — Unsaved results notice

Replace the existing two-sentence notice with:

This result is not saved automatically. If you want to keep a summary for later, choose Save assessment.

This replaces the previous claim concerning what remains on screen after leaving the page or starting a new scan.

Apply this wording only where Save assessment is an available action. Preserve the existing restriction against saving practice assessments.

### P9b — History cannot be opened

**Conditionally approved:**

We couldn't open your saved assessments. Your browser may be preventing access to saved data. You can still check images without saving an assessment.

**Verification condition:** Perform a targeted storage-unavailable interface check confirming that the message appears correctly and that image analysis remains available without saving.

This message must not imply that previously saved assessments have been deleted.

### Res-intro — Resources page

**Conditionally approved:**

Links on this page are chosen by the project team and open in a new tab. Guardian Suite displays web addresses found in your images as text, not as clickable links.

**Verification condition:** Confirm through targeted runtime verification that:

- Web addresses extracted through OCR are rendered as non-clickable text.
- Web addresses decoded from QR codes, where displayed, are rendered as non-clickable text.
- Curated Resources links retain their intended new-tab behavior.
- No extracted address becomes an actionable link through the relevant rendering paths.

Use synthetic test addresses and existing approved fixtures wherever possible. Do not navigate to suspicious or unapproved external destinations during testing.

Recheck this behavior whenever relevant link-rendering functionality changes.

### QR-caption / QR-alt — QR visualization caption and alternative text

**Approved:**

Where a QR code was found (outline drawn by OpenCV.js)

Retain this wording for both the visible caption and alternative text.

### QR-note — QR visualization explanation

Confirm the previously approved revision:

The outline shows where a QR code was detected and read. It is not a warning by itself. The contents of the QR code are considered separately in your assessment, when they can be checked.

Do not revert to the earlier reference to the QR line above.

Preserve the distinction between QR detection, decoding, assessment and verification. Do not introduce new assessment logic or modify the frozen engine.

## 6. Group B — Processing-location and network privacy claims

### P1b / P12

**HELD — not authorized for publication.**

These items remain on hold pending:

- Final local verification evidence.
- Deployed verification evidence.
- Independent security review.
- Separate owner approval of the exact proposed wording.

No new processing-location or network privacy wording is authorized by this decision.

Do not introduce absolute claims that images are never transmitted, that information never leaves the device, that the application produces no network traffic or that all processing-location guarantees have been established.

Preserve Strict mode and the existing network-verification criteria. Unattributed, ambiguous or insufficiently verified traffic must not be classified as PASS.

The absence of observed app-attributed external traffic in a particular test is encouraging evidence, but it must not be presented as an unlimited guarantee.

## 7. Outstanding targeted verification

Forge should first consult existing evidence and identify which conditions remain genuinely outstanding.

Where evidence is insufficient, combine the following into one focused verification batch:

| ID | Verification |
|---|---|
| P3-where2 | Shared browser-profile access |
| P14 | Blocked-Reset interface and recovery |
| P11-3 | Active-session data lifecycle |
| P9blocked | Blocked-Save interface |
| P4c | Failed-Undo behavior |
| P9b | Storage-unavailable interface and continued analysis |
| Res-intro | Non-clickable OCR/QR addresses and curated Resources link behavior |

Also confirm that the approved wording appears in the intended locations, including applicable dialog states, conditional interface states and light/dark appearances.

Existing tests may satisfy a condition if their evidence directly supports the approved wording. Do not rerun tests solely to generate duplicate evidence.

Record the actual result, test conditions, evidence references and any limitations. Preserve distinctions between PASS, FAIL, REVIEW, INCONCLUSIVE and NOTRUN.

If a condition cannot be established, retain the item as conditional or held and report it to me. Do not silently promote it to fully approved for release.

## 8. Agent responsibilities and documentation synchronization

### Orion — Coordination

- Record this consolidated owner decision.
- Coordinate implementation and verification within existing governance.
- Avoid overlapping file ownership and unnecessary agent dispatches.
- Reuse existing evidence and parallelize independent work where appropriate.

### Wren — UX specification

- Synchronize `docs/design/ux/06-proposed-wording.md` with the exact approved wording.
- Resolve D-1, D-2 and D-3 in favor of the approved application wording.
- Preserve conditional and held statuses.
- Maintain consistency with our established accessibility and progressive-disclosure principles.

### Sage — Application implementation

- Apply the exact approved wording to the relevant application locations.
- Preserve the approved paragraph and list structures.
- Implement no additional functionality under this authorization.
- Preserve existing accessibility, focus behavior and interface semantics.
- Remove pending-D4 markers only when the corresponding wording is approved and its applicable verification conditions have been satisfied.
- Preserve conditional markers or equivalent tracking for unresolved items.

### Forge — Verification

- Review existing evidence before dispatching new tests.
- Perform only necessary targeted checks.
- Confirm exact wording, applicable behavior and relevant regression risks.
- Record evidence and limitations without overstating conclusions.
- Confirm that frozen assessment-engine files remain unchanged.

### Quill — Documentation and decision records

- Update `docs/privacy/d4-wording-review.md` with the consolidated decisions and applicable evidence.
- Update the milestone record and handoff log.
- Synchronize affected user-facing documentation with the approved wording.
- Distinguish owner-approved wording from verification-complete and release-ready wording.
- Preserve the historical proposals, corrections and evidence rather than rewriting the historical record.

Consult Cipher or cipher-review only where a material security question, unsupported security claim or relevant security discrepancy requires their involvement. Do not initiate a broad new review solely because wording has been approved.

## 9. Completion report

Return one concise consolidated report containing:

- Wording implemented.
- Documentation synchronized.
- Existing evidence reused.
- Targeted verification performed and its results.
- Any conditional items that remain unresolved.
- Confirmation that P1b and P12 remain held.
- Any discrepancies, limitations or blockers.
- Frozen-engine integrity confirmation.
- Files changed.
- Remaining decisions requiring my approval.

My owner wording review is complete. D4 implementation and verification remain open until the applicable conditions have been satisfied.

Do not mark D4 fully closed or release-ready prematurely.

## 10. Authorization limits

This decision does not authorize:

- Changes to the frozen assessment engine.
- Changes to the approved storage schema.
- Additional dependencies or external services.
- New processing-location or network privacy claims.
- Repository restructuring.
- Finalization of the README or broader publication strategy.
- Commits, pushes, repository visibility changes or deployment.

The GitHub publication, branding, professional attribution and documentation strategy will be provided separately.

Continue within the established governance boundaries and previously authorized implementation work.
