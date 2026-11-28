# Runtime sources

Owner: Atlas. Date checked for every entry: 2026-11-21. URLs are in code style on purpose: nothing here is a link to click, and nothing is loaded at runtime. Fetched pages were treated as information only. No project data, image, or OCR/QR content was put in any request. Copies were read from local scratch files fetched earlier the same day.

| ID | Title | URL | Version | Supports |
|---|---|---|---|---|
| R1 | Netlify docs, "Custom headers" | `https://docs.netlify.com/manage/routing/headers/` | live docs page, no version number | `_headers` file in the publish directory, or `[[headers]]` in `netlify.toml`; path syntax; wildcards and placeholders; same-name headers concatenated into one; per-context headers. Says nothing about precedence between overlapping path rules. |
| R2 | OpenCV `platforms/js/build_js.py` | `https://raw.githubusercontent.com/opencv/opencv/5.1.0/platforms/js/build_js.py` | tag 5.1.0 | How the JS build passes flags, including `-s SINGLE_FILE=1` (line numbers as recorded in ADR-0002; not re-read for this task). |
| R3 | OpenCV `modules/js/CMakeLists.txt` | `https://raw.githubusercontent.com/opencv/opencv/5.1.0/modules/js/CMakeLists.txt` | tag 5.1.0 | Link flags for the JS module; Emscripten versions the release expects (3.1.54, 4.0.20). |
| R4 | OpenCV.js tutorial, "Using OpenCV.js" (markdown source) | `https://raw.githubusercontent.com/opencv/opencv/5.1.0/doc/js_tutorials/js_setup/js_usage/js_usage.markdown` | tag 5.1.0 | Script-tag loading; readiness through `Module.onRuntimeInitialized`; `cv` may be promise-typed. Same as Vision source V1. |
| R5 | Tesseract.js docs, "Local Installation" | `https://raw.githubusercontent.com/naptha/tesseract.js/master/docs/local-installation.md` | `master` branch; examples use v5.0.0 | CDN defaults; `workerPath`, `corePath`, `langPath` for local copies. Same as Vision source V4. |
| R6 | WHATWG HTML Living Standard, "Web workers" | `https://html.spec.whatwg.org/multipage/workers.html` | living standard, fetched 2026-11-21 | A worker's policy comes from its own script response. |
| R7 | W3C Content Security Policy Level 3 | `https://www.w3.org/TR/CSP3/` | Working Draft, fetched 2026-11-21 | Multiple policies on one resource are each enforced. |
| R8 | Emscripten `src/settings.js` | `https://raw.githubusercontent.com/emscripten-core/emscripten/main/src/settings.js` | `main` branch, no version pinned | `DYNAMIC_EXECUTION` setting (background for the ADR-0002 options). |
| R9 | OpenCV.js file under test (the artifact, not documentation) | `https://docs.opencv.org/5.1.0/opencv.js` | self-reports 5.1.0; 15,855,937 bytes; SHA-256 `efa9e76529df8bf21fd8256be99ee11add2c4ca60a76d76585d58c9cb8ea1f64` | Size and base64-embedded Wasm, as recorded in ADR-0002 and Forge's evidence. Provenance unverified. Never loaded from this URL at runtime. |

### Added 2026-11-22 (Tesseract dependency proposal; read-only metadata, nothing downloaded)

Date checked for each row below: 2026-11-22. Only registry metadata, GitHub source text and jsDelivr file listings were read. The summaries come from a fetch tool, so exact option names and file contents are **unverified** until Forge or Atlas reads the real files after approval.

