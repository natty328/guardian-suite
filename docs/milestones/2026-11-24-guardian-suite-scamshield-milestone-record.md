# Milestone record: Guardian Suite shell and ScamShield MVP (2026-11-24)

Governance companion to the brief. It holds the items CLAUDE.md "Milestone mode" requires that the brief does not list. It does not change the brief.

## 1. Status

LAUNCHED on 2026-11-24. Brief SHA-256 `aa300abb546c39e9926279b9d63a2f449bd392a75724e9cbd0ba780050802de9` (Orion rechecked it on 2026-11-24 and it was unchanged).

Natty's launch approval (chat, 2026-11-24), quoted exactly:
> "I launch the milestone: yes."

This is an approval, not test evidence. Nothing in this milestone is Verified.

## 2. Brief reference

- Brief: `docs/milestones/2026-11-24-guardian-suite-scamshield-implementation-brief.md`
- SHA-256: `aa300abb546c39e9926279b9d63a2f449bd392a75724e9cbd0ba780050802de9`
- Baseline commit: `555c66f`

## 3. Frozen files (must not change)

| File | SHA-256 |
|---|---|
| public/js/analysis/assess.js | 2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5 |
| public/js/analysis/index.js | 3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35 |
| public/js/analysis/rules.js | 836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545 |
| public/js/analysis/signs.js | b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6 |
| public/js/analysis/text.js | 9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716 |
| public/js/analysis/url.js | 92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b |
| public/js/contracts/analysis.js | 5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690 |
| tests/analysis/fixtures.json | 76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372 |

## 4. Human gates this milestone is expected to reach (per CLAUDE.md)

- Exact privacy wording shown to users: **OPEN.** The exact wording must be presented to Natty and approved before milestone acceptance (see D4).
- Schema v2 migration Option A (destructive): **Approved** by Natty on 2026-11-24, with the conditions in D2.
- Accessibility tool (axe-core, test-only): **Approved** by Natty on 2026-11-24, with the conditions in D3. Still to be obtained; see "axe-core provenance" below.
- Any other new test tool or dependency.
- Any commit, push, PR, merge, or deploy.
- Any frozen-file change.
- ADR-0002/CSP and licensing decisions (deployment readiness).

## 5. Open decisions from Orion's conformance check

- **D1. "How it works" and "Resources". Status: Approved (2026-11-24).** The brief's navigation is Home / My assessments / About / Appearance, with these topics inside About. The academic checklist requires a "How it works" page and a "Resources" page linking official docs, the GitHub repository and the assignment guide. Proposed: About links to two dedicated pages, How it works and Resources (also in the footer).
- **D2. Option A migration** (see gate in section 4). **Status: Approved (2026-11-24), limited.**
- **D3. Accessibility tooling. Status: Approved (2026-11-24), test-only.** Automated checks need a tool approval (for example, a vendored test-only axe-core), or the milestone relies on Chrome DevTools Protocol checks plus manual checks.
- **D4. Privacy wording. Status: Approved as a process (2026-11-24); exact wording still open.** Mockup phrases such as "not sent to any server" and "processed in this browser and isn't saved automatically" may be used only after Forge's network test (fail-on-third-party-request) passes and Natty approves the exact words.
- **D5. Reference filename. Status: Accepted (2026-11-24).** `alternatives/homepage-alternative-centered.png` corresponds to the brief's `homepage-alternative-centered-light.png`.

## Owner decisions (2026-11-24)

Natty's words, quoted verbatim. This section records them; it does not change the brief. Natty's launch approval is quoted in section 1.

**D1: Approved.**
> "Approved. Implement dedicated How it works and Resources pages, accessible from About and the footer. Include the required GitHub repository and assignment guide links in Resources. Preserve the uncluttered primary navigation and Warm & Wise design direction."

**D2: Approved (limited).**
> "Approved. I authorize the deletion of legacy ScamShield assessment records necessary to implement the approved storage schema. This authorization is narrowly limited to the existing ScamShield assessment data affected by the approved migration. It does not authorize deletion of unrelated databases, unrelated browser storage, appearance preferences, or other application data. Nexus must follow the approved migration proposal, handle blocked connections and failures appropriately, and document and verify the migration using synthetic test data. Do not use localStorage.clear() or indiscriminate browser-storage clearing."

**D3: Approved (test-only; subject: axe-core).**
> "Approved as a development/testing-only accessibility dependency. Use a pinned version, document its source and license, and follow the existing dependency and security verification policies. It must not introduce external runtime services, telemetry, or production application dependencies. Automated accessibility testing must supplement rather than replace manual keyboard, focus, contrast, responsive-layout, and accessibility verification. Do not represent automated test results alone as proof of WCAG conformance."

**D4: Approved (as a process).**
> "Approved as a process. Privacy claims must be supported by verified application behavior. Forge should complete the relevant network and storage verification, and the exact proposed user-facing privacy wording should be presented for approval before milestone acceptance."

**D5: Accepted.**
> "Accepted as is. The recorded mapping between homepage-alternative-centered.png and the brief's homepage-alternative-centered-light.png is sufficient. No rename is necessary."

### Gate status after these decisions

| Gate | Status | Conditions |
|---|---|---|
| Schema v2 migration Option A | Approved | Limited to the existing ScamShield assessment data affected by the approved migration. No unrelated databases, browser storage, appearance preferences or other app data. No `localStorage.clear()` or indiscriminate clearing. Nexus follows the approved migration proposal, handles blocked connections and failures, and documents and verifies with synthetic data. |
| Accessibility tool (axe-core) | Approved | Test-only, pinned version, source and license documented. No runtime services, telemetry or production dependency. Supplements, never replaces, manual keyboard, focus, contrast and responsive checks. Automated results alone are not proof of WCAG conformance. |
| Privacy wording | Open | Forge completes network and storage verification. The exact proposed wording is presented to Natty and approved before milestone acceptance. |

### axe-core provenance

axe-core was obtained by Forge on 2026-11-26 under D3 and Natty's 2026-11-26 decision 9 ("Proceed with axe-core under the existing authorization, subject to verified provenance and appropriate use as a testing tool. Do not add an application runtime dependency."). Details and command output: `docs/status/2026-11-26-c2-prep-and-baseline.md` section 4.

| Field | Value |
|---|---|
| Version (pinned) | 4.14.1 (npm `latest` dist-tag on 2026-11-26; published 2026-11-16 per the registry `time` field) |
| Source URL | https://registry.npmjs.org/axe-core/-/axe-core-4.14.1.tgz (npm registry tarball, fetched with curl only; upstream repository per package.json: https://github.com/dequelabs/axe-core) |
| License | MPL-2.0 (package.json `license`; LICENSE file kept beside the file) |
| SHA-256 | tarball `e6b0ce02b84d892e2e33e403485e7f3d6c29e2be6df65daf44d89ba564139745`; `axe.min.js` `29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c` |
| Integrity check | Registry-published `dist.integrity` sha512-FHfa+lmNjQZfJz1q8wKqIDwC6DExcHt/pkjNQb09a3NPjCKg2rhu5qb2S4r76ASyFNNtuFooJpZe37OgudVGtQ== and `dist.shasum` (sha1) 14d8a6f3f085afd126b8b5ca1e42e50e17fb1d99: both recomputed from the downloaded file and equal. The registry's npm signature and SLSA provenance attestation were NOT verified (no npm tooling used). |
| Stored at | `tests/vendor/axe-core/4.14.1/` (axe.min.js, LICENSE, LICENSE-3RD-PARTY.txt, package.json, the tarball, SHA256SUMS.txt). Not under `public/`. Injected only into test pages through Chrome DevTools Protocol. |
| Obtained by / date | Forge, 2026-11-26. No `npm install`, no application runtime dependency, nothing added to `public/`. |

Conditions on how it is obtained: no global npm installs; keep it out of `public/` (tests only).

## Owner decisions, second set (2026-11-24)

Natty's chat message, quoted verbatim. This section records it; it does not change the brief. It is an approval and instruction, not test evidence.

