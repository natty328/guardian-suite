# Knowledge index

Author: Quill (documentation). Date: 2026-11-21. Status: **Planned** structure with written content; nothing here is **Verified**.

`knowledge/` holds one folder per specialist: short sourced notes and small examples. It is reference material for the team. It is not application code and not test evidence. Every statement about images staying on the device is a **design goal** (CLAUDE.md), not a verified fact.

## The eleven folders

Skills are **drafts pending governance**. They live in [docs/agents/skill-drafts/](../docs/agents/skill-drafts/) and none is installed (`.claude/skills/` is governance-controlled). Skill lists follow [docs/agents/roster.md](../docs/agents/roster.md), reconciled with each folder README on 2026-11-21.

| Agent | Folder | Owner | Skills | Notes | Examples | Example status |
|---|---|---|---|---|---|---|
| Vera | [vera/](vera/README.md) | Vera | opencv-mat-lifecycle, safe-plain-text-rendering, source-recording, evidence-recording (citing), network-guard-check, approval-and-escalation-gate | [01 OpenCV.js in a worker and Mat lifecycle](vera/docs/01-opencv-js-in-a-worker-and-mat-lifecycle.md); [02 QR detection and OCR preprocessing](vera/docs/02-qr-detection-and-ocr-preprocessing.md) | [01 worker-qr-decode](vera/examples/01-worker-qr-decode/README.md); [02 preprocess-preview](vera/examples/02-preprocess-preview/README.md) | Both Unverified (not yet executed) |
| Atlas | [atlas/](atlas/README.md) | Atlas | opencv-mat-lifecycle, source-recording, approval-and-escalation-gate, network-guard-check, static-deployment-verification | [01 Serving library assets locally](atlas/docs/01-serving-library-assets-locally.md); [02 Netlify static deploy and headers](atlas/docs/02-netlify-static-deploy-and-headers.md) | [01 worker-opencv-loader](atlas/examples/01-worker-opencv-loader/README.md); [02 local-static-server](atlas/examples/02-local-static-server/README.md) | Both Unverified (not yet executed) |
| Nexus | [nexus/](nexus/README.md) | Nexus | indexeddb-persistence-and-migrations, source-recording, approval-and-escalation-gate | [01 IndexedDB versioning and migrations](nexus/docs/01-indexeddb-versioning-and-migrations.md); [02 Deletion and Reset app data](nexus/docs/02-deletion-and-reset-app-data.md) | [01 saved-results-store](nexus/examples/01-saved-results-store/README.md); [02 reset-app-data](nexus/examples/02-reset-app-data/README.md) | Both Unverified (not yet executed) |
| Cipher | [cipher/](cipher/README.md) | Cipher | safe-plain-text-rendering, source-recording, network-guard-check, approval-and-escalation-gate, static-deployment-verification | [01 Untrusted OCR/QR text, plain rendering](cipher/docs/01-untrusted-ocr-qr-text-plain-rendering.md); [02 URL warning signs with WHATWG URL](cipher/docs/02-url-warning-signs-with-whatwg-url.md) | [01 render-plain-text](cipher/examples/01-render-plain-text/README.md); [02 extract-url-signs](cipher/examples/02-extract-url-signs/README.md) | Both Unverified (not yet executed) |
| cipher-review | [cipher-review/](cipher-review/README.md) | cipher-review (read-only; Forge saved the folder verbatim from its draft) | approval-and-escalation-gate, evidence-recording, network-guard-check | [01 Independent review method](cipher-review/docs/01-independent-review-method.md); [02 Auditing CSP, provenance and untrusted text](cipher-review/docs/02-auditing-csp-provenance-and-untrusted-text.md) | [01 review findings for a synthetic diff](cipher-review/examples/01-review-findings-for-a-synthetic-diff/README.md); [02 CSP header audit](cipher-review/examples/02-csp-header-audit/README.md) | Both Unverified, not yet checked |
| Sage | [sage/](sage/README.md) | Sage | accessible-ui-workflows, safe-plain-text-rendering, source-recording, approval-and-escalation-gate | [01 Accessible screenshot upload](sage/docs/01-accessible-screenshot-upload.md); [02 Presenting signs and previews](sage/docs/02-presenting-signs-and-previews.md) | [01 upload-component](sage/examples/01-upload-component/README.md); [02 signs-list](sage/examples/02-signs-list/README.md) | Both Unverified (not yet executed) |
| Forge | [forge/](forge/README.md) | Forge | evidence-recording, network-guard-check, opencv-mat-lifecycle (tracker), indexeddb-persistence-and-migrations, accessible-ui-workflows, static-deployment-verification, safe-plain-text-rendering, source-recording, approval-and-escalation-gate | [01 Evidence discipline](forge/docs/01-evidence-discipline.md); [02 Network monitoring method](forge/docs/02-network-monitoring-method.md) | [01 netlog-tier-classifier](forge/examples/01-netlog-tier-classifier/README.md); [02 mat-tracker-leak-control](forge/examples/02-mat-tracker-leak-control/README.md) | Both Unverified (not yet executed) |
| Quill | [quill/](quill/README.md) | Quill | evidence-recording (citing), source-recording, safe-plain-text-rendering (wording only), accessible-ui-workflows (claims wording), approval-and-escalation-gate | [01 Signs not verdicts and plain language](quill/docs/01-signs-not-verdicts-and-plain-language.md); [02 ADRs and research notes](quill/docs/02-adrs-and-research-notes.md) | [01 adr-english-only-ocr](quill/examples/01-adr-english-only-ocr/README.md); [02 sign-explanations](quill/examples/02-sign-explanations/README.md) | Both Unverified, not yet checked |
| Orion | [orion/](orion/README.md) | Orion (read-only; written by Quill, not reviewed by Orion) | approval-and-escalation-gate, evidence-recording (citing), static-deployment-verification (approvals and coordination only; no note or example) | [01 Approval gates and delegation](orion/docs/01-approval-gates-and-delegation.md); [02 Sequencing and escalation](orion/docs/02-sequencing-and-escalation.md) | [01 delegation-brief](orion/examples/01-delegation-brief/README.md); [02 escalation-report](orion/examples/02-escalation-report/README.md) | Both Unverified, not yet checked (synthetic, nobody should act on them) |
| Sable | [sable/](sable/README.md) | Sable | design-specification, accessible-ui-workflows (both Planned until installed) | **Planned**: [docs placeholder](sable/docs/README.md) | **Planned**: [examples placeholder](sable/examples/README.md) | **Planned** (no examples yet) |
| Wren | [wren/](wren/README.md) | Wren | design-specification, accessible-ui-workflows (both Planned until installed) | **Planned**: [docs placeholder](wren/docs/README.md) | **Planned**: [examples placeholder](wren/examples/README.md) | **Planned** (no examples yet) |

