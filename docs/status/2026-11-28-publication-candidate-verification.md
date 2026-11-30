Publication copy: private references and local paths removed; original preserved privately.

# Publication candidate: consolidated targeted verification, 2026-11-28

Status: **mixed. 6 PASS, 2 FAIL (checks 4 and 5), 2 INFO** (see the table). Nothing here is marked Verified beyond what each check shows. No frozen hash changed. No real secret or personal datum was found. No non-loopback action was needed.

Authorization: milestone `docs/milestones/2026-11-28-publication-candidate-preparation.md` section 5 (quoted by Orion). One planned run. Read-only. No server, no browser, no app test. The only file written is this one (plus two scratch scripts and their outputs in the session scratchpad, outside both repositories).

This file stays in the source repository for now. It names no username (paths use "~", the local username is shown as `$U`).

## Summary

| # | Check | Result | One line |
|---|---|---|---|
| 1 | Personal information and secrets | **PASS** (with INFO notes) | Username, course code, section: 0 hits in 368 files. No key or token found. 1 known AIza and 4 AKIA false positives are inside vendor WASM-in-JS. 9 files hold path words as pattern names or `/tmp/claude-<id>-cwd` temp names, with no username. |
| 2 | Image metadata | **PASS** | 24 PNG, 1 JPEG, 23 SVG. Only metadata left: 10 `eXIf` chunks (pixel dimensions only, no GPS). No `tEXt`, `iTXt`, `zTXt`, `caBX`, APP1, APP11, COM or `<metadata>`. |
| 3 | Frozen engine | **PASS** | 8 of 8 SHA-256 match the brief in the source and in the candidate, at start and at end. |
| 4 | Functional file integrity | **FAIL** (literal criterion 4b) | Manifest 368 of 368 OK. Runtime assets present and identical. HTML and import references resolve. But 16 files differ from the source and are not named in `sanitization.diff` (retained privately) (15 images, documented elsewhere; 1 milestone brief, stale copy). |
| 5 | Publication and deployment contents | **FAIL** (one item) | All exclusions confirmed; `.gitignore` ignores no required asset. `<publication-workspace>/public/samples/README.md` is an internal development note inside the served folder. |
| 6 | Documentation links and exclusions | **PASS** for exclusions, **INFO** for the rest | 0 broken links caused by exclusions. 16 broken links existed before export (14 inside code fences, 2 real). 106 plain-text mentions of removed review files in 31 files. README links all present. |
| 7 | Academic evidence traceability | **PASS** | All cited evidence files exist. Every file:line reference I checked still points to the cited code. |
| 8 | Header configuration comparison | **INFO** (identity PASS) | `netlify.toml` byte-identical to the source and to the hash recorded on 2026-11-26. Hosted behaviour still unverified (F1, F2). F5 deferred. |
| 9 | Resources-intro / SECURITY.md:55 | **INFO** | The wording matches the recorded status. Not upgraded. |

## Environment

- macOS (Darwin 25.3.0), zsh, `python3 -I` standard library only, `grep` (ugrep build), `shasum`, `diff`, `cmp`, `git check-ignore`.
- Source: `<development-workspace>`, branch `feat/mvp-core`, HEAD `8b951a6` plus uncommitted work (no commit exists for the candidate).
- Candidate: `<publication-workspace>`, 368 files (`find . -type f | wc -l` returned 368). No `.git` directory.
- Private records: a private project folder (`export-manifest.txt` 368 lines, `export-notes.md`, `sanitization.diff`, `readiness-register.md`, `workstream-a-report.md`; all retained privately).
- Scripts I wrote (not stored in either repository, kept in the session scratchpad `<scratchpad>/`): `imgmeta.py`, `pixcmp.py`, `htmlrefs.py`, `imports.py`, `links2.py`. **I cannot verify my own test code.** These are evidence about the candidate, not proof the scripts are right. Their output was cross-checked against independent facts where possible (noted per check).
- Online/offline: no network used. No server started.

---

## 1. Personal information and secrets: PASS (INFO notes)

Commands (run from `<publication-workspace>`; `U` is the local username):

