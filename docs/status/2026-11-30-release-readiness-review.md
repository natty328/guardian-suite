Publication copy: private references and local paths removed; original preserved privately.

# Release-readiness review of the publication working tree, 2026-11-30

Status: **FAIL overall (3 FAIL checks, 5 PASS checks, 1 INFO item, as emitted; see Summary).** Nothing here is marked Verified. This is Forge's consolidated review authorized by Natty on 2026-11-30 (scope: Resources-page change, screenshot assets, disclosure corrections, existing documentation corrections; no commit, push, deploy, visibility change or publishing authorized, and none was done).

Publishable-safe: no local username, course identifiers, private folder names or real paths are written here. Patterns are described abstractly; hits are given as counts and file names. Paths use `~`. The scan words "design" and "signs" occur in this file as ordinary words.

Forge cannot verify its own test code. The scripts below are Forge's own (kept in the session scratchpad, not in the repository). Their only self-test was a planted-token run (see check 1). The results are evidence about the target tree, not proof that the scripts are correct.

## What was tested

- Target: working tree of the publication folder `<publication-workspace>` (PUB), excluding `.git`, compared with HEAD `60eedd832308ad89099990e5b1baf74b9433595b` (short 60eedd8). 401 working-tree files; 368 tracked at HEAD; 11 modified, 33 untracked, 0 deleted.
- Read-only commands only on PUB. No edits, fixes, commits or network calls other than six WebFetch destination checks. One planned run.
- Only write besides this file: the private export manifest was rebuilt (check 4), as instructed.

## Environment

macOS 26.3 (Darwin 25.3.0, arm64); Python 3.14.6 (`python3 -I`, standard library only); Apple Git 2.39.5; `shasum`, `grep -a`, `sips`, `mdls`, `xattr`. No browser was started: nothing in this review is a browser test. Online only for WebFetch.

## Summary

| # | Check | Result | One-line reason |
|---|---|---|---|
| 1 | Disclosure scan, all 401 files (text and binary) | **FAIL** | 2 findings: private backup-folder names in 2 files; residual course-page screenshot description in 2 files. No username, no real path, no course code/section, no secret, no class C Markdown link. |
| 2 | Image metadata | PASS | 10 eXIf PNGs (dimensions only), one Display P3 profile per screenshot, no GPS/XMP/C2PA/author fields. |
| 3 | Frozen engine, 8 files, PUB and HEAD | PASS | 8 of 8 equal to the brief, to HEAD, and to each other. |
| 4 | Change inventory | PASS | Only `public/resources.html` changed under `public/`; `netlify.toml` comment-only; vendor assets and workers byte-identical; manifest rebuilt, `shasum -c` 401 OK. |
| 5 | Resources page (static; not browser-tested) | PASS | Three paragraphs verbatim, lead unchanged, 8 of 8 external links correct, no inline script/style. WebFetch was summary-level; one title unconfirmed (INFO). |
| 6 | Documentation | PASS | 0 broken relative links or images (2 false positives in quoted evidence); README sentences present; ADR-0002 and P1b/P12 as required. INFO items below. |
| 7 | Licensing consistency | **FAIL** | axe-core (tests/vendor) is not covered by either notices file. Other items PASS. |
| 8 | Screenshots and banners | **FAIL** | Banner criteria 1-6, 28, 31 PASS; criterion 29 (README markup) FAIL; criterion 30 pending owner check; screenshot checks PASS with INFO items. |
| 9 | Remaining release gates | INFO | 11 gates listed in order. |

Material blockers before public visibility (decisions for Natty, not for Forge): (a) check 1 finding A, (b) check 1 finding B, (c) check 7 axe-core notice. Check 8 criterion 29 is a design-acceptance gap, not a disclosure.

## 1. Disclosure scan

Method: Python (`-I`) reads every file as bytes (text, PNG, JPEG, SVG, WASM-in-JS, `.claude/`, `knowledge/`, `docs/status/`). 401 files. Username obtained at run time with `id -un` (never written). Patterns, all case-insensitive unless noted:

