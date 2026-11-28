# Knowledge-folder migration verification

Type: **Test evidence** (read-only checks). Author: Forge. Date: 2026-11-24.
Requested by: Orion. Basis: Natty, quoted 2026-11-24: "Forge verifies that active knowledge references are consistent and that no unintended changes have occurred."

## Environment

- macOS 26.3 (arm64), git 2.39.5 (Apple Git-154), Python 3.14.6 (`python3 -I`, stdlib only).
- Repo HEAD: `ddb8ad42f1ca027d94a734399e1e4a5967e826b2` (baseline `ddb8ad4`). Branch `feat/mvp-core`. The changes under test are uncommitted (81 staged renames plus unstaged edits plus untracked `knowledge/sable/`, `knowledge/wren/`).
- Git used read-only only (`diff`, `show`, `ls-files`, `status`, `rev-parse`). No add, commit, reset, checkout or stash.
- No network. No browser. This is a static text/path check, not an application test.
- Username masked as `<username>`. The real username was never printed (scan below counted 0 hits).

## Result summary

| # | Check | Result |
|---|---|---|
| 1 | Renames are pure moves | PASS |
| 2 | Edited files changed only by paths / ids / notes->docs / nine->eleven / expected removals and additions | PASS (with 2 observations) |
| 3 | `knowledge/quill/sources.md` differs only by the held-back Q4 row | PASS |
| 4 | Untouched areas empty; 8 frozen hashes match | PASS |
| 5 | No missed references to old `knowledge/<old>` paths or old relative links | PASS (all hits in allowed classes) |
| 6 | Relative link targets exist | PASS (0 broken of 366) |
| 7 | `knowledge/sable` and `knowledge/wren` have required files, no invented versions/dates | PASS |
| 8 | Username scan | PASS (0 hits) |

## 1. Renames are pure moves

Command: `git diff -M100% --cached --name-status ddb8ad4 | awk '{print $1}' | sort | uniq -c`

```
  81 R100
```

Command: `git diff -M100% --cached --name-status ddb8ad4 | grep -v '^R100'` -> empty (no non-R100 entry; no A, D or M in the staged set).

The three staged entries the brief singled out are staged as R100 (their later edits are unstaged):

```
R100	knowledge/runtime/README.md	knowledge/atlas/README.md
R100	knowledge/runtime/examples/01-worker-opencv-loader/README.md	knowledge/atlas/examples/01-worker-opencv-loader/README.md
R100	knowledge/runtime/examples/01-worker-opencv-loader/worker-opencv-loader.js	knowledge/atlas/examples/01-worker-opencv-loader/worker-opencv-loader.js
R100	knowledge/docs/sources.md	knowledge/quill/sources.md
```

Note: the staged index is R100 for all 81 renames. The brief's RM entries (the Atlas `README.md`, `01-worker-opencv-loader/README.md`, `worker-opencv-loader.js`, `02-local-static-server/README.md`, and `knowledge/quill/sources.md`) are R100 in the index with edits only in the working tree, which is consistent with the brief. Per `git status --porcelain`, the Atlas RM entries are those four files.

Working tree, `git diff -M --name-status ddb8ad4`:

```
46 R100 (unchanged content)
35 R<100 (renamed and edited)
16 M     (edited in place)
 0 A or D
```

`git diff -M ddb8ad4 --shortstat`: `97 files changed, 131 insertions(+), 130 deletions(-)`. So 51 files were edited (16 M + 35 renamed-and-edited), not "~59" as Quill reported. Observation only: the count differs from the report; the content check in 2 covers all 51.

The 16 M files: `README.md`, `docs/agents/agent-file-change-proposal.md`, `docs/agents/roster.md`, nine files under `docs/agents/skill-drafts/*/SKILL.md`, `docs/agents/skills-proposal.md`, `docs/architecture/folder-structure.md`, `docs/research/tesseract-dependency-proposal.md`, `knowledge/README.md`.

## 2. Only path text changed in edited files

Method: a stdlib script (`<scratchpad>/norm.py`, run as `python3 -I`) takes each edited file's baseline text (`git show ddb8ad4:<old path>`), applies the expected substitutions, and diffs the result against the working-tree file. Substitutions applied: `knowledge/<old id>` to `knowledge/<new id>`; relative-link folder segments inside `knowledge/` files; `notes/` to `docs/`. Not applied (so they show as residuals to be read by eye): bare folder ids in prose or link text, and nine/eleven. Lines that appear unchanged from baseline (not edited) were printed as "kept as-is".

