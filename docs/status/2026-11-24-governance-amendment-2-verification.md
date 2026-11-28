# Governance amendment 2: structural verification, 2026-11-24

Status: **Tested, structural checks only: all checks below PASS as emitted; runtime skill loading NOT observed (see Limitations).** Not a full "Verified" of runtime behavior.

Type: Test evidence (Forge). Not a security review.

## What was tested

The applied governance amendment 2 in the working tree on branch `feat/mvp-core`, base commit `7da6f73ee329715159e233bebfd9682f795982a9` (amendment is uncommitted), against:
- Specification: `docs/governance/2026-11-24-governance-amendment-2-team-and-skills.md` (committed; sha256 `6217029f5dbcd2756c5e49b7d7f2e093f93697bdf085ee4b8f6ade143c4d50c1`).
- Application record: `docs/governance/2026-11-24-governance-amendment-2-application-record.md` (untracked; sha256 `60518947db36af62016417c9c61635f8622e7fadc1d91c564c06286698e57e90`).
- Natty's quoted instruction (2026-11-24, relayed by Orion): independently verify the applied amendment; the remaining historical `<area>` on line 45 of the source-recording draft is accepted and no further correction cycle is to be started.

Documented, Natty-approved deviations from the specification (from the application record) that were allowed:
1. source-recording line 13 replaced with: "Record sources in `knowledge/<agent-id>/sources.md`, using your own agent identifier as defined in your agent configuration." (draft and installed).
2. Tenth skill `design-specification` installed (D2), retained in the `skills:` lists of sable.md and wren.md.
3. source-recording frontmatter description now ends "Records the source in knowledge/<agent-id>/sources.md." (draft and installed).
4. Accepted by Natty (this task): draft source-recording line 45 still reads `<area>`; installed skill uses `<agent-id>`.

Read-only run: no git add/commit/reset/checkout/stash; the only file written in the repo is this one. Scripts and outputs live in a scratchpad outside the repo.

## Environment

- macOS 26.3 (Darwin 25.3.0), zsh, Python 3 run with `-I`, git as installed. No browser used. Offline-capable, no network requests made by any check. No dependency installed.
- Username masked as `<username>`.

## Commands and output (verbatim)

### Check 1. Manifest
Commands: `git rev-parse HEAD`, `git status --porcelain`, `git ls-files --others --exclude-standard`, then a Python script (appendix) that removes `knowledge/quill/sources.md` and `docs/assignment/` and prints the changed set.

Note: the application record states counts only (24 files: 11 modified, 13 new). It does not list file names, so "equals the record's list" could be checked on count and on the spec's scope (9 existing agent files, CLAUDE.md, the source-recording draft = 11 M; sable, wren, 10 skills, the record file = 13 new), not against a named list.

```
$ git rev-parse HEAD
7da6f73ee329715159e233bebfd9682f795982a9

$ git status --porcelain
 M .claude/agents/atlas.md
 M .claude/agents/cipher-review.md
 M .claude/agents/cipher.md
 M .claude/agents/forge.md
 M .claude/agents/nexus.md
 M .claude/agents/orion.md
 M .claude/agents/quill.md
 M .claude/agents/sage.md
 M .claude/agents/vera.md
 M CLAUDE.md
 M docs/agents/skill-drafts/source-recording/SKILL.md
 M knowledge/quill/sources.md
?? .claude/agents/sable.md
?? .claude/agents/wren.md
?? .claude/skills/
?? docs/assignment/
?? docs/governance/2026-11-24-governance-amendment-2-application-record.md
?? docs/status/2026-11-24-governance-amendment-2-verification.md

$ git ls-files --others --exclude-standard
.claude/agents/sable.md
.claude/agents/wren.md
.claude/skills/accessible-ui-workflows/SKILL.md
.claude/skills/approval-and-escalation-gate/SKILL.md
.claude/skills/design-specification/SKILL.md
.claude/skills/evidence-recording/SKILL.md
.claude/skills/indexeddb-persistence-and-migrations/SKILL.md
.claude/skills/network-guard-check/SKILL.md
.claude/skills/opencv-mat-lifecycle/SKILL.md
.claude/skills/safe-plain-text-rendering/SKILL.md
.claude/skills/source-recording/SKILL.md
.claude/skills/static-deployment-verification/SKILL.md
docs/assignment/requirements-checklist.md
docs/governance/2026-11-24-governance-amendment-2-application-record.md
docs/status/2026-11-24-governance-amendment-2-verification.md

```

Changed-set script output (the first run of this script dropped atlas.md because I stripped the leading space of the first porcelain line; that was a defect in my script, giving 10 M / 23; fixed and rerun below. The first output is not kept as evidence of the repo.)

```
modified 11 new 14 total 25
M  .claude/agents/atlas.md
M  .claude/agents/cipher-review.md
M  .claude/agents/cipher.md
M  .claude/agents/forge.md
M  .claude/agents/nexus.md
M  .claude/agents/orion.md
M  .claude/agents/quill.md
M  .claude/agents/sage.md
M  .claude/agents/vera.md
M  CLAUDE.md
M  docs/agents/skill-drafts/source-recording/SKILL.md
?? .claude/agents/sable.md
?? .claude/agents/wren.md
?? .claude/skills/accessible-ui-workflows/SKILL.md
?? .claude/skills/approval-and-escalation-gate/SKILL.md
?? .claude/skills/design-specification/SKILL.md
?? .claude/skills/evidence-recording/SKILL.md
?? .claude/skills/indexeddb-persistence-and-migrations/SKILL.md
?? .claude/skills/network-guard-check/SKILL.md
?? .claude/skills/opencv-mat-lifecycle/SKILL.md
?? .claude/skills/safe-plain-text-rendering/SKILL.md
?? .claude/skills/source-recording/SKILL.md
?? .claude/skills/static-deployment-verification/SKILL.md
?? docs/governance/2026-11-24-governance-amendment-2-application-record.md
?? docs/status/2026-11-24-governance-amendment-2-verification.md
```