> Network verification — Option A approved, with safeguards
> Approve suppressing Chrome's own background activity where practical and separately classifying any remaining browser-originated requests.
> This must not weaken application privacy verification.
>
> * Establish a browser-only baseline using the same isolated browser configuration.
> * Monitor requests originating from application pages and associated workers.
> * Preserve evidence of all observed network attempts, including browser background traffic.
> * Unattributed or ambiguous traffic must remain REVIEW, never PASS.
> * Have cipher-review independently review the classification method and test coverage.
> * Include synthetic negative controls demonstrating that unauthorized requests are detected.
> * Distinguish expected same-origin static asset requests from transmission of user data. Verify that neither same-origin nor third-party requests transmit user images, extracted text, QR contents or assessment data.
> * Repeat verification against the completed application and its eventual deployment configuration.
>
> This approves the testing methodology, not any final privacy claim.
> Sable's branding decisions
>
> 1. The original navy background was conceptual and is not a brand requirement. Omit it from the application. Preserve the recognizable G-shield identity and adapt it to Warm & Wise light and dark appearances. Retain the original reference asset.
> 2. A faithful, clean vector adaptation of the G-shield is approved. Preserve its recognizable identity while improving scalability, contrast and clarity. This is refinement, not authorization for a complete redesign.
> 3. Optional decorative illustration is approved, provided it is sophisticated, intentional, understated and consistent with the primary references and product philosophy. Avoid generic AI-generated aesthetics, excessive gradients, glowing effects, stereotypical cybersecurity imagery and unnecessary complexity. Favor cohesive vector artwork.
>
> Retain the sun/moon icon alongside the visible Appearance label if compatible with the reconciled accessibility specification.
> Privacy wording
> I have reviewed the proposed wording document. Final D4 approval remains pending.
> Please revise overly broad storage statements to distinguish saved assessment data from appearance preferences, temporary processing data and browser-level traces.
> In particular:
>
> * Prefer "Assessments are not saved automatically" over "Nothing is saved unless you choose to save it."
> * P4b should confirm removal of the saved assessment without claiming that no other traces exist.
> * P9 must not guarantee that nothing was saved unless transaction failure is confirmed.
> * P13 must accurately describe Reset's scope, including preservation of appearance preferences.
> * Verify the Save consent description against the implemented storage allow-list.
>
> Present the revised wording at the appropriate approval checkpoint. Continue holding processing-location and network privacy claims until verification is complete.
> Academic documentation
> Quill should reconcile historical proposal status statements with the current implementation and evidence, particularly the Tesseract dependency proposal. Preserve historical records while clearly identifying their current status.
> Please continue all authorized implementation work under bounded autonomy. These decisions do not authorize additional dependencies, frozen-engine changes, commits, pushes or deployment.

### Status after the second set

| Item | Status | Note |
|---|---|---|
| C2 network verification, methodology Option A | Approved with safeguards | Methodology only. Not a privacy claim. |
| Branding decisions 1 to 3 | Approved | Omit navy background; faithful vector G-shield adaptation; optional understated vector illustration. |
| Sun/moon icon with visible Appearance label | Approved if compatible with the accessibility spec | Condition: must fit the reconciled accessibility specification. |
| R4 Orion default (no artwork) | Superseded | Superseded by branding decision 3. |
| D4 privacy wording | Still OPEN | Revision requested (P4b, P9, P13, Save consent versus the storage allow-list). Processing-location and network claims stay on hold until verification is complete. |
| Academic documentation reconciliation | Assigned to Quill | See the 2026-11-24 status notes added to historical docs. |

## Owner decisions, third set (2026-11-24)

Natty's chat message, sections 2 to 8, quoted verbatim as relayed by Orion. This section records it; it does not change the brief. It is an approval and instruction, not test evidence.

> 2. Outstanding UX decisions
>
> * Save consent: Approved without an additional acknowledgment checkbox. The explicit Save locally action following informed consent is sufficient.
> * Reset label: Retain "Reset app data", with accurate wording explaining its scope and preservation of the appearance preference.
> * Sample assessments: Do not allow saving sample assessments. Do not expand the storage schema to accommodate them. Prefer wording such as "This is a practice assessment. Only assessments of your own images can be saved."
> * Repeated QR wording: Exact duplication may be suppressed at the presentation layer only when the identical limitation remains clearly visible. No unique limitation may be removed, no frozen wording may be changed, and no frozen engine files may be modified. Forge should verify this behavior.
> * Optional next-step guidance: Approved within the established product philosophy and security boundaries. Do not introduce unsupported security assurances.
>
> 3. Storage Q4 — Unreadable records
> Option A is approved for the MVP.
> Unreadable records must be excluded from displayed assessment history, counted accurately and disclosed to the user. Reset app data may remain the only interface mechanism for removing them.
> Clearly explain that Reset removes both readable and unreadable saved assessments while preserving the appearance preference.
> Do not introduce a separate deletion path during this milestone. Do not automatically delete unreadable records.
> This is an intentional, temporary MVP limitation to avoid additional schema and storage edge cases, UI confirmation states, privacy wording reviews and expanded testing during the current integration milestone.
> Full-release requirement: Option B is mandatory before Guardian Suite's full product release. Users must be able to explicitly remove unreadable records without sacrificing valid saved assessments.
> This is a non-negotiable future release requirement, not an optional enhancement. Requiring users to delete valid assessments to remove a corrupted record is inconsistent with our principles of user autonomy and transparent control over personal data.
> Option C, automatic deletion without explicit consent, is rejected.
> Quill should record this decision. Nexus should retain the current MVP implementation, and Forge should verify its behavior within the existing storage test plan.
>
> 4. Privacy wording decisions
>
> * D-A: Use P9 only where the failed-save outcome is established. Use the cautious P9c wording for BLOCKED, UNSUPPORTED, UNKNOWN and unrecognized errors until the relevant behavior is verified. Do not infer transaction outcomes from an error label alone.
> * D-B: Include the browser-storage availability caveat. Preferred direction: "Your browser remembers your appearance choice when browser storage is available. This preference is separate from your saved assessments. Reset app data keeps it."
> * D-C: Include P4c, P9c, P14, T16 and T17 in the D4 review.
>
> These decisions approve the wording direction, not final D4 privacy claims.
> Final privacy wording approval remains pending Forge's storage and network verification and my review of the exact proposed wording.
>
> 5. Branding
> I have viewed Sable's light and dark illustrations. The direction is approved.
>
> * Retain the single-color wordmark provisionally.
> * Evaluate the logo and illustrations within the actual application before making further aesthetic changes.
> * Retain the approved Warm & Wise palette and recognizable G-shield identity.
> * Use the SVG favicon for the MVP.
> * Defer PNG favicon conversion. No additional conversion dependency is authorized.
> * Keep decorative artwork restrained and subordinate to usability.
>
> 6. Academic requirements
>
> * X5: A synthetic demonstration image is approved. Use entirely fictional content, with no real personal information, credentials or live malicious destinations. It should support onboarding, testing and the eventual presentation.
> * X1: Keep the professor's original assignment text as an outstanding owner-supplied item. Do not invent or infer missing assignment requirements.
> * Continue the authorized academic workstream without delaying the working application.
> * Record remaining human-factors research gaps for future work. Do not launch an expansive new research effort during this implementation milestone.
>
> 7. Integration priorities
> Prioritize:
>
> 1. Completing Sage's main application build.
> 2. Integrating the approved design assets and reconciled UX specifications.
> 3. Providing a local browser preview for owner review.
> 4. Completing storage runtime verification.
> 5. Completing independent network-test review and integrated privacy verification.
> 6. Accessibility, responsiveness, regression and security testing.
> 7. Resolving remaining deployment-readiness decisions.
>
> Respect the existing application-version approval. Do not prematurely promote the application to v0.1.0 before the required integration verification. Raise any conflict between that approval and storage testing rather than silently changing the version.
>
> 8. Scope and authorization
> Our goal now is completion, verification and refinement of the approved MVP.
> Avoid unnecessary scope expansion, redesign, new dependencies, repeated research or additional governance work.
> Continue routine authorized work without waiting for individual approvals. Escalate genuine blockers and material decisions under the existing policies.
> No frozen-engine changes, commits, pushes, merges or deployment are authorized by this message.
> Please prioritize recovering the build and getting the actual application running locally.

### Status after the third set

| Item | Status | Note |
|---|---|---|
| Save consent without an acknowledgment checkbox | Approved | The explicit Save locally action after informed consent is sufficient. |
| Reset label "Reset app data" | Approved | Wording must state its scope and that the appearance preference is kept. |
| Sample assessments not saveable | Approved | No storage schema expansion. |
| Repeated QR wording suppression (presentation layer only; Forge verifies) | Approved with conditions | Only exact duplicates, only if the identical limitation stays clearly visible. No unique limitation removed, no frozen wording or engine file changed. |
| T14 / T15 (optional next-step guidance) | Approved | Within product philosophy and security boundaries; no unsupported security assurances. |
| Q4 Option A (unreadable records, MVP) | Approved | Excluded from history, counted, disclosed. Reset app data is the only removal path. Intentional, temporary MVP limitation. |
| Q4 Option B (explicit removal of unreadable records) | Mandatory before full release | Non-negotiable future release requirement. Not part of this milestone. |
| Q4 Option C (automatic deletion without consent) | Rejected | |
| D-A, D-B, D-C | Wording direction approved; D4 final still OPEN | Final wording needs Forge's storage and network verification and Natty's review of the exact text. |
| Branding | Direction approved | Single-colour wordmark provisional; SVG favicon for the MVP; PNG favicon conversion deferred. |
| X5 synthetic demonstration image | Approved | Fully fictional content. |
| X1 professor's original assignment text | Owner materials received 2026-11-24; reconciliation by Quill | Earlier status: Open (owner-supplied); instruction then: do not invent or infer missing requirements. Files are owner-supplied, not in repo. Result: [docs/assignment/requirements-checklist.md](../assignment/requirements-checklist.md) and [departures.md](../assignment/departures.md). Documentation, not test evidence. |
| APP_VERSION | Stays `'0.0.0-skeleton'` | Until integration verification is complete. |

## Owner decisions, fourth set (2026-11-24)

