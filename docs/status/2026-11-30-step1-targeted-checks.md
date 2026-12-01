Publication copy: private references and local paths removed; original preserved privately.

# Step 1 targeted checks, 2026-11-30

Status: PASS on all 8 checks (see Summary for two INFO items). Not a full regression, network cycle or security review.

Publishable-safe: no local username, private folder names, course identifiers or real paths appear here. Paths use `~` or a placeholder. Scan results are given as categories, counts, file names and line numbers only. PUB means the publication working tree (`<publication-workspace>`).

## What was tested

Approval quoted by Orion (Natty, 2026-11-30): a targeted disclosure and sensitive-information scan of the changed files; frozen engine integrity against the approved hash baseline; affected internal links and referenced assets; `public/` unchanged; functional Netlify configuration unchanged; changed-file inventory inside the authorized scope. No new full regression suite, network verification cycle, broad security review or unrelated investigation was run.

Target: PUB working tree against HEAD `ff29218`. One run. Read-only on PUB. No fixes. The only file written outside this evidence file is the private export manifest (check 8, as instructed).

Authorized scope: README.md, SECURITY.md, CONTRIBUTING.md, CHANGELOG.md, docs/README.md, docs/verification.md, docs/limitations.md, docs/engineering-philosophy.md, docs/assignment/README.md, netlify.toml (comments only).

## Environment

macOS (Darwin 25.3.0, arm64); Python 3.14.6 (`python3 -I`, standard library only); Apple Git; `shasum`, `grep`, `diff`. No browser was started. Offline for all checks (no WebFetch used). Fixtures: none; the inputs are the 9 changed files themselves.

## Summary

| # | Check | Result |
|---|---|---|
| 1 | Inventory inside authorized scope, no untracked files | PASS |
| 2 | `public/` unchanged | PASS |
| 3 | `netlify.toml` functionally unchanged | PASS |
| 4 | Frozen engine, 8 of 8 hashes | PASS |
| 5 | Disclosure scan of changed files | PASS (INFO a) |
| 6 | Relative links, images, README anchor | PASS (INFO b) |
| 7 | Required README text; no "Verified" claim; no absolute privacy wording | PASS (INFO c) |
| 8 | Export manifest rebuilt and checked | PASS |

Changed files (9): CONTRIBUTING.md, README.md, SECURITY.md, docs/README.md, docs/assignment/README.md, docs/engineering-philosophy.md, docs/limitations.md, docs/verification.md, netlify.toml. CHANGELOG.md is in scope but was not changed.

## 1. Inventory

```
$ git -C PUB status --porcelain -uall
 M CONTRIBUTING.md
 M README.md
 M SECURITY.md
 M docs/README.md
 M docs/assignment/README.md
 M docs/engineering-philosophy.md
 M docs/limitations.md
 M docs/verification.md
 M netlify.toml
untracked count: 0
HEAD: ff29218
```

9 modified, all inside the scope list; 0 untracked; 0 added, deleted or renamed. `git diff --stat HEAD`: 9 files changed, 59 insertions, 55 deletions.

## 2. `public/` unchanged

```
$ git -C PUB diff --quiet HEAD -- public/ ; echo "exit=$?"
exit=0
$ git -C PUB diff --name-only HEAD -- public/ | wc -l
       0
$ git -C PUB status --porcelain -uall -- public/ | wc -l
       0
```

## 3. `netlify.toml` functional equality

Comment lines (`#` after optional blanks) and blank lines were removed from HEAD and from the working copy, then diffed. No `#` remains in either stripped file, so there are no trailing inline comments.

```
$ sed -E 's/^[[:space:]]*#.*$//' <file> | grep -v '^[[:space:]]*$'     (HEAD copy and working copy)
$ diff old.stripped new.stripped ; echo "stripped diff exit=$?"
stripped diff exit=0
 216 old.stripped
 216 new.stripped
```

The raw diff shows comment lines only (the old "Status: deployed from ..." line replaced by a two-line pointer to docs/status/, and the ADR-0002 sentence re-wrapped).

```
$ python3 -I (tomllib.load of HEAD copy and of working copy)
python 3.14.6
old==new: True
json-canonical equal: True
top-level keys: ['build', 'headers'] headers rules: 25
```

## 4. Frozen engine

Baseline: the table in `docs/milestones/2026-11-28-publication-candidate-preparation.md` ("Frozen engine files", 8 rows), copied into `shasum -c` format by script, then checked in PUB.

```
$ cd PUB && shasum -a 256 -c frozen.sha ; echo "exit=$?"
public/js/analysis/assess.js: OK
public/js/analysis/index.js: OK
public/js/analysis/rules.js: OK
public/js/analysis/signs.js: OK
public/js/analysis/text.js: OK
public/js/analysis/url.js: OK
public/js/contracts/analysis.js: OK
tests/analysis/fixtures.json: OK
exit=0
```