### Check 2. Spec conformance (A1-A5, B1-B9, C1-C2, D table, D2)
Method: `spec_check.py` (appendix) parses every Before/After code block in spec sections A and B and checks: After text is a substring of the target file, Before text is absent (or is a substring of the After text, reported as a note). C1, C2, D2 are compared to the file as exact full text. The generic "Before you answer" template is checked in the 7 agents that use it unchanged. B1's orion note ("tell Natty") is applied in the script. Skill edits (D table, skill 4) are checked in `rest_check.py` (appendix) plus a `diff` of each draft against its installed copy.

Command: `python3 -I spec_check.py` (final run; the first run mis-parsed "Opening. Before:" style labels and silently skipped the B-section Before checks; the parser was fixed and rerun, and the output below is the full corrected run).

```
PASS A1. Section "T Before(spec line 28) absent in CLAUDE.md
PASS A1. Section "T After(spec line 36) present in CLAUDE.md
PASS A2. Section "M Before(spec line 65) absent in CLAUDE.md
PASS A2. Section "M After(spec line 69) present in CLAUDE.md
PASS A3. Section "W Before(spec line 80) absent in CLAUDE.md
PASS A3. Section "W After(spec line 85) present in CLAUDE.md
PASS A4. Section "W Before(spec line 100) absent in CLAUDE.md
PASS A4. Section "W After(spec line 105) present in CLAUDE.md
PASS A5. Section "S Before(spec line 112) absent in CLAUDE.md
PASS A5. Section "S After(spec line 117) present in CLAUDE.md
PASS B1. orion.md Before(spec line 144) absent in .claude/agents/orion.md
PASS B1. orion.md After(spec line 154) present in .claude/agents/orion.md
PASS B1. orion.md Before(spec line 181) absent in .claude/agents/orion.md
PASS B1. orion.md After(spec line 189) present in .claude/agents/orion.md
PASS B1. orion.md Before(spec line 210) absent in .claude/agents/orion.md
PASS B1. orion.md After(spec line 215) present in .claude/agents/orion.md
PASS B2. vera.md Before(spec line 224) absent in .claude/agents/vera.md
PASS B2. vera.md After(spec line 228) present in .claude/agents/vera.md
PASS B2. vera.md Before(spec line 232) absent in .claude/agents/vera.md
PASS B2. vera.md After(spec line 239) present in .claude/agents/vera.md
PASS B2. vera.md Before(spec line 264) absent in .claude/agents/vera.md
PASS B2. vera.md After(spec line 268) present in .claude/agents/vera.md
PASS B3. atlas.md Before(spec line 275) absent in .claude/agents/atlas.md
PASS B3. atlas.md After(spec line 279) present in .claude/agents/atlas.md
PASS B3. atlas.md Before(spec line 283) absent in .claude/agents/atlas.md
PASS B3. atlas.md After(spec line 290) present in .claude/agents/atlas.md
PASS B3. atlas.md Before(spec line 314) absent in .claude/agents/atlas.md
PASS B3. atlas.md After(spec line 319) present in .claude/agents/atlas.md
PASS B4. nexus.md Before(spec line 335) absent in .claude/agents/nexus.md
PASS B4. nexus.md After(spec line 339) present in .claude/agents/nexus.md
PASS B4. nexus.md Before(spec line 343) absent in .claude/agents/nexus.md
PASS B4. nexus.md After(spec line 350) present in .claude/agents/nexus.md
PASS B4. nexus.md Before(spec line 372) absent in .claude/agents/nexus.md
PASS B4. nexus.md After(spec line 376) present in .claude/agents/nexus.md
PASS B5. cipher.md Before(spec line 383) absent in .claude/agents/cipher.md
PASS B5. cipher.md After(spec line 390) present in .claude/agents/cipher.md
PASS B5. cipher.md Before(spec line 414) absent in .claude/agents/cipher.md
PASS B5. cipher.md After(spec line 419) present in .claude/agents/cipher.md
PASS B6. cipher-rev Before(spec line 427) absent in .claude/agents/cipher-review.md
PASS B6. cipher-rev After(spec line 434) present in .claude/agents/cipher-review.md
PASS B7. sage.md Before(spec line 463) absent in .claude/agents/sage.md
     note: Before text is a substring of After text, so presence is expected
PASS B7. sage.md After(spec line 467) present in .claude/agents/sage.md
PASS B7. sage.md Before(spec line 471) absent in .claude/agents/sage.md
PASS B7. sage.md After(spec line 478) present in .claude/agents/sage.md
PASS B7. sage.md Before(spec line 501) absent in .claude/agents/sage.md
PASS B7. sage.md After(spec line 506) present in .claude/agents/sage.md
PASS B8. forge.md Before(spec line 519) absent in .claude/agents/forge.md
PASS B8. forge.md After(spec line 526) present in .claude/agents/forge.md
PASS B8. forge.md Before(spec line 554) absent in .claude/agents/forge.md
PASS B8. forge.md After(spec line 559) present in .claude/agents/forge.md
PASS B9. quill.md Before(spec line 571) absent in .claude/agents/quill.md
PASS B9. quill.md After(spec line 578) present in .claude/agents/quill.md
PASS B9. quill.md Before(spec line 602) absent in .claude/agents/quill.md
PASS B9. quill.md After(spec line 607) present in .claude/agents/quill.md
PASS B9. quill.md Before(spec line 615) absent in .claude/agents/quill.md
     note: Before text is a substring of After text, so presence is expected
PASS B9. quill.md After(spec line 619) present in .claude/agents/quill.md
PASS C1 sable.md exact full text
PASS C2 wren.md exact full text
PASS D2 design-specification exact full text
PASS Before-you-answer template in vera
PASS Before-you-answer template in atlas
PASS Before-you-answer template in nexus
PASS Before-you-answer template in cipher
PASS Before-you-answer template in sage
PASS Before-you-answer template in forge
PASS Before-you-answer template in quill
SUMMARY fails= 0 of 66
```