Natty's chat message, quoted verbatim as relayed by Orion. This section records it; it does not change the brief. It is an approval and instruction, not test evidence. It does not approve any privacy wording.

> Thank you. The storage verification results are encouraging.
> Network verification
>
> 1. Approve Forge addressing all findings from cipher-review's network-check harness review in one coordinated correction pass, followed by self-tests, planted-fault tests, a browser-only baseline and independent review.
> 2. Retain Strict mode. Unattributed, ambiguous or insufficiently verified traffic must remain REVIEW. No baseline-based PASS exceptions are authorized.
> 3. Defer the additional Opus review until after the corrected harness undergoes its normal independent review. Bring me a targeted recommendation if material uncertainty remains.
>
> Keep this work proportionate to the MVP. Document residual coverage limitations rather than expanding indefinitely or forcing a PASS.
> Storage
>
> * Accept the reported successful storage verification results, subject to the remaining identified tests.
> * Approve Nexus addressing the blocked-loading timeout.
> * Approve Quill correcting the test-plan wording.
> * Include a QR-containing scan in the remaining storage verification.
> * Preserve grader-facing evidence of IndexedDB persistence, saved fields and Reset behaviour in Chrome DevTools.
> * Document O5 as a browser-level data-remanence limitation. We are not implementing forensic secure erasure or claiming that Reset removes all browser-level traces.
>
> Privacy wording — D4
> Please consolidate Wren's exact proposed privacy sentences into a single review table containing:
>
> * Exact wording.
> * Where it appears.
> * Supporting evidence.
> * Whether it is supported by storage verification, requires network verification, or remains otherwise unverified.
>
> Separate storage-related claims from processing and network-related claims so that they can be approved independently. Do not treat this message as approval of the wording itself.
> Assignment
>
> * Retain the approved structured-assessment storage approach.
> * Exclude offline reopening and service workers from this milestone.
> * Retain the separate Resources page.
> * Clearly distinguish OpenCV.js image processing, Tesseract OCR and Cipher's assessment logic.
> * My current orchestrator session is configured to Opus 5.5 at Medium effort. Quill should distinguish whether the professor's instruction applies to the orchestrator, every agent, or the demonstrated workflow. Do not retroactively claim settings that cannot be substantiated.
>
> UI and verification
>
> * Approve the minimal theme-flicker correction, subject to compatibility with our eventual CSP. Do not weaken CSP to accomplish it.
> * Continue the already authorized routine fixes and functional, accessibility and regression verification.
> * Preserve Cipher's 13 test strings as a reusable, appropriately located test fixture or documented test artifact.
> * I will provide consolidated visual and usability feedback separately.
>
> Execution efficiency
> Our session allowance is being consumed rapidly. Please batch related corrections and verification, consolidate routine status reports, reuse existing evidence and avoid unnecessary agent dispatches.
> Maintain independent verification for material security, privacy and architectural changes. Exercise existing bounded autonomy for routine work without introducing unnecessary additional approval or review cycles.
> Do not expand the MVP scope.
> No push, deployment, frozen-engine modification or additional model changes are authorized by this message.

### Status after the fourth set

| Item | Status | Note |
|---|---|---|
| Forge: one coordinated correction pass on all findings of cipher-review's harness review, then self-tests, planted-fault tests, browser-only baseline, independent review | Approved | Methodology and work only. Not a privacy claim. |
| C2 Strict mode | Retained | Unattributed, ambiguous or insufficiently verified traffic stays REVIEW. No baseline-based PASS exceptions. |
| Additional Opus review | Deferred | Until the corrected harness has its normal independent review. Orion brings a targeted recommendation if material uncertainty remains. Using Opus for a review stays a human gate (CLAUDE.md gate 8). |
| Storage verification results | Accepted, subject to remaining tests | Evidence: [storage v2 runtime verification](../status/2026-11-24-storage-v2-runtime-verification.md) (Tested; mixed results as emitted by Forge; not marked Verified). |
| Nexus: blocked-loading timeout (Forge observation D1) | Approved | Implementation by Nexus; Forge rechecks. |
| Quill: test-plan wording (O2, O3) | Approved | Done in `docs/storage/schema-v2-proposal.md` section 8. |
| QR-containing scan in remaining storage verification | Approved | Forge. |
| DevTools evidence of IndexedDB persistence, saved fields and Reset | Approved | Forge preserves grader-facing evidence. |
| O5 (bytes of deleted data can remain in browser files) | Documented as a browser-level data-remanence limitation | No forensic secure erasure. No claim that Reset removes all browser-level traces. |
| D4 review table | Requested | [docs/privacy/d4-wording-review.md](../privacy/d4-wording-review.md). Prepared for Natty. Not approved wording. D4 stays OPEN. |
| Structured-assessment storage approach | Retained | |
| Offline reopening and service workers | Excluded from this milestone | |
| Separate Resources page | Retained | |
| OpenCV.js, Tesseract OCR and Cipher's assessment logic | Must be clearly distinguished | Applies to in-app text and docs. |
| Opus 5.5 / Medium effort instruction | Recorded in the requirements checklist | Natty states the current orchestrator session is Opus 5.5 at Medium effort. No earlier-session setting is claimed. |
| Minimal theme-flicker correction | Approved, subject to CSP compatibility | Do not weaken CSP. |
| Cipher's 13 test strings | Preserve as a reusable fixture or documented artifact | Location is for the owners to decide. |
| Push, deployment, frozen-engine change, model changes | Not authorized | |

## Owner decisions, fifth set (2026-11-24)

Natty's chat message, quoted verbatim as relayed by Orion. This section records it; it does not change the brief. It is an approval and instruction, not test evidence. It does not approve any privacy wording.

### Context

- Natty's earlier owner UI feedback (accordion heading shown once; About links placed after the intro; highlighting in the explore view). Orion named these three points in the task. The verbatim text of that feedback was not supplied to Quill, so it is listed here as a summary, not a quote. Orion to supply the exact words if they should be quoted.
- Vera's feasibility assessment (read-only, reported in the Orion session; analysis, not test evidence), as Orion relayed it: Option A is an outline of the QR code, reusing existing OpenCV.js output. Option B is matching individual findings to links, estimated at about 1.5 to 2 days. Phrase and password signs are deferred. Quill has not seen Vera's report itself.

### Decision

> I approve Option A for the MVP, with B reserved for consideration once the application is deployment-ready.
> For Option A:
> * Reuse the existing OpenCV.js QR outline and detection output.
> * Preserve the untouched original and genuine processed images.
> * Clearly distinguish QR detection from assessment of its decoded contents. An outlined QR code does not inherently indicate danger.
> * Use accessible labels and do not rely on color alone to communicate meaning.
> * Keep annotations temporary and do not expand the approved storage schema.
> * Do not modify frozen engine files or introduce new dependencies.
> * Include the implementation in the consolidated review and verification pass wherever practical.
> Option B is not authorized for implementation yet. Record it as a prioritized enhancement to revisit only after the core MVP, academic requirements, security verification and deployment readiness are complete.
> For the future product, I want to explore interactive annotations that connect individual findings to reliably located regions of the original image. This supports our educational mission and progressive-disclosure philosophy.
> Please also include the minor heading-hierarchy correction Sage identified in the next appropriate batch.
> Our priority remains completing, verifying and deploying ScamShield. Avoid delaying the existing combined verification run for optional enhancements.

### Status after the fifth set

| Item | Status | Note |
|---|---|---|
| Option A: QR outline annotation (MVP) | Approved | Planned. Conditions as quoted above: temporary, no schema change, no frozen-file change, no new dependency, accessible labels, not color alone, detection kept separate from assessment. |
| Option B: findings linked to image regions | Not authorized for implementation | Prioritized enhancement, revisit only after core MVP, academic requirements, security verification and deployment readiness. Recorded as O6 in [requirements-checklist.md](../assignment/requirements-checklist.md). |
| Interactive annotations (future product) | Exploration goal | Recorded as O7 in the checklist. Not a commitment or a schedule. |
| Heading-hierarchy correction (identified by Sage) | Approved for the next appropriate batch | Sage. |
| Existing combined verification run | Not to be delayed | Optional enhancements must not hold it up. |

## Owner decisions, sixth set (2026-11-25)

Natty's chat message, quoted verbatim as relayed by Orion. This section records it; it does not change the brief. It is an approval and instruction, not test evidence. It does not approve any privacy wording.