Per-file results (first-pass script output, then the residuals read by eye):

- Files that matched exactly after substitution (NORM-OK): 44 of the 51 edited files, including 8 of the 9 skill drafts (all but `source-recording`), `docs/architecture/folder-structure.md`, `docs/research/tesseract-dependency-proposal.md`, and most renamed example READMEs.
- Remaining residual files (7), all read by eye:

```
RESIDUAL M   README.md                                          4
RESIDUAL M   docs/agents/agent-file-change-proposal.md          16
RESIDUAL M   docs/agents/skill-drafts/source-recording/SKILL.md 2
RESIDUAL M   docs/agents/skills-proposal.md                     14
RESIDUAL M   knowledge/README.md                                28
RESIDUAL R083 knowledge/quill/sources.md                        1
RESIDUAL R086 knowledge/sage/README.md                          2
```

Residual content, verbatim (truncated only for width):

```
README.md
  -| [knowledge/](knowledge/README.md) | Index of nine per-specialist folders ...
  +| [knowledge/](knowledge/README.md) | Index of eleven per-specialist folders ...
  -12. **Nine knowledge folders.** One per specialist ...
  +12. **Eleven knowledge folders.** One per specialist ...

docs/agents/skill-drafts/source-recording/SKILL.md
  -... using your own area (vision, runtime, storage, security, frontend, testing, docs).
  +... using your own area (vera, atlas, nexus, cipher, sage, forge, quill).

docs/agents/skills-proposal.md  (7 "Links:" lines, bare folder ids only)
  -- **Links:** ADR-0001 (Accepted); knowledge/cipher, frontend, docs.
  +- **Links:** ADR-0001 (Accepted); knowledge/cipher, sage, quill.
  (same pattern for vision/runtime/testing, forge/docs/security-review, forge/security/security-review,
   nexus/testing, sage/testing/docs, atlas/security/testing)

knowledge/sage/README.md
  -- Neighbouring knowledge: [vision](../vera/README.md) (what the pipeline returns), [storage](../nexus/README.md)
  +- Neighbouring knowledge: [vera](../vera/README.md) (what the pipeline returns), [nexus](../nexus/README.md)

knowledge/quill/sources.md
  +| Q4 | "Computer Vision Final Exam: ..." (the held-back row, see 3)
```

`knowledge/README.md`: a second script run applied the folder-name substitutions on top of the expected ones (`[vision/]` to `[vera/]` and so on for all nine rows, "The nine folders" to "The eleven folders", `security-review/README.md` to `cipher-review/README.md`). The only remaining difference was exactly this (verbatim script output):

```
@@ -22,2 +22,2 @@
-
-The `orchestration/` and `security-review/` folders are not yet referenced from `orion.md` and `cipher-review.md`. Adding the references is a governance change ([proposal](../docs/agents/agent-file-change-proposal.md)).
+| Sable | [sable/](sable/README.md) | Sable | design-specification, accessible-ui-workflows (both Planned until installed) | **Planned**: [docs placeholder](sable/docs/README.md) | **Planned**: [examples placeholder](sable/examples/README.md) | **Planned** (no examples yet) |
+| Wren | [wren/](wren/README.md) | Wren | design-specification, accessible-ui-workflows (both Planned until installed) | **Planned**: [docs placeholder](wren/docs/README.md) | **Planned**: [examples placeholder](wren/examples/README.md) | **Planned** (no examples yet) |
```

That is the expected change: Sable/Wren rows added, the "not yet referenced" sentence and its blank line removed. The two link fixes are in the diff too: `docs/notes/01-signs-not-verdicts-...` to `quill/docs/01-...` and `testing/notes/01-evidence-discipline.md` to `forge/docs/01-evidence-discipline.md` (both path-only).

`docs/agents/agent-file-change-proposal.md`: 8 residual pairs are the "Before:" quote lines and the common snippet at line 16 (`- Vision sources in knowledge/vision/sources.md.`, inside a code fence). The file kept the old paths there, unchanged from baseline (printed as kept as-is). These quote the current text of `.claude/agents/*` files. Classified as allowed.

Observations (not failures):

1. `docs/agents/agent-file-change-proposal.md` still says "The nine knowledge folders now exist". It was not edited by Quill, so it is stale next to the new count of eleven. The task text did not ask for it to change.
2. `README.md` item 11 still says "nine skill drafts"; this is correct (nine skill-draft folders exist), and the check confirms it was not changed.

Finding: no unexpected content change found in the 51 edited files. Limitation: the "path-only" judgement for bare folder ids in prose (the skills-proposal and sage lines) is by eye, not an exhaustive tokenizer. Whole-file diffs were reduced to the residuals above and reading them is the evidence.