| ID | Title | URL | Version | Supports |
|---|---|---|---|---|
| R10 | npm registry metadata, tesseract.js | `https://registry.npmjs.org/tesseract.js/latest` | 7.0.0 | `dist.integrity`, `dist.shasum`, license Apache-2.0, dependency `tesseract.js-core ^7.0.0`. |
| R11 | npm registry metadata, tesseract.js-core | `https://registry.npmjs.org/tesseract.js-core/7.0.0` (and `/latest`, which reports 6.1.2) | 7.0.0 | `dist.integrity`, `dist.shasum`, unpacked size, license Apache-2.0. |
| R12 | npm registry metadata, @tesseract.js-data/eng | `https://registry.npmjs.org/@tesseract.js-data/eng/latest` | 1.0.0 | Integrity, shasum, license MIT, repo `naptha/tessdata`. |
| R13 | jsDelivr package file listings (file sizes and SHA-256 per file) | `https://data.jsdelivr.com/v1/packages/npm/tesseract.js-core@7.0.0?structure=flat`, `.../npm/tesseract.js@7.0.0?structure=flat`, `.../npm/@tesseract.js-data/eng@1.0.0?structure=flat` | as listed | File names, byte sizes, base64 SHA-256 computed by jsDelivr (not published by upstream). Metadata only; no file was fetched from the CDN. |
| R14 | tesseract.js GitHub release v7.0.0 | `https://api.github.com/repos/naptha/tesseract.js/releases/latest` | v7.0.0, 2025-12-15 | No release assets; notes: new `relaxedsimd` build, 15-35% faster than v6. |
| R15 | tesseract.js `docs/api.md` | `https://raw.githubusercontent.com/naptha/tesseract.js/master/docs/api.md` | master | `createWorker` options and defaults (`cacheMethod` write, `workerBlobURL` true, `gzip` true). |
| R16 | tesseract.js `docs/local-installation.md` | same as R5 | master | CDN defaults and local paths (page still describes v5 file names). |
| R17 | tesseract.js source at tag v7.0.0 | `https://raw.githubusercontent.com/naptha/tesseract.js/v7.0.0/src/` : `worker/browser/defaultOptions.js`, `worker/browser/spawnWorker.js`, `worker-script/browser/getCore.js`, `worker-script/index.js`, `createWorker.js`, `constants/defaultOptions.js` | v7.0.0 | CDN defaults, `importScripts` core loading, variant selection, traineddata `fetch`, `cacheMethod: 'none'`, gzip handling. |
| R18 | tesseract.js `docs/performance.md` | `https://raw.githubusercontent.com/naptha/tesseract.js/v7.0.0/docs/performance.md` | v7.0.0 | Qualitative only: workers are memory-heavy; no numbers. |

### Added 2026-11-25 (dependency provisioning, approval A2 in `public/vendor/README.md`)

Date checked for each row: 2026-11-25. Raw text or raw bytes were read for every row unless marked. No project data was sent in any request.

| ID | Title | URL | Version | Supports | Confidence |
|---|---|---|---|---|---|
| R19 | GitHub release API, OpenCV 5.1.0 | `https://api.github.com/repos/opencv/opencv/releases/tags/5.1.0` | tag 5.1.0, published 2026-11-06 | No standalone `opencv.js` asset; `opencv-5.1.0-docs.zip` digest `sha256:62ad86c8...2c49f`, 135,854,844 bytes | raw JSON |
| R20 | OpenCV 5.1.0 docs release asset (artifact) | `https://github.com/opencv/opencv/releases/download/5.1.0/opencv-5.1.0-docs.zip` | 5.1.0 | Contains `js/bin/opencv.js`, SHA-256 `efa9e765...ea1f64`; embedded build info says OpenCV 5.1.0 | raw bytes, hashed |
| R21 | OpenCV `LICENSE`, `COPYRIGHT`, and 3rdparty licence files | `https://raw.githubusercontent.com/opencv/opencv/5.1.0/{LICENSE,COPYRIGHT,3rdparty/protobuf/LICENSE,3rdparty/zlib/LICENSE,3rdparty/harfbuzz/COPYING,3rdparty/flatbuffers/LICENSE.txt,modules/imgproc/fonts/Rubik_OFL.txt}` | tag 5.1.0 (commit `e4f78fbc`) | Apache-2.0 for OpenCV; notices in `public/vendor/THIRD-PARTY-NOTICES.md`; no `NOTICE` file (404) | raw text |
| R22 | Tesseract docs, "Data Files" | `https://tesseract-ocr.github.io/tessdoc/Data-Files.html` | live page | tessdata = legacy + integerized tessdata_best LSTM; best = float; fast = smaller integer network | fetch-tool summary with quotes **[UNCONFIRMED]**; matches tessdata README (R23, raw) |
| R23 | tesseract-ocr/tessdata `eng.traineddata`, `README.md`, `LICENSE` | `https://raw.githubusercontent.com/tesseract-ocr/tessdata/4.0.0/eng.traineddata`, `.../4.0.0/README.md`, `.../4.1.0/LICENSE`; GitHub API contents/tags/commits for blob SHAs | tags 4.0.0 / 4.1.0 (commit `4767ea92`) | Data file, blob `f4744c20` identical at both tags; LICENSE (Apache-2.0) added in `5643c61` (2019-06-13), absent at 4.0.0 | raw bytes and text |
| R24 | tesseract.js and tesseract.js-core licences, core `.gitmodules` and `third_party` submodule pins | `https://raw.githubusercontent.com/naptha/tesseract.js/v7.0.0/LICENSE.md`, `https://raw.githubusercontent.com/naptha/tesseract.js-core/v7.0.0/{LICENSE,.gitmodules}`, GitHub API `contents/third_party?ref=v7.0.0` | v7.0.0 | Apache-2.0 template without holder; bundled native libraries and their commits | raw text |
| R25 | Licence files of core's bundled libraries at the pinned submodule commits | URLs listed per section in `public/vendor/THIRD-PARTY-NOTICES.md` | per commit | Notices text | raw text |
| R26 | Emscripten `LICENSE` | `https://raw.githubusercontent.com/emscripten-core/emscripten/main/LICENSE` | main, not pinned | Runtime glue licence (MIT / NCSA) | raw text; version unpinned |