> Thank you for the recovery assessment. I approve the following next steps.
> 1. Network-check harness
> Approve the recommended G1 and G2 corrections in one targeted Forge task.
>
> * G1: redirect the synthetic navigation requests to the second local test server and accurately document the previously omitted DNS activity.
> * G2: recognize outbound packet-send events within the harness's existing observable logs, including events without a corresponding connection event. Add the targeted self-check and planted-fault coverage, and use a local listener for the synthetic WebRTC test.
> * Retain Strict mode.
> * Document G3, G4, G6, G7 and other residual coverage limitations.
> * Restore T6 to Cipher's exact original test string before application verification.
>
> Do not introduce system-wide packet capture, firewall changes, new monitoring dependencies or broader network infrastructure.
> After the corrections, perform the required harness checks once and obtain one targeted independent review of G1 and G2. If non-blocking, proceed with the already approved combined application verification.
> 2. Temporary artifacts
> Approve cleanup of the specifically identified temporary folders and loose files, provided the evidence necessary to substantiate existing findings has first been preserved.
> Use explicit paths and follow our existing deletion rules. Do not delete repository files, private recovery materials or evidence required to reproduce or substantiate findings.
> 3. Documentation
> In parallel with Forge, dispatch Quill once to:
>
> * Record the recovery checkpoint.
> * Catch up the missing milestone and handoff-log entries.
> * Record today's decisions.
> * Complete the D4 wording review table, including the missing Resources and QR-view sentences and the three wording discrepancies.
> * Prepare the README draft and grader quick-start instructions using existing evidence.
>
> Do not mark pending verification or deployment as completed. Leave placeholders where necessary.
> Please provide the completed D4 table for my review. I will approve exact wording separately.
> 4. Application verification
> Sage's previous UI changes are implemented and do not need further changes unless verification identifies a defect.
> After the targeted harness review clears, run the previously approved combined Forge verification, including QR-containing scan storage, Chrome DevTools evidence, accessibility, keyboard and focus checks, responsive layout, the exact 13 test strings, functional regression and frozen-file verification.
> Retain honest PASS, FAIL, REVIEW and INCONCLUSIVE classifications. Do not force a PASS.
> 5. Deployment preparation
> Once the combined results are available, bring me the remaining deployment decisions in a consolidated report, including ADR-0002, CSP/security headers, reproducible OpenCV.js and Tesseract provisioning, licensing and any necessary worker-location changes.
> We will review the repository change inventory and decide the appropriate commit grouping and public repository contents before committing.
> 6. Usage efficiency
> We are currently at 8% usage, with the next reset at 5:30 PM.
> Please minimize coordination overhead:
>
> * Batch related tasks and documentation updates.
> * Reuse valid existing evidence.
> * Avoid redundant reviews and repeated tests.
> * Keep routine progress reports concise.
> * Preserve independent verification where required by governance.
> * Establish a durable checkpoint before another usage interruption becomes likely.
>
> Today's objective is deployment readiness and, if feasible, a verified Netlify deployment.
> No optional enhancements, frozen-engine modifications, commits, pushes, public repository changes or deployment are authorized yet.

### Status after the sixth set

| Item | Status | Note |
|---|---|---|
| G1 and G2 corrections (one targeted Forge task) | Approved | Pending. Harness work only; supports no privacy claim. |
| C2 Strict mode | Retained | Unchanged. |
| Residual limits G3, G4, G6, G7 and others | To be documented | By Forge in its evidence. Pending. |
| T6 restored to Cipher's exact original test string | Approved | Before application verification. Pending. |
| System-wide packet capture, firewall changes, new monitoring dependencies, broader network infrastructure | Not authorized | |
| One targeted independent review of G1 and G2 | Approved | Pending. If non-blocking, the combined verification proceeds. |
| Cleanup of identified temporary artifacts | Approved, conditional | Evidence needed to substantiate findings preserved first; explicit paths; no repository files, private recovery materials or reproduction evidence. Pending. |
| Documentation task (checkpoint, handoff catch-up, decisions, D4 table, README draft) | Approved, one dispatch | Done by Quill as documentation only; see the handoff log. Natty reviews the D4 table; exact wording approved separately. D4 stays OPEN. |
| Sage UI changes | Implemented; no further change unless verification finds a defect | Not Verified. |
| Combined Forge verification | Approved, after the harness review clears | Not run. The 2026-11-24 attempt was interrupted after the start hash check. |
| Consolidated deployment-decision report | Requested, after combined results | Pending. |
| Commit grouping and public repository contents | Open | Natty and Orion decide after reviewing the change inventory. |
| Commit, push, public repository change, deployment, optional enhancements, frozen-engine change | Not authorized | |
| Durable checkpoint | Done | [docs/status/2026-11-25-recovery-checkpoint.md](../status/2026-11-25-recovery-checkpoint.md) (handoff, not test evidence). |

## Owner decisions, seventh set (2026-11-25)

D4 consolidated decision. Natty's chat message is recorded verbatim in [docs/privacy/d4-owner-decision-2026-11-25.md](../privacy/d4-owner-decision-2026-11-25.md). It is an approval and instruction, not test evidence. Conditionally approved items (P3-where2, P14, P11-3, P9blocked, P4c, P9b, Res-intro) are not release-ready until their verification conditions are met. P1b and P12 remain HELD. D4 is not closed.

### Process notes (Open)

- Forge used a glob `rm -f` in its scratch folder.
- Sage ran a harmless `rm -f /dev/null`.

Recorded as stated by Orion. Both stay Open; no decision about them has been made.

## Owner decisions, eighth set (2026-11-25)

Natty's chat message, quoted verbatim as relayed by Orion. This section records it; it does not change the brief. It is an approval and instruction, not test evidence. It does not approve any privacy wording beyond what it states.

> F6 — Approved: retain.
> Keep "with more confidence, privacy and independence" on the About page. This describes Guardian Suite's design purpose and intended user experience rather than making an unverified technical, privacy or network assurance claim.
>
> F7 — Approved: retain.
> Keep the assignment guide link under the Resources introduction stating that links on the page are chosen by the project team. The guide is an intentionally curated educational and academic evaluation resource.
>
> F8 — Held pending verification.
> Do not change the P9, P9blocked or P9c wording or behavior at this time.
> Forge's combined verification should establish the exact runtime behavior, error-code mapping, combined wording, presentation order, recovery sequence and whether retrying after an uncertain outcome can create duplicate saved assessments.
> Provide a targeted recommendation if adjustments are warranted. Owner acceptance remains pending.

Note (as relayed by Orion): after the usage reset Natty authorized the small correction batch (F3 notices-file header rule; F4 ADR-0002 reconciliation with status kept Proposed; headers-spec reconciliation; Atlas fetch of missing official Tesseract.js licence notices for the approved artifacts) and one combined Forge verification with the checkpoint-2 scope plus P14 blocked-Reset, P5 after Save, both workers under header policies and test-reference corrections. F1 and F2 are pending hosted verification (no Netlify preview authorized). P1b and P12 are held. No commits, pushes, restructuring, visibility changes, hosting connections or deployments are authorized. Publication Specification v1.0 is to follow, with separate Workstream A authorization.

### Status after the eighth set

| Item | Status | Note |
|---|---|---|
| F6 (About page wording) | Approved: retain | Owner's reasoning quoted above. |
| F7 (assignment guide link under the Resources introduction) | Approved: retain | |
| F8 (P9, P9blocked, P9c wording and behavior) | Held pending verification | No change now. Forge's combined verification to establish the points quoted above. Owner acceptance pending. |
| F3, F4, headers-spec reconciliation, Tesseract.js licence notices fetch | Authorized (small correction batch) | Pending. F4 keeps ADR-0002 status Proposed. |
| Combined Forge verification | Authorized (one run) | Pending. Not run. |
| F1, F2 | Pending hosted verification | No Netlify preview authorized. |
| P1b, P12 | Held | |
| Commits, pushes, restructuring, visibility changes, hosting connections, deployments | Not authorized | |
| Publication Specification v1.0 | To follow | Separate Workstream A authorization needed. |

## Owner decisions, ninth set (2026-11-26)

Natty's decisions, **as relayed by Orion**. Quill did not see Natty's original chat message; only the sentences in quotation marks below were supplied as exact text, and everything else is Orion's summary. This section records them; it does not change the brief. It is an approval and instruction, not test evidence. Evidence basis: [combined verification 2](../status/2026-11-25-combined-verification-2.md) and the F3/F4 review (security review retained privately). Quill has not summarized their results here. Nothing in this section is Verified, and no privacy wording is approved by it.