## 3. Held-back file

Command: `git diff -M ddb8ad4 --stat -- knowledge/docs/sources.md knowledge/quill/sources.md`

```
 knowledge/{docs => quill}/sources.md | 1 +
 1 file changed, 1 insertion(+)
```

Command: `git diff -M ddb8ad4 -U0 -- knowledge/docs/sources.md knowledge/quill/sources.md | grep -E '^(@@|[-+][^-+])'`

```
@@ -11,0 +12 @@ Fetched pages were treated as information only. ...
+| Q4 | "Computer Vision Final Exam: an OpenCV.js app in the browser, built by your own AI agent team" (the professor's guide; ...
```

Only the Q4 source row differs. No path edit in this file. (A path-limited `git diff -- knowledge/quill/sources.md` alone shows the whole file as new, because git cannot pair the rename; the pair of paths is needed.) Q4 is marked in the file as "Summary only ... **[UNCONFIRMED]**" with version "none shown". This check does not assess Q4 itself.

## 4. Untouched areas and frozen hashes

Command: `git diff --stat ddb8ad4 -- public tests docs/status docs/adr CLAUDE.md .claude`

```
(empty output, exit 0)
```

Command: `git status --porcelain -- public tests docs/status docs/adr CLAUDE.md .claude` -> empty (before this evidence file was written).

Frozen files, start of task and end of task (same command, run twice, identical): `git ls-files -z | xargs -0 shasum -a 256 | grep -E '^<prefix>'`

```
2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5  public/js/analysis/assess.js
3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35  public/js/analysis/index.js
836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545  public/js/analysis/rules.js
b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6  public/js/analysis/signs.js
9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716  public/js/analysis/text.js
92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b  public/js/analysis/url.js
5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690  public/js/contracts/analysis.js
76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372  tests/analysis/fixtures.json
```

All 8 prefixes in the brief match (2b15faa662e2cba4, 3269ce5567ab2938, 836e6683e99df4ab, b18e005d01d9bdd6, 9c2336bfdcd5c92b, 92ac009c86e127db, 5bb143195f43aaae, 76679a93c1f1468e). Hashes were checked against the prefixes only, since the brief gives prefixes; the full values above are what was computed.

## 5. Reference consistency

Command: `grep -rnE "knowledge/(vision|runtime|storage|security|security-review|frontend|testing|docs|orchestration)\b" . --exclude-dir=.git`

Hit files (one line each; 15 files, grouped by class). My own allow-list filter in the command did not apply (grep printed paths without `./`), so I classified by hand:

```
.claude/agents/{atlas,cipher,forge,nexus,quill,sage,vera}.md   7 files, 1 line each     ALLOWED (governance amendment 2, section B)
docs/adr/0002-opencv-js-csp-strategy.md:284                                             ALLOWED (docs/adr)
docs/adr/0002-opencv-js-csp-strategy.md:19                                              ALLOWED (docs/adr; matched line text, not changed)
docs/agents/agent-file-change-proposal.md:16,46,52,58,64,79,85,90                      ALLOWED ("Before:" quote lines and the code-fenced snippet at line 16)
docs/assignment/requirements-checklist.md:67  (`knowledge/vision`)                      ALLOWED (docs/assignment)
docs/governance/2026-11-24-governance-amendment-2-team-and-skills.md  (about 25 lines)  ALLOWED (docs/governance; includes the old->new mapping table at lines 963-971)
docs/status/2026-11-21-security-review-adr0002-followup.md:67                           ALLOWED (docs/status)
docs/status/2026-11-22-security-re-review-extraction-fixes.md:137                       ALLOWED (docs/status)
docs/status/2026-11-22-security-review-adr0002-opus-architecture.md:164,264,313         ALLOWED (docs/status)
docs/status/2026-11-24-h1-history-sanitization-verification.md:157-159,176-178         ALLOWED (docs/status; quotes of historic commit paths)
```

Missed references (hits outside the allowed classes): **none**.

Relative-link check: `grep -rnE "\]\((\.\./)*(vision|runtime|storage|security|security-review|frontend|testing|orchestration)/" knowledge docs README.md`

```
docs/assignment/requirements-checklist.md:39:](../storage/schema-v2-proposal.md)
docs/assignment/requirements-checklist.md:69:](../storage/reset-design-proposal.md)
docs/assignment/requirements-checklist.md:92:](../storage/schema-v2-proposal.md)
```