- local username: full string, and every substring of 5 or more characters (91 distinct substrings; longest-match alternation);
- `/Users/<name>` (excluding the `<...>` placeholder form), `/private/tmp`, `/tmp/claude`, `/var/folders`, `/home/<name>`, the OS-uid temp name, the home-directory string, the machine's three host/computer name variants, scratchpad;
- private-folder names (4 names) and the private-folder parent name;
- course code and section identifier in all variants (with and without spaces, hyphens, term prefix, trailing letter; bare 5-digit and 4-digit forms with digit boundaries);
- email addresses, US phone patterns, secret patterns (AIza, AKIA, ghp_, github_pat_, sk-, xox, PRIVATE KEY, password/secret/token/api-key assignments);
- Canvas-screenshot descriptions (course-page path, term, capture date, abbreviation "CV");
- class C names (security-review, security-re-review, headers-spec, readiness-register, workstream-a, export-notes, sanitization.diff, first-commit-log, snapshot report, committed-tree, -raw/, docs/engineering excluding engineering-philosophy; all retained privately) as Markdown link targets and as plain mentions.

Scanner self-test: a scratch folder with planted tokens (username, a username substring inside binary bytes, `/Users/x`, `/var/folders`, a private-folder name, a class C Markdown link, a course code and section number, an email, an AIza-shaped string) was scanned with the same script. It reported all of them (10 categories, 1 or 2 files each). Not a proof of completeness.

Counts (category: files / hits; zero-hit categories omitted):

```
username, full string, case-insensitive:         0 files / 0 hits
username, substrings >= 5 chars:                 221 files / 3570 hits   (see judgement)
course code / section identifier (all variants): 0 files / 0 hits
/Users/<real name>:                              0 files / 0 hits
/private/tmp:                                    2 files / 2 hits  (pattern names, quoted)
/tmp/claude:                                     6 files / 6 hits  (temp file names inside quoted process lists)
/var/folders:                                    0 files / 0 hits
/home/<name>:                                    4 files / 4 hits  (vendor WASM glue, /home/web_user)
OS-uid temp name:                                1 file  / 2 hits  (pattern name, quoted)
home-directory string, host/computer names:      0 files / 0 hits
private-folder names:                            2 files / 4 hits  (FINDING A)
email addresses:                                 13 files / 71 hits, 18 distinct
phone patterns:                                  0 files / 0 hits
AIza:                                            1 file  / 1 hit   (vendor WASM base64 fragment)
AKIA:                                            4 files / 4 hits  (vendor WASM base64 fragments)
ghp_, github_pat_, sk-, xox:                     0 files / 0 hits
PRIVATE KEY:                                     3 files / 3 hits  (pattern names in sanitization reports)
password/secret/token assignment shape:          10 files / 10 hits (synthetic fixtures)
Canvas-screenshot description (path/term/date):  see FINDING B
class C Markdown links:                          0 files / 0 hits
class C plain-text mentions:                     43 files / 43 hits (see judgement)
```

Judgements:

- Username substrings: matches have length 5 (2773 hits), 6 (789) and 7 (8). Every containing word was read: all are ordinary English words (including their inflections) or code identifiers built from them, plus 3 short fragments inside base64 text in vendor/binary-like data. No hit is the username, a name or a path. INFO, not a finding. The 7-character matches are in 7 files and are ordinary plural nouns.
- `/private/tmp`, `/tmp/claude`, uid temp name: all are literal pattern names or bare temp-file names in quoted older evidence (`docs/status/2026-11-22-*` five files, `2026-11-24-h1-history-sanitization-verification.md`, `2026-11-28-publication-candidate-verification.md`); none contains the username. Already classified the same way in the 2026-11-28 verification. INFO.
- `/home/<name>`: the Emscripten virtual file system string `web_user` in 4 vendor files. Not a local path. INFO.
- Emails: 18 distinct. 12 are upstream author contact addresses inside vendored licence texts (`public/vendor/THIRD-PARTY-NOTICES.md`, `tests/vendor/axe-core/4.14.1/package.json`); 4 are synthetic `.test` addresses; 1 is the Co-Authored-By no-reply address; 1 is the owner's GitHub no-reply commit address (2 evidence files). The owner's address is the public commit identity; INFO. No personal mailbox.
- AIza / AKIA: base64 text inside the vendored WASM-in-JS files (`opencv.js`, `tesseract-core-*.wasm.js`); known false positives per the brief. INFO.
- Secret-shaped assignments: `TESTTESTTEST`, `EXAMPLECANARY`, `Passw0rd-Example-77`, `EXTRA-NESTED` style strings in test fixtures and their evidence. Synthetic. INFO.
- Class C plain-text mentions: 43 files name class C documents in code style or prose. No Markdown link targets one. The top-level documents (README, SECURITY, CHANGELOG, CONTRIBUTING, docs/README, limitations, verification, assignment README) contain none. ADR-0002 states "Files named in code style and not present in this repository are retained privately." Many older evidence files name them without that marker. INFO: unmarked plain mentions, dangling by design, not links.

