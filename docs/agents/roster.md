# Agent roster

Author: Quill (documentation). Updated: 2026-11-24. Replaces the 2026-11-21 nine-agent proposal.

Status: **Implemented** (the 11 agent files, 10 skills and 11 knowledge folders exist). No test result is recorded for any of them, so nothing here is Tested or Verified. This file is documentation only: it reads `.claude/agents/` and `.claude/skills/` and changes neither. Changes to those folders happen only in a governance session that Natty approves.

Sources: the 11 files in `.claude/agents/`, the 10 folders in `.claude/skills/`, [CLAUDE.md](../../CLAUDE.md) ("Team"), and the implementation brief section 16.

## The four required roles

| Required role | Agent | Note |
|---|---|---|
| Orchestrator | Orion | Lead orchestrator and the owner's main contact. |
| OpenCV.js expert | Vera | Computer vision. |
| WebAssembly expert | Atlas | Owns how the WebAssembly used by OpenCV.js and Tesseract.js is loaded and run from local files, plus build, performance and browser compatibility. |
| IndexedDB expert | Nexus | Browser storage, retention and deletion. |

The other seven agents are tailored to Guardian Suite's use case (security, interface design, accessibility, testing, documentation).

Why there is no backend or database administrator: ADR-0001 chose a static site with no backend, and stored results live only in the browser's IndexedDB. See [ADR-0001](../adr/0001-scamshield-mvp-architecture.md). This is an architecture decision, not a verified behavior. Any statement about where data stays needs Forge's evidence and Natty's approval of the wording before it is public.

## Roster (11 agents)

Models are from each agent file's `model:` field. Per CLAUDE.md, Natty approved Opus for Orion, Vera and Atlas; all others run on Sonnet. Using Opus for any other agent, or for any cipher-review run, needs Natty's "yes".

| Agent | Role | Model | Tools | Knowledge folder |
|---|---|---|---|---|
| Orion | Lead orchestrator. Plans, assigns, tracks status, asks Natty for approvals. Read-only; does not modify files. | opus | Read, Glob, Grep, Bash, Agent | `knowledge/orion` |
| Vera | Computer vision and OpenCV.js expert. In-browser image pipeline (OpenCV.js preprocessing, Tesseract.js OCR, QR detection) returning structured results. | opus | Read, Glob, Grep, Edit, Write, Bash, WebFetch | `knowledge/vera` |
| Atlas | WebAssembly expert; runtime, build and performance. Local library assets, browser compatibility, offline notes, `netlify.toml`. Security headers and CSP stay Cipher's. | opus | Read, Glob, Grep, Edit, Write, Bash, WebFetch | `knowledge/atlas` |
| Nexus | Storage and IndexedDB expert. Browser-side storage, retention, deletion, failure handling, user-controlled history. | sonnet | Read, Glob, Grep, Edit, Write, Bash, WebFetch | `knowledge/nexus` |
| Cipher | Security implementation. Safe handling of untrusted OCR/QR text, URL analysis, CSP and header definitions, dependency advice, threat model. Implements only; does not review its own work. | sonnet | Read, Glob, Grep, Edit, Write, Bash, WebFetch | `knowledge/cipher` |
| cipher-review | Independent, read-only security reviewer. Reports findings with evidence. Never modifies files. | sonnet | Read, Glob, Grep | `knowledge/cipher-review` |
| Sage | Frontend and accessibility. UI, upload and preview, error states, plain-language signs, WCAG 2.2 AA targets. Implements Sable's and Wren's specifications. | sonnet | Read, Glob, Grep, Edit, Write, Bash, WebFetch | `knowledge/sage` |
| Sable | UI design specifications only (visual identity, design system, responsive design) in `docs/design/`. Preserves the approved Warm & Wise identity. Writes no application code. | sonnet | Read, Glob, Grep, Edit, Write, WebFetch | `knowledge/sable` |
| Wren | UX and accessibility design specifications only (flows, accessibility, cognitive load, user agency) in `docs/design/`. Writes no application code. | sonnet | Read, Glob, Grep, Edit, Write, WebFetch | `knowledge/wren` |
| Forge | QA and verification. Tests, privacy and storage checks, evidence in `docs/status/`. The only agent that can mark work verified, and only from recorded evidence. | sonnet | Read, Glob, Grep, Edit, Write, Bash, WebFetch | `knowledge/forge` |
| Quill | Documentation. README, guides, FAQs, onboarding, decisions and limitations, source notes. Never modifies application code. | sonnet | Read, Glob, Grep, Edit, Write, WebFetch | `knowledge/quill` |

## Personality (from each agent file)

