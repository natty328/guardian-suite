Publication copy: private references and local paths removed; original preserved privately.

# Publication candidate: targeted recheck of checks 4 and 5, 2026-11-28

Status: **Check 4 PASS. Check 5 PASS.** Frozen hashes: 8 of 8 match, in both trees, at start and end. Nothing is marked Verified beyond what is shown here.

Authorization: milestone `docs/milestones/2026-11-28-publication-candidate-preparation.md`, as relayed by Orion. Read-only commands. No fixes. The earlier file `docs/status/2026-11-28-publication-candidate-verification.md` is unchanged and still holds the original FAILs for checks 4 and 5. This file records what changed after the owners' routine fixes.

## Environment

- macOS (Darwin 25.3.0), zsh, `shasum`, `cmp`, `grep`, `find`, `git check-ignore`, `python3 -I` (standard library only, for the image-data comparison).
- Source: `<development-workspace>`, branch `feat/mvp-core`, HEAD `8b951a6` plus uncommitted work. Candidate: `<publication-workspace>` (no `.git`). Private records: a private project folder.
- No network, no server, no browser. Scratch files only in the session scratchpad.

## Frozen files (start and end)

Expected values are those in the brief (section "Frozen engine files"). Start block, then end block, S = source, C = candidate:

```
S 2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5  public/js/analysis/assess.js
C 2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5  public/js/analysis/assess.js
S 3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35  public/js/analysis/index.js
C 3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35  public/js/analysis/index.js
S 836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545  public/js/analysis/rules.js
C 836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545  public/js/analysis/rules.js
S b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6  public/js/analysis/signs.js
C b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6  public/js/analysis/signs.js
S 9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716  public/js/analysis/text.js
C 9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716  public/js/analysis/text.js
S 92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b  public/js/analysis/url.js
C 92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b  public/js/analysis/url.js
S 5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690  public/js/contracts/analysis.js
C 5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690  public/js/contracts/analysis.js
S 76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372  tests/analysis/fixtures.json
C 76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372  tests/analysis/fixtures.json
```

The same 8 lines for S and C were printed three times (start, after check 4, and a final recheck after check 5). All identical to the brief values. Only the first block is shown in full above because the three runs were byte-for-byte the same for every file.

Result: **PASS** (8 of 8, start and end, both trees).

## Check 4: Functional file integrity: PASS

### 4a. Manifest

Command:

```
cd <publication-workspace>
shasum -a 256 -c <a private project folder>/export-manifest.txt
find . -type f | wc -l
```

Output:

```
exit=0
OK lines: 368  non-OK lines: 0
file count:      368
```

### 4b. Every differing file is named in sanitization.diff or is one of the 15 cleaned images

Method: `cmp -s` of each candidate file against the same path in the source; the `+++` header lines of `sanitization.diff` (retained privately) normalized to relative paths; set difference with `grep -vxFf`.

First attempt (my script defect, see "Test-assertion correction" below), output:

```
named in diff: 60
differ: 44
differ and NOT named in diff:   (44 lines, i.e. every differing file)
differ and named: 0
```

Corrected normalization (strip the literal `<publication-workspace>/` prefix and the trailing parenthetical annotation on two header lines), output:

```
named in diff (normalized):       56
README.md
SECURITY.md
docs/README.md
named but absent in candidate:       24
differ: 44   differ and named:       29
differ and NOT named:
docs/design/branding/guardian-suite-logo-original.jpeg
docs/design/references/alternatives/homepage-alternative-banner.png
docs/design/references/alternatives/homepage-alternative-centered-dark.png
docs/design/references/alternatives/homepage-alternative-centered.png
docs/design/references/functional/my-assessments.png
docs/design/references/functional/save-assessment-consent.png
docs/design/references/functional/scamshield-analysis-detail.png
docs/design/references/functional/scamshield-assessment-structure.png
docs/design/references/functional/scamshield-upload-initial-state.png
docs/design/references/functional/suite-module-hierarchy.png
docs/design/references/primary/homepage-dark.png
docs/design/references/primary/homepage-light.png
docs/design/references/primary/scamshield-assessment.png
docs/design/references/primary/scamshield-processing.png
docs/design/references/primary/scamshield-upload.png
unnamed count:       15
unnamed non-image: 0
```

- 44 files differ from the source. 29 are named in `sanitization.diff`. 15 are not named, and all 15 are the images under `docs/design/`. No other differing file exists (the non-image count is 0).
- The 24 named files absent from the candidate are the removed security reviews (not independently counted here as such; I only show they are absent).
- The 15 images: compared the concatenated PNG IDAT chunk data, and the JPEG bytes from the SOS marker to the end, source vs candidate:

```
IMAGE-DATA-IDENTICAL docs/design/branding/guardian-suite-logo-original.jpeg
IMAGE-DATA-IDENTICAL docs/design/references/alternatives/homepage-alternative-banner.png
IMAGE-DATA-IDENTICAL docs/design/references/alternatives/homepage-alternative-centered-dark.png
IMAGE-DATA-IDENTICAL docs/design/references/alternatives/homepage-alternative-centered.png
IMAGE-DATA-IDENTICAL docs/design/references/functional/my-assessments.png
IMAGE-DATA-IDENTICAL docs/design/references/functional/save-assessment-consent.png
IMAGE-DATA-IDENTICAL docs/design/references/functional/scamshield-analysis-detail.png
IMAGE-DATA-IDENTICAL docs/design/references/functional/scamshield-assessment-structure.png
IMAGE-DATA-IDENTICAL docs/design/references/functional/scamshield-upload-initial-state.png
IMAGE-DATA-IDENTICAL docs/design/references/functional/suite-module-hierarchy.png
IMAGE-DATA-IDENTICAL docs/design/references/primary/homepage-dark.png
IMAGE-DATA-IDENTICAL docs/design/references/primary/homepage-light.png
IMAGE-DATA-IDENTICAL docs/design/references/primary/scamshield-assessment.png
IMAGE-DATA-IDENTICAL docs/design/references/primary/scamshield-processing.png
IMAGE-DATA-IDENTICAL docs/design/references/primary/scamshield-upload.png
```

- I did not re-read `export-notes.md` (retained privately) section 5 in this run to confirm the "15 documented" claim; the count (15, 14 PNG plus 1 JPEG) matches the number given in the request and in my earlier file.

### 4c. Candidate brief vs source brief, at this moment

```
cmp <publication-workspace>/docs/milestones/2026-11-28-publication-candidate-preparation.md \
    <development-workspace>/docs/milestones/2026-11-28-publication-candidate-preparation.md
cmp exit=0
5ed3ec4c4482dbb3067fda67123d633839174f8a7ab67f9418b9ce091536916c  (candidate)
5ed3ec4c4482dbb3067fda67123d633839174f8a7ab67f9418b9ce091536916c  (source)
```

Repeated at the end of the run: `brief cmp exit=0`.

- Observed: byte-identical now. In the earlier run the candidate lacked 5 handoff-log lines; that is no longer so.
- Note: the source brief's handoff log keeps growing, so this identity holds only at this moment. (private register entry, not reproduced).
- Note: if the log gains lines after this run, the candidate copy goes stale again until the release checkpoint.

Result for check 4: **PASS** (4a, 4b, 4c). Also noted: the original 4b FAIL had 16 unnamed differences (15 images and the brief). The brief copy is now identical. The 15 images remain unnamed in `sanitization.diff` (it is a text diff). The criterion is read here, as in the request, as "named in the diff or one of the 15 documented images". That reading came from Orion's recheck request and not from the brief's literal wording. Natty or Orion should confirm it if the literal criterion matters.

## Check 5: Publication and deployment contents: PASS

### 5a. `public/samples/README.md`

Full content of the candidate file (31 lines; sha256 `9616c04361724a0f1e9d5cce0bddde1f885f0393047d53b4f9a220123a3f44a4`):

```
# Practice sample: demo-message.png

This is a practice example. All content in it is fictional.

## What it shows

A fictional phone text-message screen, 390 x 844 pixels. It is drawn dim and washed out, like a screenshot taken at low brightness. The screen has a status bar ("9:41"), a sender shown as `555-0142`, and two received messages:

(example message text block, 10 lines)

It also shows "Text Message", "Today 9:38 AM", "Delivered 9:38 AM", an input bar, and the visible footer line "Practice example. All content is fictional."

There is no QR code.

## All content is fictional

- "Example Bank" is an invented name.
- `555-0142` is in the 555-0100 to 555-0199 range, which is set aside for fictional use. No area code is shown.
- The only web address uses the reserved `.test` top-level domain (RFC 2606 and RFC 6761). It cannot be registered and does not resolve on the public internet.
- No real people, accounts, credentials or screenshots were used.
```

(The 10-line message text block was shortened here by me; the complete file is in the candidate and was read in full before the scan.)

Keyword scan, command:

```
grep -n -iE "vera|atlas|forge|orion|quill|sage|sable|wren|nexus|cipher|natty|owner|status|implemented|verified|generat|sha-?256|hash|approv|milestone|swift|tests/|\.\./|/Users|~/|claude|internal|TODO|draft" public/samples/README.md
```

Output:

```
1:# Practice sample: demo-message.png
7:A fictional phone text-message screen, 390 x 844 pixels. ... The screen has a status bar ("9:41"), ...
22:It also shows "Text Message", "Today 9:38 AM", ...
grep exit=0 (1 = no hits)
```

