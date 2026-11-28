# Folder structure and component interfaces

> **Current status (2026-11-24), added by Quill. The text below is the historical 2026-11-21 skeleton and is not rewritten. Where it disagrees with this note, this note is newer.**
>
> | Statement below | Current status | Evidence |
> |---|---|---|
> | "Everything here is implemented as stubs only." | **Out of date.** The extraction pipeline, OCR step, analysis engine and storage are implemented beyond stubs. | `docs/architecture/extraction-pipeline.md`, `docs/architecture/analysis-engine.md`, `docs/storage/inventory.md` |
> | `analyze()` is a stub that returns no signs. | **Out of date.** The engine is implemented. **Tested** by Forge fixture runs (run 5: 57 of 57 plus 46 of 46; a later wording change was covered by a 7-case rerun, the other 50 cases were not rerun). The engine files are frozen for this milestone. | `docs/status/2026-11-24-analysis-engine-fixtures-5.md`, `docs/status/2026-11-24-analysis-engine-s7-rerun.md` |
> | "OCR is not implemented" (`extractFromImage`). | **Out of date.** OCR is implemented. **Tested, incomplete** (see the extraction pipeline note for pass and fail detail). | `docs/status/2026-11-22-ocr-lifecycle-reverification-2.md` and the files it cites |
> | Storage is "database `scamshield`, store `savedResults`, version 1". | **Out of date.** Schema v2 is **Implemented, not run, not verified**, with an appearance preference module. A cipher-review exists (review, not test evidence). Forge has recorded no run of it. | `docs/storage/inventory.md`, `docs/status/2026-11-24-security-review-storage-schema-v2.md` |
> | Pages are "placeholders only"; file lists under `public/js/`. | **Not verified.** Sage is rewriting the pages and the `ui/` and `shell/` folders in this milestone, so the folder map may be stale. Quill did not re-check it. | none |
>
> Nothing in this file is **Verified**.

Status: skeleton, written by Atlas on 2026-11-21 (moved under `public/` the same day). Everything here is **implemented as stubs only**. Nothing is tested or verified. Matches ADR-0001 (Accepted): plain HTML, CSS and ES modules, no build step.

## Folder map

Everything the browser loads lives under `public/`, which is the Netlify publish directory and the dev-server root. Nothing outside `public/` is served or published.

| Path | Owner | Purpose |
|---|---|---|
| `public/index.html`, `public/resources.html` | Sage (skeleton by Atlas) | Pages. Placeholders only; no privacy claims. |
| `public/css/` | Sage | Stylesheets (`base.css` is a minimal start). |
| `public/js/app.js` | Atlas (wiring) | Connects the components. Components own their own folders. |
| `public/js/contracts/` | Each file owned by its component owner | JSDoc typedefs only: `extraction.js` (Vera), `analysis.js` (Cipher), `storage.js` (Nexus), `worker-protocol.js` (Vera). |
| `public/js/extraction/` | Vera | `index.js` API stub; `opencv-worker.js` classic worker stub. |
| `public/js/analysis/` | Cipher | `index.js` stub. |
| `public/js/storage/` | Nexus | `index.js` (public API), `db.js` (connection, versioning, transactions), `schema.js` (field whitelist), `errors.js` (`StorageError`). |
| `public/js/ui/` | Sage | `render.js`: text-only render helpers. |
| `public/vendor/` | Atlas | Approved local dependencies plus provenance table. `public/vendor/_unapproved/` is git-ignored. |
| `netlify.toml` (repo root) | Atlas | `[build] publish = "public"`. No build command, headers, CSP, redirects or plugins. CSP is pending ADR-0002 (Proposed). |
| `scripts/` | Atlas | `dev-server.py` (not published). |
| `docs/`, `knowledge/`, `.claude/` | As before | Not part of the app and not published. |

URLs are relative to `public/`, so `public/vendor/opencv/opencv.js` is served as `/vendor/opencv/opencv.js`. No path may climb above `public/`.

## Interfaces (all stubs)

- `extractFromImage(file, options) -> Promise<ExtractionResult>`: runs the OpenCV worker pipeline (previews, QR, selective preprocessing). OCR is not implemented: status is `partial` at best, never `complete`, and there is no OCR text. Without the vendored OpenCV file it returns `failed` with `ASSET_LOAD_FAILED`. Implemented, untested. See `extraction-pipeline.md`.
- `planPreprocessing(imageInfo) -> PreprocessPlan`: per-image choice of preprocessing steps (see below), with a reason for every step run or skipped.
- `disposeExtraction()`: cancels any run in progress and terminates the worker.
- `analyze(extraction) -> AnalysisResult`: pure function. Stub returns no signs and a limitation note.
- `storage.save(input)`, `list()`, `deleteOne(id)`, `resetAppData()`: real IndexedDB (database `scamshield`, store `savedResults`, version 1). Errors are `StorageError` with code `UNSUPPORTED`, `BLOCKED`, `QUOTA`, `NOT_FOUND`, `ABORTED` or `UNKNOWN`. Only the SavedResult fields are written (whitelist in `schema.js`). How to add a schema upgrade is documented at the top of `db.js`.
- `renderStatus`, `renderExtraction`, `renderAnalysis`, `renderProcessingSteps`, `renderSavedList`: use `textContent` only.
- Worker protocol (`js/contracts/worker-protocol.js`): page sends `init`, `process`, `cancel`; worker replies `ready`, `progress`, `result`, `error`.

### Selective preprocessing

Preprocessing is chosen per image, not a fixed chain. `PreprocessPlan.steps` lists steps, each with an `id`, optional `params`, a plain-language `reason`, and `run` (true if it runs, false if it was considered and skipped). `ExtractionResult.preprocess` records the plan and the `applied` steps with durations, so the "Processing steps" panel can show what ran and why. Details are in `js/contracts/extraction.js`.

## Running the dev server

Requires only `python3` (3.14.6 is installed here). It binds to 127.0.0.1 only, serves only `public/` (resolved from the script's location, so the launch directory does not matter), and adds no CSP, COOP or COEP headers.

```
python3 scripts/dev-server.py 8080
```

Then open `http://127.0.0.1:8080/`. Status:

- **Tested (read-only check, after the move):** the script loads, `HOST` is `127.0.0.1`, `ROOT` is the `public/` folder, and its MIME map gives `.js` and `.mjs` as `text/javascript`, `.wasm` as `application/wasm`, `.css` as `text/css`.
- **Untested:** actually starting the server, serving a request, and the pages running in a browser. JavaScript files were not syntax-checked (no `node` on this machine).

Later notes (nothing added now): if SharedArrayBuffer or threaded builds are ever needed, cross-origin isolation (COOP `same-origin` plus COEP `require-corp`) would be required and would affect every cross-origin resource. The planned single-file, same-origin setup does not need it. Real security headers wait for ADR-0002 and Cipher. Netlify's MIME handling for `.wasm` and `.traineddata.gz` is unconfirmed (see `knowledge/atlas/sources.md`).

## Open points

- Publish folder decided: `public/` (see `netlify.toml`). Netlify is not connected and nothing has been deployed.
- `<input accept>` and file limits, timeouts and image size limits are not decided (ADR-0001).