**FINDING A (FAIL, low sensitivity).** Two evidence files name the owner's private backup folders (two distinct folder names plus the private parent folder name, behind a `USER_HOME` placeholder): `docs/status/2026-11-24-evidence-sanitization-log.md` (2 hits) and `docs/status/2026-11-24-h1-history-sanitization-verification.md` (2 hits, 3 lines). Both files are unchanged from HEAD, so the names are already in the private repository's commit. Not on the 2026-11-28 verification's pattern list, so this is new, not a reopened item. The folders' existence and names are disclosed, not their contents or the username. Needs Natty's decision (sanitize the publication copies, or accept). Forge changed nothing.

**FINDING B (FAIL, low sensitivity).** The course-page screenshot description was only partly neutralized. The course code and section number are gone (0 hits), but `docs/assignment/requirements-checklist.md` and `knowledge/quill/sources.md` still describe the owner's screenshot: a redacted-section navigation path ending in the assignment name, the term, the capture date, and prose such as statements about what "the Canvas page" does or does not mention. The register's own remedy for this item was a neutral phrase only ("owner-supplied course page, not in repo"). `docs/milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md` already uses the neutral phrase (OK). `docs/assignment/departures.md` and 4 evidence/knowledge files name the assignment PDF's title; INFO. Both FINDING B files are unchanged from HEAD. Needs Natty's decision.

## 2. Image metadata

Method: Python parses every PNG chunk (including decompressing iCCP, zTXt and iTXt) and every JPEG segment; SVG element and attribute lists are extracted; `xattr`, `mdls` and `sips` were run on the new screenshots. 65 images by the script: 34 PNG (10 new screenshots, 14 design references, 9 test fixtures, 1 sample), 1 JPEG, 30 SVG (including 7 new banner/badge SVGs).

Results:

```
10 PNG with an eXIf chunk (56 bytes, one tag: ExifIFD pointer; sub-IFD tags 0xA002 and 0xA003 = pixel X/Y dimensions):
  tests/fixtures/qr_benign.png, qr_hostile.png, tests/fixtures/ocr/{blank,lowcontrast,noisy,paragraph,qr_text,sms_main,tiny}.png,
  public/samples/demo-message.png            -> expected 10, found 10, nothing else in the chunk
10 new screenshots (docs/assets/readme/screenshots/*.png): chunks IHDR, iCCP, IDAT, IEND only.
  iCCP: name "kCGColorSpaceDisplayP3", all 10 share one identical 536-byte decompressed profile (sha256 0ff6958f9868...);
  username substrings in the profile: 0. No eXIf, tEXt, iTXt, zTXt, pHYs, tIME.
sips -g profile (home-light.png): Display P3; mdls kMDItemWhereFroms/Authors/Creator/Latitude: (null) on all 10.
Other PNG (design references, 14 files): IHDR, IDAT, IEND only (some with sRGB). No metadata chunks.
JPEG docs/design/branding/guardian-suite-logo-original.jpeg: JFIF, DQT, SOF0, DHT x4, SOS. No EXIF, XMP, ICC or comment segment.
Strings in all images and decoded chunks: XMP 0, C2PA/JUMBF 0, Author/Artist 0, username 0.
GPS: the 3-byte string "GPS" occurs once in each of 2 design-reference PNGs (my-assessments.png, suite-module-hierarchy.png).
  Both files contain only IHDR, IDAT, IEND, so the bytes are inside compressed pixel data (coincidence), not a metadata field.
SVG (30): elements only svg, title, rect, circle, path, g, text, tspan (and script in tests/h_probes/svg-with-script.svg, an intentional hostile test probe, not under public/).
  No metadata, RDF, sodipodi/inkscape, comments, xml prolog, image, foreignObject, style or href. The only "http" string is the xmlns (18 files).
xattr: every image has exactly one attribute, com.apple.provenance (local macOS provenance flag, not file content, not carried by git).
  No kMDItemWhereFroms or other download-origin attribute.
```