- Observed: 3 lines match, all false positives for the scan's substrings. Lines 1 and 22 match `sage` inside the word "message". Line 7 matches `status` in "status bar" (a part of the pictured phone screen). No agent or owner names, no status line, no generator or command, no hash, no approval text, no internal path, no `../` link.
- The earlier internal content (Owner line, "Status: Implemented. Not tested ...", generation commands, `../../tests/gen_demo_sample.swift`) is gone. The first line of the earlier file was `Owner: Vera...`.
- The hash in the "Observed" bullet above is of the file itself, recorded by me; it is not inside the file.
- Nothing in the application references `samples/README.md` (grep over `*.html`, `*.js`, `*.toml` returned nothing). It is still served at `/samples/README.md` under the `/samples/*` header rule.

### 5b. `public/` contents and exclusions

Output (excerpt; `find public -maxdepth 2` printed the full list, trimmed to the first 40 lines by `head`):

```
files: 67
md files in public (excl vendor):
public/samples/README.md
md files in public/vendor:
public/vendor/THIRD-PARTY-NOTICES.md
public/vendor/README.md
non-asset extensions:
   2 css
   1 gz
   7 html
  42 js
   3 md
   1 png
  11 svg
candidate public/ vs manifest entries starting public/: 67
.git ->        0
.DS_Store ->        0
__pycache__ ->        0
*.pyc ->        0
settings.local.json ->        0
*-raw ->        0
*headers-spec* ->        0
*security-re* ->        0
*snapshot* ->        0
ls: docs/engineering: No such file or directory
ls: docs/security: No such file or directory
.gitignore cmp exit=0
check-ignore (all 368 candidate paths, expect exit 1): exit=1
```

- Observed: 67 files in `public/`, equal to the manifest entries for `public/`. Types are html, css, js, svg, one png, one gz (the Tesseract language data), and 3 `.md` (the samples README and the two vendor notices). Every listed exclusion count is 0. The candidate `.gitignore` is byte-identical to the source. None of the 368 candidate paths is ignored by it (exit 1).
- Not re-run this time: I did not re-read `public/vendor/README.md` for internal wording, did not recheck the vendor hash table and did not repeat the negative-control ignore test. Those passed in the earlier file, and the manifest in 4a shows the vendor files are unchanged since the export. I make no new claim about them.
- Not repeated: the earlier `docs/design` reading of "reviewed application assets". The `public/` check here is limited to the earlier FAIL item and the list above.

Result for check 5: **PASS**.

## Test-assertion correction

- Old matching: the `+++` header paths of `sanitization.diff` were used as printed, after stripping `b/` and tabs, and compared with relative paths.
- Problem: the headers hold a literal `<publication-workspace>/` prefix, and two carry a trailing annotation ("(after F3 sync, = source)"). Nothing matched, and the first attempt reported "named: 0". That would have been a false FAIL.
- New matching: strip the `<publication-workspace>/` prefix and any trailing ` (...)`.
- Reason: a test-script defect, not an app defect. The acceptance criterion is unchanged (every difference must be named or be one of the 15 images). I did not loosen a privacy, security or accessibility check. The first attempt is shown above, not erased. This was a correction of the matching inside the same single run, not a rerun of a batch.

## Observed / Interpretation / Unresolved

**Observed:** manifest 368 of 368 OK; 15 unnamed differences, all images with identical pixel data; candidate brief identical to the source now; `public/samples/README.md` contains only user-facing description; 67 files in `public/`; no excluded item present; frozen hashes unchanged.

**Interpretation:** the two earlier FAILs no longer reproduce under the criteria stated in the recheck request.

**Unresolved:**
1. The brief copy will go stale again when the source handoff log grows. It is tracked in the readiness register (line 204), "Release checkpoint".
2. The 15 images are not named in `sanitization.diff`. Whether the record should name them is a documentation decision. I did not change it.
3. Not rechecked: checks 1, 2, 6, 7, 8 and 9 from the earlier file, and anything not listed in this file. Changes since the earlier run to files other than those compared here would not show in this recheck, beyond what the manifest and the cmp pass cover (the manifest and `cmp` cover all 368 candidate files).
4. The INFO items in the earlier file are unchanged by this recheck.

## Limitations

- Read-only text and byte checks only. No browser, server or app test.
- The `cmp`, `grep` and `find` pipelines and the small `python3 -I` image comparison are my own test code and are not independently verified. They are evidence about the candidate, not proof the scripts are right. The first matching attempt in 4b was wrong, as shown.
- The image comparison covers pixel data only, not whether the removed metadata blocks are exactly those in `export-notes.md` section 5.
- One planned run, plus the matching correction in 4b and one extra read-only frozen-hash and brief `cmp` at the end. No batch was rerun after a fix.
- Scratch files (`differ.txt`, `named*.txt`, `unnamed*.txt`, `sc.out`) are in the session scratchpad, outside both repositories.