| # | Item | Decision (as relayed by Orion) | Status | Note |
|---|---|---|---|---|
| 1 | D-1, D-2, D-3 (live wording kept) | Approved with conditions, plus one additional targeted network rerun. Characterization to use: "No external network traffic attributable to the application was observed during the tested scenarios. The overall Strict network verification result remains FAIL." | Approved with conditions; rerun pending | The Strict result stays FAIL as emitted. The characterization is a description of what was observed, not a privacy claim. The conditions themselves were not relayed to Quill in detail. |
| 2 | P14 (deletion waiting) | Applied to the blocked-Reset state. | Approved; implementation pending | Placement noted in [d4-wording-review.md](../privacy/d4-wording-review.md). |
| 3 | D-A mapping (failed-save messages) | Revised: BLOCKED shows P9 + P9blocked, with the link removed. P9c is kept for uncertain outcomes. The "deletion waiting" presentation is to be investigated. The earlier D-A mapping is superseded and recorded for history. | Approved; implementation pending; "deletion waiting" investigation open | Basis: combined verification 2, D-5 (BLOCKED never starts a transaction). Superseded mapping: third set, D-A ("cautious P9c wording for BLOCKED, UNSUPPORTED, UNKNOWN and unrecognized errors"). Kept as written in the third set above. |
| 4 | P5 (result-not-saved note) | Hidden after a confirmed save. Restored after a confirmed Undo. | Approved; implementation pending | |
| 5 | Duplicate save under an injected fault | Accepted as a v1 residual limitation. No deduplication mechanism will be added. | Accepted limitation | See "Residual limitation: duplicate save" below. |
| 6 | R1 to R4 | Approved. R4 sentence: "The application is configured to load its OpenCV.js and Tesseract.js runtime assets from locally hosted files rather than a CDN. Runtime network behavior is evaluated separately." | Approved | R1 to R3 text was not relayed to Quill. The R4 sentence is a configuration statement, not a network-behavior claim. |
| 7 | Tesseract.js bundled-dependency licence provenance | Atlas investigates. The gap is not accepted as public redistribution clearance. | Open; assigned to Atlas | Public redistribution stays uncleared until the gap is closed. |
| 8 | Netlify preview and ADR-0002 | A Netlify preview is necessary but not authorized. It is not part of the Workstream A read-only authorization. ADR-0002 stays Proposed. | Not authorized; ADR-0002 Proposed | F1 and F2 stay pending hosted verification. |
| 9 | axe-core (D3) | Under D3, testing only. Screen-reader check outstanding. | Approved test-only (D3); screen-reader check outstanding | Accessibility verification is incomplete until a screen-reader pass is recorded. The "axe-core provenance" table above is edited by Forge only. |

### Residual limitation: duplicate save