R4 and R5 repeat Vera's V1 and V4 on purpose: this folder cites them for loading, Vision cites them for pipeline use.

## Not covered (unsourced statements are marked in the notes)

- Python `http.server` reference and the `application/wasm` MIME requirement for streaming Wasm compilation. Example 02 and the notes use general knowledge here; it is **unsourced** and unchecked this task.
- How Netlify picks a MIME type for `.wasm` or `.traineddata.gz`, and path-rule precedence. Not documented in R1; only a deploy preview can answer them.
- App skeleton task (2026-11-21): no new documentation was fetched. `scripts/dev-server.py` uses Python's standard-library `http.server` / `mimetypes` from general knowledge (no official page was read), and the skeleton relies only on ADR-0001 and ADR-0002. Only the MIME map values and the 127.0.0.1 binding were checked by reading the script's own settings, not against documentation.
- Tesseract.js API reference (`createWorker` options). See Vision's "Not covered".
- Browser support tables and real performance numbers: none gathered. No number in this folder was measured by Atlas.

### Added 2026-11-25 (F3 notices; raw bytes read)

| ID | Title | URL | Version | Supports | Confidence |
|---|---|---|---|---|---|
| R27 | tesseract.js npm tarball (artifact) | `https://registry.npmjs.org/tesseract.js/-/tesseract.js-7.0.0.tgz` | 7.0.0; SHA-256 `9a93bf51...4b606a`, integrity equal to R10 | `dist/*.min.js.LICENSE.txt` texts; `dist/*.min.js` equal to shipped files; `worker.min.js.map` lists bundled `node_modules`; `package.json` dependency ranges (no lockfile) | raw bytes, hashed |
| R28 | tesseract.js-core npm tarball (A1 local copy, not re-downloaded) | `https://registry.npmjs.org/tesseract.js-core/-/tesseract.js-core-7.0.0.tgz` | 7.0.0; integrity equal to R11 | Only notice file is `LICENSE`, same bytes as R24 copy | raw bytes, hashed |

### Added 2026-11-25 (netlify.toml header application)

| ID | Title | URL | Version | Supports | Confidence |
|---|---|---|---|---|---|
| R1 (re-read) | Netlify docs, "Custom headers" | `https://docs.netlify.com/manage/routing/headers/` | live page, no version | `*` "at any place inside of a path segment"; depth across `/`, precedence between overlapping rules, 404 and pretty-URL header behavior are **not stated** | fetch-tool summary with verbatim quotes **[UNCONFIRMED]** |

### Added 2026-11-26 (tesseract.js bundled-library provenance, Natty's decision 7)

Date checked for each row: 2026-11-26. Fetched with `curl` (raw bytes, hashed), not the fetch tool. No project data in any request. Only metadata and licence text files; no package code downloaded.

