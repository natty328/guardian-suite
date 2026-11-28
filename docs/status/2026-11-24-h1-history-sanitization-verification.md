# H1 history sanitization: independent verification, publishable-history scan, helper cleanup (2026-11-24)

Test evidence, recorded by Forge. Forge cannot verify its own test code; these are read-only git and shell commands, and the reader can rerun them.

Redaction: in the pasted output only, the macOS username is shown as `<username>` and the home directory as `USER_HOME`. Nothing else was altered. Long outputs are cut only where marked.

Environment: Darwin 25.3.0 arm64; git 2.39.5 (Apple Git-154); repo `USER_HOME/Documents/guardian-suite`; HEAD = `feat/mvp-core` = 21242f1a0857724c48d81452e4074a24307afe31. Read-only git only (no add/commit/checkout/reset/gc/prune/reflog expire/push/update-ref). `GIT_TERMINAL_PROMPT=0`.

Names used: O = ff73c0befd1318152c7cc2f8f03c208b9cd0d89a, NEW = 21242f1a0857724c48d81452e4074a24307afe31, P = `USER_HOME/Documents/guardian-suite-private/history-backup-2026-11-24`.

## A. H1 verification

### A1 refs, HEAD, remote (PASS)
```
$ git for-each-ref --format='%(refname) %(objectname)'
refs/heads/docs/academic-deliverables 21242f1a0857724c48d81452e4074a24307afe31
refs/heads/feat/mvp-core 21242f1a0857724c48d81452e4074a24307afe31
refs/heads/feat/scamshield-mvp e152066a58aa8fe99253bef31e11bb4e2d04670d
refs/heads/main e152066a58aa8fe99253bef31e11bb4e2d04670d
$ git symbolic-ref HEAD
refs/heads/feat/mvp-core
$ GIT_TERMINAL_PROMPT=0 git ls-remote origin
(empty output, rc=0)
```
Note: `ls-remote` returned empty with rc 0, matching the expectation. I did not separately check whether a remote named `origin` is configured, so "empty" does not by itself prove a reachable remote with no refs.

### A2 commit headers and message (PASS)
```
$ git cat-file -p NEW | sed '/^$/q'
tree 3e9895adedc0fafd77c8dc8e6ec8c1096064b9f0
parent e152066a58aa8fe99253bef31e11bb4e2d04670d
author Natty <211604512+natty328@users.noreply.github.com> 1795305019 -0500
committer Natty <211604512+natty328@users.noreply.github.com> 1795305019 -0500

$ git cat-file -p O | sed '/^$/q'
tree c16c1c45bc3d4e4ecae31e690a6a049db751713d
parent e152066a58aa8fe99253bef31e11bb4e2d04670d
author Natty <211604512+natty328@users.noreply.github.com> 1795305019 -0500
committer Natty <211604512+natty328@users.noreply.github.com> 1795305019 -0500

$ cmp <(git cat-file commit O | sed '1,/^$/d') <(git cat-file commit NEW | sed '1,/^$/d') && echo MSG_IDENTICAL
MSG_IDENTICAL
```
Same parent, author, committer and timestamps; only the tree differs. Message bytes identical.

### A3 O to NEW diff (PASS)
```
$ git diff --stat O NEW
 docs/status/2026-11-21-opencv-feasibility-evidence.md   |  4 +++-
 docs/status/2026-11-21-process-findings.md              |  4 +++-
 docs/status/2026-11-21-security-review-adr0002-draft.md | 10 ++++++----
 3 files changed, 12 insertions(+), 6 deletions(-)
```
`git diff O NEW` (full), changed lines only:
```
opencv-feasibility-evidence.md
+> Sanitization notice (2026-11-24): personal filesystem paths were replaced with PROJECT_ROOT, USER_HOME, SCRATCH_ROOT or USER. No other change. Log: docs/status/2026-11-24-evidence-sanitization-log.md
+
-`S=<tmp>/scratchpad`
+`S=SCRATCH_ROOT/50718b0e-c224-4941-ab16-3535ff66ccdc/scratchpad`
process-findings.md
+ (same notice + blank line)
-`S=<tmp>/scratchpad`.
+`S=SCRATCH_ROOT/50718b0e-c224-4941-ab16-3535ff66ccdc/scratchpad`.
security-review-adr0002-draft.md
+ (same notice + blank line)
-4 lines "- `<tmp>/scratchpad/<sub>`"
+4 lines "- `SCRATCH_ROOT/50718b0e-c224-4941-ab16-3535ff66ccdc/scratchpad/<sub>`"
```
(The old-side paths are abbreviated here because they contain the username; the real diff showed them in full. The `-` side was the personal `<tmp>` path, the `+` side the placeholder.) 6 deletions and 12 insertions: 6 path-line replacements (6 deletions + 6 insertions) plus 3 notice blocks of 2 lines (6 insertions). Only path substitutions and notice lines; no other content changed.

### A4 working files equal NEW; index clean (PASS)
```
$ git diff NEW -- <the 3 files> | wc -c
0
$ git diff --cached --stat | wc -c
0
```

