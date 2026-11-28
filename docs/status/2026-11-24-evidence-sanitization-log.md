# Evidence sanitization log (2026-11-24)

Type: sanitization log. This is NOT test evidence of the application.
Performed by: Forge. Independent review: pending (cipher-review).

## Approval (Natty, chat, 2026-11-24)
> "I approve the following decisions: The proposed controlled evidence-sanitization procedure and private backup location outside the repository. The narrow exception to evidence immutability for approved personal-path substitutions and sanitization notices, with mechanical verification and independent review."

Scope: exactly 14 files in docs/status/. Only the path substitutions below and one notice line per file. No other change.

## Private backup
Location (outside the repo): `USER_HOME/Documents/guardian-suite-private/evidence-originals-2026-11-24/`
Contents: the 14 original files (cp -p, original names) and `sanitization.diff` (unified diff, original vs sanitized, for the reviewer). The diff contains the original paths and must never enter the repo.

## Replacement rules (literal strings, applied in this order)
a. SCRATCH_ROOT rule: the session temp directory path (`<tmp>`) becomes `SCRATCH_ROOT`
b. the project directory path (`/Users/<username>/Documents/guardian-suite`) becomes `PROJECT_ROOT`
c. the home directory path (`/Users/<username>`) becomes `USER_HOME`
d. any remaining occurrence of the username becomes `USER`

(The log writes `<username>` in place of the real value so this file contains no personal path.)

Then, directly after line 1 (title), one notice line plus one blank line were inserted:
`> Sanitization notice (2026-11-24): personal filesystem paths were replaced with PROJECT_ROOT, USER_HOME, SCRATCH_ROOT or USER. No other change. Log: docs/status/2026-11-24-evidence-sanitization-log.md`

Method: Python 3 standard-library script (bytes mode, so encoding and line endings are preserved; all files were LF-only, 0 CR characters), kept in the session scratchpad, not in the repo. Run as `python3 -I SCRATCH_ROOT/.../scratchpad/sanitize.py <in> <out>`.

## Step 1: precondition
Command: `grep -rIl <username> . --exclude-dir=.git --exclude-dir=vendor | sort`
Result: exactly the 14 files below. Set matched the approved list.

## Step 2: backup hashes
Each original in the repo was copied with `cp -p`, then `shasum -a 256` was compared. All 14 reported MATCH before any edit (hashes in the table are the originals).

## Per-file results
Counts are replacement occurrences (rules a, b, c, d). Lines: original, then sanitized (original + 2).

| # | File (docs/status/) | a | b | c | d | Lines before | Lines after |
|---|---|---|---|---|---|---|---|
| 1 | 2026-11-21-mvp-ui-storage-verification.md | 1 | 0 | 0 | 0 | 385 | 387 |
| 2 | 2026-11-21-opencv-feasibility-evidence.md | 1 | 0 | 0 | 0 | 390 | 392 |
| 3 | 2026-11-21-process-findings.md | 1 | 0 | 0 | 0 | 35 | 37 |
| 4 | 2026-11-21-security-review-adr0002-draft.md | 4 | 0 | 0 | 0 | 125 | 127 |
| 5 | 2026-11-22-ocr-lifecycle-reverification-2.md | 3 | 0 | 1 | 0 | 323 | 325 |
| 6 | 2026-11-22-ocr-lifecycle-reverification.md | 3 | 0 | 1 | 0 | 342 | 344 |
| 7 | 2026-11-22-ocr-local-smoke-test.md | 4 | 0 | 2 | 1 | 580 | 582 |
| 8 | 2026-11-22-security-re-review-extraction-fixes.md | 0 | 1 | 0 | 0 | 148 | 150 |
| 9 | 2026-11-22-security-review-adr0002-opus-architecture.md | 0 | 8 | 0 | 0 | 311 | 313 |
| 10 | 2026-11-22-security-review-extraction-pipeline.md | 0 | 1 | 0 | 0 | 139 | 141 |
| 11 | 2026-11-22-security-review-round3-fixes.md | 0 | 1 | 0 | 0 | 82 | 84 |
| 12 | 2026-11-22-tier1-targeted-followup.md | 2 | 1 | 1 | 0 | 154 | 156 |
| 13 | 2026-11-22-tier1-verification-evidence.md | 5 | 3 | 1 | 0 | 1307 | 1309 |
| 14 | 2026-11-24-handoff-mvp-integration.md | 1 | 0 | 0 | 0 | 526 | 528 |
| | Totals | 25 | 15 | 6 | 1 | | |

Total replacements: 47 (on 30 lines). Diff line check: 30 original lines removed, 30 replacement lines added, plus 14 notice lines and 14 blank lines added.

## SHA-256 before (original) and after (sanitized)