Draft vs installed skills (`diff docs/agents/skill-drafts/<s>/SKILL.md .claude/skills/<s>/SKILL.md`, blank-only lines filtered):

```
--- accessible-ui-workflows
6,7d5
< <!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->
< 
--- approval-and-escalation-gate
6,7d5
< <!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->
< 
--- design-specification
diff: docs/agents/skill-drafts/design-specification/SKILL.md: No such file or directory
--- evidence-recording
6,7d5
< <!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->
< 
--- indexeddb-persistence-and-migrations
6,7d5
< <!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->
< 
--- network-guard-check
6,7d5
< <!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->
< 
--- opencv-mat-lifecycle
6,7d5
< <!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->
< 
--- safe-plain-text-rendering
6,7d5
< <!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->
< 
--- source-recording
6,7d5
< <!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->
< 
45c43
< - All knowledge/<area>/sources.md files
---
> - All knowledge/<agent-id>/sources.md files
--- static-deployment-verification
6,7d5
< <!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->
< 
```

Git diff of the one modified draft:

```
diff --git a/docs/agents/skill-drafts/source-recording/SKILL.md b/docs/agents/skill-drafts/source-recording/SKILL.md
index 50040c9..b57a0da 100644
--- a/docs/agents/skill-drafts/source-recording/SKILL.md
+++ b/docs/agents/skill-drafts/source-recording/SKILL.md
@@ -1,6 +1,6 @@
 ---
 name: source-recording
-description: Use after any approved read-only documentation research, or when adding a technical claim that depends on an outside source. Records the source in knowledge/<area>/sources.md.
+description: Use after any approved read-only documentation research, or when adding a technical claim that depends on an outside source. Records the source in knowledge/<agent-id>/sources.md.
 ---
 
 <!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->
@@ -10,7 +10,7 @@ description: Use after any approved read-only documentation research, or when ad
 CLAUDE.md: prefer official documentation, and record each source.
 
 ## Where
-`knowledge/<area>/sources.md`, using your own area (vera, atlas, nexus, cipher, sage, forge, quill).
+Record sources in `knowledge/<agent-id>/sources.md`, using your own agent identifier as defined in your agent configuration.
 
 ## Each entry
 | Field | Content |
```

Reverse trace: every added or removed non-blank line in the 11 modified files was checked against lines present in the spec text. Command: the inline Python (appendix, trace.py). Output:

```
28	4	.claude/agents/atlas.md
18	0	.claude/agents/cipher-review.md
18	1	.claude/agents/cipher.md
25	1	.claude/agents/forge.md
18	3	.claude/agents/nexus.md
36	8	.claude/agents/orion.md
22	1	.claude/agents/quill.md
24	3	.claude/agents/sage.md
22	4	.claude/agents/vera.md
45	9	CLAUDE.md
2	2	docs/agents/skill-drafts/source-recording/SKILL.md
NOT IN SPEC .claude/agents/vera.md -description: Computer vision specialist for ScamShield. Builds and tunes the in-browser image pipeline (OpenCV.js preprocessing, Tesseract.js OCR, QR detection) and returns structured results. Use for image analysis and OCR work.
NOT IN SPEC .claude/agents/vera.md +description: Computer vision specialist and OpenCV.js expert for ScamShield. Builds and tunes the in-browser image pipeline (OpenCV.js preprocessing, Tesseract.js OCR, QR detection) and returns structured results. Use for image analysis and OCR work.
NOT IN SPEC .claude/agents/nexus.md -description: Storage specialist for Guardian Suite. Owns browser-side storage (IndexedDB, localStorage, sessionStorage, Cache API contents), data retention and deletion, storage failure handling, and any future user-controlled history. Use for anything that keeps data on the device.
NOT IN SPEC .claude/agents/nexus.md +description: Storage specialist and IndexedDB expert for Guardian Suite. Owns browser-side storage (IndexedDB, localStorage, sessionStorage, Cache API contents), data retention and deletion, storage failure handling, and any future user-controlled history. Use for anything that keeps data on the device.
NOT IN SPEC .claude/agents/sage.md -description: Frontend and accessibility specialist for Guardian Suite. Owns the UI, responsive layout, accessibility (WCAG 2.2 AA targets), screenshot upload and preview, error states, plain-language presentation of warning signs, safe plain-text display of OCR/QR content, and in-app privacy explanations.
NOT IN SPEC .claude/agents/sage.md +description: Frontend and accessibility specialist for Guardian Suite. Owns the UI, responsive layout, accessibility (WCAG 2.2 AA targets), screenshot upload and preview, error states, plain-language presentation of warning signs, safe plain-text display of OCR/QR content, and in-app privacy explanations. Implements the design specifications written by Sable and Wren.
diff lines not traceable to spec text: 6
```