```
for p in "$U" "/Users/" "/private/tmp" "/tmp/claude" "<course-code>" "<course-code-spaced>" "<course-section-id>"; do grep -rIl -F -- "$p" . ; done
grep -rl -a -F -- "$U" . ; grep -rl -a -F "<course-section-id>" .          # binary-aware pass
grep -rIhoE "[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}" . | sort | uniq -c | sort -rn
grep -rlaE 'AIza[0-9A-Za-z_-]{35}|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|BEGIN [A-Z ]*PRIVATE KEY|password=|AKIA[0-9A-Z]{16}|xox[baprs]-' .
```

Output (counts of files with a hit):

```
username:                0   (text pass), 0 (grep -a binary pass)
<course-code> / <course-code-spaced>:      0 / 0
<course-section-id>:     0   (text), 0 (binary)
/Users/                  4 files (see below)
/private/tmp             1 file
/tmp/claude              5 files
```

Classification of the 9 path-word hits (all in `docs/status/`, none contains the username):
- `/Users/`, `/private/tmp`: the hit lines (15 lines in 5 files by `grep -c`) are **pattern names or placeholders** in sanitization reports, for example `/Users/<username>/Documents/guardian-suite`, `(pattern: /Users/ ... (no hits))`.
- `/tmp/claude`: 5 files (`2026-11-22-ocr-lifecycle-reverification.md`, `...-reverification-2.md`, `...-ocr-local-smoke-test.md`, `...-tier1-verification-evidence.md`, `...-tier1-targeted-followup.md`), each one process-list line ending in a bare temp file name such as `/tmp/claude-4383-cwd'`. The five tokens seen: `claude-3e8a-cwd`, `4383`, `5110`, `7fed`, `9659`. No session path, no username.
- Interpretation: not personal data. INFO for Natty: they name an AI tool's temp files only.

Email-like strings (full output; counts are occurrences):

```
   9 211604512+natty328@users.noreply.github.com      (docs/status/2026-11-24-h1-history-sanitization-verification.md only)
   8 user@example.test        6 user@pay.example.test   3 trusted-name@elsewhere.test   3 support@mail.example.test
   2 noreply@anthropic.com                              (same h1 report only)
   2 zlib@gzip.org  2 madler@alumni.caltech.edu  2 jloup@gzip.org  1 info@winimage.com  1 steve@moshier.net
   1 pmqs@cpan.org  1 markn@ieee.org  1 mail-server@rtfm.mit.edu  1 jpeg-info@jpegclub.org  1 amk@amk.ca  1 aj@suse.de
                                                        (all in public/vendor/THIRD-PARTY-NOTICES.md)
   1 dylan@barrell.com                                  (tests/vendor/axe-core/4.14.1/package.json, upstream author)
```