### A5 O unreachable from branches; reflog keeps old value (PASS)
```
$ git branch --contains O
(empty)
$ git reflog show feat/mvp-core -3
21242f1 feat/mvp-core@{0}: H1: sanitized replacement of ff73c0b
ff73c0b feat/mvp-core@{1}: branch: Created from HEAD
$ git reflog show docs/academic-deliverables -3
21242f1 docs/academic-deliverables@{0}: H1: sanitized replacement of ff73c0b
ff73c0b docs/academic-deliverables@{1}: commit: docs: add academic pre-execution deliverables
e152066 docs/academic-deliverables@{2}: branch: Created from HEAD
```

### A6 recovery bundle (PASS)
```
$ git bundle verify "P/pre-h1-all-refs.bundle"
USER_HOME/Documents/guardian-suite-private/history-backup-2026-11-24/pre-h1-all-refs.bundle is okay
The bundle contains these 5 refs:
ff73c0befd1318152c7cc2f8f03c208b9cd0d89a refs/heads/docs/academic-deliverables
ff73c0befd1318152c7cc2f8f03c208b9cd0d89a refs/heads/feat/mvp-core
e152066a58aa8fe99253bef31e11bb4e2d04670d refs/heads/feat/scamshield-mvp
e152066a58aa8fe99253bef31e11bb4e2d04670d refs/heads/main
ff73c0befd1318152c7cc2f8f03c208b9cd0d89a HEAD
The bundle records a complete history.
The bundle uses this hash algorithm: sha1
```
`git bundle list-heads` printed the same 5 lines. The bundle is outside the repository and holds O for the two branches.

### A7 worktree hashes (PASS)
```
$ find . -type f -not -path './.git/*' -print0 | sort -z | xargs -0 shasum -a 256 > wt-now.txt
$ diff wt-now.txt P/worktree-before.txt
(empty output)
$ wc -l P/worktree-before.txt
     218
```
Run before this evidence file was created, so the new file is not in the 218 lines. The `diff` exit code was not captured (zsh PIPESTATUS quirk); empty diff output is the evidence.

### A8 frozen engine hashes (PASS)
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
Baseline (`grep` of docs/status/2026-11-24-frozen-engine-baseline-check.md lines 24-31) shows the same 8 hashes, character for character (visually compared; no scripted comparison was run).

## B. Publishable-history scan

Commits scanned: `git rev-list main feat/scamshield-mvp feat/mvp-core docs/academic-deliverables` returned exactly two commits: 21242f1a0857724c48d81452e4074a24307afe31 (NEW) and e152066a58aa8fe99253bef31e11bb4e2d04670d. O is not reachable and not scanned.

Method: script run with bash; for each commit and each pattern `git grep -I -n -E '<pattern>' <commit>`; username built at runtime with `id -un`. Patterns: username; `/Users/`; `/private/tmp/`; `/home/`; `claude-501`; `BEGIN [A-Z ]*PRIVATE KEY`; `ghp_`; `github_pat_`; `sk-[A-Za-z0-9]{20}`; `AKIA[0-9A-Z]{16}`; `nfp_`; `xox[bp]-`; `password\s*[:=]\s*\S`; `token\s*[:=]\s*\S` (`\s` written as `[[:space:]]` for macOS grep). Also `.env` file names via `git ls-tree -r --name-only` and an email regex with `-o`.

Output (pasted, redacted; the per-commit pattern headings had no hit lines under them):
```
== 21242f1a0857724c48d81452e4074a24307afe31
-- pattern: <username>                              (no hits)
-- pattern: /Users/                                 (no hits)
-- pattern: /private/tmp/                           (no hits)
-- pattern: /home/                                  (no hits)
-- pattern: claude-501                              (no hits)
-- pattern: BEGIN [A-Z ]*PRIVATE KEY                (no hits)
-- pattern: ghp_                                    (no hits)
-- pattern: github_pat_                             (no hits)
-- pattern: sk-[A-Za-z0-9]{20}                      (no hits)
-- pattern: AKIA[0-9A-Z]{16}                        (no hits)
-- pattern: nfp_                                    (no hits)
-- pattern: xox[bp]-                                (no hits)
-- pattern: password[[:space:]]*[:=][[:space:]]*[^[:space:]]  (no hits)
-- pattern: token[[:space:]]*[:=][[:space:]]*[^[:space:]]     (no hits)
-- .env files                                       (none)
-- email
21242f1...:docs/use-cases.md:87:support@mail.example.test
21242f1...:knowledge/security/examples/02-extract-url-signs/README.md:24:user@pay.example.test
21242f1...:knowledge/security/examples/02-extract-url-signs/extract-url-signs.js:90:user@pay.example.test
21242f1...:knowledge/security/notes/02-url-warning-signs-with-whatwg-url.md:21:trusted-name@elsewhere.test
== e152066a58aa8fe99253bef31e11bb4e2d04670d
(all 14 patterns: no hits; .env files: none; email: none)
== METADATA authors (git log ... --format='%H%x09%an%x09%ae%x09%cn%x09%ce' | sort -u)
21242f1a0857724c48d81452e4074a24307afe31	Natty	211604512+natty328@users.noreply.github.com	Natty	211604512+natty328@users.noreply.github.com
e152066a58aa8fe99253bef31e11bb4e2d04670d	Natty	211604512+natty328@users.noreply.github.com	Natty	211604512+natty328@users.noreply.github.com
== messages (--format=%B, same 14 patterns + email regex)
all 14 patterns: no hits
email: line 5: Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```
(Full commit hashes were shortened to `21242f1...` in the email lines above for readability; the raw output used the full hash.)