These three point to the repo's `docs/storage/` folder (which exists: `inventory.md`, `reset-design-proposal.md`, `schema-v2-proposal.md`), not to a knowledge folder. They are false positives of the grep, and sit in an allowed area. No hit in `knowledge/` or `README.md`.

Extra: `grep -rnE "\]\((\.\./)*notes/|\]\(notes/" knowledge docs README.md` -> no output (no leftover `notes/` links).

## 6. Link targets

Script `<scratchpad>/links.py`, run `python3 -I`. It walks every `*.md` under `knowledge/` plus `README.md`, and ignores fenced code blocks and inline code spans. It skips links with a URL scheme and anchor-only links (it counted 0 of each). It strips `#fragment` and does not verify that anchors exist. It resolves each target relative to the file and checks that it exists.

```
scope knowledge+README: files 70 relative links checked 366 external-scheme skipped 0 anchor-only skipped 0 broken 0
plus modified docs/*.md files: 14 ; additional links 5 ; additional broken 0
```

Broken links: **0**. Limits: links inside code spans or fences are not checked; `#anchor` targets are not checked; reference-style links (`[x][id]`) are not parsed (a text search was not run for them).

## 7. New folders

Commands: `test -f knowledge/<a>/<file>` for each of `README.md`, `sources.md`, `docs/README.md`, `examples/README.md`; `find knowledge/sable knowledge/wren -type f`.

```
OK knowledge/sable/README.md 34 lines      OK knowledge/wren/README.md 34 lines
OK knowledge/sable/sources.md 9 lines      OK knowledge/wren/sources.md 9 lines
OK knowledge/sable/docs/README.md 3 lines  OK knowledge/wren/docs/README.md 3 lines
OK knowledge/sable/examples/README.md 3    OK knowledge/wren/examples/README.md 3
```

`knowledge/sable/sources.md` (wren is the same except IDs WR1-3 and wording in the Supports column):

```
Owner: Sable. Status: **Planned**. These are planned sources only. None has been read or fetched for this folder. Version and Date checked are left blank on purpose and must be filled in by whoever reads the source.
| SB1 | Apple Human Interface Guidelines | `https://developer.apple.com/design/human-interface-guidelines/` | | | Design principles only, not a theme to copy |
| SB2 | Web Content Accessibility Guidelines (WCAG) 2.2 | `https://www.w3.org/TR/WCAG22/` | | | ... |
| SB3 | W3C Web Accessibility Initiative (WAI) guidance | `https://www.w3.org/WAI/` | | | ... |
```

The Version and Date checked cells are empty in all 6 rows. The "2.2" in the WCAG title is the name of the standard, not a version recorded as read. Nothing here was fetched or checked by me. I did not verify that those URLs are the correct official locations (no network access was used). I also did not review the README content of the two folders beyond the existence and line counts.

## 8. Username scan

Command: `grep -rIl --exclude-dir=.git --exclude-dir=vendor -e "$(whoami)" .` (counted), same for `<user>`, and `grep -rIhoE ... "/Users/[^ \`)\"']*"`.

```
username hits (files): 0
<user> hits: 0
/Users/<name> real-path hits: 0
   3 /Users/
   1 /Users/<username>
   1 /Users/<username>/Documents/guardian-suite
```

The last three lines are literal placeholder text already in `docs/status/` sanitization evidence, not a real username. Scope: working tree, excluding `.git` and `public/vendor`. Git history was not scanned here. Scan was run before this file was written; this file uses only `<username>` and `<scratchpad>`.

## Limits and honesty notes

- I cannot verify my own scripts (`norm.py`, `links.py`). They are evidence about the files, not proof that the scripts are correct. My first pass of `norm.py` over-normalised (it rewrote `nine`/`docs` where it should not), which produced false residuals. I corrected the script and re-ran it twice. Both runs' outputs were read. The old runs are not saved. The corrected script's results are the ones above.
- Path-only judgement for 51 files is partly by eye on residuals; it is not a formal proof of equivalence.
- Not tested: whether the new `.claude/agents/*` files should reference the new folders (governance), whether the example code in `knowledge/` runs (it is unverified, per the folder READMEs), whether sources are accurate, whether the app runs. The static app, `public/` and tests were not executed.
- Status of Quill's claims after this check: the migration is consistent for what was checked. "Verified" applies only to the eight checks above, on this working tree at HEAD `ddb8ad4`, uncommitted.
- Temporary files: `<scratchpad>/norm.py`, `links.py`, `wd.txt`, `norm-out*.txt`. Left in the scratchpad (outside the repo).