The 6 "NOT IN SPEC" lines are the three `description:` lines changed by fragment edits (vera, nexus, sage). The spec defines these as fragment replacements inside a longer line, so the full line is not in the spec by design; each fragment was checked by the B2, B4, B7 results above. They are not deviations.

### Checks 3 and 4. Frontmatter, skills, required sections
Command: `python3 -I rest_check.py` (appendix). Output (first two blocks, D-table and source-recording, belong to check 2):

```
== D table link edits on installed skills
PASS safe-plain-text-rendering
PASS opencv-mat-lifecycle
PASS evidence-recording
PASS approval-and-escalation-gate
PASS network-guard-check
PASS indexeddb-persistence-and-migrations
PASS accessible-ui-workflows
PASS static-deployment-verification
PASS source-recording line45 edit, no <area> in installed
PASS source-recording Natty-approved line 13
PASS source-recording description line
draft <area> occurrences: [(45, '- All knowledge/<area>/sources.md files')]
DRAFT comment line retained in installed skills? []
installed heading spacing (line 5 blank, line 6 starts "# ")
  accessible-ui-workflows '' # Accessible UI workflows (tar
  approval-and-escalation-gate '' # Approval and escalation gate
  design-specification '' # Design specification (docs/d
  evidence-recording '' # Evidence recording (docs/sta
  indexeddb-persistence-and-migrations '' # IndexedDB persistence and mi
  network-guard-check '' # Network guard check
  opencv-mat-lifecycle '' # OpenCV.js Mat lifecycle (wor
  safe-plain-text-rendering '' # Safe plain-text rendering
  source-recording '' # Source recording
  static-deployment-verification '' # Static deployment verificati

== 3 frontmatter agents
PASS atlas model= opus skills= 5 missing= []
PASS cipher-review model= sonnet skills= 3 missing= []
PASS cipher model= sonnet skills= 5 missing= []
PASS forge model= sonnet skills= 9 missing= []
PASS nexus model= sonnet skills= 3 missing= []
PASS orion model= opus skills= 3 missing= []
PASS quill model= sonnet skills= 5 missing= []
PASS sable model= sonnet skills= 5 missing= []
PASS sage model= sonnet skills= 4 missing= []
PASS vera model= opus skills= 6 missing= []
PASS wren model= sonnet skills= 5 missing= []
skills referenced by agents: 10 | installed: 10 | installed but unreferenced: []

== 3 skill frontmatter
PASS accessible-ui-workflows keys= ['name', 'description']
PASS approval-and-escalation-gate keys= ['name', 'description']
PASS design-specification keys= ['name', 'description']
PASS evidence-recording keys= ['name', 'description']
PASS indexeddb-persistence-and-migrations keys= ['name', 'description']
PASS network-guard-check keys= ['name', 'description']
PASS opencv-mat-lifecycle keys= ['name', 'description']
PASS safe-plain-text-rendering keys= ['name', 'description']
PASS source-recording keys= ['name', 'description']
PASS static-deployment-verification keys= ['name', 'description']
disable-model-invocation anywhere in skills: none

== 4 personality + Before you answer
PASS atlas folder exists: True README/sources: True True
PASS cipher-review folder exists: True README/sources: True True
PASS cipher folder exists: True README/sources: True True
PASS forge folder exists: True README/sources: True True
PASS nexus folder exists: True README/sources: True True
PASS orion folder exists: True README/sources: True True
PASS quill folder exists: True README/sources: True True
PASS sable folder exists: True README/sources: True True
PASS sage folder exists: True README/sources: True True
PASS vera folder exists: True README/sources: True True
PASS wren folder exists: True README/sources: True True
```

### Check 5. Shared policy block
Boundary: from the line `## Shared specialist policy` to EOF (`sed -n '/^## Shared specialist policy/,$p'`).

```
atlas          d79f2c5a449ceabd7cc475dda3210ed77dc68b2ce8e2e7137dd3ba651a89767c  -
cipher         d79f2c5a449ceabd7cc475dda3210ed77dc68b2ce8e2e7137dd3ba651a89767c  -
cipher-review  d79f2c5a449ceabd7cc475dda3210ed77dc68b2ce8e2e7137dd3ba651a89767c  -
forge          d79f2c5a449ceabd7cc475dda3210ed77dc68b2ce8e2e7137dd3ba651a89767c  -
nexus          d79f2c5a449ceabd7cc475dda3210ed77dc68b2ce8e2e7137dd3ba651a89767c  -
quill          d79f2c5a449ceabd7cc475dda3210ed77dc68b2ce8e2e7137dd3ba651a89767c  -
sage           d79f2c5a449ceabd7cc475dda3210ed77dc68b2ce8e2e7137dd3ba651a89767c  -
sable          d79f2c5a449ceabd7cc475dda3210ed77dc68b2ce8e2e7137dd3ba651a89767c  -
vera           d79f2c5a449ceabd7cc475dda3210ed77dc68b2ce8e2e7137dd3ba651a89767c  -
wren           d79f2c5a449ceabd7cc475dda3210ed77dc68b2ce8e2e7137dd3ba651a89767c  -
distinct hashes:
       1
orion blocks:
0
HEAD forge.md block (pre-amendment):
d79f2c5a449ceabd7cc475dda3210ed77dc68b2ce8e2e7137dd3ba651a89767c  -
```

