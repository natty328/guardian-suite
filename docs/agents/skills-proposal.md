# Shared skills proposal

> **Current status (2026-11-24), added by Quill. The text below is the historical 2026-11-21 proposal and is not rewritten.** The state it describes (nine agents, nine draft skills, none installed) is **out of date**. The team now has 11 agents (orion, vera, atlas, nexus, cipher, cipher-review, sage, sable, wren, forge, quill) and `.claude/skills/` holds 10 skills, including `design-specification`, which this proposal does not list. The installed skills are the ten folders found in `.claude/skills/`. Status: **Implemented** (the files exist). No test of any skill in real use is recorded, so none is Tested or Verified. Evidence: `docs/agents/roster.md` (Implemented) and `docs/status/2026-11-24-governance-amendment-2-verification.md` (Quill read only its title; what it records about skills is **not verified** by Quill). The skill text may have been changed in a governance session after this proposal; the installed files are the authority, not the drafts in `docs/agents/skill-drafts/`.

Author: Quill (documentation). Date: 2026-11-21. Status: **Planned** (proposal only). ADR-0001 says `.claude/skills/` is governance-controlled. Natty creates the skills in a separate approved session. The drafts are in `docs/agents/skill-drafts/<skill-name>/SKILL.md`. None is installed, and none has been tested in use.

## Why these nine

ADR-0001 requires "shared skills in `.claude/skills`" and says to keep additions to the minimum. Each skill below covers something several agents must do the same way, so the rule lives in one place and is not repeated in each agent file. All nine are drawn from current rules (CLAUDE.md, agent files, ADR-0001, ADR-0002) and from the recorded feasibility work. They add no new rules.

Overlap is avoided on purpose: the approval skill holds approval rules, the evidence skill holds the evidence format, and the others point to them.

## Summary

| # | Skill | Main users |
|---|---|---|
| 1 | safe-plain-text-rendering | Cipher, Sage, Vera, Forge, Quill (wording only) |
| 2 | opencv-mat-lifecycle | Vera, Atlas, Forge |
| 3 | evidence-recording | Forge (writes); Orion, Quill, Vera (cite); cipher-review (labels its saved reviews) |
| 4 | source-recording | Vera, Atlas, Nexus, Cipher, Sage, Forge, Quill |
| 5 | approval-and-escalation-gate | All nine |
| 6 | network-guard-check | Forge, Atlas, Cipher, cipher-review, Vera |
| 7 | indexeddb-persistence-and-migrations | Nexus, Forge |
| 8 | accessible-ui-workflows | Sage, Forge, Quill |
| 9 | static-deployment-verification | Atlas, Cipher, Forge, Orion |

## 1. safe-plain-text-rendering

- **Purpose:** keep OCR text, QR contents, and extracted URLs inert.
- **When:** any code, test, review, or doc touching that text.
- **Agents:** Cipher (owns helper), Sage, Vera, Forge, Quill (wording only). cipher-review reviews against this rule but does not list it as a skill of its own (see `knowledge/cipher-review/README.md`).
- **Key steps:** `textContent` only; no `innerHTML`; links not clickable; never fetch or preview a link; never build code or names from text; signs, not verdicts.
- **Inputs/outputs:** in, changed files or synthetic strings; out, checklist and a Forge test (planted `<script>` and `javascript:` strings).
- **Links:** ADR-0001 (Accepted); knowledge/cipher, sage, quill.
- **Acceptance:** a reviewer can run the checklist in under 10 minutes; Forge's rendering test is described in the skill and recorded when run.

## 2. opencv-mat-lifecycle

- **Purpose:** keep OpenCV.js in a worker and free every `cv.Mat`.
- **When:** writing, reviewing, or testing OpenCV code.
- **Agents:** Vera, Atlas, Forge.
- **Key steps:** worker only; `.delete()` in `try/finally`; tracker wrapper (created minus deleted equals 0); error-path runs; prove the detector catches a planted leak (the first feasibility run failed because heap size did not grow, so a stable heap was not proof of no leak); previews from real output.
- **Inputs/outputs:** in, pipeline code or test plan; out, checklist and Forge evidence.
- **Links:** ADR-0001 (checkpoint 3 is still an OPEN QUESTION); docs/status/2026-11-21-opencv-feasibility-evidence.md; knowledge/vera, atlas, forge.
- **Acceptance:** covers success and error paths; says plainly that the cleanup-check method is undecided until the ADR question is answered.

## 3. evidence-recording

- **Purpose:** one format for docs/status/.
- **When:** recording a result, saving a review, or citing either.
- **Agents:** Forge writes; Orion, Quill and Vera cite; cipher-review follows the labeling rule ("not test evidence") and its output is saved by Forge.
- **Key steps:** exact command; environment; verbatim output; Observed / Interpretation / Unresolved; never upgrade a verdict; reviews labeled "not test evidence."
- **Inputs/outputs:** in, a test run; out, `docs/status/<date>-<topic>.md`.
- **Links:** CLAUDE.md "Verification"; knowledge/forge, quill, cipher-review.
- **Acceptance:** a stranger could rerun the command; no result is shown as better than emitted.

## 4. source-recording