| File | Before | After |
|---|---|---|
| 2026-11-21-mvp-ui-storage-verification.md | a27ea1a54870cbc6a491e3565e1e532aa19d802ecce8d81754ab92ce5c40616b | b4f3ba9f0204ed2c5adc0a078114e3b1b9e1ff2536bb3db5c71b664bc25f75f2 |
| 2026-11-21-opencv-feasibility-evidence.md | eb747aa61fddc8daafb90cdb4c3462f830a2bcd39aceb43f8f2a654b6fd8373e | ef22a8de05dc7b7d6d8f19a1e4830b09a2b20affbddd2479a693ff3fe8b19092 |
| 2026-11-21-process-findings.md | 4228353354fda27a271cb36307cde912c00909b20f9f6ea74b052a088bd3ad3c | 00b8aa1f63e33402be3076e4e85187c2429eaa1e8383834480fef55f4b38aae0 |
| 2026-11-21-security-review-adr0002-draft.md | fa4a8a6196217d9b286f1596bc84b80c0e095be0281f4745c41ce55b7376b187 | 0ce194f2efd155e126d855dc35ecd3b290f1d4de80b967d0a2f46c576c458fb1 |
| 2026-11-22-ocr-lifecycle-reverification-2.md | 7545c1501d262624aed442b941bebf05aee866084c86762815f4b0616e874142 | fa7759c898ad8281ac4684a021b45eadfa574b1eaf21e78f8dd5d0769b567de3 |
| 2026-11-22-ocr-lifecycle-reverification.md | ada2955bf304ce5cacea50ce29c57b655c0c543ff71492ee940ae69dd1f36896 | f8d310fb76e0c8de19cdfaa5bb15b38964c1ead216bfccc9cb6adf7292bf0a2d |
| 2026-11-22-ocr-local-smoke-test.md | 8e7239d1cf8bd05d12664a1544b158911d54b415e62836423033aeefa397abad | 15ef59831c5860e321f663de061de98451775f797f1eda5b09ca164ead8d6649 |
| 2026-11-22-security-re-review-extraction-fixes.md | 38a44759411af6b81b12c10ba2c6ddc903660152d5488ce18ad7aad5b3d47d65 | 3cb29a72ad0d557c56189c617acd0935c2cd1f93c05aec67c54cd11fbb4ad6c0 |
| 2026-11-22-security-review-adr0002-opus-architecture.md | 8d9736197738d7d1a3714fdb08234e72d994441fd41301a6081376de124d1acd | 8d51ff25912dbd8c2705665e7a442675c0d38fac8af2c2d7bde56eef9e69bffc |
| 2026-11-22-security-review-extraction-pipeline.md | 568eeb9841b64473c6e8431908a98c5a7dec0aedb6f53960a63b519e5f3f0df3 | 877bd1910616c32dfbebdd8bb000b5de10878a46755ba7044b4cad0f1744e289 |
| 2026-11-22-security-review-round3-fixes.md | 6370b2135edef07d7e6019b5fcea9f300405c27affde280e7595746d11f7f231 | 5a5c6311d13b5b5a971af14655c2ef092588d78e5b7688b7f8730d2126f7f806 |
| 2026-11-22-tier1-targeted-followup.md | a540e1caac0b26c4c058a5f192925afec6ef3ed3c65bd1d02d6a4c5bb47be8be | 8b95b2f71ad82b61a22da04f01bba0658c0851f1117563a1345b173f10a2202e |
| 2026-11-22-tier1-verification-evidence.md | 832d001f9e20940f6d11a40b1a20d1ddc2445f6cf16b767f99fe2b90a2ece9c3 | b7bcc6009cfe5d0ab6e401c7b0baa27773927cf6b51647d41a160724788e72d6 |
| 2026-11-24-handoff-mvp-integration.md | cb147c6b887896f6e7acff7526eb9a9ca1fd1cb2fdad90e17f0ec2da1d722a50 | 184d6853710949d146baaca8c7958feead8f194022e7db500e6d8694b2f99e80 |

## Mechanical verification (real output, usernames abbreviated as above)
1. Residual search: `grep -rIc <username> . --exclude-dir=.git --exclude-dir=vendor | grep -v ':0$'` printed nothing (no file contains it).
2. Line counts: for each file original + 2 == sanitized. 14 of 14 printed `OK` (see table).
3. Reproduction: the same script was run on the 14 private copies into a second scratchpad folder, then `diff <repro> <repo file>` for each file. Output was empty for all 14 (each printed only my `same` marker).
4. Counts from run 1 (repo originals) and run 2 (private copies) were identical (`diff` of both count tables: no output).
5. Diff shape check on `sanitization.diff`: 30 removed content lines, 30 added replacement lines, 14 notice lines, 14 blank lines; 14 file headers.
6. Git: no `git add`, no commit, no index change by this task. Files were overwritten in place (approved).

## Limitations
- Mechanical checks show only that the listed substitutions and the notice line were applied. Whether any replaced text changes meaning (for example a path shown as a command output) needs the independent review.
- Evidence files that quote hashes of other files are unchanged; the hashes of these 14 files themselves changed (table above). Earlier documents that cite their old hashes, if any, were not searched or edited.

## Temporary files left in the session scratchpad (SCRATCH_ROOT/.../scratchpad/)
`sanitize.py`, `files.txt`, `counts.tsv`, `counts2.tsv`, `out-repo/` (14 sanitized files), `out-repro/` (14 reproduced files).

## Frozen-file SHA-256 (recomputed at end of task)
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

Independent review: pending (cipher-review).