| ID | Title | URL | Version | Supports | Confidence |
|---|---|---|---|---|---|
| R29 | tesseract.js repository root listing and `package-lock.json` | `https://api.github.com/repos/naptha/tesseract.js/contents/?ref=v7.0.0`; `https://raw.githubusercontent.com/naptha/tesseract.js/v7.0.0/package-lock.json` | tag v7.0.0; lockfile SHA-256 `afa73532...088ed0`, git blob `ffc483d5` (equal to listing) | Pinned versions: regenerator-runtime 0.13.11, buffer 6.0.3, ieee754 1.2.1, zlibjs 0.3.1, bmp-js 0.1.0, is-url 1.2.4, idb-keyval 6.2.1, wasm-feature-detect 1.8.0, base64-js 1.5.1 | raw JSON |
| R30 | jsDelivr data API per-file listing for each of those nine versions | `https://data.jsdelivr.com/v1/packages/npm/<name>@<version>?structure=flat` | as listed | Per-file SHA-256 of the npm packages; all 12 bundled files in the R27 source maps match; licence-file hashes; no NOTICE files | raw JSON (hashes computed by jsDelivr, not upstream) |
| R31 | npm registry version metadata for the nine versions | `https://registry.npmjs.org/<name>/<version>` | as listed | `license` field, `repository`, `gitHead` commit, `dist.integrity` (agrees with R29) | raw JSON |
| R32 | Licence files of the nine libraries at their `gitHead` commits | URLs in `public/vendor/THIRD-PARTY-NOTICES.md`, "tesseract.js 7.0.0 bundled JavaScript libraries" | per commit | Notice texts; each SHA-256 equals the npm-published licence file (R30) | raw text, hashed |
| R33 | GitHub root listings for idb-keyval, wasm-feature-detect, is-url at those commits | `https://api.github.com/repos/<owner>/<repo>/contents/?ref=<gitHead>` | per commit | No `NOTICE` file; is-url licence file name `LICENSE-MIT` | raw JSON |

### Added 2026-11-28 (open licence items; milestone "Publication Candidate Preparation", brief section 2)

Date checked for each row: 2026-11-28. Fetched with `curl` (raw text, hashed where stated), not the fetch tool. Only metadata, build scripts, headers and licence texts; no executable or runtime file was downloaded. No project data in any request. Results: `public/vendor/THIRD-PARTY-NOTICES.md`, "Open items".

| ID | Title | URL | Version | Supports | Confidence |
|---|---|---|---|---|---|
| R34 | is-url `package.json`, `Readme.md`, `LICENSE-MIT`; npm registry record | `https://raw.githubusercontent.com/segmentio/is-url/d20482833e861b9a0c5bb3712dfe232efa75c87c/{package.json,Readme.md,LICENSE-MIT}`; `https://registry.npmjs.org/is-url/1.2.4` | 1.2.4 (`gitHead` commit) | No `author` or `contributors`; README licence section says only "MIT"; licence SHA-256 unchanged (`80957b52...1ce1fc1`). No copyright holder identified. | raw text |
| R35 | tesseract.js-core repository: root listing, `.gitmodules`, `build.sh`, `build-with-docker.sh`, `build-scripts/{var,build-giflib,build-openlibm,build-leptonica,build-tesseract}.sh` | `https://api.github.com/repos/naptha/tesseract.js-core/contents/?ref=v7.0.0`; `https://raw.githubusercontent.com/naptha/tesseract.js-core/v7.0.0/<file>` | tag v7.0.0 | Shipped core files equal the committed files (git blob SHA-1); giflib and openlibm are built; `EM_VERSION=4.0.15` in the Docker build script | raw text |
| R36 | Tesseract fork `CMakeLists.txt`, `tessdata/` listing, `src/api/pdfrenderer.cpp` | `https://raw.githubusercontent.com/Balearica/tesseract/2a9c1c49c360462733c386d2a44fcd22c4e21411/CMakeLists.txt` (and the same commit for the others) | submodule commit `2a9c1c49` | Core link line lists `libgif.a` and `libopenlibm.a`; `ERROR_ON_UNDEFINED_SYMBOLS=0`; `--embed-file ../tessdata/pdf.ttf`; no separate licence file for `pdf.ttf` | raw text |
| R37 | giflib `COPYING`, `lib/gif_lib.h`, `lib/egif_lib.c` | `https://raw.githubusercontent.com/mirrorer/giflib/fa37672085ce4b3d62c51627ab3c8cf2dda8009a/<file>` | commit `fa376720` (giflib 5.1.4) | Version; `GIF87a` / `GIF89a` literals are giflib's; COPYING SHA-256 `0c9b7990...591dd8e` | raw text |
| R38 | Leptonica `src/gifio.c`, `src/readfile.c` | `https://raw.githubusercontent.com/DanBloomberg/leptonica/4af068b56a9674da915debea4ed7e1b9885b17e8/src/<file>` | commit `4af068b5` | Leptonica GIF I/O calls giflib (`DGifOpen`, `EGifOpen`); its format check uses single characters, not the stamp strings | raw text |
| R39 | openlibm `LICENSE.md` (re-fetch) | `https://raw.githubusercontent.com/JuliaMath/openlibm/ae2d91698508701c83cab83714d42a1146dccf85/LICENSE.md` | commit `ae2d9169` | Text unchanged, SHA-256 `b1843fbf...a17b17` | raw text |
| R40 | Emscripten `LICENSE`, `system/lib/libc/musl/COPYRIGHT`, `system/lib/libcxx/LICENSE.TXT`, `system/lib/libcxxabi/LICENSE.TXT`, `system/lib/compiler-rt/LICENSE.TXT` | `https://raw.githubusercontent.com/emscripten-core/emscripten/<tag>/<path>`; tag commit from `https://api.github.com/repos/emscripten-core/emscripten/commits/4.0.15` | tags 3.1.54, 4.0.15 (commit `09f52557`), 4.0.20; `LICENSE` also `main` | Each file byte-identical across the three tags; `main` `LICENSE` equals the tagged one. Texts reproduced in the notices file | raw text, hashed |