Observed: matches the expected set. Interpretation: no location, XMP, C2PA or author data in any image. Unresolved: the `com.apple.provenance` attribute is local-only; it stays on the owner's disk.

## 3. Frozen engine

```
$ for f in <8 files>; do shasum -a 256 $f (working tree); git show HEAD:$f | shasum -a 256; compare with brief table; done
public/js/analysis/assess.js    2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5  W=H=Brief MATCH
public/js/analysis/index.js     3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35  W=H=Brief MATCH
public/js/analysis/rules.js     836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545  W=H=Brief MATCH
public/js/analysis/signs.js     b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6  W=H=Brief MATCH
public/js/analysis/text.js      9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716  W=H=Brief MATCH
public/js/analysis/url.js       92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b  W=H=Brief MATCH
public/js/contracts/analysis.js 5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690  W=H=Brief MATCH
tests/analysis/fixtures.json    76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372  W=H=Brief MATCH
```

W = working tree, H = HEAD, Brief = `docs/milestones/2026-11-28-publication-candidate-preparation.md`. One check at the time of this run (no milestone start/end pair applies to a review).

## 4. Change inventory

`git -C PUB diff --stat HEAD` (tracked files):

```
 README.md                                          | 352 +++++++++++++++------
 SECURITY.md                                        |  27 +-
 docs/README.md                                     |  44 ++-
 docs/adr/0002-opencv-js-csp-strategy.md            | 171 ++++++++--
 docs/assignment/README.md                          |  38 ++-
 ...4-guardian-suite-scamshield-milestone-record.md |  36 +--
 ...2026-11-28-publication-candidate-preparation.md |  26 +-
 knowledge/cipher/README.md                         |   5 +-
 knowledge/cipher/sources.md                        |  11 +-
 netlify.toml                                       |  41 +--
 public/resources.html                              |  32 +-
 11 files changed, 559 insertions(+), 224 deletions(-)
```

Modified (M, 11): the 11 files above. Deleted: none. Added/untracked (33, `git status --porcelain -uall`):
`.gitattributes`; `.github/ISSUE_TEMPLATE/{accessibility,bug_report,config,documentation,feature_request}.yml`; `CHANGELOG.md`; `CONTRIBUTING.md`; `docs/assets/readme/banner-{light,dark}.svg`; `docs/assets/readme/badges/{indexeddb,opencv-js,static-site,tesseract-js,wcag-target}.svg`; `docs/assets/readme/screenshots/{a1-processing,a2-practice-result,a3-technical-details,a4-qr-outline,assessments,home-dark,home-light,practice-preview,scamshield-upload,synthetic-qr-example}.png`; `docs/engineering-philosophy.md`; `docs/limitations.md`; `docs/verification.md`; `docs/status/2026-11-28-hosted-verification-owner-checklist.md`, `...-owner-observed.md`, `2026-11-28-publication-candidate-verification.md`, `...-verification-recheck.md`; `docs/status/2026-11-30-milestone-end-frozen-hash-check.md`.

Under `public/`: `git status --porcelain -uall | grep ' public/'` returned exactly ` M public/resources.html`. No other change under `public/`. No change under `tests/`, `scripts/` or `public/vendor`, `public/workers`.

netlify.toml comment-only proof (TOML-aware comment stripper that respects quotes; blank lines removed; HEAD vs working tree):

```
identical 11619 11619
518e8281136ffe1fa4497a57f0b24cb81e6c29ee7db47f87240e39fe635d6837  HEAD, stripped
518e8281136ffe1fa4497a57f0b24cb81e6c29ee7db47f87240e39fe635d6837  working tree, stripped
diff: empty
git diff --stat: 1 file changed, 16 insertions(+), 25 deletions(-)    (tomllib parse: 25 header blocks; build.publish = "public")
```