Classification of every hit:

| Commit | Path:line / location | Match | Class |
|---|---|---|---|
| NEW | docs/use-cases.md:87 | support@mail.example.test | expected, fictional (.test TLD) |
| NEW | knowledge/security/examples/02-extract-url-signs/README.md:24 | user@pay.example.test | expected, fictional |
| NEW | knowledge/security/examples/02-extract-url-signs/extract-url-signs.js:90 | user@pay.example.test | expected, fictional |
| NEW | knowledge/security/notes/02-url-warning-signs-with-whatwg-url.md:21 | trusted-name@elsewhere.test | expected, fictional |
| metadata | author/committer, both commits | 211604512+natty328@users.noreply.github.com | expected, GitHub noreply address (contains a numeric id and GitHub handle, which is an identifier the owner chose for commits) |
| message | commit message line 5 | noreply@anthropic.com (Co-Authored-By trailer) | expected, noreply |

Unexpected personal or credential hits: none. No stop condition triggered.

Observation (not a failure): the `.test` addresses and the noreply address are present in the publishable history by design. The GitHub noreply address will be public if pushed; it is the address Natty configured.

## Limits
- Scan patterns are not exhaustive: other names, other email shapes, base64/obfuscated secrets, binary files (`-I` skips binaries) and images were not inspected. Only the listed patterns were searched.
- Only the two commits reachable from the four named branches were scanned. Tags, stashes, notes and other refs were not enumerated beyond `for-each-ref` (which listed only the 4 branches).
- Unreferenced local objects remain in the local object store and reflog by design: O (ff73c0b, contains the old personal paths) and the failed-attempt object 8e8199b. I did not inspect 8e8199b. They are not published by pushing branches, but they would be part of any copy of the whole `.git` directory, and are in the private bundle (O). `git gc` could eventually remove them after reflog expiry; this was not run.
- I did not test a real push and did not check what an `origin` remote is.
- Working-tree files outside tracked/committed content (untracked files) are not part of the history scan; the worktree hash comparison in A7 only shows they are unchanged from before H1.
- Forge cannot verify its own test code (scan script and commands). It can be rerun from the commands above.

## D. Cleanup of the four approved helper files

Scratchpad S = `<tmp>/scratchpad` (a session scratchpad outside the repo).

Before (`ls -la "$S"`, relevant lines): body.tmp 6188, exp.tmp 6188, hdr.tmp 303, new.tmp 6491 bytes, all dated Nov 24 13:24, owner `<username>`; also h1a.sh, h1b.sh, scan.out, scan.sh, scan.sh.msgs, wt-now.txt (mine, from this task, not touched), and `tesseract-dl` was not in this listing at all (this session's scratchpad directory does not contain it).

Identity check (`wc -c`, `head -c 120`):
```
body.tmp  6188  "Blocking: no\n\n# Security review (cipher-review, read-only): evidence sanitization of 14 files in docs/status/\n\nThis is a"
exp.tmp   6188  (same first 120 bytes as body.tmp)
hdr.tmp    303  "Security review by cipher-review, not test evidence.\n\nType: security review (read-only)\nDate: 2026-11-24\nBranch: feat/mv"
new.tmp   6491  (same first 120 bytes as hdr.tmp)
```
Sizes match those Natty and Orion stated and the content is the review-correction text I created earlier. (I judged identity by size, timestamp and first 120 bytes only, not by a full hash.)

Deletions, one per command:
```
rm "$S/body.tmp"   rc=0
rm "$S/exp.tmp"    rc=0
rm "$S/hdr.tmp"    rc=0
rm "$S/new.tmp"    rc=0
```
After (`ls -la "$S"`): h1a.sh, h1b.sh, scan.out, scan.sh, scan.sh.msgs, wt-now.txt remain; the four .tmp files are gone. Nothing else was deleted. The private bundle and evidence originals in P were not touched.

## Summary
| Check | Result |
|---|---|
| A1 refs/HEAD/ls-remote | pass (see caveat on remote) |
| A2 headers, message byte-exact | pass |
| A3 diff = 3 files, path substitutions + notices | pass |
| A4 working files = NEW, index clean | pass |
| A5 O unreachable, reflog intact | pass |
| A6 bundle verify, heads | pass |
| A7 worktree hashes vs worktree-before | pass |
| A8 frozen hashes (8) vs baseline | pass |
| B history scan | no unexpected hits; 6 expected hits classified above |
| D cleanup | done, 4 files removed |

## Correction (2026-11-24)

One pasted line (line 59) still contained the username after the redaction step; it was replaced with <username> after Orion's pre-staging scan. No other change.