Local analysis (not a source; method recorded for reproducibility): the base64 WebAssembly inside each shipped file was decoded with Python (`python3 -I`, a small script in the session scratch folder) and scanned with `strings -n 6`; nothing was executed. No module has custom sections (no names, no producers). Markers found: musl "Illegal byte sequence" and libc++abi "terminate_handler unexpectedly" and `NSt3__2` type names in all four modules; giflib stamps and Leptonica GIF functions in all three cores; no openlibm or compiler-rt marker. OpenCV build info gives no Emscripten version.

### Added 2026-11-28 (pdf.ttf notice; precautionary entries re-checked)

Date checked for each row: 2026-11-28. Fetched with `curl` (raw bytes or raw JSON, hashed where stated), not the fetch tool. No project data in any request. Results: `public/vendor/THIRD-PARTY-NOTICES.md`, "Tesseract GlyphLessFont" and open items 2 to 4.

| ID | Title | URL | Version | Supports | Confidence |
|---|---|---|---|---|---|
| R41 | Tesseract fork `tessdata/pdf.ttf`, `src/api/pdf_ttf.h`, `src/api/pdfrenderer.cpp`, `LICENSE`; `tessdata/` and root listings | `https://raw.githubusercontent.com/Balearica/tesseract/2a9c1c49c360462733c386d2a44fcd22c4e21411/<path>`; `https://api.github.com/repos/Balearica/tesseract/contents/tessdata?ref=2a9c1c49...` | submodule commit `2a9c1c49` | Font blob `d1472b20`, SHA-256 `c7845420...ef1a59`, 572 bytes; `name` table only "Version 1.0", OS/2 vendor `GOOG`; credit "Design notes from Ken Sharp"; fallback to built-in `pdf_ttf` copy; `LICENSE` SHA-256 `cfc7749b...523d30`; no `NOTICE` (404), no `tessdata/LICENSE` (404) | raw bytes and text |
| R42 | tesseract-ocr/tesseract history and listings for `tessdata/pdf.ttf` and `src/api/pdf_ttf.h`; commits `a011b15b`, `b30930b9`; `LICENSE` at `5.5.0` | `https://api.github.com/repos/tesseract-ocr/tesseract/commits?path=tessdata/pdf.ttf`, `.../commits/<sha>`, `.../contents/tessdata?ref=5.5.0` (and `main`); `https://raw.githubusercontent.com/tesseract-ocr/tesseract/5.5.0/LICENSE` | tag 5.5.0, `main` | Same blob upstream; current file added 2017-02-13 ("fix #712"); `sharp2.ttf` replacement in 2016; upstream `LICENSE` identical; no `NOTICE` on `main` (404) | raw JSON and text |
| R43 | tesseract-ocr/tesseract issues #182 and #712 with comments | `https://api.github.com/repos/tesseract-ocr/tesseract/issues/182` (and `/comments`), same for `712` | as of 2026-11-28 | "pdf.ttf - currently shipping font, by Ken Sharp"; contour and width changes. No licence statement for the font. The "Artifex" copyright line in #712 is Ghostscript's program banner, not about the font | raw JSON |
| R39, R40 (re-check) | openlibm `LICENSE.md`; Emscripten `system/lib/compiler-rt/LICENSE.TXT` | as in R39, R40 | as in R39, R40 | Re-fetched; the reproduced blocks in the notices file are byte-identical (5857 and 16708 bytes) | raw text, hashed |

Local analysis for R41 (not a source): the base64 WebAssembly in each shipped core was decoded with `python3 -I` (script in the session scratch folder, nothing executed). The font's whole 572 bytes are not contiguous in the modules, but all seven non-zero byte runs of 8 or more bytes appear exactly twice in each core. Why the zero runs are missing is not established; a likely cause is the optimizer dropping zero bytes from data segments **[UNCONFIRMED]**.