- **Synthetic** (`.test` domains, RFC 2606): `user@example.test`, `user@pay.example.test`, `trusted-name@elsewhere.test`, `support@mail.example.test`.
- **No-reply**: `211604512+natty328@users.noreply.github.com` (GitHub no-reply commit identity; it contains the owner's public GitHub handle and a numeric ID), `noreply@anthropic.com`.
- **Upstream licence/author text** (11 in vendor notices, 1 in the axe-core `package.json`): 12 addresses, as printed by upstream projects.
- **Concern: none** by my classification. For Natty's awareness only: the GitHub no-reply line shows the handle and numeric ID, and export-notes (retained privately) E10 already records it as a known item. I did not decide whether it should stay.

Key and token patterns:

```
AIza[0-9A-Za-z_-]{35}  -> public/vendor/tesseract/core/tesseract-core-lstm.wasm.js  (1 match)
AKIA[0-9A-Z]{16}       -> public/vendor/tesseract/core/tesseract-core-lstm.wasm.js
                          public/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js
                          public/vendor/tesseract/core/tesseract-core-simd-lstm.wasm.js
                          public/vendor/opencv/opencv.js
ghp_ / sk- / BEGIN PRIVATE KEY / password= / xox*-   -> no files
```

AIza reconfirmation (match content not printed; only its shape):

```
offset 3649057 len 39 distinct_chars 9 count_A 30
```

- 30 of the 39 characters are `A`, 9 distinct characters in all, inside a 3.9 MB single-line file of embedded base64 WASM. This matches export-notes section 4. Not a credential.
- The AKIA matches are in the same kind of embedded base64 (vendor executables). I did not print them. I did not show each is inside a base64 run; I rely on export-notes section 3 for that (not independently confirmed here).

Workstream A reconciliation (56 vs 66 files). Source counts, text files, run in `<development-workspace>`:

```
files containing the username:                          63   (16 in docs/status, 47 in *-raw/ folders)
files containing /Users/:                               40
files containing /tmp/claude or /private/tmp:           60
files containing any of the three:                      73
of the candidate's 368 files, source copies with a hit: 15
candidate files with the username:                       0
candidate files matching any of the three words:         9   (the 9 classified above)
```

- Neither 56 (Forge, Workstream A) nor 66 (Quill, 301 occurrences) was reproduced exactly. Current source counts are 63 (username), 73 (any of three). Likely causes: different pattern sets and a tree that changed between counts. I did not find the exact cause.
- Reconciliation that matters: the **candidate has 0 username hits**, and the 58 source files with a hit that are not in the candidate are in the excluded `*-raw/` folders or other excluded files; 15 candidate files had hits in the source and were sanitized.
- The 58 and 15 split is arithmetic from the counts above (73 total, 15 in the candidate set); I did not list the 58 individually.

Limitations: `grep -I` skips binary files; the `-a` pass covered them for the username and section. Image text or pixels were not read (no OCR). A name that is not the username (for example the owner's name or the professor's name) was not searched, as requested. README states "Professor: Dr. Ernesto Lee" (owner attribution, published by decision; INFO).

## 2. Image metadata: PASS

Method: `python3 -I imgmeta.py .` (walks PNG chunks, JPEG segments before SOS, SVG text), plus `grep -rlaiE "GPSLatitude|GPSLongitude|GPSInfo|exif:GPS|GPS Latitude"`, plus `grep -laE "c2pa|jumb|trainedAlgorithmicMedia|digitalSourceType|OpenAI|Google AI|SynthID"` on every PNG, JPEG, SVG.

```
COUNTS {'png': 24, 'jpg': 1, 'svg': 23, 'gif': 0, 'webp': 0, 'ico': 0}
image-ish files by extension: 1 jpeg, 24 png, 23 svg (also searched gif, webp, ico, heic, tif*: none)
PNG ancillary chunks seen (other than IHDR/PLTE/IDAT/IEND):
   14 files: none
    8 files: ['eXIf', 'sRGB']
    2 files: ['eXIf']
PNG with any of tEXt/iTXt/zTXt/eXIf/caBX: 10 (all eXIf, 56 bytes each); the other 14 have meta=[]
JPEG docs/design/branding/guardian-suite-logo-original.jpeg: segments [0xe0 (16 bytes), DQT, SOF0, DHT x4]  -> only JFIF APP0; no APP1, APP11, COM
SVG: 23 files, each: <metadata>: 0, rdf: 0, c2pa/exif/gps: False
GPS strings anywhere (binary-aware):   (none)
C2PA / AI-provenance strings in images: (none)
```

The 10 `eXIf` PNGs, decoded by `python3 -I` (TIFF header, IFD0, Exif sub-IFD), compared with the PNG header (IHDR):

```
public/samples/demo-message.png      IHDR (390, 844)   IFD0 tags ['0x8769']  ExifIFD [0xa002=390, 0xa003=844]   len 56
tests/fixtures/qr_benign.png         IHDR (312, 312)   ... [0xa002=312, 0xa003=312]
tests/fixtures/qr_hostile.png        IHDR (280, 280)   ... [0xa002=280, 0xa003=280]
tests/fixtures/ocr/blank.png         IHDR (800, 400)   ... [0xa002=800, 0xa003=400]
tests/fixtures/ocr/lowcontrast.png   IHDR (1080, 420)  ... [0xa002=1080, 0xa003=420]
tests/fixtures/ocr/noisy.png         IHDR (1080, 420)  ... [0xa002=1080, 0xa003=420]
tests/fixtures/ocr/paragraph.png     IHDR (1080, 620)  ... [0xa002=1080, 0xa003=620]
tests/fixtures/ocr/qr_text.png       IHDR (1080, 760)  ... [0xa002=1080, 0xa003=760]
tests/fixtures/ocr/sms_main.png      IHDR (1080, 420)  ... [0xa002=1080, 0xa003=420]
tests/fixtures/ocr/tiny.png          IHDR (1080, 200)  ... [0xa002=1080, 0xa003=200]
```

- Observed: each `eXIf` holds one IFD0 entry (Exif IFD pointer, tag 0x8769) and one Exif IFD with PixelXDimension (0xA002) and PixelYDimension (0xA003) equal to the image's own width and height. No GPS pointer (0x8825) in any. No date, device, author or software tag.
- Interpretation: matches Orion's published-by-decision exception (export-notes section 9, O2). The `sRGB` chunk is a colour tag, not personal metadata.
- Limitations: PNG `sRGB` and the JPEG `JFIF` header are not examined further. Embedded PNG text inside compressed IDAT data is not inspected. The SVG check is textual (case-insensitive strings), not an XML parse.

## 3. Frozen engine: PASS

Command: `shasum -a 256 <file>` for the 8 files in `<development-workspace>` (S) and `<publication-workspace>` (C), at the start of this run and again at the end, against the brief table.

```
public/js/analysis/assess.js     2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5  S = C = brief
public/js/analysis/index.js      3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35  S = C = brief
public/js/analysis/rules.js      836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545  S = C = brief
public/js/analysis/signs.js      b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6  S = C = brief
public/js/analysis/text.js       9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716  S = C = brief
public/js/analysis/url.js        92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b  S = C = brief
public/js/contracts/analysis.js  5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690  S = C = brief
tests/analysis/fixtures.json     76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372  S = C = brief
```

The start and end runs printed identical values (the end run is the block labelled `END S/END C` in my session; same 8 lines for S and C). The comparison against the brief was done by eye line by line; the same strings appear in the brief table (`sed` of that table was printed in the first run).

## 4. Functional file integrity: FAIL (criterion 4b, literal)

### 4a. Manifest: PASS

```
cd <publication-workspace>
shasum -a 256 -c <a private project folder>/export-manifest.txt
exit=0    OK lines: 368    non-OK lines: 0
candidate file set == manifest paths (368)     (diff of sorted path lists: empty)
```

### 4b. Every file not listed in sanitization.diff is byte-identical to its source: FAIL

Method: `cmp` of each of the 368 candidate files against the same path in the source; the set of unique files named in `sanitization.diff` (`+++` headers) compared with the differing set.

```
identical to source: 324; differ: 44; candidate file absent in source: 0
unique files named in sanitization.diff: 54 (24 of them are the removed security reviews, no longer in the candidate;
   README.md and SECURITY.md are named but are now identical to the source because they were synced)
differing files NOT named in sanitization.diff: 16
```

The 16:
- **15 images** (the 14 design reference PNGs listed below plus the logo JPEG). Their differences are documented in `export-notes.md` section 5 (C2PA `caBX`, XMP `iTXt` and JPEG APP11 removed). My check: `pixcmp.py` compared the concatenated compressed PNG image data (IDAT) and the JPEG bytes from SOS to the end:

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

  (15 lines printed; 14 PNG plus 1 JPEG. The "15" matches the export notes.) These files are binary, so `sanitization.diff` (a text diff) does not list them. Literal criterion not met; difference is documented and pixel data is unchanged.
- **1 milestone brief**: `docs/milestones/2026-11-28-publication-candidate-preparation.md`. `diff` source vs candidate:

```
186,190d185
(handoff-log lines summarizing an internal security review and owner decisions; detail retained privately)
```

  The candidate copy lacks 5 handoff-log lines appended in the source after export. Candidate = source minus those 5 lines (no `>` lines, so nothing else differs). Not in `sanitization.diff`, not documented in export-notes. The published brief is therefore a stale copy. For Orion to decide (re-sync, or leave); I did not change anything. Note the dropped lines mention a security-review filename and its outcome, so the stale copy is, if anything, the safer one for publication; I express no view on which is intended.

### 4c. Required runtime assets: PASS

First 16 hex characters of SHA-256, candidate then source (the full hash is in the README table and matched, see below):

```
aa45497b5b5b6d5a aa45497b5b5b6d5a public/vendor/README.md
54a21797e07a57fc 54a21797e07a57fc public/vendor/THIRD-PARTY-NOTICES.md
efa9e76529df8bf2 efa9e76529df8bf2 public/vendor/opencv/opencv.js
eef5f8b2f8e20e15 eef5f8b2f8e20e15 public/vendor/tesseract/core/tesseract-core-lstm.wasm.js
861a536cf9ef8e63 861a536cf9ef8e63 public/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js
c58b46a4c796c0b8 c58b46a4c796c0b8 public/vendor/tesseract/core/tesseract-core-simd-lstm.wasm.js
297449154c1f7e6f 297449154c1f7e6f public/vendor/tesseract/lang/eng.traineddata.gz
000c27d9cd0def65 000c27d9cd0def65 public/vendor/tesseract/tesseract.min.js
12cf9f88b1549e85 12cf9f88b1549e85 public/workers/opencv/opencv-worker.js
576b7df7e3393e13 576b7df7e3393e13 public/workers/tesseract/worker.min.js
```

- `public/` file lists: source 68 files, candidate 67; the difference is `public/.DS_Store` (excluded by design).
- The 7 hashes in `public/vendor/README.md`'s file table were checked against the files: `MATCH` for all 7 (opencv.js, tesseract.min.js, worker.min.js, three cores, eng.traineddata.gz).

### 4d. Static reference check: PASS

`htmlrefs.py` parsed every `public/*.html` for `src`, `href`, `poster`:

```
local refs checked 90 unresolved 3 external 2
UNRESOLVED 404.html a href /      (x3)
EXTERNAL resources.html a href https://www.w3.org/TR/WCAG22/
EXTERNAL resources.html a href https://cvfinal-doc-scanner.netlify.app/guide/
```

- The 3 "unresolved" are `href="/"` (the site root) in `404.html`; my script checks files, and a root URL has no file. `public/index.html` exists, and the source gives the identical result. All other script, stylesheet, icon and image references resolve. Not a defect.
- The 2 external links are the curated clickable links on the Resources page (plain `<a>` navigation by the user, not loaded on page load). INFO: one points to another Netlify site, `cvfinal-doc-scanner.netlify.app`; whether the owner wants that link published is not mine to judge.
- `imports.py` (static `import`/`importScripts` specifiers in `public/js` and `public/workers`, excluding `vendor/`): `static import/importScripts specifiers checked 75 unresolved 0`.
- Runtime paths in `ocr.js` (`/vendor/tesseract/tesseract.min.js`, `/workers/tesseract/worker.min.js`, `/vendor/tesseract/core`, `/vendor/tesseract/lang`) and `index.js:257` (`/workers/opencv/opencv-worker.js`) all point to files that exist. The directory paths hold the expected files.
- Limitation: static check only. Nothing was loaded in a browser.

## 5. Publication and deployment contents: FAIL (one item)

```
find . -name '.git' / '.DS_Store' / '__pycache__' / '*.pyc' / 'settings.local.json' / '*-raw' / '*headers-spec*' / '*security-re*' / '*snapshot*'
   -> 0 for each (nine separate finds)
find . -iname '*security*review*' -o -iname '*security-re-*'  -> 0
docs/engineering exists? no     docs/security exists? no
top level: .claude .gitignore CLAUDE.md README.md SECURITY.md THIRD-PARTY-NOTICES.md docs knowledge netlify.toml public scripts tests
```

PASS for every listed exclusion. (`CLAUDE.md`, `.claude/` and `knowledge/` are published; not in my list to judge.)

`public/` has 67 files: 7 HTML pages, `css/` (2), `assets/` (10 SVG), `js/` (application code), `workers/` (2), `vendor/` (runtime libraries and 2 notices), `samples/` (demo image and a README). 

- **FAIL item:** `public/samples/README.md` is not an application asset, user-facing page, runtime dependency or notice. It is an internal development note. Its first lines:

```
# Practice sample: demo-message.png
Owner: Vera. Created 2026-11-24 under the approved milestone and Natty's approval (X5) for one synthetic demonstration image.
**Status: Implemented. Not tested in the app and not verified.** ...
```

  It also gives agent roles, expected app behaviour ("expected, not verified"), generation commands and a link `../../tests/gen_demo_sample.swift` that would not resolve once deployed. `netlify.toml` has a header rule for `/samples/*`, so it would be served at `/samples/README.md`. It is identical in the source (not changed by export). Location: `<publication-workspace>/public/samples/README.md`. Owner decision for Orion/Natty; I did not change it. Source for the rule: brief section 4, "The deployment directory must contain only reviewed application assets, user-facing resources, required runtime dependencies and applicable notices. Exclude internal development notes".
- `public/vendor/README.md`: keyword search for `atlas|forge|orion|quill|milestone|TODO|internal|natty|owner|open question|unresolved|draft` returned nothing. It is a provenance table (versions, official sources, sizes, hashes). Its last paragraph points to open licence questions in the notices file. **PASS.** Its hash table matches the files (4c).
- `.gitignore` in the candidate is byte-identical to the source (`cmp`). Method: `git --git-dir=<source>/.git --work-tree=<candidate> check-ignore --no-index <all 368 candidate paths>` (read-only; it reads the candidate's `.gitignore` and writes nothing):

```
(no output)  exit=1      # exit 1 = no candidate file is ignored
git check-ignore --no-index public/workers/opencv/opencv-worker.js public/workers/tesseract/worker.min.js public/vendor/tesseract/lang/eng.traineddata.gz -> exit=1
negative control (must be ignored):
.gitignore:41:public/vendor/opencv/*         public/vendor/opencv/extra.bin
.gitignore:34:public/vendor/_unapproved/     public/vendor/_unapproved/x.js
.gitignore:15:__pycache__/                   tests/__pycache__/a.pyc
exit=0
```

  Result: the 3 negative-control paths are ignored, and none of the 368 candidate paths is. **PASS.** Manual read of `.gitignore` lines 36-52 agrees: the `*` rules in `opencv/`, `tesseract/`, `core/` and `lang/` are followed by exceptions for the exact required files.

## 6. Documentation links and exclusions: PASS (exclusions), INFO (rest)

Method: `links2.py` over all 205 `.md` files. It extracts inline links and images `[text](target)` and reference definitions, skips URL schemes and pure `#anchors`, and tests that the relative target exists. Two modes: `raw` (all text) and `strip` (fenced code blocks removed).

```
raw   relative links 745  external 5  broken 16
   13 docs/status/2026-11-24-knowledge-migration-verification.md
    2 docs/architecture/analysis-engine.md                       (target "url")
    1 knowledge/forge/examples/01-netlog-tier-classifier/README.md   (target "443")
strip relative links 731  external 4  broken 2
    2 docs/architecture/analysis-engine.md
```

- **Broken before export: 16** (matches Atlas's 16). I confirmed each of the 16 targets also does not exist from the same location in the source (`also_broken_in_source` for all 16). 13 of the 14 that disappear in `strip` mode sit inside fenced code (13 in the migration report, 1 in the netlog README), so they are text, not working links. The 2 real broken links are in `docs/architecture/analysis-engine.md` (target `url`).
- **Broken caused by exclusions: 0.** Search for any link target containing `security-re`, `-raw/`, `headers-spec`, `private-snapshot` or `engineering/`: no match. The 8 links to excluded targets were rewritten to "(not published)" / "(raw evidence retained privately)" (6 occurrences of `(not published)`), and 46 occurrences of "retained privately" appear in 15 files.
- **Plain-text references to removed review files** (informational): `grep -rIEo "security-re(view|-review)" .` counts 106 occurrences in 31 files. cipher-review counted 100 in 31 files. File count agrees; the occurrence count differs by 6 (pattern or rule differences; not investigated). Not links. Not assessed for content.
- **README links** (`README.md`): `THIRD-PARTY-NOTICES.md` (2 links, one as `./THIRD-PARTY-NOTICES.md`), `SECURITY.md` (1), `docs/assignment/README.md` (1), and 8 distinct `docs/status/` evidence files, all existing:

```
exists docs/status/2026-11-24-analysis-engine-fixtures-5.md     exists docs/status/2026-11-26-c2-final-rerun.md
exists docs/status/2026-11-24-storage-v2-runtime-verification.md  exists docs/status/2026-11-26-engineering-checkpoint.md
exists docs/status/2026-11-25-combined-verification-2.md        exists docs/status/2026-11-26-targeted-verification.md
exists docs/status/2026-11-25-combined-verification.md          exists docs/status/2026-11-28-legacy-reconciliation-and-academic-trace.md
```

- Limitations: Markdown parsing is by regex. Anchor fragments (`#section`) were not checked. Reference-style links were handled only in definition form. HTML `href` inside `.md` was not checked.

## 7. Academic evidence traceability: PASS

- Evidence files cited: the regex extractor found 12 distinct repository paths in `docs/assignment/README.md` and 15 in `docs/status/2026-11-28-legacy-reconciliation-and-academic-trace.md`. 12 of 12 exist; 14 of 15 exist, and the remaining one (`2026-11-28-publication-candidate-preparation.md`) is a milestone file that exists under `docs/milestones/` (my extractor looked only under `docs/status/` for bare names). Section 6 also confirmed that the README's evidence links exist.
- file:line references. Candidate files are byte-identical to the source (324 identical, none of these in the differing set). Lines checked in `<publication-workspace>/public/`:

```
js/extraction/index.js:257     const worker = new Worker(new URL('/workers/opencv/opencv-worker.js', import.meta.url));
js/extraction/index.js:671     s.worker.postMessage({ type: 'process', ... rgba: buffer, plan }, [buffer]);
js/extraction/index.js:697     terminateSession(s);
js/extraction/index.js:279-281 function terminateSession(s) { ... }
js/extraction/index.js:812-818 export function disposeExtraction() { ... if (session) terminateSession(session); ... }
js/extraction/index.js:68/70/73  MAX_PROGRESS_MESSAGES: 50 / INIT_TIMEOUT_MS: 30_000 / CANCEL_GRACE_MS: 1_500
js/extraction/ocr.js:252       const cap = captureRawWorker(() => T.createWorker(K.LANGUAGE, 1, {
js/extraction/ocr.js:257       cacheMethod: 'none',
js/extraction/ocr.js:301-305   } finally { clearTimeout(timer); ... stop(); // always terminate
js/extraction/ocr.js:180-183   (killWorker, terminate-once logic)
workers/opencv/opencv-worker.js:87-90   function makeTracker() { var items = []; ...
workers/opencv/opencv-worker.js:177     importScripts(OPENCV_SCRIPT_PATH);
workers/opencv/opencv-worker.js:435     var t = makeTracker();
workers/opencv/opencv-worker.js:554-556 } finally { t.deleteAll(); // every Mat, detector and CLAHE object, on every path }
```

- Observed: worker creation (`index.js:257`), OpenCV worker termination (`:697`, `:279-288`, `:812-818`), OCR worker `finally` termination (`ocr.js:301-305`) and the `.delete()` path (`opencv-worker.js:554-556` via `makeTracker`, `:87-108`) are at the cited lines. I did not print every cited line (for example `index.js:321-323`, `:686-693` beyond three lines, `:512-513`, `render.js:38`, `preview.js:15`, `db.js:34-52`, `storage/index.js:50`, `ocr.js:130`, `ui/copy.js:137-144`); those were not checked.
- Not covered: this shows the code sits at the cited lines, not that `.delete()` runs on every production path (the trace itself records gap G2: `.delete()` not observed at runtime on the production worker; G1 responsiveness not measured; G3 hostile-reply check not rerun on the current build). I did not re-test those gaps.

## 8. Effective header configuration comparison: INFO (identity PASS)

```
cmp <development-workspace>/netlify.toml <publication-workspace>/netlify.toml  -> byte-identical
2821c17ed8e886056ee5705fcd0ed5e659dbc9eb8722361749a88f41a6dc1d4a  (source)
2821c17ed8e886056ee5705fcd0ed5e659dbc9eb8722361749a88f41a6dc1d4a  (candidate)
grep -c '^\[\[headers\]\]' netlify.toml  -> 25
no `for = "/*"` rule; no _headers file (ls: No such file)
```

Recorded expectation (`docs/status/2026-11-26-targeted-verification.md`, section 7, copied from its output):

```
netlify.toml sha256 2821c17ed8e886056ee5705fcd0ed5e659dbc9eb8722361749a88f41a6dc1d4a
[[headers]] blocks: 25  (spec: 25)
spec paste block == netlify.toml (every rule, every header value, exact strings): True
URLs checked: 76 ... known gaps: ['/.DS_Store', '/404', '/index']
OVERALL: REVIEW  (local, documented-glob assumption; says nothing about Netlify's real behaviour)
```

- Observed: the candidate file has the same hash and the same block count (25) as the recorded run. I did not rerun `header_coverage_check.py` (it is not in scope: no app tests).
- My own rough rule-to-file match of the 67 `public/` files against the 25 `for =` patterns found 0 files with no rule. (It printed 5 `.html` files "matching two rules" because my matcher treats `/about` and `/about.html` as the same file; they are two request paths, not an overlap. I do not count it.)
- **Still unverified, needs hosted verification:** F1 wildcard depth (does `/js/*` etc. cover nested paths on Netlify), F2 real 404 headers, and every hosted-preview check. The recorded verdict is REVIEW, not PASS.
- **F5 (deferred):** `netlify.toml:8` still reads `# Header rules: docs/security/headers-spec.md (retained privately) (Cipher, 2026-11-25) ...`; that file is not in the candidate (`docs/security` does not exist there). Dangling plain-text reference, as expected.
- The file's own header says "LOCAL TESTING ONLY - NOT APPROVED FOR DEPLOYMENT" (lines 3-6), and ADR-0002 remains Proposed.

## 9. Resources-intro (SECURITY.md:55 wording): INFO

SECURITY.md line 55 (candidate): "The related D4 wording is **conditionally approved** and still depends on the checks recorded in the [D4 decision](docs/privacy/d4-owner-decision-2026-11-25.md); this policy does not treat it as finished."

Recorded status (existing evidence only):
- `docs/privacy/d4-owner-decision-2026-11-25.md`: "Res-intro: Conditionally approved", with a verification condition (OCR addresses non-clickable, QR addresses non-clickable, curated links keep new-tab behaviour, no extracted address becomes actionable).
- `docs/status/2026-11-25-combined-verification-2.md` row Res-intro: **PASS** for four fixtures (addresses rendered as `<p class="evidence-block">`, not in `<a>`, no `role=link`, no `onclick`; the 2 Resources links have `target=_blank rel="noopener noreferrer"`; "attributes checked, links not clicked, no external navigation"). The row ends "Re-run whenever link rendering changes."
- `docs/status/2026-11-26-engineering-checkpoint.md` section 4: "Wording markers stay `conditional-d4` until Natty releases them."
- I found no recorded release of the Res-intro condition by Natty.

Interpretation: the SECURITY.md wording matches the recorded status. The runtime checks in the condition were run once and passed (2026-11-25), but the owner has not released the marker, so "conditionally approved" is still the correct label. I did not re-run the check and I do not know whether link rendering changed after 2026-11-25. Nothing is upgraded to Verified.

---

## Observed / Interpretation / Unresolved (overall)

**Observed:** checks 1, 2, 3, 6 (exclusions), 7 produced the results above. Check 4 failed its literal criterion (4b) on 16 files. Check 5 failed on one file. Checks 8 and 9 are informational.

**Interpretation:** none of the failures looks like a leak of personal data or a damaged runtime file. 4b is an incompleteness in `sanitization.diff` (binary images) plus a stale brief copy. 5 is a content-class decision about one served README.

**Unresolved (for Orion and Natty, not fixed by me):**
1. 4b: re-sync or accept the stale `docs/milestones/2026-11-28-publication-candidate-preparation.md` in the candidate; consider noting the 15 images in the diff records (documentation question).
2. 5: decide whether `public/samples/README.md` stays in `public/` (it is served under `/samples/`).
3. INFO: `cvfinal-doc-scanner.netlify.app` link on the Resources page; the GitHub no-reply line in `2026-11-24-h1-history-sanitization-verification.md`.
4. INFO: 56 vs 66 not reproduced exactly (63 username files, 73 any-pattern files today).
5. 100 vs 106 plain-text references to removed reviews.
6. Hosted verification for F1, F2; F5 deferred.

## Limitations (overall)

- Read-only text and byte checks only. No server, no browser, no app test, no rerun of existing harnesses.
- My scripts (`imgmeta.py`, `pixcmp.py`, `htmlrefs.py`, `imports.py`, `links2.py`) are not stored in the repository and are not independently verified. Their results were cross-checked as noted: link count 16 matches Atlas; image data identity agrees with export-notes; image counts (24, 1, 23) and the 10 eXIf files agree with export-notes.
- Not covered: fonts, PDFs and other binaries for personal data; whether the candidate is reproducible from the source (only copy identity was checked); the 25 removed security-review files (I confirmed none exists, not that exactly 25 were removed); `.claude/` agent files for personal content beyond the username/path greps; any claim in README prose.
- One planned run; no reruns.

## Sign-off on the frozen files

Start of run and end of run: 8 of 8 identical to the brief, in both trees. No frozen file was opened for editing.