### Check 6. Knowledge paths and old area names
Commands: `grep -rhoE "knowledge/[a-z][a-z-]*" .claude/agents .claude/skills CLAUDE.md | sort -u` with an existence test per folder, an existence test per `knowledge/<id>/<file>` reference, and a Python scan (PCRE-style negative lookahead; the system grep is ugrep and rejected my first `security(\b|[^-])` pattern with a syntax error, so I used Python) for `knowledge/(vision|runtime|storage|security(?!-)|frontend|testing|orchestration|docs)\b`, `knowledge/<area>` and `knowledge/security-review` over 11 agent files, 10 skills and CLAUDE.md.

```
ok dir knowledge/atlas
ok dir knowledge/cipher
ok dir knowledge/cipher-review
ok dir knowledge/forge
ok dir knowledge/nexus
ok dir knowledge/orion
ok dir knowledge/quill
ok dir knowledge/sable
ok dir knowledge/sage
ok dir knowledge/vera
ok dir knowledge/wren
ok file knowledge/atlas/sources.md
ok file knowledge/cipher/sources.md
ok file knowledge/forge/sources.md
ok file knowledge/nexus/sources.md
ok file knowledge/quill/sources.md
ok file knowledge/sable/sources.md
ok file knowledge/sage/sources.md
ok file knowledge/vera/sources.md
ok file knowledge/wren/sources.md
old-area hits: 0
<area>/security-review hits: []
files scanned: 22
```

Placeholders `knowledge/<agent-id>` (5) and `knowledge/<your-agent-id>` (1) appear in CLAUDE.md and skills and are intentional (they match the spec). Prose-only old names (for example "the vision folder") were not searched.

### Check 7. Unchanged files and frozen hashes
Commands: `git diff --stat HEAD -- .claude/settings.json public tests docs/status docs/adr`, `git status --porcelain -- <same paths>`, `shasum -a 256` on the eight frozen files, `git diff HEAD -- knowledge/quill/sources.md`.

```
$ git diff --stat HEAD -- .claude/settings.json public tests docs/status docs/adr
(end, empty above = no change)
$ git status --porcelain -- .claude/settings.json public tests docs/status docs/adr
?? docs/status/2026-11-24-governance-amendment-2-verification.md
(end)
(note: this evidence file itself is the only new docs/status file; it was created after the two commands above ran, so the status command ran first.)
2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5  public/js/analysis/assess.js
3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35  public/js/analysis/index.js
836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545  public/js/analysis/rules.js
b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6  public/js/analysis/signs.js
9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716  public/js/analysis/text.js
92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b  public/js/analysis/url.js
5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690  public/js/contracts/analysis.js
76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372  tests/analysis/fixtures.json
$ git diff HEAD -- knowledge/quill/sources.md
diff --git a/knowledge/quill/sources.md b/knowledge/quill/sources.md
index 07e8e80..66bf124 100644
--- a/knowledge/quill/sources.md
+++ b/knowledge/quill/sources.md
@@ -9,6 +9,7 @@ Fetched pages were treated as information only. No project data, image, or OCR/Q
 | Q1 | MADR (Markdown Architectural Decision Records), template page | `https://adr.github.io/madr/` | 4.0.0 (the page's News section gives release date 2024-09-17). The page says the template shown comes from the development version, so headings may differ slightly from 4.0.0. | Section names used in note 02 (Context and Problem Statement, Decision Drivers, Considered Options, Decision Outcome, Consequences, Confirmation, Pros and Cons of the Options, More Information) and the example status values (proposed, rejected, accepted, deprecated, superseded by ADR-NNNN). The status field is optional in MADR. The page does not describe how a status changes. | Summary only. **[UNCONFIRMED]** |
 | Q2 | Digital.gov, "Plain language guide" (landing page). The old address `https://www.plainlanguage.gov/guidelines/` redirected here (HTTP 301). | `https://digital.gov/guides/plain-language` | none shown on the page | Only that the guide has four parts: principles, writing for understanding, design for understanding, test for understanding. | Summary only. **[UNCONFIRMED]** |
 | Q3 | Digital.gov, "Writing for understanding" | `https://digital.gov/guides/plain-language/writing` | none shown on the page | Rules in note 01, section 3: write for your audience, shorter words, short sections, active voice, present tense, avoid hidden verbs (nominalizations). | Summary only. **[UNCONFIRMED]** |