- **Purpose:** every outside source recorded the same way.
- **When:** after approved read-only research.
- **Agents:** all with WebFetch (Vera, Atlas, Nexus, Cipher, Sage, Forge, Quill).
- **Key steps:** title, URL, version, date checked in `knowledge/<area>/sources.md`; mark summary-only claims **[UNCONFIRMED]**; no project or user data in requests.
- **Inputs/outputs:** in, an approved URL; out, one sources.md entry.
- **Links:** CLAUDE.md "Sources and explanations"; every knowledge folder.
- **Acceptance:** each entry has all four required fields.

## 5. approval-and-escalation-gate

- **Purpose:** one clear list of what needs Natty's yes, and when to stop.
- **When:** before any possibly restricted action; when a task grows or instructions conflict.
- **Agents:** all nine.
- **Key steps:** only Natty's own "yes" counts; one approval, one action; delegation is not approval; stop, report in a short format, wait.
- **Inputs/outputs:** in, a planned action; out, proceed or a short stop-and-ask report.
- **Links:** CLAUDE.md; every agent file; knowledge/orion. Every knowledge folder's README should list it.
- **Acceptance:** matches CLAUDE.md exactly. If the skill and CLAUDE.md differ, CLAUDE.md wins.

## 6. network-guard-check

- **Purpose:** show whether anything leaves the site's origin.
- **When:** designing, running, or reviewing a network test.
- **Agents:** Forge, Atlas, Cipher, cipher-review, Vera.
- **Key steps:** loopback-only server plus a second "other origin" server; names fail to resolve; fresh Chrome profile; NetLog with tiers and attribution; verdicts PASS, REVIEW, FAIL, ERROR; test the monitor with a planted request; test three phases separately.
- **Inputs/outputs:** in, built page or harness; out, Forge evidence.
- **Links:** docs/research/network-monitoring-method.md; ADR-0001 checkpoint 1; knowledge/forge, cipher, cipher-review.
- **Acceptance:** REVIEW is never reported as PASS; known gaps are listed (IP literals, one machine, OS traffic). Open point: confirm the "unknown" tier mapping with Forge.

## 7. indexeddb-persistence-and-migrations

- **Purpose:** explicit, text-only, deletable saved results.
- **When:** designing, building, reviewing, or testing storage.
- **Agents:** Nexus, Forge (Sage for UI messages). cipher-review reviews storage changes but does not list this as its own skill.
- **Key steps:** save only on click; no images; versioned schema with `onupgradeneeded` migrations; handle `blocked`, `versionchange`, errors, quota; delete one; Reset app data; inventory in docs/storage/inventory.md; Tesseract `cacheMethod: 'none'`.
- **Inputs/outputs:** in, storage design or code; out, checklist, inventory update, Forge storage test.
- **Links:** ADR-0001 "Persistence", storage checkpoint; knowledge/nexus, forge.
- **Acceptance:** upgrade tested from each older version; Reset returns storage to baseline; save notice wording approved by Natty before release.

## 8. accessible-ui-workflows

- **Purpose:** build and check the UI toward WCAG 2.2 AA.
- **When:** any UI screen or UI wording.
- **Agents:** Sage, Forge, Quill.
- **Key steps:** keyboard, visible focus, labels, focus management, live regions for progress and errors, text alternatives for canvases, contrast, reduced motion, partial-result clarity, manual and automated checks.
- **Inputs/outputs:** in, a screen; out, checklist or Forge evidence with who/method/result for each manual check.
- **Links:** ADR-0001 checkpoints 5 and 9; knowledge/sage, forge, quill.
- **Acceptance:** claims say "targets WCAG 2.2 AA" until Forge verifies; missing manual checks mark verification incomplete. An automated checker such as axe-core needs Natty's approval first (ADR-0001).

## 9. static-deployment-verification

- **Purpose:** configure and check the Netlify static deployment.
- **When:** headers, netlify.toml, deploy preview, the live Chrome check.
- **Agents:** Atlas, Cipher, Forge, Orion.
- **Key steps:** no build command; non-overlapping `_headers` rules (no CSP on `/*`, one rule per HTML path, one for the exact worker path); no outside requests; deploy-preview header checks; Chrome check; each connection, deploy, and push needs a separate approval.
- **Inputs/outputs:** in, config and a deploy preview URL; out, Forge evidence and header mismatch reports.
- **Links:** ADR-0001; ADR-0002 (Proposed at the time of writing, so confirm its status); docs/research/csp-and-web-workers.md; knowledge/atlas, cipher, forge.
- **Acceptance:** header design matches the ADR in force; precedence between overlapping Netlify rules is tested on a deploy preview, not assumed.

## Decisions for Natty (governance session)

1. Approve the list of nine, or remove any that is more than the course needs.
2. Confirm that the installed Claude Code version supports a `skills:` field in subagent frontmatter. If not, agent files mention skills in the body text instead.
3. ADR-0002 is Proposed. Skill 9 refers to it. Decide whether to install skill 9 before the ADR is accepted.
4. Skill 6 depends on an unconfirmed detail (the "unknown" tier mapping).
5. Drafts were not run, and no skill has been tested in a real session.