`git diff --quiet HEAD -- <file>` also returned 0 for each of the 8 files.

Hashes (equal to the brief's table):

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

## 5. Disclosure scan (changed files only)

Method: Python (`-I`) reads the 9 working-copy files, and separately only the added or changed lines from `git diff -U0 HEAD` (new-side line numbers). Username read at run time with `id -un` and never written; every printed string is redacted. Same categories as the 2026-11-30 release-readiness review: username full string and every substring of 5 or more characters (each containing word classified against the system dictionary); home and private paths (`/Users/...`, temp and scratch locations, `/home`, `/Volumes`, `~/Documents` forms); private folder names (derived at run time from the private folders' contents, 6 names); course code and section identifiers in all variants; course-code-shaped strings; Canvas and course-page screenshot descriptions; emails (classified); US phone patterns; secret patterns (strict and loose, plus password/secret/token assignments); class C document names (security reviews, headers spec, readiness register, workstream report, export notes, sanitization diff, first-commit log, snapshot verification, committed-tree, `-raw/`, `docs/engineering/` except the philosophy page; all retained privately) as Markdown/HTML link targets and as plain mentions.

Scanner self-test: a planted file with one instance of each category (username, a username substring, a fake home path, a temp path, a private folder name, a course code and section, an email at a non-approved domain, a synthetic email, a key-shaped string, a password assignment, a class C link, a class C plain mention, a Canvas mention) was scanned with the same script. It reported 13 categories (all planted ones; the username-substring planted lines were reported as unclassified, as intended). Not a proof of completeness.

Result on the 9 changed files:

```
files scanned: 9  username length>=5: True  dictionary loaded: True  private names derived: 6
== A. whole working-tree file   (categories with hits only)
  course-code-shape                README.md 151,170,178 | SECURITY.md 56,60,63 | docs/README.md 34 |
                                   docs/assignment/README.md 38,67 | docs/limitations.md 26 | docs/verification.md 78 | netlify.toml 1,6,11
  private-folder-name              docs/assignment/README.md 20
  username-substring-ordinary-word lines in all 9 changed files (74 matching runs in total)
== B. added or changed lines only
  course-code-shape                README.md 178
  username-substring-ordinary-word README.md 178,293 | SECURITY.md 68 | docs/verification.md 77
username-substring hits by classification: {'ordinary-word': 74}
```

Zero hits in: username full string, home/private paths, course identifiers, Canvas/course-page descriptions, emails (all classes), phone, secret (strict, loose, assignment), class C link targets, class C plain mentions. Unclassified username substrings: 0.

Judgement of the hits:

- `course-code-shape`: every match is an ADR identifier (ADR-0001 or ADR-0002). Not a course code.
- `private-folder-name`, `docs/assignment/README.md` line 20: the matched string (29 characters) is the file name of a published evidence file, linked in a relative link that resolves (check 6). It coincides with a name derived from the private folders because that evidence file also exists there. The line is outside the added or changed lines (category B shows no hit). INFO a: pre-existing, public file name, not a private folder name.
- `username-substring-ordinary-word`: all 74 hits sit inside ordinary dictionary words (or their inflections); none is the username, a name or a path.
- Emails: none found. The creator section uses two profile URLs, which are not email addresses and are the owner's approved text.

Scanner bug note: the first execution of the scan script stopped with a Python `TypeError` in my own reporting code (`map` object sliced) after printing the header and before any category output. I fixed the one line and executed the script again. No check result existed before the fix, so nothing was reinterpreted. That is two executions of the scan script, one of which produced no result.

## 6. Links and referenced assets

Method: Python (`-I`). The 8 changed Markdown files were read; fenced code blocks and inline code removed; collected Markdown inline links, reference definitions, and HTML `href`, `src`, `srcset` values. Relative targets were resolved against the file's own folder (or repository root for a leading `/`), tested for existence, and `#anchor` fragments were checked against GitHub-style heading slugs of the target file (and of the same file for bare `#anchor`).

Checker self-test: a scratch folder with a bad same-file anchor, a missing file, a missing image and a bad anchor into another file. All 4 were reported as broken.

```
files: 8 relative links/refs: 215 of which image refs: 16 with anchors: 15 external skipped: 1
broken: 0
README heading slug 'creator--project-lead' present: True
README links to '#creator--project-lead': 1
references to old anchor name (creator-and-project-lead): 0
```

All 16 image references resolve (banner, badges, screenshots). INFO b: the README link to `#creator--project-lead` is in the audience table (unchanged line). At HEAD the heading text was "Creator and project lead", whose slug differs from that target, so by heading text alone the link would not have resolved at HEAD. In the working copy the heading is "Creator & Project Lead" and the anchor resolves. I did not run the checker on HEAD itself; this is read from the diff.

Not checked: the 1 external link (not requested), and links in files that were not changed.

## 7. Required README text and wording

Method: Python string comparison of the working README against fixed strings and against HEAD's README (the rights notice and privacy-values paragraph are unchanged lines in the diff).

```
rights notice 5 lines: identical to HEAD: True  line count: 5
rights notice first line starts with copyright sign + 2026: True
network sentence exact, count: 1  (HEAD: 1)
ScamShield sentence exact, count: 1  (HEAD: 1)
Netlify F1 sentence exact, count: 0  (HEAD: 0)
privacy-values paragraph: found 1 identical to HEAD: True
privacy-values rendered text equals expected wording: True   (link markup removed; three phrases are links, as in the earlier review)
creator heading present once: True
creator block (8 lines) equals the 8 expected lines: True
old heading 'Creator and project lead' absent: True
```

The 8 creator lines are the name, the three descriptor lines plus school line, the role line, the responsibilities line, and the GitHub and LinkedIn lines, each ending in a line-break tag except the last. The comparison is against the lines as they appear in the working diff. The text Natty supplied in her approval was not given to me, so I could not compare character by character with her original; limitation.

"F1 sentence": in the earlier review this meant the ScamShield sentence, which is present exactly once. The longer owner conclusion about Netlify header rules at nested depths is not in README.md at HEAD or in the working copy (0 and 0); it exists in a `docs/status/` owner-observation file (1 file). INFO c: if Orion meant that sentence as required README text, it is absent and was already absent at HEAD.

Claims, on the 55 added or changed lines of the 8 Markdown files:

```
"Verified" hits (capital V): 3 lines, all of the form "nothing is marked Verified" / "none is marked Verified" / "Neither is marked Verified"
"verified" any case: 1 more line: "Forge has not marked any item as verified."
```

No line claims anything is verified. Absolute and verdict phrases searched (never leaves, on your device, stays on, no network, private by design, 100 %, completely/fully private, nothing leaves, never uploaded/sent, processed locally/only, guarantee, safe, secure, fraud, never, always): on added lines the only hit is "Never post real messages ..." in a contributor instruction, not a privacy claim. On the whole changed documents the only strict-phrase hit is the HTML attribute `width="100%"` in README.md line 3.

## 8. Export manifest

Method as in the earlier review: every file in PUB except `.git`, sorted with `LC_ALL=C`, `shasum -a 256`, paths relative to PUB, format `sha256  path`. The previous manifest (401 lines) was copied to scratch first. The new manifest has 401 lines; the set of paths is identical; the lines that differ are exactly the 9 changed files (18 diff lines), and that path set equals the git-changed set.

```
$ cd PUB && shasum -a 256 -c <private-folder>/export-manifest.txt ; echo "exit=$?"
exit=0
OK 401
manifest lines: 401
manifest sha256: 8dcde1ee68c1045e7b87c9a283f8ffcc4bb95cfb6a2b7e865bc41fcc701b692a
```

End-of-run recheck: frozen hashes OK 8 of 8; `git status --porcelain -uall | wc -l` = 9 (unchanged from the start).

## Observed / Interpretation / Unresolved

**Observed.** The 9 changed files are all in scope; `public/` has no change; `netlify.toml` differs only in comments (stripped text and parsed data both equal); 8 of 8 frozen hashes match the brief; no username, path, course identifier, email, secret, Canvas description or class C link was found in the changed files; all 215 relative links and 16 image references in the changed Markdown files resolve, including the README anchor; the rights notice, network sentence, ScamShield sentence, privacy-values paragraph and creator block are present; no "Verified" claim or absolute privacy phrase was added; the manifest verifies 401 of 401.

**Interpretation.** The documentation edits stayed inside the authorized scope and introduced no disclosure that these patterns can detect. The earlier README anchor mismatch is fixed by the heading rename.

**Unresolved.**
- Whether Orion meant the Netlify "owner conclusion" sentence as required README text (absent at HEAD and now; INFO c).
- The creator lines were not compared with Natty's original wording, only with the diff.
- Page content of the changed files was not read for tone or accuracy beyond the listed checks.

## Limitations

- Targeted scope: only the 9 changed files were scanned for disclosure; the other tracked files were not rescanned. No history scan. No browser, network, accessibility, or deployed-site check.
- The username-substring judgement relies on a system dictionary; the scanner self-test is not a completeness proof. Class C names were matched by name pattern only.
- The link check does not follow external links and does not verify that anchors exist in HTML (non-Markdown) targets.
- Forge's scripts are not independently verified; they are evidence about the files, not proof that the scripts are correct. Scripts and intermediate files were kept in the session scratch folder and are not part of the repository.
- The manifest proves PUB matched its hashes at the time of the run; it does not prove the content is correct.