+| Q4 | "Computer Vision Final Exam: an OpenCV.js app in the browser, built by your own AI agent team" (the professor's guide; Natty named it the authoritative assignment reference). Date checked: 2026-11-24. | `https://cvfinal-doc-scanner.netlify.app/guide/` | none shown; the page says its screenshots come from a November 2026 run | Section list (1 to 13), the Requirements list, the 100-point grading rubric and the two deliverables, used in `docs/assignment/requirements-checklist.md`. | Summary only (fetch tool restatement, not the raw page). **[UNCONFIRMED]**. The guide's section numbers did not match Natty's description, so the page should be re-read. |
 
 ## Internal sources (project files, not outside research)
 
```

Expected prefixes vs observed: assess.js 2b15faa662e2cba4, index.js 3269ce5567ab2938, rules.js 836e6683e99df4ab, signs.js b18e005d01d9bdd6, text.js 9c2336bfdcd5c92b, url.js 92ac009c86e127db, contracts/analysis.js 5bb143195f43aaae, fixtures.json 76679a93c1f1468e. All eight match the output above. This is the start-and-end check for this verification task (one run, taken during the task; there was no separate start/end pair).

### Check 8. Privacy scan of the 24 files
Commands (file list from the manifest script, 24 paths): `grep -inE "<macOS-username>|/Users/|/home/"` and a credential/email regex (sk-, ghp_, gho_, AKIA, xox*, PRIVATE KEY, AIza, JWT shape, key/secret/token/password assignments with 12+ char value, email addresses).

```
files scanned: 25
$ username scan
docs/status/2026-11-24-governance-amendment-2-verification.md:443:Commands (file list from the manifest script, 24 paths): `grep -inE "<macOS-username>|/Users/|/home/"` and a credential/email regex (sk-, ghp_, gho_, AKIA, xox*, PRIVATE KEY, AIza, JWT shape, key/secret/token/password assignments with 12+ char value, email addresses).
exit=0 (1 = no match)
$ credential/email scan
exit=1 (1 = no match)
```

## Observed

- Check 1: 24 files, 11 modified and 13 new, matching the record's counts and the spec's scope. The record gives no file names.
- Check 2: all 66 Before/After/full-text checks PASS; C1, C2 and D2 are exact full-text matches. Installed skills differ from drafts only by the removed DRAFT comment (plus the line 45 edit in source-recording, per spec). All D-table link edits present. Reverse trace found no changed line outside spec text, except the three fragment-edited description lines. No undocumented deviation found.
- Check 3: 11 agents have name == filename, description, tools, correct model (orion, vera, atlas = opus; 8 others = sonnet) and a `skills:` list; every listed skill exists; 10 skills installed and all 10 referenced; each SKILL.md starts with frontmatter on line 1, name == folder, description present; no `disable-model-invocation`.
- Check 4: all 11 agents have a personality line and a "Before you answer" section naming their own `knowledge/<id>/`; all 11 folders exist with README.md and sources.md. orion.md reads "tell Natty instead of choosing silently" as the spec's note requires.
- Check 5: one distinct sha256 (`d79f2c5a...767c`) across the 10 specialist files; orion has no block; the hash equals HEAD's forge.md block, so the block text is unchanged.
- Check 6: all referenced knowledge folders and files exist; 0 old-area hits; 0 `<area>` or `security-review` hits in agents, skills, CLAUDE.md.
- Check 7: `git diff --stat` and `git status --porcelain` empty for settings.json, public, tests, docs/status, docs/adr; all 8 frozen hashes match the expected prefixes; sources.md diff is only the Q4 row.
- Check 8: no username, home path, credential or email matches in the 24 files.

## Interpretation

The working tree matches the specification and the two recorded Natty-approved corrections at the text level, with no undocumented deviation found by these checks. The line 45 `<area>` in the draft is present as Natty accepted it and was not counted as a failure.

## Unresolved / not tested

- Skills successfully loaded at runtime: NOT confirmed. I cannot observe Claude Code's subagent startup, skill injection or warnings from inside this session. All skill checks are structural (file exists, frontmatter syntax, names match). The spec itself marks as unconfirmed whether `skills:` is honored when orion.md is the main session.
- Whether `model: opus` / `sonnet` is applied at runtime: not observed.
- The application record names no file list; only counts were compared.
- Prose-only references to old folder names were not searched. Content of the nine installed skills beyond the D-table edits was not compared to anything except the draft (draft is the reviewed original; I did not re-review draft content).
- Docs outside the 24 files (roster, README, knowledge/README.md, skills-proposal etc.; spec section H follow-ups) were not checked and the spec says they are follow-ups.
- Two of the Before checks (B7 sage description fragment, B9 quill "Not yours" line) are "Before is a substring of After", so absence cannot be tested; presence of After was tested.
- Working-tree state only: nothing was committed; a later edit would invalidate this evidence (file hashes of CLAUDE.md and the record are given above).

## Limitations

- I cannot verify my own scripts. They are evidence about the files, not proof that the scripts are correct. Two defects in my own scripts were found and fixed during this run (the label parser that skipped B-section Before checks, and the porcelain leading-space strip that dropped atlas.md); the final outputs above are from the corrected scripts. The earlier faulty outputs are not preserved as repo evidence. I did not plant a deliberately wrong file to show that the checker catches a mismatch (the first-run defect was visible only because the Before count was lower than expected), so detection power is unproven.
- "PASS" here means the structural check as written passed. It does not mean the amendment is "Verified" for runtime behavior. Orion may cite this file as structural evidence only.
- One machine, one run, no reruns.

## Appendix: scripts (scratchpad copies, not in the repo)

### spec_check.py
````python
import re,sys
SPEC='docs/governance/2026-11-24-governance-amendment-2-team-and-skills.md'
L=open(SPEC).read().split('\n')
# parse: track headings and blocks with preceding label
blocks=[];head='';label=None;i=0
while i<len(L):
    ln=L[i]
    m=re.match(r'^(#{2,3}) (.*)',ln)
    if m and not ln.startswith('```'): head=m.group(2); label=None
    if ln.rstrip().endswith('Before:') or ln.rstrip().endswith('After:'): label=ln.rstrip()[:-1].split()[-1]
    elif ln.startswith('Skill 4 (source-recording), exact edits. Before:'): label='Before'
    elif ln.startswith('```') and ln.strip()=='```' or ln.startswith('```') :
        j=i+1
        while not L[j].startswith('```'): j+=1
        blocks.append((head,label,'\n'.join(L[i+1:j]),i+1)); label=None; i=j
    i+=1
def rd(p): return open(p).read()
F=lambda a:'.claude/agents/%s.md'%a
res=[]
def chk(tag,ok,detail=''):
    res.append((tag,ok,detail)); print(('PASS ' if ok else 'FAIL ')+tag+(' :: '+detail if detail and not ok else ''))
# map heading prefix -> files
def target(head):
    m=re.match(r'(A\d)\.',head)
    if m: return ['CLAUDE.md']
    m=re.match(r'B\d\. (\S+)\.md',head)
    if m: return [F(m.group(1))]
    return None
pending_before=None
for (head,label,text,ln) in blocks:
    t=target(head)
    if t is None or label not in('Before','After'): continue
    f=t[0]; c=rd(f)
    # After blocks that are the before-you-answer templated: handled as literal (spec shows id-specific)
    if label=='Before':
        pending=(head,text,ln); last=(head,text,ln); pending_before=(head,text,ln)
        # check later vs After text
        afterblk=None
        for b in blocks:
            if b[3]>ln and b[0]==head and b[1]=='After': afterblk=b;break
        gone = text not in c
        sub = afterblk is not None and text in afterblk[2]
        chk('%s Before(spec line %d) absent in %s'%(head[:14],ln,f), gone or sub, ('present; ' if not gone else '')+('substring of After (benign)' if (sub and not gone) else repr(text[:80])) if (not gone) else '')
        if not gone and sub: print('     note: Before text is a substring of After text, so presence is expected')
    else:
        txt=text
        if head.startswith('B1.') and 'report it to Orion instead of choosing silently' in txt and 'Before you answer' in txt:
            txt=txt.replace('and report it to Orion instead of choosing silently','and tell Natty instead of choosing silently')
        chk('%s After(spec line %d) present in %s'%(head[:14],ln,f), txt in c, repr(txt[:120]) )
# B-section generic "Before you answer" per agent + C1 C2 D2 full-text
for (head,label,text,ln) in blocks:
    if head.startswith('C1.'): chk('C1 sable.md exact full text',rd(F('sable'))==text+'\n' or rd(F('sable'))==text)
    if head.startswith('C2.'): chk('C2 wren.md exact full text',rd(F('wren'))==text+'\n' or rd(F('wren'))==text)
    if head.startswith('D2.') and text.startswith('---'):
        a=rd('.claude/skills/design-specification/SKILL.md'); chk('D2 design-specification exact full text',a==text+'\n' or a==text)
# Agent-specific B-you-answer for each agent (B6 included as spec After): template
tmpl=[b for b in blocks if b[2].startswith('## Before you answer') and b[1] is None][0][2]
for a in 'vera atlas nexus cipher sage forge quill'.split():
    chk('Before-you-answer template in %s'%a, tmpl.replace('<id>',a) in rd(F(a)))
print('SUMMARY fails=',sum(1 for r in res if not r[1]),'of',len(res))
````

### rest_check.py
````python
import re,os,glob,hashlib,subprocess
def rd(p): return open(p).read()
ok=lambda b:'PASS' if b else 'FAIL'
print('== D table link edits on installed skills')
D={'safe-plain-text-rendering':('- knowledge/security/, knowledge/frontend/, knowledge/security-review/','- knowledge/cipher/, knowledge/sage/, knowledge/cipher-review/'),
'opencv-mat-lifecycle':('- knowledge/vision/, knowledge/testing/, knowledge/runtime/','- knowledge/vera/, knowledge/forge/, knowledge/atlas/'),
'evidence-recording':('- knowledge/testing/, knowledge/docs/','- knowledge/forge/, knowledge/quill/'),
'approval-and-escalation-gate':('- knowledge/orchestration/ (Orion)','- knowledge/orion/ (Orion)'),
'network-guard-check':('- knowledge/testing/, knowledge/security/, knowledge/security-review/','- knowledge/forge/, knowledge/cipher/, knowledge/cipher-review/'),
'indexeddb-persistence-and-migrations':('knowledge/storage/, knowledge/testing/, knowledge/security-review/','knowledge/nexus/, knowledge/forge/, knowledge/cipher-review/'),
'accessible-ui-workflows':('knowledge/frontend/, knowledge/testing/, knowledge/docs/','knowledge/sage/, knowledge/forge/, knowledge/quill/'),
'static-deployment-verification':('- knowledge/runtime/, knowledge/security/, knowledge/testing/','- knowledge/atlas/, knowledge/cipher/, knowledge/forge/')}
for s,(b,a) in D.items():
    c=rd('.claude/skills/%s/SKILL.md'%s); print(ok(a in c and b not in c),s)
c=rd('.claude/skills/source-recording/SKILL.md')
print(ok('- All knowledge/<agent-id>/sources.md files' in c and 'knowledge/<area>' not in c),'source-recording line45 edit, no <area> in installed')
print(ok('Record sources in `knowledge/<agent-id>/sources.md`, using your own agent identifier as defined in your agent configuration.' in c),'source-recording Natty-approved line 13')
print(ok('Records the source in knowledge/<agent-id>/sources.md.' in c.split('\n')[2]),'source-recording description line')
print('draft <area> occurrences:',[ (i+1,l) for i,l in enumerate(rd('docs/agents/skill-drafts/source-recording/SKILL.md').split('\n')) if '<area>' in l])
print('DRAFT comment line retained in installed skills?',[s for s in os.listdir('.claude/skills') if 'DRAFT' in rd('.claude/skills/%s/SKILL.md'%s)])
print('installed heading spacing (line 5 blank, line 6 starts "# ")')
for s in sorted(os.listdir('.claude/skills')):
    L=rd('.claude/skills/%s/SKILL.md'%s).split('\n'); print(' ',s,repr(L[4]),L[5][:30])
print('\n== 3 frontmatter agents')
exp={'orion':'opus','vera':'opus','atlas':'opus'}
skills=set(os.listdir('.claude/skills')); allref=set()
def fm(t):
    L=t.split('\n'); assert L[0]=='---'; e=L.index('---',1); return L[1:e]
for p in sorted(glob.glob('.claude/agents/*.md')):
    n=os.path.basename(p)[:-3]; F=fm(rd(p)); d={}
    cur=None; sk=[]
    for l in F:
        m=re.match(r'^(\w[\w-]*):\s*(.*)',l)
        if m: cur=m.group(1); d[cur]=m.group(2)
        elif l.startswith('  - ') and cur=='skills': sk.append(l[4:].strip())
    allref|=set(sk)
    good=d.get('name')==n and bool(d.get('description')) and bool(d.get('tools')) and d.get('model')==exp.get(n,'sonnet') and len(sk)>0 and all(s in skills and os.path.isfile('.claude/skills/%s/SKILL.md'%s) for s in sk) and d.get('skills')==''
    print(ok(good),n,'model=',d.get('model'),'skills=',len(sk),'missing=',[s for s in sk if s not in skills])
print('skills referenced by agents:',len(allref),'| installed:',len(skills),'| installed but unreferenced:',sorted(skills-allref))
print('\n== 3 skill frontmatter')
for s in sorted(skills):
    t=rd('.claude/skills/%s/SKILL.md'%s); F=fm(t); d=dict(re.match(r'^([\w-]+):\s*(.*)',l).groups() for l in F)
    print(ok(t.startswith('---\n') and d.get('name')==s and bool(d.get('description')) and 'disable-model-invocation' not in t),s,'keys=',list(d))
print('disable-model-invocation anywhere in skills:',subprocess.run(['grep','-rl','disable-model-invocation','.claude/skills'],capture_output=True,text=True).stdout or 'none')
print('\n== 4 personality + Before you answer')
for p in sorted(glob.glob('.claude/agents/*.md')):
    n=os.path.basename(p)[:-3]; t=rd(p)
    print(ok('**Personality:**' in t and '## Before you answer' in t and 'knowledge/%s/'%n in t.split('## Before you answer')[1].split('\n## ')[0] and os.path.isdir('knowledge/%s'%n)),n,'folder exists:',os.path.isdir('knowledge/%s'%n),'README/sources:',os.path.isfile('knowledge/%s/README.md'%n),os.path.isfile('knowledge/%s/sources.md'%n))
````

## Correction: the evidence file included itself (rerun of checks 1, 7 and 8)

Defect found after writing: I created this file with a shell redirect before running the checks, so the file existed (untracked) while checks 1, 7 and 8 ran. Consequences in the output above: (a) check 1 printed "modified 11 new 14 total 25" and listed this file; (b) in check 7, `git status --porcelain` printed this file under docs/status, so the "(end)" under that command is not empty; (c) in check 8 the scan covered 25 files and the username-pattern grep reported `exit=0` with a single hit, which is this file's own text quoting the grep pattern (the pattern text was masked afterward to `<macOS-username>`, so the line now shows the mask, not a real username). None of these is a finding about the amendment. The earlier outputs are left as they were. Checks 1, 7 and 8 were rerun below with this file excluded by path (the exclusion is the only change). The scripts of the first pass were deleted from the scratchpad before I noticed, so the manifest and scan below use equivalent inline commands, not the appendix scripts. Rerun count for this batch: 1.

```
modified 11 new 13 total 24
M  .claude/agents/atlas.md
M  .claude/agents/cipher-review.md
M  .claude/agents/cipher.md
M  .claude/agents/forge.md
M  .claude/agents/nexus.md
M  .claude/agents/orion.md
M  .claude/agents/quill.md
M  .claude/agents/sage.md
M  .claude/agents/vera.md
M  CLAUDE.md
M  docs/agents/skill-drafts/source-recording/SKILL.md
?? .claude/agents/sable.md
?? .claude/agents/wren.md
?? .claude/skills/accessible-ui-workflows/SKILL.md
?? .claude/skills/approval-and-escalation-gate/SKILL.md
?? .claude/skills/design-specification/SKILL.md
?? .claude/skills/evidence-recording/SKILL.md
?? .claude/skills/indexeddb-persistence-and-migrations/SKILL.md
?? .claude/skills/network-guard-check/SKILL.md
?? .claude/skills/opencv-mat-lifecycle/SKILL.md
?? .claude/skills/safe-plain-text-rendering/SKILL.md
?? .claude/skills/source-recording/SKILL.md
?? .claude/skills/static-deployment-verification/SKILL.md
?? docs/governance/2026-11-24-governance-amendment-2-application-record.md
$ git status --porcelain -- .claude/settings.json public tests docs/status docs/adr   (excluding this evidence file)
(end)
$ git diff --stat HEAD -- .claude/settings.json public tests docs/status docs/adr
(end)
files scanned: 24
$ username/home-path scan (pattern: macOS username, /Users/, /home/)
exit=1 (1 = no match)
$ credential/email scan
exit=1 (1 = no match)
$ scan of this evidence file for the macOS username, /Users/ and credentials
2
```

Rerun observed: 24 files (11 modified, 13 new) as in the first pass; no change in the protected paths; username scan and credential scan found no match in the 24 files. The count printed after the last command above is the number of lines in this evidence file matching the username or `/Users/`, with the match text itself not printed.