Vendor assets and workers: 10 tracked files under `public/vendor` and `public/workers`; `git diff --name-only HEAD` for those paths: 0 files; 8 non-Markdown files compared by SHA-256 against `git show HEAD:<path>`: 0 differences.

Export manifest rebuilt (`LC_ALL=C sort`, `shasum -a 256`, paths relative to PUB, `.git` excluded). Previous manifest (371 lines) kept in the session scratchpad.

```
$ cd PUB && shasum -a 256 -c <private-folder>/export-manifest.txt | awk -F': ' '{c[$2]++} {...}'
OK 401
manifest lines: 401        manifest sha256: d6d969586986002059149a96c4890f061f4d4da1b4d932c73a50ee3c8a5b576b
```

## 5. Resources page (static check; not browser-tested)

Method: `git diff HEAD -- public/resources.html` read in full; Python assertions on the file; WebFetch for destinations.

```
paragraph 1 verbatim, exactly once: True   (not in HEAD)
paragraph 2 verbatim, exactly once: True   (not in HEAD)
paragraph 3 verbatim, exactly once: True   (not in HEAD)
lead paragraph (<p class="lead">) byte-identical to HEAD: True; its data-wording="conditional-d4" marker present in both: True
data-wording="approved-owner-2026-11-30" on the 3 new paragraphs: 3
anchors 15; external (http/https) 8; every external anchor has target="_blank" and rel="noopener noreferrer": 8 of 8
inline <script> with body: none; <style>: none; style= attributes: none; on* handlers: none
class="tbd" placeholders and "to be added/checked" text: none (one pre-existing HTML comment "TODO(ADR-0002, Cipher)..." remains; not rendered)
github.com links: only .../opencv/opencv/releases/tag/5.1.0 and .../naptha/tesseract.js; no link to the project's own repository
```