## Shared folder template

Every folder follows the layout first used in [vera/](vera/README.md):

```
knowledge/<area>/
  README.md            owner, purpose, status words, contents, example status,
                       skills used, related links, rules that apply
  sources.md           each source: title, URL (or internal path), version,
                       date checked, what it supports, read or only cited
  docs/
    01-<topic>.md      short sourced note
    02-<topic>.md      short sourced note
  examples/
    01-<name>/README.md   small example, labeled untested until run
    02-<name>/README.md   small example, labeled untested until run
```

Some examples add a code or document file beside their README. Outside sources read only as summaries are marked **[UNCONFIRMED]** in the folder's `sources.md`.

## Status words

The four labels for features and claims in project docs are **Planned**, **Implemented**, **Tested** (always with passed, failed or incomplete stated) and **Verified** (Forge-marked, with an evidence file in `docs/status/`).

The folder READMEs use **Unverified** in example tables. It is shorthand for "not Verified". It is not a fifth label and must not appear in a public feature table. Mapping:

| Folder README word | Label to use in project docs |
|---|---|
| Unverified (not yet executed / not yet checked) | **Planned**, or **Implemented** if the code is written but nothing has been run. No test results are recorded. |
| Unverified, but run with recorded results that did not all pass or are incomplete | **Tested**, with failed or incomplete stated |
| Verified | **Verified**, with a link to the file in `docs/status/` |

Today every example is in the first row. This mapping follows the instruction given to Quill on 2026-11-21. [Documentation note 01, section 4](quill/docs/01-signs-not-verdicts-and-plain-language.md) recorded the same question as open for Orion, so Orion should confirm it. When unsure, use the lower label.

## How examples get verified

1. Natty approves the run. Running examples is not part of writing them.
2. Forge runs each example with the existing approach: Python (standard library) plus headless Chrome, with the loopback-only server used for the feasibility harness. **No Node.** An example that needs Node, or any new tool, dependency or browser, needs its own separate approval first.
3. Forge saves the exact command and the real output under `docs/status/`, following the format in [testing note 01](forge/docs/01-evidence-discipline.md). Pass, fail, review and error are reported as emitted, never upgraded.
4. Only then may the example's status change in its folder README, with a link to the evidence file. Writers (including Quill and cipher-review) never mark their own work Verified.
5. Document-style examples (Quill's and Orion's) are checked by applying their checklists, with the grep or listing commands in each example README. Those commands are untested until Forge runs them.
6. Examples that touch rendering, URLs, storage or network behavior also need a cipher-review pass.

## Known inconsistencies

- **Agent files.** `orion.md` and `cipher-review.md` do not yet reference their folders (governance session).
- **Reviewed text.** `cipher-review/README.md` still has a "Discrepancy for governance" paragraph describing the older skill list in the proposal. It is resolved by the dated Update note (2026-11-21) directly below that paragraph; the original paragraph text is kept verbatim. The proposal was reconciled on 2026-11-21 to match that folder.