Accepted by Natty as relayed by Orion (item 5). If a save fails in an uncertain way (for example, a fault injected by a test), the user may retry, and a retry could create a second saved copy of the same assessment. The MVP will not add a mechanism to detect or merge duplicates. The wording for uncertain outcomes (P9c) already tells the user to check My assessments before saving again. This is a documented v1 limitation, not a defect fix. It is also noted in [d4-wording-review.md](../privacy/d4-wording-review.md). The storage inventory (Nexus's file) was deliberately not changed by Quill.

## Owner decisions, tenth set (2026-11-26)

Natty's decision, quoted verbatim as relayed by Orion. This section records it; it does not change the brief. It is an approval and instruction, not test evidence. Nothing in this section is Verified. The first item approves a narrow storage interface change; it does not approve any privacy wording as final, and the new wording below is conditional.

> Approve all three recommendations, with the following scope and verification conditions.
> 1. Nexus — narrowly scoped storage interface change approved. Authorize exposing the existing pending-Reset state check to the interface. Do not change storage schemas, retained information, persistence, deletion behavior, migration logic or other storage functionality. Confirm and document whether the exposed state identifies only a Reset initiated by the current tab or can establish pending deletion more broadly. The interface must not make claims about other tabs' deletion states that the available information cannot support. Escalate if a broader storage change is necessary.
> 2. P14 — conditional presentation approved. Show the existing approved P14 wording only when a pending deletion is established. Do not display deletion-waiting guidance merely because access to saved assessments is blocked. Preserve P9b for its existing approved condition and preserve the revised D-A save-error mapping.
> 3. New blocked-access wording — approved exactly as proposed. "Another open Guardian Suite tab or window may be preventing your saved assessments from opening. Close any other Guardian Suite tabs or windows and try again." Mark this wording conditional pending runtime verification.

### Status after the tenth set

| Item | Status | Note |
|---|---|---|
| 1. Nexus: expose the existing pending-Reset state check to the storage interface | Approved (narrow scope); implementation pending | Planned. No change to schemas, retained information, persistence, deletion behavior, migration logic or other storage functionality. Open for Nexus: confirm and document whether the exposed state identifies only a Reset started by the current tab, or can establish pending deletion more broadly. The interface must not claim anything about other tabs' deletion states that the available information cannot support. If a broader storage change is needed, Nexus stops and escalates (human gate; scope expansion). Quill has not seen the answer. |
| 2. P14 (deletion waiting): conditional presentation | Approved; implementation pending | Planned. Show the existing approved P14 wording only when a pending deletion is established. Not shown merely because access to saved assessments is blocked. P9b stays for its existing approved condition. The revised D-A save-error mapping (ninth set, item 3) is preserved. This narrows the ninth set's "applied to the blocked-Reset state" (item 2); the ninth-set text is left as written. |
| 3. New blocked-access wording (provisional ID P14b; Wren assigns the final ID) | Approved exactly as proposed; **conditional pending runtime verification** | Planned. Not release-ready until Forge records the runtime check. Exact text is in [d4-wording-review.md](../privacy/d4-wording-review.md), 2026-11-26 note. |

Context, as relayed by Orion in the handoff rows below (Quill has not read Sage's report): Sage's investigation stopped because, when loading is blocked, the app showed P14 even though no pending deletion was established; `isResetPending` is not exported from the storage interface; and no existing approved wording fitted that state. The tenth set answers each of these. Sage's work on P14 in the Reset dialog, the BLOCKED mapping (P9 + P9blocked) and the P5 behaviour is Implemented, not run.

### Answers to the open questions of the tenth set (recorded 2026-11-26, as stated by Orion)

The tenth-set text above is left as written. Quill had three open questions; Orion stated these answers. Quill has not read Wren's or Nexus's own files for them. Status: Implemented; the runtime behavior is covered by Forge's rows in [targeted verification](../status/2026-11-26-targeted-verification.md) (Tested, passed for the scenarios run; not marked Verified).

| Question | Answer (as stated by Orion) |
|---|---|
| Final ID for the new blocked-access wording | **P14b**, confirmed by Wren. The provisional ID is now final. |
| When P14b shows | For blocked access without a pending Reset from this tab. |
| What `isResetPending` identifies (Nexus) | Confirmed by Nexus: it covers only a Reset started by this tab. It is false for other tabs, for other BLOCKED causes, and after a reload. |

Consistency check by Quill against files it read: cipher-review's correction-batch review (security review retained privately) reads `isResetPending` as `pendingResets > 0`, set only by this tab's `deleteDatabase`, which agrees. Forge's [targeted report](../status/2026-11-26-targeted-verification.md) (D-1) shows the "false after reload" consequence: a real reload of the same tab shows P14b, not P14. That consequence is an open decision for Natty, not a defect finding.

## Owner decisions, eleventh set (2026-11-26)

Natty's decisions, **as relayed by Orion**. Quill did not see Natty's original chat message. Only the sentence in quotation marks below was supplied as exact text; everything else is Orion's summary. This section records them; it does not change the brief. It is an approval and instruction, not test evidence. Nothing in this section is Verified, and no privacy wording is approved by it.

> "A passing network result is not a prerequisite for establishing a clean engineering checkpoint or beginning read-only publication inventory. Outstanding verification requirements must remain explicitly documented."

| # | Item | Decision (as relayed by Orion) | Status | Note |
|---|---|---|---|---|
| 1 | Network rerun, Option A (settle wait) | Approved: one correction and one rerun. | Done as authorized. Result: OVERALL FAIL. | [C2 final rerun](../status/2026-11-26-c2-final-rerun.md). Cause: one start-up `browser_ui` row in phase `pre`. Characterization: "No external network traffic attributable to the application was observed during the tested scenarios. The overall Strict network verification result remains FAIL." No further reruns authorized. Any reclassification needs Natty's "yes". |
| 2 | Engineering checkpoint and read-only publication inventory | May proceed without a passing network result. Outstanding verification stays explicitly documented. | Checkpoint written; inventory not started | [Engineering checkpoint](../status/2026-11-26-engineering-checkpoint.md) (handoff, not test evidence). Inventory is Workstream A, a separate step. |
| 3 | Licensing | `is-url`: preserve the upstream MIT text; no copyright holder identified; do not invent attribution. Build-toolchain system-library notices and whether giflib and openlibm are included stay open. Public redistribution clearance pending. | Open | Atlas's licence work is Implemented, not tested (handoff log). |
| 4 | `public/vendor/README.md` | Contains internal project information (owner name, scratch-folder references, commit notes). Treat as a publication-inventory and deployment-content review item. Do not move or trim it yet. | Open | Matches a security review finding (retained privately). |
| 5 | Other holds | `.gitignore` still excludes vendored OpenCV and Tesseract files. P1b and P12 held. ADR-0002 Proposed. README draft and publication specification wait for Workstream A. | Held | No commit, push, PR, visibility change, hosting connection or deployment is authorized. |

## 6. Notes (non-blocking)

- Reference images carry embedded AI-provenance metadata (C2PA from ChatGPT/OpenAI and Google; Canva XMP). This is fine for design references in docs/. Any logo asset derived for public/ should be exported fresh and checked.
- The logo is AI-assisted. Record its origin in the academic acknowledgments.
- The mockups contain fabricated values that must not be copied: 75% progress, "just a few seconds", sample counts and dates, the placeholder "The engine's original explanation appears here.", and the typo "My assesments".
- See `docs/status/2026-11-24-design-assets-intake-check.md`.

## 7. Handoff log

Orion states entries; Quill records them exactly as stated, never retroactively.

| Date | From → To | Task | Inputs | Outputs | Evidence |
|---|---|---|---|---|---|
| 2026-11-24 | Natty → Orion | Launch milestone | Brief (SHA-256 aa300abb…802de9), handoff docs/status/2026-11-24-handoff-implementation-session.md | Launch approval quoted in section 1 | Natty's chat message "I launch the milestone: yes." (approval, not test evidence) |
| 2026-11-24 | Orion → Quill | Record launch approval in milestone record | Natty's quote | Section 1 and this log updated | This file (documentation, not test evidence) |
| 2026-11-24 | Orion → Sable | Wave 1: Warm & Wise UI design spec | Brief, record, 15 references, logo, intake check | docs/design/ui/** | Pending (design spec, not test evidence) |
| 2026-11-24 | Orion → Wren | Wave 1: UX and accessibility spec | Brief, record, schema-v2 proposal, engine doc, references | docs/design/ux/** | Pending (design spec, not test evidence) |
| 2026-11-24 | Orion → Quill | Wave 1: academic docs and two stale wordings | Brief §18, handoff docs | docs/assignment/, docs/agents/, docs/research/, listed knowledge folders, two doc fixes | Pending |
| 2026-11-24 | Orion → Forge | Wave 1: start-of-milestone frozen-hash check; C2 network test harness and baseline run | Record §3 hashes, handoff-mvp-integration C2 | New tests/ files, docs/status/ evidence | Pending |
| 2026-11-24 | Orion → Vera | Wave 1 (read-only): how actual CV outputs can reach the UI without frozen-file changes | public/js/extraction/**, workers, app.js | Report to Orion | Pending (analysis, not test evidence) |
| 2026-11-24 | Orion → Atlas | Wave 1 (read-only): worker/WASM side of exposing CV outputs; responsiveness and memory lifecycle | Workers, vendor, extraction | Report to Orion | Pending (analysis, not test evidence) |
| 2026-11-24 | Vera → Orion | Wave 1 result: CV output exposure (read-only) | Extraction/worker/UI code | Report: all CV outputs already reach the main thread; no frozen-file change needed; Save in app.js:165-170 still passes ocrText/qrValues (already prohibited by schema v2 proposal, fix assigned to wave 2) | Report in Orion session (analysis, not test evidence) |
| 2026-11-24 | Atlas → Orion | Wave 1 result: worker/WASM exposure (read-only) | Workers, vendor, ADR-0002 | Report: no frozen-file/dependency/architecture change needed for exposure; deployment-readiness items flagged for later human gates (worker file locations, Tesseract worker CSP / ADR-0002 revision, vendoring and language-data licence) | Report in Orion session (analysis, not test evidence) |
| 2026-11-24 | Forge → Orion | Wave 1 result: milestone-start frozen-hash check | Record §3 | PASS, 8 of 8 match | docs/status/2026-11-24-milestone-start-frozen-hash-check.md |
| 2026-11-24 | Forge → Orion | Wave 1 result: C2 network check baseline (old UI) | tests/privacy_network_check.py (new) | REVIEW: no page/worker non-loopback request; 7 Chrome-initiated failed lookups to Google hosts. Stop condition reported to Natty; decision (Option A/B/C) pending | docs/status/2026-11-24-c2-network-check-baseline.md |
| 2026-11-24 | Quill → Orion | Wave 1 result: academic docs and two stale wordings | Brief §18 | Checklist rewrite, roster, knowledge folders, 3 research notes, analysis-engine.md and inventory.md status fixes | Documentation, not test evidence |
| 2026-11-24 | Sable → Orion | Wave 1 result: UI design spec | References, brief | docs/design/ui/warm-and-wise-visual-spec.md (Planned; contrast computed by hand, Forge to recompute) | Design spec, not test evidence |
| 2026-11-24 | Wren → Orion | Wave 1 result: UX and accessibility spec | References, brief, schema v2 | docs/design/ux/ (10 files, Planned; proposed privacy wording pending Natty, D4) | Design spec, not test evidence |
| 2026-11-24 | Orion → Sable | Wave 2: reconcile UI spec with Wren's UX spec | docs/design/ui/, docs/design/ux/ | Updated docs/design/ui/ and a conflict list | Pending (design spec) |
| 2026-11-24 | Orion → Nexus | Wave 2: implement storage schema v2 incl. Option A migration (D2 limits) and appearance preference | docs/storage/schema-v2-proposal.md, D2 | public/js/storage/**, public/js/contracts/storage.js, storage docs | Pending; Forge verifies, cipher-review reviews |
| 2026-11-24 | Sable → Orion | Wave 2 result: UI spec reconciled with UX spec | docs/design/ux/ | docs/design/ui/warm-and-wise-visual-spec.md §9 (14 remaining items listed) | Design spec, not test evidence |
| 2026-11-24 | Orion → Wren | Wave 2: resolve remaining UI/UX items R1–R14 | Sable §9 | docs/design/ux/** updates, 09 "2a. Resolution log" | Pending (design spec) |
| 2026-11-24 | Wren → Orion | Wave 2 result: R-items resolved; R4 (no artwork) and R8 (on-screen layer names) are Orion defaults Natty may override | Sable §9 | docs/design/ux/ 02, 03, 04, 05, 06, 08, 09; knowledge/wren/README.md | Design spec, not test evidence |
| 2026-11-24 | Nexus → Orion | Wave 2 result: storage schema v2 implemented, incl. Option A migration and appearance key; not run (no JS runtime available to Nexus) | Schema v2 proposal, D2 | public/js/storage/schema.js, db.js, index.js, descriptions.js (new), appearance.js (new); public/js/contracts/storage.js; storage docs | Implemented, untested |
| 2026-11-24 | Orion → cipher-review | Security review of storage schema v2 | Changed-file list, diff summary, proposal, D2 | Findings to be saved by Forge in docs/status/ | Pending |
| 2026-11-24 | Orion → Sage | Wave 2: implement shell and ScamShield UI per specs, incl. Save caller change | Sable and Wren specs, storage API, Vera/Atlas findings | public/*.html, public/css/**, public/js/app.js, public/js/ui/**, public/js/shell/** | Pending; Forge verifies |
| 2026-11-24 | Natty → Orion | Second decision set: C2 Option A with safeguards; branding 1–3; sun/moon icon; D4 revision request; doc reconciliation | Orion's decision list | Quoted in "Owner decisions, second set" | Natty's chat message (approval, not test evidence) |
| 2026-11-24 | cipher-review → Orion | Storage schema v2 review: (review outcome retained privately) | Storage files, proposal, D2 | Findings | docs/status/2026-11-24-security-review-storage-schema-v2.md (retained privately) (security review, not test evidence) |
| 2026-11-24 | Orion → Forge | Save storage review verbatim | cipher-review output | docs/status/2026-11-24-security-review-storage-schema-v2.md (retained privately) | Pending |
| 2026-11-24 | Orion → Nexus | Fix F1 (docs accuracy), F8 (read-once), F2 doc note; refresh nexus examples | Review | storage schema.js, contracts/storage.js, inventory.md, knowledge/nexus/examples | Pending; needs new review pass |
| 2026-11-24 | Orion → Quill | Record second decision set; reconcile historical proposal statuses | Natty's message | Record; status notes in historical docs | Pending (documentation) |
| 2026-11-24 | Orion → Wren | Revise privacy/storage wording per Natty; check Save consent against implemented allow-list | Natty's points, storage code | docs/design/ux/06, 04 | Pending (design spec) |
| 2026-11-24 | Orion → Sable | Vector G-shield adaptation (light/dark), optional illustration, sun/moon + Appearance label | Branding decisions 1–3 | docs/design/ui/assets/**, branding addendum | Pending (design spec) |
| 2026-11-24 | Orion → Forge | C2 harness revision per Option A safeguards; browser-only baseline; controls | Natty's safeguards | tests/privacy_network_check.py, docs/status/ | Pending |
| 2026-11-24 | Wren → Orion | Revised privacy/storage wording, Save consent vs allow-list table | Natty's second-set directions | docs/design/ux/06, 04, 05, 01, 02, 08, 09 | Design spec, not test evidence; D4 pending |
| 2026-11-24 | Sable → Orion | Vector G-shield (light/dark/mono/small), two illustrations, appearance icons, Branding addendum §13 | Branding decisions 1–3 | docs/design/ui/assets/**, visual spec §13 | Design spec, not rendered or tested |
| 2026-11-24 | Quill → Orion | Second decision set recorded; historical status notes added | Natty's message | Record; tesseract-dependency-proposal, vendor README note, extraction-pipeline, folder-structure, skills-proposal, agent-file-change-proposal | Documentation, not test evidence |
| 2026-11-24 | Orion → cipher-review | Follow-up review of storage F1/F2/F8 fixes | Changed lines, earlier review | Findings: (review outcome retained privately) | docs/status/2026-11-24-security-review-storage-schema-v2-followup.md (retained privately) (security review, not test evidence) |
| 2026-11-24 | Sage → Orion | Wave 2 build INTERRUPTED (usage limit); partial: pages, CSS, shell, most ui/ modules; app.js not yet updated | Specs | Partial files in public/ (all end cleanly) | Implemented in part, untested |
| 2026-11-24 | Forge → Orion | C2 harness revision INTERRUPTED (usage limit); harness partly edited (sha256 e17ef1b3…), no evidence file yet | Natty's safeguards | tests/privacy_network_check.py (partial) | None yet |
| 2026-11-24 | Natty → Orion | Third decision set (UX, Q4, wording directions, branding, X5/X1, priorities, version) | Orion's open-decision list | Quoted in "Owner decisions, third set" | Natty's chat message (approval, not test evidence) |
| 2026-11-24 | Orion → Sage | Resume build: app.js wiring, third-set decisions, assets, preview command | Specs, storage API, Natty's decisions | public/** (Sage's files), public/assets/** | Pending; Forge verifies |
| 2026-11-24 | Orion → Vera | Synthetic demo image (X5) | Natty's X5 approval | public/samples/demo-message.png, README, generator in tests/ | Pending |
| 2026-11-24 | Orion → Forge | Resume C2 harness revision and browser-only baseline | Natty's safeguards, partial harness | tests/privacy_network_check.py, docs/status/2026-11-24-c2-harness-revision-and-browser-baseline.md | Pending |
| 2026-11-24 | Orion → Quill | Record third decision set; Q4 decision; research-gap note | Natty's message | Record; docs/research note | Pending (documentation) |
| 2026-11-24 | Natty → Orion | X1 assignment materials supplied (owner-supplied course page (not in repository), Final Exam PDF, Masterclass PDF, guide URL) | Owner files (not in repo) | Reconciliation request | Natty's chat message (not test evidence) |
| 2026-11-24 | Orion → Quill | Requirements reconciliation against original assignment materials | Three owner sources, guide URL, checklist | docs/assignment/**, findings list | Pending (documentation) |
| 2026-11-24 | Forge → Orion | Storage v2 runtime verification: all storage checks PASS in planned run; network phases REVIEW (Chrome background); 1 FAIL = test defect corrected; D1, O2, O3, O5 noted | Storage v2, UI | Evidence | docs/status/2026-11-24-storage-v2-runtime-verification.md |
| 2026-11-24 | Orion → cipher-review / Forge | UI review, plaintext/pageshow follow-up, harness rev2 review; saved verbatim | Changed files | Reviews | docs/status/2026-11-24-security-review-ui-shell-scamshield.md (retained privately); ...-plaintext-pageshow-followup.md (retained privately); ...-c2-harness-rev2.md (retained privately) (security reviews, not test evidence) |
| 2026-11-24 | Cipher → Sage | Widened hidden-character class + 50-line cap spec | F1 | knowledge/cipher/examples/01; plaintext.js updated by Sage | Implemented; review follow-up (review outcome retained privately) |
| 2026-11-24 | Natty → Orion | Fourth decision set (Strict network mode, harness pass, storage acceptance, D4 table, assignment, UI) | Orion's reports | Quoted | Natty's chat message |
| 2026-11-24 | Orion → Forge / Sage / Nexus / Quill | Batch: harness rev3 + plaintext fixture; UI fixes (N4, theme flicker, CV/OCR/assessment labels, guide link); open timeout + O5 note; D4 table + plan wording | Fourth set | Respective files | Pending |
| 2026-11-24 | Orion (correction) | Correction to the row "Forge → Orion \| Storage v2 runtime verification": Forge's run recorded 79 PASS, 1 FAIL (test defect, corrected check PASS), 6 REVIEW (network phases), 4 INCONCLUSIVE, 1 NOTRUN (Edge); "all storage checks PASS" is Forge's summary of the storage checks only. Also, the abbreviated filenames in the "Orion → cipher-review / Forge" row are docs/status/2026-11-24-security-review-plaintext-pageshow-followup.md (retained privately) and docs/status/2026-11-24-security-review-c2-harness-rev2.md (retained privately) | — | — | docs/status/2026-11-24-storage-v2-runtime-verification.md |
| 2026-11-24 | Nexus → Orion | D1 open timeout (5 s → BLOCKED) and O5 remanence note | Storage evidence | public/js/storage/db.js, docs/storage/inventory.md | Implemented, not run |
| 2026-11-24 | Sage → Orion | Batch: N4 stale dialogs, theme-early.js (CSP-compatible), who-does-what labels, guide link; accordion heading once; About links moved | Natty's fourth set and UI feedback | public/** UI files | Implemented, not run |
| 2026-11-24 | Quill → Orion | D4 review table, test-plan wording, checklist decisions, model-setting note | Fourth set | docs/privacy/d4-wording-review.md, schema-v2-proposal §8, checklist | Documentation |
| 2026-11-24 | Orion → Vera | Feasibility of annotated suspicious-region view (read-only) | Natty's request | Report: Option A/B/C | Analysis, not test evidence |
| 2026-11-24 | Natty → Orion | Fifth decision set: Option A approved; B deferred as prioritized enhancement | Vera's assessment | Quoted | Natty's chat message |
| 2026-11-24 | Orion → Sage | Option A QR outline presentation + heading-hierarchy fix | Fifth set | render.js, copy.js, base.css | Pending; consolidated review and Forge run |
| 2026-11-25 | Forge → Orion | Harness rev3 result (entry added late, on 2026-11-25, from Orion's statement) | Fourth set; cipher-review rev2 findings (review outcome retained privately) | Self-test 131/131; mutants 33/33; baseline REVIEW; controls REVIEW; app scan not run | docs/status/2026-11-24-c2-harness-rev3.md (Tested; not Verified) |
| 2026-11-25 | Orion → cipher-review | Two reviews: batch UI/storage changes; harness rev3 (entry added late) | Changed files; rev3 evidence | Findings | Pending at the time; results in the next two rows |
| 2026-11-25 | cipher-review → Orion | Batch UI/storage review: (review outcome retained privately) (entry added late) | Changed UI and storage files | Findings | docs/status/2026-11-24-security-review-batch-ui-storage-changes.md (retained privately) (security review, not test evidence) |
| 2026-11-25 | cipher-review → Orion | Harness rev3 review: security review findings (retained privately); addressed in later revisions (entry added late) | Harness rev3 and its evidence | Findings | docs/status/2026-11-24-security-review-c2-harness-rev3.md (retained privately) (security review, not test evidence) |
| 2026-11-25 | Orion → Forge | Save both reviews verbatim (entry added late) | cipher-review output | The two review files above | The two review files above |
| 2026-11-25 | Orion → Forge | Combined verification run: INTERRUPTED by usage limit after the start hash check; no results (entry added late) | Approved combined verification plan | Start hashes only | docs/status/2026-11-24-combined-verification-raw/frozen-start.txt (retained privately) (raw output; not a result) |
| 2026-11-25 | Natty → Orion | Sixth decision set | Orion's recovery assessment | Quoted in "Owner decisions, sixth set (2026-11-25)" | Natty's chat message (approval, not test evidence) |
| 2026-11-25 | Orion → Forge | G1/G2 fix, T6 restore, cleanup, harness checks once | Sixth set, item 1 and 2 | tests/privacy_network_check.py, docs/status/2026-11-25-c2-harness-rev4* | Pending |
| 2026-11-25 | Orion → Quill | Recovery checkpoint, handoff catch-up, sixth set, D4 table completion, README draft | Sixth set, item 3; Orion's task text | docs/status/2026-11-25-recovery-checkpoint.md; this record; docs/privacy/d4-wording-review.md; docs/drafts/README-draft.md | Pending (documentation, not test evidence) |
| 2026-11-25 | Sage → Orion | Routine correction batch: dialog focus loop, Home 44 px, QR note, Res-intro tag | Earlier verification findings and approved routine fixes | public/** (Sage's files) | Implemented, not run |
| 2026-11-25 | Cipher → Orion | ADR-0002 Revision 4 and docs/security/headers-spec.md (retained privately): no `/*` CSP, partition design, route-coverage check; header content awaiting Natty | ADR-0002, deployment-readiness items | docs/adr/0002-opencv-js-csp-strategy.md, docs/security/headers-spec.md (retained privately) | Not tested; header content awaiting Natty |
| 2026-11-25 | Natty → Orion | D4 consolidated decision | Orion's D4 review table | Recorded verbatim in docs/privacy/d4-owner-decision-2026-11-25.md | Natty's chat message (approval, not test evidence) |
| 2026-11-25 | Orion → Quill | Record D4 decision | Natty's message | docs/privacy/d4-owner-decision-2026-11-25.md; status block in docs/privacy/d4-wording-review.md; this record | Documentation, not test evidence |
| 2026-11-25 | Orion → Sage / Wren / Forge | D4 implementation (Sage), spec sync (Wren), targeted verification (Forge) | docs/privacy/d4-owner-decision-2026-11-25.md | Pending | Pending |
| 2026-11-25 | Atlas → Orion | Provisioning and worker move: OpenCV.js 5.1.0 confirmed identical to the official release asset; eng.traineddata replaced with official tessdata 4.1.0; workers moved to /workers/opencv/ and /workers/tesseract/ | Vendor files, official release assets | public/vendor/README.md, THIRD-PARTY-NOTICES.md, language data, worker files | Implemented, not tested |
| 2026-11-25 | Orion → Atlas | Apply headers to netlify.toml, local testing only | ADR-0002 Revision 4, docs/security/headers-spec.md (retained privately), Natty's header local-testing approval | netlify.toml | Pending at the time |
| 2026-11-25 | Atlas → Orion | netlify.toml applied, LOCAL TESTING ONLY (sha256 f8bea4ea…): 24 rules, no /* CSP; deviations: OCR worker path, /404.html rule | Headers spec | netlify.toml | Implemented, not tested |
| 2026-11-25 | Sage → Orion | D4 wording applied (approved-d4 / conditional-d4 markers) | docs/privacy/d4-owner-decision-2026-11-25.md | public/** (Sage's files) | Implemented, not tested |
| 2026-11-25 | Wren → Orion | docs/design/ux/06 synced to the D4 decision (Revision 3) | D4 decision | docs/design/ux/06 | Design spec, not test evidence |
| 2026-11-25 | Sage → Orion | 404 page | Natty's 404 approval | public/404.html | Implemented, not tested |
| 2026-11-25 | Natty → Orion | Header local-testing approval; 404 approval; README and same-origin notes; P9 mapping clarifications | Orion's questions and reports | Recorded as relayed by Orion; Natty's exact wording not quoted to Quill | Natty's chat messages (approval, not test evidence) |
| 2026-11-25 | Orion → Quill | Checkpoint 2 and this handoff-log catch-up | Orion's task text | docs/status/2026-11-25-checkpoint-2.md; this log | Documentation, not test evidence |
| 2026-11-25 | cipher-review → Orion | Headers, dependencies and D4 review: (review outcome retained privately) | Headers, dependency and D4 materials | Findings | docs/status/2026-11-25-security-review-headers-deps-d4.md (retained privately) (security review, not test evidence) |
| 2026-11-25 | Orion → Forge | Save the headers/deps/D4 review verbatim | cipher-review output | docs/status/2026-11-25-security-review-headers-deps-d4.md (retained privately) | Saved verbatim, as stated by Orion |
| 2026-11-25 | Natty → Orion | Eighth decision set (F6, F7 retained; F8 held) | Orion's findings | Quoted in "Owner decisions, eighth set (2026-11-25)" | Natty's chat message (approval, not test evidence) |
| 2026-11-25 | Orion → Cipher | F3 spec and F4 ADR-0002 reconciliation | Eighth set, review findings | Pending | Pending |
| 2026-11-25 | Orion → Atlas | F3 netlify.toml rule; Tesseract.js licence notices | Eighth set, review findings | Pending | Pending |
| 2026-11-25 | Orion → Quill | Record the eighth decision set and these handoffs | Natty's message | This record | Done (documentation, not test evidence) |
| 2026-11-25 | Forge → Orion | Combined verification 2 | Authorized single combined run (eighth set note) | Results are as emitted in the evidence file; Quill does not restate them | docs/status/2026-11-25-combined-verification-2.md |
| 2026-11-25 | Orion → Forge | F3/F4 corrections review saved | cipher-review output | Review saved | docs/status/2026-11-25-security-review-f3-f4-corrections.md (retained privately) (security review, not test evidence) |
| 2026-11-26 | Natty → Orion | Ninth decision set | Orion's reports | Recorded as relayed by Orion in "Owner decisions, ninth set (2026-11-26)" | Natty's chat message (approval, not test evidence) |
| 2026-11-26 | Orion → Sage / Cipher / Atlas / Forge / Quill | Correction batch from the ninth set | Ninth set | Pending | Pending |
| 2026-11-26 | Cipher → Orion | R1/R2 done | Ninth set, item 6 (R1 to R4) | R1 and R2 completed, as stated by Orion | Not stated by Orion; no evidence file cited (not test evidence) |
| 2026-11-26 | Sage → Orion | P14 in Reset dialog; BLOCKED → P9 + P9blocked; P5 behaviour (Implemented, not run). Investigation stop: load-blocked shows P14 without a pending deletion; `isResetPending` is not exported; no fitting wording | Ninth set, items 2 to 4 | Implemented, not run; investigation stopped with the three findings stated | Not run; no evidence file. Report in Orion session (not test evidence) |
| 2026-11-26 | Natty → Orion | Tenth decision set | Orion's three recommendations | Quoted in "Owner decisions, tenth set (2026-11-26)" | Natty's chat message (approval, not test evidence) |
| 2026-11-26 | Orion → Nexus | Export `isResetPending` to the storage interface (narrow scope; confirm and document whether it identifies only a Reset started by the current tab) | Tenth set, item 1 | Pending | Pending |
| 2026-11-26 | Orion → Wren / Quill | Wording records: assign the ID for the new blocked-access wording (Wren); record the wording and P14's narrowed condition (Quill) | Tenth set, items 2 and 3 | Quill: this record and docs/privacy/d4-wording-review.md. Wren: pending | Documentation, not test evidence |
| 2026-11-26 | Orion → Sage | Conditional P14 presentation and the new blocked-access wording, after the Nexus export | Tenth set, items 2 and 3 | Pending | Pending |
| 2026-11-26 | Nexus → Orion | `isResetPending` exported to the storage interface; confirmed it covers only a Reset started by this tab (false for other tabs, other BLOCKED causes and after reload) | Tenth set, item 1 | `public/js/storage/index.js` re-export (as stated by Orion; cipher-review read it at line 27) | Implemented. Runtime behavior covered by Forge's rows in docs/status/2026-11-26-targeted-verification.md (Tested, passed; not marked Verified) |
| 2026-11-26 | Wren → Orion | Final ID for the new blocked-access wording confirmed: P14b | Tenth set, item 3 | P14b ID, as stated by Orion | Design spec, not test evidence |
| 2026-11-26 | Sage → Orion | Conditional P14 / P14b presentation (P14 when a Reset from this tab is pending, P14b for blocked access otherwise) | Tenth set, items 2 and 3; Nexus export | `public/**` (Sage's files), as stated by Orion | Implemented. Forge rows: docs/status/2026-11-26-targeted-verification.md (Tested, passed; `P14X-USER-PATHS` REVIEW, decision D-1 open; not marked Verified) |
| 2026-11-26 | Atlas → Orion | R3 (notices), R4 sentence, licence texts | Ninth set, items 6 and 7 | `public/vendor/README.md`, `public/vendor/THIRD-PARTY-NOTICES.md`, licence texts, `netlify.toml` comment change (comment-only per Atlas, as stated by Orion). Public redistribution clearance stays open | Implemented, not tested. Reviewed, not tested: docs/status/2026-11-26-security-review-correction-batch.md (retained privately) (security review, not test evidence) |
| 2026-11-26 | cipher-review → Orion | Correction-batch review: (review outcome retained privately) | Changed files of the correction batch | (review outcome retained privately) | docs/status/2026-11-26-security-review-correction-batch.md (retained privately) (security review by cipher-review, not test evidence) |
| 2026-11-26 | Forge → Orion | C2 preparation: launcher v2, probe redirection, new browser-only baseline, axe-core provenance | Ninth set, items 1 and 9 | Dev run OVERALL FAIL (one `browser_ui` row in `pre`); probe batch PASS 10 / REVIEW 2; baseline OVERALL REVIEW; axe-core 4.14.1 obtained, integrity matches the registry. No application verdict | docs/status/2026-11-26-c2-prep-and-baseline.md |
| 2026-11-26 | Forge → Orion | Targeted verification: storage messages, P5, axe-core, legacy harness check, header route coverage | Tenth set; ninth set items 2 to 4 | Combined harness corrected cases 34 PASS; targeted harness 91 PASS, 1 FAIL (Forge's own assertion, corrected, rerun PASS), 1 REVIEW, 2 INCONCLUSIVE; axe-core 0 violations in 40 runs (automated only; accessibility INCOMPLETE); legacy cases mixed (D-3); `T8-static` FAIL (D-4); header coverage REVIEW. Open: D-1, D-3, D-4, D-6 | docs/status/2026-11-26-targeted-verification.md |
| 2026-11-26 | Forge → Orion | Final C2 Strict application rerun (Option A settle wait): OVERALL FAIL | Eleventh set, item 1 | `pre` FAIL (one `browser_ui` row, `chrome://theme/colors.css`); all later phases REVIEW (Chrome background only); 0 rows attributed to the app. No further reruns authorized | docs/status/2026-11-26-c2-final-rerun.md |
| 2026-11-26 | Natty → Orion | Eleventh decision set (Option A approval; licensing and vendor README directions) | Orion's reports | Recorded as relayed by Orion in "Owner decisions, eleventh set (2026-11-26)" | Natty's chat message (approval, not test evidence) |
| 2026-11-26 | Sage / Wren → Orion | Comment fixes | Not relayed to Quill | Comment-only edits in files owned by Sage and Wren; contents not relayed to Quill | Not stated by Orion; no evidence file cited (not test evidence) |
| 2026-11-26 | Orion → Quill | Engineering checkpoint and this record update | Eleventh set; Forge's four 2026-11-26 evidence files | docs/status/2026-11-26-engineering-checkpoint.md; this record | Documentation, not test evidence |