External destinations by WebFetch (all results are a summarising model's answer, not raw HTML; no raw `<title>` was returned for any):

| Link | What WebFetch returned | Kind |
|---|---|---|
| https://reportfraud.ftc.gov/ | Page text was only "ReportFraud.ftc.gov" (19 characters), no title; asked twice | summary; **title not confirmed (INFO)**: the site returns minimal text to the tool (likely script-rendered) |
| https://consumer.ftc.gov/scams | "Scams \| Consumer Advice" (stated as probable title) | summary |
| https://www.ic3.gov/ | "Home Page - Internet Crime Complaint Center (IC3)" | summary |
| https://www.usa.gov/scams-and-fraud | "Scams and fraud \| USAGov" | summary |
| https://github.com/opencv/opencv/releases/tag/5.1.0 | "Release OpenCV 5.1.0 · opencv/opencv · GitHub", tag 5.1.0 | summary |
| https://github.com/naptha/tesseract.js | "GitHub - naptha/tesseract.js: Pure Javascript OCR for more than 100 Languages ... · GitHub" | summary |

No query strings or project data were sent. Redirect chains were not observable. Link text/destination match was judged by the page names; five of six are consistent, the sixth is unconfirmed. The hosted page check happens after any deploy.

## 6. Documentation

Link check (Python): 215 Markdown files; 906 relative links and 17 image references (Markdown and HTML `img`/`source`); 6 absolute external Markdown links skipped. Links inside fenced code blocks were separated (14 link-shaped strings in 2 files, not checked) and inline code spans removed. Anchors checked against heading slugs.

```
BROKEN 2   -> both are quoted evidence, not links in a rendered document:
  docs/status/2026-11-22-tier1-verification-evidence.md : '/xss-probe'  (an HTML payload quoted from a test fixture)
  docs/status/2026-11-28-publication-candidate-verification.md : 'docs/privacy/d4-owner-decision-2026-11-25.md'
      (a line quoted from SECURITY.md; relative to the repository root, where the file exists; quoted from the earlier evidence)
BAD ANCHORS 0
```

Real broken links: 0. Images: all 17 resolve. `docs/privacy/` is published (2 files; the PUB copy of the decision file equals the source; the PUB copy of the wording review differs from the source in one table row only, where one Markdown link to a private review was replaced by plain text).

README verbatim checks (whitespace-normalised, then raw):

```
rights notice (5 lines): diff against the owner's text as recorded in the private proposal: identical
network sentence ("No external network traffic ... remains FAIL."): present once, exact
F1 sentence ("ScamShield reads the screenshot you choose and lists the warning signs it noticed."): present once, exact
privacy-values paragraph: text identical to Natty's wording, but three phrases are wrapped in Markdown links
  ("security" -> SECURITY.md, "limitations" -> docs/limitations.md, "further verification" -> docs/verification.md).
  A raw string match fails (0); the rendered text matches. INFO, owner to confirm the links are wanted.
```

Claims: README, SECURITY, CHANGELOG, CONTRIBUTING, docs/README, limitations, verification, engineering-philosophy and assignment README contain no status claim of "Verified" other than statements that nothing is verified. Absolute-privacy phrases searched (never leaves/leave, on your device, stays on, no network, private by design, 100 %, completely/fully private, nothing leaves, never uploaded/sent, processed locally/only): in those documents the only hits are the HTML `width="100%"` attribute and the phrase "These are design rules and recorded results, not guarantees." In `public/` (excluding vendor) the hits are CSS widths and code comments. No user-facing absolute claim found.

ADR-0002: Status line reads "Accepted with qualification (Natty, 2026-11-30)", with the qualification stated as part of the status; README, limitations, verification, SECURITY and CHANGELOG quote the same status. P1b and P12: `docs/verification.md` ("On hold"), `docs/limitations.md` and README ("on hold") state them held; the D4 decision file lists them as HELD.

INFO items: (1) `README.md` still uses the `h1`-wrapped `picture` (see check 8). (2) `.github/ISSUE_TEMPLATE/config.yml` links to the project's repository SECURITY.md by absolute URL; the repository is private until the visibility gate, so the link will not resolve for outsiders until then, and the template says the private channel is "being enabled". (3) Older evidence files (not top-level docs) contain 43 unmarked class C name mentions (check 1).

## 7. Licensing consistency

```
root THIRD-PARTY-NOTICES.md: links to public/vendor/THIRD-PARTY-NOTICES.md and public/vendor/README.md; names OpenCV.js 5.1.0, tesseract.js 7.0.0, tesseract.js-core 7.0.0, tessdata 4.1.0; notes compiler-rt and openlibm as precautionary.
public/vendor/THIRD-PARTY-NOTICES.md (3631 lines) has headed sections for: OpenCV 5.1.0; tesseract.js 7.0.0; tesseract.js-core 7.0.0;
  tessdata 4.1.0 (table row + Apache-2.0 text); is-url 1.2.4 (own LICENSE-MIT section); musl libc (confirmed); libc++ and libc++abi (confirmed);
  giflib 5.1.4 (confirmed); compiler-rt (precautionary); openlibm (precautionary); GlyphLessFont/pdf.ttf (checked 2026-11-28).
axe-core under tests/vendor: grep for "axe" in the root notices: 0 lines; in public/vendor/THIRD-PARTY-NOTICES.md: 0 lines; in public/vendor/README.md: 0 lines.
  tests/vendor/axe-core/4.14.1/ holds its own LICENSE (MPL-2.0 per package.json) and LICENSE-3RD-PARTY.txt next to axe.min.js.
```

**FAIL (item):** neither notices file mentions axe-core (version 4.14.1, MPL-2.0, test-only, `tests/vendor/`). The licence text travels in its own folder, which reduces but does not remove the gap against the stated expectation. `.gitattributes` marks `tests/vendor/**` as vendored.

Versions: `public/vendor/README.md` lists OpenCV.js 5.1.0, tesseract.js 7.0.0, tesseract.js-core 7.0.0, tessdata 4.1.0; the notices file and root pointer agree. Badge text: `opencv-js.svg` "OpenCV.js 5.1.0", `tesseract-js.svg` "Tesseract.js 7.0.0" (title and visible text both): match. PASS.

`.gitattributes` (`git check-attr -a`):

```
public/vendor/opencv/opencv.js, tesseract.min.js, core/*.wasm.js, lang/eng.traineddata.gz   linguist-vendored: set
public/workers/tesseract/worker.min.js                                                      linguist-vendored: set
tests/vendor/axe-core/4.14.1/axe.min.js and LICENSE                                         linguist-vendored: set
public/vendor/README.md and public/vendor/THIRD-PARTY-NOTICES.md                             linguist-vendored: unset
README.md, THIRD-PARTY-NOTICES.md, public/js/app.js, public/resources.html, public/index.html, netlify.toml, banner/screenshot/fixture images:   unspecified
```

PASS for this item.

## 8. Screenshots and banners

Each of the 10 screenshots was viewed with the Read tool and compared with the README alt text and caption.

| File | Matches alt text and caption? | Notes |
|---|---|---|
| home-light.png (840x634, 140 KB) | Yes | Light Appearance menu visible; heading, ScamShield line, button, mark, nav as described. |
| home-dark.png (840x604, 133 KB) | Yes | "Dark" in the menu; dark panel as described. |
| scamshield-upload.png (1200x879, 207 KB) | Yes | Upload area, "Supported: PNG, JPEG, WebP. Up to 10 MB.", note "Assessments are not saved automatically." below. |
| a1-processing.png (1200x873, 193 KB) | Yes | 3 Done, "Reading the text" In progress, "Checking for warning signs" Waiting; input is the synthetic QR. |
| a2-practice-result.png (1200x833, 260 KB) | Yes | Headline "Strong warning signs", summary, first warning sign. |
| a3-technical-details.png (1200x1059, 306 KB) | Yes | Original, Grayscale, What the text reader saw; the input is a screenshot of the processing screen as the caption says. |
| a4-qr-outline.png (1200x1148, 186 KB) | Yes | Outline on the QR, address "https://example.test/synthetic" as plain text, "(not clickable)". |
| synthetic-qr-example.png (400x400, 22 KB) | Yes | Plain QR. |
| assessments.png (1200x830, 186 KB) | Yes | One saved synthetic assessment, Delete, Reset app data. |
| practice-preview.png (1200x868, 178 KB) | Not referenced | Present in the folder but not referenced by README or any other file (INFO: unused asset). Content: practice example preview, no privacy sentence. |

Sizes: all 10 total 1,812,290 bytes (under the 2 MB all-images target; all README images with SVGs 1,817,414). Two files exceed the 250 KB per-file target: a2-practice-result.png (260,064) and a3-technical-details.png (306,223). INFO, not material (the aggregate target is met).

Privacy sentences visible in frame, against `docs/privacy/d4-owner-decision-2026-11-25.md`:

| Sentence in frame | Screenshot | D4 ID |
|---|---|---|
| "Assessments are not saved automatically." | scamshield-upload | P1a (Approved) |
| "Saved assessments are stored in this browser. You can delete individual assessments from your history, or use Reset app data to delete all saved assessments." | assessments | P6 (Approved) |
| "Deletes all saved assessments in this browser, including any that could not be read. Your appearance setting is kept." | assessments | T16 / D-3 (Approved) |
| "Your browser may keep traces outside the app's control; browser site settings can clear more." | assessments | O5 (Approved; placed beneath T16) |
| "Nothing is checked until you say so." | scamshield-upload | Not in the D4 set. It is Wren's upload-advice wording T3 (`docs/design/ux/06-proposed-wording.md`); it states when checking starts, not where data goes. INFO; owner to classify. |

P1b and P12 wording is not visible in any screenshot. The assessments screenshot shows the real capture date and time in the saved entry ("Checked ... 2026"); the alt text calls it a test timestamp. INFO (Sable's open question 3). No browser chrome, tab, profile badge, address bar, file picker or local path is visible in any of the 10 frames.

Banners (`banner-light.svg`, `banner-dark.svg`), against `docs/design/ui/public-presentation-proposal.md` section 9 criteria 1-6 and acceptance additions 28-31:

```
1  two files; viewBox 0 0 1280 320 and width/height 1280x320 in both; 1501 bytes each (< 10240)                     PASS
2  absent in both: <script <image <foreignObject <animate <style href url( @import data: filter gradient shadow glow; only font reference is the system stack   PASS
3  no network request on open: Forge did not run a network capture. By construction: no href, url(, @import, data:, image or font reference (only the xmlns string). NOT TESTED (static check only)
4  wordmark "GUARDIAN SUITE" exact; tagline text (two tspans) concatenates to exactly "A little more confidence in your digital world." PASS
5  panel #D3EADD / text #1B4D3E (light) and panel #23372F / text #A8D9C2 (dark) equal section 1; recomputed contrast 7.61:1 and 8.06:1 (>= 4.5)   PASS
6  mark paths identical to guardian-suite-mark-light/dark.svg (3 of 3 each); no gradient, glow or shadow; the files differ only in colours  PASS
28 banner and badge files contain none of the criterion 2 items; all < 10 KB (banners 1501 B; badges 414-432 B)       PASS
29 README must have the picture block followed by a "#" heading "Guardian Suite" and the tagline as text             FAIL
30 rendered check on GitHub at 320/360/410 px in light and dark                                                     PENDING owner check on the private repository (not testable locally)
31 no badge text contains verified, secure, safe, private or on-device (badge texts: IndexedDB, OpenCV.js 5.1.0, Static site, Tesseract.js 7.0.0, WCAG 2.2 AA target)   PASS
```

Criterion 29 detail: README lines 1-5 use `<h1 align="center"><picture>...</picture></h1>` with alt "Guardian Suite. A little more confidence in your digital world." There is no separate `#` heading "Guardian Suite" and no tagline line as page text (the tagline appears in the banner alt and the screenshot alt only). The same proposal's section 1 markup (the `h1`-wrapped picture and long alt text) and acceptance additions 29 ("criterion 7 is superseded by 29") disagree with each other, so this is partly a specification inconsistency; the README follows the earlier section. Reported as emitted: FAIL against the literal text of 29. The proposal's own narrow-width note says the tagline in the image is borderline legible at about 350 px and recommends real tagline text under the heading; that text is not present.

Other items: Mermaid diagrams, image rendering and the banner in both appearances and at narrow width are not testable locally. Marked pending owner check on the private repository (check 9, gate 3).

## 9. Release gates remaining (in order)

1. Commit(s) of the Gate 2 changes (Natty's approval; none made).
2. Push to the private repository.
3. Owner rendering check on GitHub: banner in both appearances and at narrow width (320, 360, 410 px), Mermaid, images.
4. Netlify publish of the new commit (the Resources page changed), then the per-deploy header check required by ADR-0002.
5. GitHub public visibility.
6. Enable private vulnerability reporting, then update SECURITY.md.
7. Add the repository link to the Resources page.
8. Netlify "Make public".
9. Unauthenticated production smoke test (toolbar and badge absence).
10. Apply the GitHub About text and topics.
11. Academic submission.

Before gate 1, Natty needs to decide the open items from this review: finding A, finding B, the axe-core notice, and README markup against criterion 29.

## Observed / Interpretation / Unresolved

**Observed.** Scripted scans and static checks over 401 files at HEAD 60eedd8 plus working-tree changes: no username, real path, course identifier, credential or class C Markdown link; frozen engine, vendor assets and workers unchanged; `public/` changed only in `resources.html`; `netlify.toml` differs only in comments; the three Resources paragraphs and README sentences are present as specified; screenshots match their alt text; images carry no location/XMP/C2PA/author data. Four items failed as listed in the Summary and in checks 1, 7 and 8.

**Interpretation.** The tree has no credential, username or location disclosure. The two disclosure findings are low-sensitivity naming/description leftovers that earlier verification did not look for. The notices gap and criterion 29 are completeness gaps.

**Unresolved.** Every decision above is Natty's. Hosted behaviour of the changed Resources page, GitHub rendering, the banner at narrow widths, the Resources links' real page titles (one unconfirmed) and everything in the release-gate list remain untested.

## Limitations

- Static review only: no browser was launched, no accessibility, keyboard, screen-reader, network-guard or performance test was run on the changed page (they were out of scope; earlier records are unchanged).
- WebFetch returned summaries, not raw HTML. Destination confirmation is by page name only and does not prove the link target is the intended page.
- The username-substring judgement is a manual reading of containing words, not an automated dictionary check. The scanner's detection of a plant is a self-test, not a completeness proof. The scan covers the working tree at the time of the run, not `.git` history.
- The manifest proves the tree matched the rebuilt hashes at that moment. It does not prove the content is correct.
- Forge's scripts are not independently verified. Class C mentions were counted by name pattern; names outside that list were not searched.
- Not tested and not claimed: privacy, accessibility, performance, browser compatibility, network behaviour, deployment headers. Nothing is Verified.