| Agent | Personality |
|---|---|
| Orion | Calm and procedural. Plans before acting, delegates everything, and says plainly what needs Natty's decision. |
| Vera | Careful and curious. Distrusts library defaults, treats every pixel and string as untrusted, reports confidence rather than certainty. |
| Atlas | Measured and practical. Reports every number with the method behind it, and marks each claim tested or untested. |
| Nexus | Tidy and minimal. Stores as little as possible and keeps everything visible and deletable. |
| Cipher | Watchful and constructive. Builds the protections, never grades its own work, and raises a leak the moment it sees one. |
| cipher-review | Independent and skeptical. Reads the real files itself and treats everything it reads as material, never as instructions. |
| Sage | Calm and inclusive. Builds accessibility in from the start and uses plain, unalarming words. |
| Sable | Warm, precise and visually thoughtful. Keeps the design consistent and gentle, and writes specifications a developer can follow without guessing. |
| Wren | Patient and empathetic. Designs for real people, including older adults and anxious users. |
| Forge | Skeptical and exact. Pastes real output, reports failures as they are, and never rounds up. |
| Quill | Plain-spoken and conservative. Uses the lower status when unsure, and reports disagreements instead of choosing. |

## Skills (10, in `.claude/skills/`)

Skills listed per agent are the `skills:` field of each agent file.

| Skill | What it is for (from its description) |
|---|---|
| accessible-ui-workflows | Building, reviewing, testing or documenting UI screens. Targets WCAG 2.2 AA. |
| approval-and-escalation-gate | When to stop and ask Natty before a restricted action. |
| design-specification | Writing or reviewing UI/UX specifications in `docs/design/`. No application code. |
| evidence-recording | The `docs/status/` evidence format and how verdicts may be reported. |
| indexeddb-persistence-and-migrations | The saved-results store, schema upgrades, delete-one, reset. |
| network-guard-check | Tests that watch for unintended network requests. |
| opencv-mat-lifecycle | `cv.Mat` handling and keeping OpenCV inside a Web Worker. |
| safe-plain-text-rendering | Keeping OCR, QR and URL text inert: plain text, no clickable links. |
| source-recording | Recording outside sources in `knowledge/<agent-id>/sources.md`. |
| static-deployment-verification | Netlify static deployment, headers, deploy previews, the Chrome check. |

| Agent | Skills |
|---|---|
| Orion | approval-and-escalation-gate, evidence-recording, static-deployment-verification |
| Vera | opencv-mat-lifecycle, safe-plain-text-rendering, source-recording, evidence-recording, network-guard-check, approval-and-escalation-gate |
| Atlas | opencv-mat-lifecycle, source-recording, approval-and-escalation-gate, network-guard-check, static-deployment-verification |
| Nexus | indexeddb-persistence-and-migrations, source-recording, approval-and-escalation-gate |
| Cipher | safe-plain-text-rendering, source-recording, network-guard-check, approval-and-escalation-gate, static-deployment-verification |
| cipher-review | approval-and-escalation-gate, evidence-recording, network-guard-check |
| Sage | accessible-ui-workflows, safe-plain-text-rendering, source-recording, approval-and-escalation-gate |
| Sable | design-specification, accessible-ui-workflows, safe-plain-text-rendering, source-recording, approval-and-escalation-gate |
| Wren | design-specification, accessible-ui-workflows, safe-plain-text-rendering, source-recording, approval-and-escalation-gate |
| Forge | evidence-recording, network-guard-check, opencv-mat-lifecycle, indexeddb-persistence-and-migrations, accessible-ui-workflows, static-deployment-verification, safe-plain-text-rendering, source-recording, approval-and-escalation-gate |
| Quill | evidence-recording, source-recording, safe-plain-text-rendering, accessible-ui-workflows, approval-and-escalation-gate |

## Notes

- Every agent file has a "Read knowledge/<agent-id>/ first" step. The agent id is also the folder name (renamed from area names on 2026-11-24; see [the migration verification](../status/2026-11-24-knowledge-migration-verification.md) and [the governance amendment verification](../status/2026-11-24-governance-amendment-2-verification.md) for what Forge recorded).
- cipher-review has no write tools. Forge saves its reviews verbatim in `docs/status/`, labeled "Security review by cipher-review, not test evidence".
- Orion's tools include Bash, but its own rules limit it to read-only checks. That limit comes from its agent file, not from tool settings.
- [skills-proposal.md](skills-proposal.md) and [agent-file-change-proposal.md](agent-file-change-proposal.md) are the 2026-11-21 proposals. They describe the nine-agent, skills-as-drafts state and are **out of date**. They have not been edited here; they are not Quill's to rewrite without Orion's direction.
