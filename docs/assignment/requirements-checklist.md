# Assignment requirements checklist (Guardian Suite, ScamShield MVP)

Reworked 2026-11-24 by Quill against the owner-supplied assignment materials. Replaces the earlier draft, which was built from the implementation brief and a summary of the online guide.

**This is a planning checklist, not evidence.** Only Forge's files in `docs/status/` record test results. No Forge file marks anything **Verified** for this work, so no row below says Verified. Statuses are Quill's reading of the files linked in each row. When unsure, the lower status is used.

Related: [departures.md](departures.md) (where we differ from the worked example, and why) and section 12 below, "Findings for Orion" (gaps and risks, with a minimal recommendation each; nothing is decided there). References like "F3" mean those findings.

## 1. Sources (X1: owner materials received 2026-11-24; reconciliation complete)

The three owner files are **owner-supplied, not in repo**. They were read from Natty's local machine and are not copied into this repository. Cite them by the abbreviations below.

| Abbrev. | Source | How it was read |
|---|---|---|
| **CV** | Owner-supplied course page (not in repository), "[course section redacted] > Assignments > Final Exam", Fall Term 2026, captured 2026-11-24. | Image, read directly. |
| **FE** | "Computer Vision Final Exam" (PDF, 34 pages). A printout of the professor's guide at `https://cvfinal-doc-scanner.netlify.app/guide/`, printed 11/24/26 9:00 PM. Owner-supplied, not in repo. Cited as "FE p.N" (printed page N of 34) and by Step number. | Text and screenshots read directly. |
| **MC** | "The Browser Is the Computer: Computer Vision course Masterclass" (PDF, 10 slides, Dr. Ernesto Lee). Owner-supplied, not in repo. Cited as "MC slide N". | Slides are images; read visually. Small text could have been misread. |
| **NB** | Natty's confirmed details and reconciliation requirements, chat 2026-11-24, relayed by Orion. | As relayed. |
| **Brief / Record** | Implementation brief section 18 and the [milestone record](../milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md). | Project files. |

Natty's confirmed details, as relayed (quoted):
- "Computer Vision course, Introduction to Computer Vision; Due December 5, 2026, 11:59 PM; Canvas value 300 points; detailed rubric 100 points: Live application 20, OpenCV.js 20, WebAssembly 15, IndexedDB 15, Agent team 20, Knowledge and research 10; Submission: live Netlify URL and GitHub repository link."

Checks made while reading:
- CV and FE agree with NB on the due date (CV: "Dec 5 by 11:59pm", 300 points) and on the rubric weights (FE p.33). CV does not show the year; "Fall Term 2026" does appear.
- CV says "The deliverable is the URL to netlify". FE p.1 and p.32 (Step 13) say to submit the Netlify URL **and** the GitHub repository link. NB confirms both. The Canvas page does not mention the repository, so submit both.
- A read-only fetch of the live guide (summary only) agreed with FE on the requirements list and the rubric, with one error: the summary said DevTools visibility is not a graded item. The raw text (FE p.33, rubric row IndexedDB) says "visible in DevTools". **The raw PDF is followed.** The earlier open question about mismatched section numbers is explained: the guide has 13 steps and the Requirements list is in Step 13 (FE p.32 to 33).
- Not checked: whether the live guide has changed since the printout time.
- The Canvas line "use the steps outlined here" points to the guide link and the Masterclass PDF. The Requirements list and rubric (FE p.32 to 33) are the only statements of what is graded. The Masterclass is a slide deck with no grading statements.

## 2. How to read the tables

**Category** (exactly one per row):
- **Explicit graded**: stated in the Requirements list (FE p.32 to 33), the rubric (FE p.33), or Canvas/NB submission details.
- **Worked-example detail**: how the professor's Smart Document Scanner example did something. We may adapt it. Not required unless a row says it is also explicit.
- **Instructional exercise**: teaching content or practice tasks (Masterclass slides, the guide's "Good to know" and hang-fix steps). Not graded as written.
- **Optional**: nice to have.
- **Guardian-specific**: decided for this product (brief, ADRs, Natty's decisions).

**Status** values: **Not started**, **In progress**, **Implemented** (built, no recorded test), **Tested** (Forge recorded results; always stated as passed, failed or incomplete; never implies success on its own), **Verified** (Forge marked it; link required; none yet), **n/a** (information or guidance, nothing to build).

**Evidence** names files. A link is not a claim that the item passed: read the file. "Earlier reading" means a status file Quill read in the previous checklist and did not re-read in this task.

As of this writing Sage's application build and Forge's C2 harness revision are in progress, so everything in the live UI is at most **Implemented** and untested.

## 3. Explicit graded requirements

### 3.1 Submission and logistics

| ID | Requirement | Category | Source | Current evidence | Status | Remaining work |
|---|---|---|---|---|---|---|
| S1 | Due Dec 5, 2026, 11:59 PM. Canvas value 300 points; the detailed rubric totals 100. Submission types: text entry, website URL, or file upload. | Explicit graded | CV; NB; FE p.33 | None needed. | n/a | How 100 rubric points map to 300 Canvas points is not stated in any source. |
| S2 | Come up with your OWN use case. | Explicit graded | CV; FE p.33 "Pick your own use case" | ScamShield is the use case ([ADR-0001](../adr/0001-scamshield-mvp-architecture.md), Accepted; a decision, not a built feature). | In progress | Application build and its Forge evidence (see section 3.2). |
| S3 | Submit the live Netlify URL. | Explicit graded | CV; FE p.1, 32 (Step 13); NB | Nothing deployed. | Not started | Deployment is a human gate (Natty's separate "yes"). See findings F5, F6. |
| S4 | Submit the GitHub repository link. | Explicit graded | FE p.1, 32; NB | Work is on branch `feat/mvp-core`; nothing pushed. | Not started | Push and merge are human gates. See F5. |

### 3.2 Requirements list and rubric rows (FE p.32 to 33)

Rubric weights are the rubric's. They do not predict our score.

| ID | Requirement | Category | Source | Current evidence | Status | Remaining work |
|---|---|---|---|---|---|---|
| R1 | **Live app (20).** One app, live on Netlify, opens in Chrome and works without errors. | Explicit graded | FE p.32; rubric p.33 | `netlify.toml` (publish `public`, no build command). C2 baseline on the old UI: [REVIEW, not PASS](../status/2026-11-24-c2-network-check-baseline.md). No deployment. | Not started | Deploy (gate). Forge Chrome run on the live URL, including a console-error check. F5, F6, F7. |
| R2 | **OpenCV.js (20).** Real, visible computer vision that fits the use case (guide examples: edges, contours, perspective warp, thresholding, face or object detection). | Explicit graded | FE p.32; rubric p.33 | Pipeline: `public/js/extraction/opencv-worker.js`. Earlier reading: Tested, incomplete (INCONCLUSIVE and REVIEW items) in [smoke test](../status/2026-11-22-opencv-local-smoke-test.md) and [Tier 1 evidence](../status/2026-11-22-tier1-verification-evidence.md). Vera's wave 1 report: all computer vision outputs already reach the main thread (milestone record, handoff log; analysis, not test evidence). | In progress | The live UI must visibly show what OpenCV.js did (processing steps, QR outline), not only the text signs. Sage is building it. Forge to confirm in Chrome. See F3. |
| R3 | **WebAssembly: OpenCV.js loads once and its readiness is awaited.** | Explicit graded | FE p.32; MC slide 6 ("wait for image + runtime readiness") | `opencv-worker.js` loads once with a 30 s init timeout and a 5 s page-side margin (`public/js/extraction/index.js`). | Implemented | Earlier reading: smoke-test init-watchdog items passed; not re-verified in the new UI. Forge to record in Chrome. |
| R4 | **WebAssembly: heavy work in a Web Worker; the page does not freeze.** | Explicit graded | FE p.32; rubric p.33; MC slide 4 | Worker exists (`new Worker(...)` in `public/js/extraction/index.js`). No recorded test measures page responsiveness. | Implemented | Forge responsiveness measurement in Chrome (the guide's own example measured the longest gap between screen updates; FE p.22). |
| R5 | **WebAssembly: every `cv.Mat` is deleted.** | Explicit graded | FE p.2, 32; MC slide 7 | `opencv-worker.js` tracks allocations and calls `.delete()` in try/finally (code comments and structure). Earlier reading: Mat lifecycle items were REVIEW with low sensitivity. | Implemented | Forge leak check with a working control (example exists: `knowledge/forge/examples/02-mat-tracker-leak-control/`, untested). |
| R6 | **IndexedDB (15).** Saves the user's results; they are still there after a refresh. | Explicit graded | FE p.32; rubric p.33 | Schema v2 by Nexus. Forge runtime record, 2026-11-24: [storage v2 runtime verification](../status/2026-11-24-storage-v2-runtime-verification.md). Relevant checks: UI-SAVE-S2, UI-SAVE-S3 (real scans, explicit Save, exactly 10 keys, no OCR text, URL, QR or file name in browser storage), UI-PERSIST-RELOAD and UI-PERSIST-REOPEN (records present after a reload and after a browser restart, same profile), T1, T2: all PASS. Earlier v1 module checks: [UI and storage verification](../status/2026-11-21-mvp-ui-storage-verification.md), passed with REVIEW items. | **Tested (mixed: the storage checks listed here passed; the file as a whole is not marked verified)**. Forge's totals for run 1: 79 PASS, 1 FAIL (a defect in Forge's own check, corrected and rerun to PASS), 6 REVIEW, 4 INCONCLUSIVE, 1 NOTRUN. Chrome 158 headless only; Edge NOTRUN. Not Verified. | Remaining storage verification Natty approved: a QR-containing scan **with Save** (the earlier QR scan was not saved). Edge run. Storage approach versus rubric: see section 7. |
| R7 | **IndexedDB: the app has a "Reset app data" button, and it works.** | Explicit graded | FE p.32; rubric p.33; NB | Wording approved by Natty (third decision set). Strings appear in `public/js/ui/copy.js`, `public/assessments.html`, `public/js/storage/index.js`. Forge, same file as R6: T10a, T10b, Q4c, T10-ui, T12-after-reset, T11m, T11-ui (Reset deletes only the `scamshield` database, readable and unreadable records together; the appearance key and unrelated storage stay; a blocked Reset says nothing is confirmed deleted): all PASS. Observation O5: bytes of deleted data can remain in the browser's own files (a limitation; see section 12a). | **Tested (passed for the checks listed; not marked verified)** | Edge not run. Scope differs from the guide's: see [departures.md](departures.md) D4. |
| R8 | **IndexedDB: saved data is visible in Chrome DevTools.** | Explicit graded | Rubric p.33 (IndexedDB row). Not in the Requirements list (FE p.32). | Method: [chrome-devtools-inspection.md](../research/chrome-devtools-inspection.md) (background reading, summary-only source). The storage evidence file inspects IndexedDB through scripted browser APIs; it does not contain a DevTools, Application, IndexedDB record. No Forge record. | Not started | Natty approved (fourth set) that Forge preserves grader-facing evidence of persistence, saved fields and Reset behaviour in Chrome DevTools. Pending. F7. |
| R9 | **Knowledge and research (10).** A `docs` folder with your research, with real notes and sources. | Explicit graded | FE p.32; rubric p.33 | [docs/research/](../research/README.md): six notes plus a human-factors gap note. Sources summary-only and marked [UNCONFIRMED]. | In progress | Five research topics: see R10. |
| R10 | **The five research topics** (Step 4: "keep the five research questions"): (1) OpenCV.js functions and loading/readiness; (2) how WebAssembly makes it fast, why Mats must be deleted, Web Worker use; (3) IndexedDB versions, transactions, storage limits; (4) serving OpenCV.js and its WebAssembly on Netlify (size, MIME types, caching headers); (5) why a browser app hangs (stuck worker, blocked upgrade, memory) and the DevTools fix (Application, IndexedDB, Storage, Clear site data). | Explicit graded (Step 4 instruction plus the Knowledge rubric row; the guide's example output is worked-example detail) | FE p.7 (Step 4 prompt and "keep the five research questions"); rubric p.33 | See the topic table below. | In progress | Topics 2, 4, 5 look thin or are only in knowledge folders. F9. |
| R11 | **Agent team (20).** `.claude/agents` with an orchestrator, an OpenCV.js expert, a WebAssembly expert and an IndexedDB expert at minimum, plus sensible others. | Explicit graded | FE p.5, 32; rubric p.33 | 11 agent files. Orion, Vera, Atlas, Nexus fill the four roles ([roster](../agents/roster.md)). Forge: [Tested, structural checks passed; runtime loading not observed](../status/2026-11-24-governance-amendment-2-verification.md). | Tested (passed, structural only) | Nothing required by the sources beyond the roles. File names are not required (see W2). |
| R12 | **`.claude/skills`; skills, models and personalities for each agent.** | Explicit graded | FE p.32; rubric p.33 | 10 skills. Models and personalities are in each agent file and the roster. Same Forge file as R11. | Tested (passed, structural only) | Optional: a "why this model" column (W3, F10). |
| R13 | **A knowledge folder for each agent, with docs and examples** (real notes with sources, and worked examples). | Explicit graded | FE p.13, 32; rubric p.33 | Nine agents have `docs/` and `examples/` with content (examples labeled untested). **Sable and Wren: `docs/README.md` and `examples/README.md` each say "Planned — no notes/examples yet."** [Structural check passed](../status/2026-11-24-knowledge-migration-verification.md); content accuracy is not tested. | In progress | Sable and Wren content. Examples unrun. Sources summary-only. F9. |
| R14 | **Built through the orchestrator**, and the orchestrator's summary of who did what is in the repo or README. | Explicit graded | FE p.33; rubric p.33 | The [milestone record handoff log](../milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md) (section 7) lists who handed what to whom. Orion has no write tools, so Quill records Orion's stated entries. The README has no such summary and is out of date. | In progress | A short end-of-milestone summary in the repo or README. F8. |
| R15 | **A Resources page** listing every link the project relies on (official docs, the GitHub repo, the guide), linked from the app. | Explicit graded | FE p.20 (Step 9 prompt), p.33 | `public/resources.html` exists, linked from About and every footer (the footer links are in each page). It currently lists one link (WCAG 2.2) and "To be added" placeholders. Implemented by Sage per D1; untested. | In progress | Fill the list. See section 6 and F2. |
| R16 | **Everything is pushed to the main branch** (also "all on main" in the Knowledge rubric row). | Explicit graded | FE p.33; rubric p.33 | Branch `feat/mvp-core`; many files uncommitted; nothing pushed. | Not started | Commit, push, merge: each a human gate. F5. |
| R17 | **Chrome verification of the live app.** Open the URL in Chrome; OpenCV.js loads; analysis works; saved results are there after a refresh. | Explicit graded (rubric: "opens in Chrome ... works without errors"); the method is Step 11 (instructional) | Rubric p.33; FE p.24 to 26 (Step 11) | Forge's harness uses Chrome (C2 baseline). No run on the new UI or a deployed URL. | Not started | After build and deploy. F7. |
| R18 | **Netlify deployment** as a static site. | Explicit graded | FE p.1, 32; Step 10 (FE p.22 to 24) | `netlify.toml`; ADR-0002 (CSP) is Proposed; no headers set. | Not started | Gates and deployment-readiness: F6. |

### Rubric summary

| Area | Points | Rows | Standing (no score predicted) |
|---|---:|---|---|
| Live app | 20 | R1, R17, R18, S3 | Not started. |
| OpenCV.js | 20 | R2 | In progress. Pipeline Tested, incomplete; visible UI step is being built. |
| WebAssembly | 15 | R3, R4, R5 | Implemented. Earlier tests incomplete; no responsiveness test. |
| IndexedDB | 15 | R6, R7, R8 | Tested for save, persistence, Reset (checks listed in R6 and R7 passed; not marked verified; Edge not run). No DevTools record yet. |
| Agent team | 20 | R11, R12, R14 | Tested (structural only). Orchestrator summary not in repo. |
| Knowledge and research | 10 | R9, R10, R13, R16 | In progress. Sable and Wren folders empty; nothing on main. |

### Research topics (R10), status per topic

| Topic | Where covered now | Status | Gap, as far as Quill checked |
|---|---|---|---|
| 1. OpenCV.js functions; loading and readiness | [opencv-js-feasibility.md](../research/opencv-js-feasibility.md); `knowledge/vera/docs/01`, `02` | In progress | Not checked that the note lists the functions ScamShield uses. |
| 2. How WebAssembly makes it fast; why Mats are deleted; Web Worker | `knowledge/vera/docs/01`; `knowledge/atlas/docs/01`; feasibility note section 3.5 | In progress | No single research note in `docs/research/` on this topic. |
| 3. IndexedDB versions, transactions, storage limits | [indexeddb-basics.md](../research/indexeddb-basics.md); `knowledge/nexus/docs/01` to `03` | In progress | Not checked that storage limits (quota) are covered. Source summary-only. |
| 4. Serving OpenCV.js and WebAssembly on Netlify: size, MIME types, caching headers | [netlify-static-hosting.md](../research/netlify-static-hosting.md); `knowledge/atlas/docs/02` | In progress | A search of the Netlify note found no mention of MIME type, `Cache-Control` or file size. Atlas doc 02 has some such mentions (not read in this task). |
| 5. Why the app hangs; DevTools fix (Application, IndexedDB, Storage, Clear site data) | [chrome-devtools-inspection.md](../research/chrome-devtools-inspection.md); [reset design proposal](../storage/reset-design-proposal.md) | In progress | No note on hang causes (stuck worker, blocked upgrade, memory). Not checked whether "Clear site data" is covered. |

## 4. Worked-example implementation details (we may adapt; not required unless stated)

| ID | What the example did | Category | Source | How Guardian Suite handles it | Status |
|---|---|---|---|---|---|
| W1 | Use case: Smart Document Scanner. Saves scans automatically as image Blobs (original and result). | Worked-example detail | FE p.7, 19 (Steps 4, 9); MC slide 8 (`imageBlob`, `edgesBlob`) | Different use case and storage. See [departures.md](departures.md) D1 to D3. | Guardian-specific (decided) |
| W2 | Agent files named `orchestrator.md`, `opencv-expert.md`, `wasm-expert.md`, `indexeddb-expert.md` (a "Check it worked" hint). | Worked-example detail | FE p.12 | The requirement is the four **roles** (FE p.5, 32), not file names. Ours are `orion.md`, `vera.md`, `atlas.md`, `nexus.md`, mapped in the roster. Renaming needs a Natty-approved governance session and is not suggested. | Implemented |
| W3 | `docs/expert-roster.md`, `docs/agent-brains.md` (table: agent, name, model, why this model, personality, knowledge folder), `docs/handoff-log.md`. | Worked-example detail | FE p.10, 17, 22 | [docs/agents/roster.md](../agents/roster.md) has models, personalities, skills, knowledge folders (no "why this model" column). The handoff log is in the milestone record. | Implemented (different names) |
| W4 | Roster included a meta-agent and Apple-style UI and UX designers (personas Sable and Wren). | Worked-example detail | FE p.10 to 11 | See [departures.md](departures.md) D6, D7. | Guardian-specific |
| W5 | "Before you answer" section in each agent file: read the knowledge folder first. | Worked-example detail | FE p.13 to 14, 16 | Every agent file has a read-knowledge step (roster notes). | Implemented |
| W6 | "Include two sample photos in the repo." | Worked-example detail | FE p.20 | One synthetic demonstration image approved (Natty, X5); Vera is producing it (handoff log). Samples cannot be saved (Natty). | In progress |
| W7 | `netlify.toml` with publish `.`, empty build command, `.wasm` headers and caching. | Worked-example detail | FE p.20, 23 | Publish `public`; no build; no headers yet (ADR-0002 Proposed). See D10. | Implemented (partial) |
| W8 | "Opus 5.5 with Medium effort for every step (not Fable). Use Google Chrome." | Worked-example detail (an instruction in the "Model and browser" box; not in the Requirements list or rubric) | FE p.2, 5 to 6 | See section 12a, item 4 (what the text says, what it applies to, and which settings are substantiated). | n/a (see 12a) |
| W9 | One question to the orchestrator; experts run in parallel; push to main at each step. | Worked-example detail | FE p.19 to 20 | See D8. | Guardian-specific |
| W10 | Reset app data deletes the whole database. | Worked-example detail | FE p.27 | Reset scope differs (D4). | Guardian-specific |
| W11 | Database `docscanner`, stores `scans`, `history`, `settings`; version 2. | Worked-example detail | FE p.3, 29 | Own database and stores per the [storage inventory](../storage/inventory.md) and [schema v2 proposal](../storage/schema-v2-proposal.md). | Implemented (untested) |
| W12 | Library grid, webcam capture, rename, download, delete with Undo, B&W/Grayscale toggle. | Worked-example detail | FE p.25 to 27 | Not required. Not planned except where the brief says so. | n/a |
| W13 | Hang-fix table: 30 s worker restart; blocked-upgrade advice; Reset app data. | Worked-example detail | FE p.31 to 32 | Our timeouts differ (30 s init plus 5 s margin; 60 s processing). Blocked-connection handling exists in `public/js/storage/db.js` (untested). A user troubleshooting page is a later Quill task. | Implemented (untested) |
| W14 | Deploy by importing the GitHub repository in Netlify. | Worked-example detail | FE p.22 to 24 | Connecting Netlify to GitHub is a human gate. F6. | Not started |

## 5. Instructional exercises (Masterclass and guide teaching content)

| ID | Item | Category | Source | Current position | Status |
|---|---|---|---|---|---|
| M1 | **Offline reopening through a service worker and cached assets.** Slide 2: "Offline reopening needs cached code." Slide 9: "Service worker + Cache API: HTML, JS, WASM assets. Cache first; then reopen offline." "Initial delivery may be online. Offline needs cached dependencies." Slide 10 mission: "Test offline." | Instructional exercise | MC slides 2, 9, 10 | **Not an explicit final-exam requirement.** The Requirements list and rubric (FE p.32 to 33) do not mention service workers or offline use. FE mentions service workers only as a Chrome label ("Unregister service workers" in the Clear site data screenshot, FE p.30). The Masterclass is a teaching deck; its slide 10 "mission" belongs to the deck's own Local Vision Notebook example. Our code has no service worker, and the storage and reset documents say none is used. **Not built and not to be built without Natty's approval** (architecture and network-behavior gates). **Decision 2026-11-24 (fourth set): excluded from this milestone** (section 12a). | Not started (excluded by decision) |
| M2 | "Speed: measure it" / "Measure the pipeline, not the slogan": benchmark the whole pipeline, not one call. | Instructional exercise | MC slides 5, 10 | No benchmark recorded. A Forge timing record would also help R4. | Not started |
| M3 | "Storage: export it." | Instructional exercise | MC slide 10 | Not planned. Exporting saved assessments would be a new capability touching stored data. Needs Natty's decision if wanted. | Not started (by design) |
| M4 | Mission: "3 photos. Change a threshold. Save. Reload. Test offline." | Instructional exercise | MC slide 10 | Our nearest equivalents: analyze images, Save locally, reload (R6). ScamShield has no user-adjustable threshold. Offline: see M1. | n/a |
| M5 | "Edges are clues, not understanding." "Build the laboratory, then question its vision." | Instructional exercise | MC slides 6, 10 | Matches the project's signs-not-verdicts rule. No task. | n/a |
| M6 | "Refresh survives is not a permanent backup." IndexedDB is structured storage, not localStorage; transactions; same-origin. | Instructional exercise | MC slide 8 | Consistent with the storage design (no localStorage for results). No task. | n/a |
| M7 | "You may be asked to explain your team" (why no database administrator or backend developer). | Instructional exercise | FE p.11 | Answered in the roster ("Why there is no backend or database administrator"). Not a deliverable. | Implemented |
| M8 | DevTools hang recovery steps: Inspect, Application, IndexedDB, Storage, Clear site data. | Instructional exercise (the rubric's "visible in DevTools" is R8) | FE p.27 to 30 | See R8, R10 topic 5. | Not started |

## 6. Resources page (R15): what it must contain

Quill's reading against D1 (Natty: "Implement dedicated How it works and Resources pages, accessible from About and the footer. Include the required GitHub repository and assignment guide links in Resources."): a dedicated page reached from About and the footer meets the form the requirement asks for ("a Resources page ... linked from the app"; FE p.20, 33). **The gap is content, not structure.** The current `public/resources.html` has one project link and "To be added" notes, which would not satisfy "listing every link the project relies on". The About page alone would not satisfy it: its Resources section is only a pointer (`public/about.html`) with no links.

Required content (the guide gives no further specification, FE p.20):

| Entry | Link status | Notes |
|---|---|---|
| The assignment guide: `https://cvfinal-doc-scanner.netlify.app/guide/` | URL known (FE p.1) | D1 requires it. Plain curated link. |
| The project's GitHub repository | **URL not yet known; owner-supplied, pending** | D1 requires it. No repository is published yet. Do not guess a URL. |
| OpenCV.js official docs: `https://docs.opencv.org/4.13.0/d5/d10/tutorial_js_root.html` | URL taken from FE p.7 | Our vendored file is recorded as 5.1.0 (version unverified; `public/vendor/README.md`). Link the docs version we rely on; confirm with Atlas. |
| WebAssembly: `https://webassembly.org/` and MDN's WebAssembly pages | FE p.7 | |
| IndexedDB: MDN `https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API` | FE p.7; also source Q5 | |
| Chrome DevTools, IndexedDB: `https://developer.chrome.com/docs/devtools/storage/indexeddb` | FE p.7; source Q8 | |
| Netlify docs (file-based configuration, headers) | Sources Q6, Q7 | |
| Claude Code docs: subagents and skills (`https://code.claude.com/docs/en/sub-agents`, `.../skills`) | FE p.11 | The team was built from these. |
| Tesseract.js (and any other library actually used) | Not recorded here | Take from the vendor README and `knowledge/*/sources.md`. |
| WCAG 2.2 (already present) | Present | |
| Scam help from official public bodies (existing placeholder) | To be added after checking | Product-specific; separate from the rubric. |

Rules that apply (from the safe-plain-text-rendering skill and D1): curated links are the only clickable links; `rel="noopener noreferrer"`; links found in user images are never links. Copy on this page must not make privacy claims. A sweep of every agent's `knowledge/<agent>/sources.md` is the practical way to meet "every link the project relies on"; Quill has read only its own.

## 7. Storage approach versus the actual rubric

Quill's reading; Orion and Natty decide. The approved storage schema is not expanded by anything here.

- **What the sources require.** "IndexedDB saves the user's results, and they are still there after a refresh. The app has a Reset app data button." (FE p.32). Rubric: "Results persist after a refresh; Reset app data works; visible in DevTools" (FE p.33).
- **What the sources do not require.** Saving original images, processed images or Blobs is not in the Requirements list or the rubric. It appears only in the worked example's Step 4 and Step 9 prompts (FE p.7, 19, "image Blobs") and in the Masterclass's own example (MC slide 8). The word is "results".
- **Our approach.** Structured assessment results, saved only on an explicit Save, without original images, raw OCR text or QR payloads (storage inventory and schema v2 proposal; Natty's decisions). A saved assessment is the product's "result". On the text of the rubric this is a reasonable fit.
- **Where the rubric could still bite** (risks, not findings of failure):
  1. A grader who analyzes an image and refreshes will find nothing saved, because Save is explicit. Samples cannot be saved (Natty). The grader needs to know to use their own image and press Save. F4.
  2. "Visible in DevTools" needs a Forge record showing our records in Application, IndexedDB. R8.
  3. Reset keeps the appearance preference (approved); in-app wording must say so. D4.
  4. A grader comparing with the example may look for image Blobs. [departures.md](departures.md) D2 explains the difference.
- **Instructor confirmation.** The earlier note (I3) was Natty's reading. The supplied text supports it, but no source states the instructor's view of image storage. Natty may ask the instructor if he wants certainty.

## 8. Instructor clarifications and earlier notes, checked against the owner materials

Natty asked that previously documented clarifications be incorporated "where supported by evidence". None of these four appears as an instructor statement in the three owner files. Each is checked against the text.

| ID | Earlier note | Supported by the owner materials? | Status |
|---|---|---|---|
| I1 | Claude Desktop is an acceptable, instructor-recommended workflow (brief 18, as relayed). | **Not supported by these files.** FE says the student needs "Claude Code at claude.ai/code" (FE p.1, 3). No mention of Claude Desktop. Stays "as relayed by Natty"; not an evidence-backed clarification. | n/a (guidance); kept with this caveat |
| I2 | The currently approved OpenCV.js version is acceptable. | **Consistent, not stated.** No source requires a specific OpenCV.js version. The guide's own example vendors 4.12.0 while citing 4.13.0 docs (FE p.15, 22). Our file is recorded as 5.1.0, version unverified. | n/a (guidance) |
| I3 | Image Blob storage belongs to the worked example; for ScamShield the result is the assessment. | **Supported by the text** (section 7), but not as an instructor quote. | n/a (interpretation) |
| I4 | The professor's actual requirements take precedence over the worked example. | **Supported.** FE p.7 ("Change the use case to your own ... but keep the five research questions"), p.33 ("You may use it, but you will learn more with your own"), p.34 ("Your agents, names and results will differ"). | n/a (rule) |

## 9. Guardian Suite product requirements

Condensed. Full acceptance criteria are in brief section 19. Only items that matter for the academic rows or honest status are listed. Nothing here is Verified.

| ID | Requirement | Source | Current evidence | Status |
|---|---|---|---|---|
| P1 | Analysis engine stays frozen; eight file hashes unchanged. | Brief 15; record section 3 | Forge [milestone-start check](../status/2026-11-24-milestone-start-frozen-hash-check.md): PASS, 8 of 8 match (per handoff log). End-of-milestone recheck still to come. | Tested (passed at start); end check pending |
| P2 | Dedicated How it works page, from About and the footer. | Record D1 | `public/how-it-works.html` exists; content not reviewed by Quill. | In progress (Sage) |
| P3 | Dedicated Resources page (see section 6). | Record D1 | `public/resources.html` exists; content incomplete. | In progress (Sage) |
| P4 | Warm & Wise identity, light and dark. | Brief 6, 19; CLAUDE.md | Sable and Wren specifications; build in progress. | In progress |
| P5 | Select, preview, replace and analyze an image; actual assessment shown. | Brief 19 | Engine fixture runs, Tested, passed: [run 5](../status/2026-11-24-analysis-engine-fixtures-5.md), [S7 rerun](../status/2026-11-24-analysis-engine-s7-rerun.md). Fixture pass rates are not real-world accuracy. UI in progress. | In progress |
| P6 | Untrusted OCR/QR text as plain text; extracted links not clickable. | CLAUDE.md; brief 19 | Earlier UI checks Tested, partly passed (earlier reading). Re-test needed on the new UI. | In progress |
| P7 | Network behavior verified (no third-party requests). | Brief 19; record, second decision set | Baseline on old UI: [REVIEW](../status/2026-11-24-c2-network-check-baseline.md). Harness revision interrupted, no evidence file yet. No public statement about where images stay until verified. | In progress |
| P8 | Actual computer vision outputs visible in the UI. | Brief 11.6, 19 | Vera and Atlas: no frozen-file change needed (analysis, not test evidence). Sage building. | In progress |
| P9 | Explicit Save, schema v2, history, delete one, Reset, appearance preference kept. | Brief 19; record D2 | Forge: [storage v2 runtime verification](../status/2026-11-24-storage-v2-runtime-verification.md) (UI-NOAUTO, UI-SAVE-S2/S3, UI-PERSIST-*, UI-DELETE-ONE, UI-UNDO, T10-ui, T12-ui, T12-after-reset: all PASS). Two cipher-review passes (Blocking: no; saved as review (security review retained privately) and follow-up (security review retained privately); security reviews, not test evidence). | **Tested (passed for the checks listed; not marked verified)**. Edge NOTRUN; QR-with-Save, blocked-loading timeout (Forge observation D1) and DevTools evidence still to come. |
| P10 | Accessibility targets (WCAG 2.2 AA, a target, not a claim). | Brief 12, 19; D3 | No test run. axe-core approved (test-only), not yet obtained. | Not started |
| P11 | Exact privacy wording approved by Natty before acceptance. | Record D4 | Open. Waiting on Forge's network and storage verification. | Not started |
| P12 | cipher-review pass for security-sensitive changes. | CLAUDE.md | Storage done (above). Not yet for the new UI. | In progress |
| P13 | Deployment readiness (assets, licences, ADR-0002 and CSP, Netlify behavior). | Brief 17E, 19 | ADR-0002 Proposed. | Not started |
| P14 | Q4 Option A: unreadable records excluded, counted, disclosed; Reset is the only removal path in the MVP; Option B mandatory before full release. | Record, third decision set | Decision recorded. Nexus retains the MVP implementation. Forge, [storage v2 runtime verification](../status/2026-11-24-storage-v2-runtime-verification.md): Q4a, Q4c, Q4-ui, Q4-ui-all all PASS (excluded from the list, count exact, disclosed, nothing auto-deleted, only Reset removes them). | **Tested (passed for the checks listed; not marked verified)** |

## 10. Optional enhancements

| ID | Item | Source | Status |
|---|---|---|---|
| O1 | Polished presentation after the required parts are secure. | Brief 18 | Not started |
| O2 | User guide, FAQ and troubleshooting page. Must agree with in-app text. | Quill scope | Not started |
| O3 | README "who built what" and how the build was run. This also supports R14. | X4 | Not started |
| O4 | Record the logo's AI-assisted origin in the academic acknowledgments. | Record section 6 | Not started |
| O5 | "Resume-worthy" polish ("something you can add to your resume"). | CV | n/a (guidance) |
| O6 | **Prioritized enhancement (Option B):** link individual findings to reliably located regions of the original image. Vera's read-only estimate, as relayed by Orion: about 1.5 to 2 days for link matching. Revisit only after the core MVP, academic requirements, security verification and deployment readiness are complete. | Milestone record, fifth set | **Planned, not authorized for implementation.** |
| O7 | **Future-product goal:** explore interactive annotations that connect findings to regions of the original image, supporting the educational mission and progressive disclosure. Phrase and password signs were deferred in Vera's assessment. | Milestone record, fifth set | **Planned (exploration only).** No schedule. |

## 11. Open items

| ID | Item | Status | Who decides |
|---|---|---|---|
| X1 | Original assignment text. | **Owner materials received 2026-11-24; reconciliation complete.** Limits: Masterclass text read from images; the live guide was not re-checked after the printout time. | Closed |
| X2 | Instructor view of image Blob storage. | Text supports the reading (section 7); no instructor statement exists in the files. Optional: Natty asks. | Natty |
| X3 | File names the guide expects. | Resolved: roles, not file names, are required (W2). Documented mapping stays. | Closed |
| X4 | README should state how the build was run. | Now tied to R14, which is explicit and graded. See F8. | Orion, Natty |
| X5 | Sample images. | Natty approved one synthetic demonstration image. In progress (W6). | Closed (decision) |
| X6 | `docs/agents/skills-proposal.md` and `agent-file-change-proposal.md` describe the 2026-11-21 nine-agent state. | Status notes were added to them on 2026-11-24 (milestone record handoff log). Not re-checked here. | Orion |
| X7 | Sources summary-only and [UNCONFIRMED]; examples untested. | Open. R13, F9. | Orion, Forge |
| X8 | Deadline and submission format. | Resolved by CV and NB (S1, S3, S4). | Closed |

## 12. Findings for Orion

Requirements that may be missing or at risk. Quill does not decide any of these. Items marked **Needs Natty** touch a human gate or a material decision. Each recommendation is the smallest step Quill can see.

| ID | Finding | Rows | Minimal recommendation | Needs Natty? |
|---|---|---|---|---|
| F1 | **Service worker and offline use.** Taught in the Masterclass (slides 2, 9, 10) but absent from the Requirements list and rubric (FE p.32 to 33). Classified as an instructional exercise (M1). The risk is small but real: the Canvas page links the Masterclass, and slide 10 says "Test offline." | M1 | Do not build. State plainly in the README and How it works (without privacy claims) that offline reopening is not part of this version. If Natty wants certainty, he can ask the instructor. If offline is ever wanted it needs an ADR first, and it touches several approved rules: the Cache API and service worker registrations would have to be cleared by Reset, ADR-0002 (CSP, workers) is still Proposed, network tests would need updating, and `nexus.md` forbids user data in caches. | Only if Natty wants offline, or wants to ask the instructor. |
| F2 | **Resources page content.** The dedicated page (D1) satisfies the form. It does not yet satisfy the content: one link and "To be added" placeholders. The GitHub repository URL does not exist yet. Placeholder text on the deployed page would look unfinished to a grader. | R15, section 6 | Sage fills the list in section 6 once the repository URL is supplied; Quill sweeps every `knowledge/<agent>/sources.md` for the full list. Until the repo URL exists, say so only in the repository, not in a shipped placeholder. | Natty supplies the GitHub URL. |
| F3 | **"Real, visible" computer vision.** ScamShield's visible output is mostly OCR text and rule-based signs. OCR is Tesseract, not OpenCV.js. A grader needs to see OpenCV.js doing something: processing steps and the QR outline. | R2, P8 | Confirm the processing-steps view is in Sage's build and labelled as computer-vision steps. Forge records, in Chrome, that those images appear. How it works should say what OpenCV.js does here. | No. |
| F4 | **Grader path to "persists after refresh".** Save is explicit, and samples cannot be saved (Natty's decisions). A grader who analyzes the demo, refreshes, and finds an empty history may mark IndexedDB down. | R6, R7, section 7 | Add a short "quick check for graders" to the README: analyze your own image, choose Save locally, refresh, open My assessments, then DevTools. Orion to ask Natty whether it may say that downloading the demo file and uploading it counts as "your own image". Do not change the schema or the sample rule. | Yes, for the wording of that last point. |
| F5 | **Repository on main.** Work is on `feat/mvp-core` with many uncommitted files. The guide and rubric ask for everything on main. Also: the remote was recorded earlier as empty and private (earlier checklist, from the handoff), so a grader may not be able to open it. Also: `docs/status/` holds security reviews, and project rules say not to publish unfixed security issues without Natty's approval. | R16, S4 | Plan the sequence now: commits, push, merge to main (each a separate gate); decide visibility; before the repo is reachable, Orion has Forge/Cipher check whether any saved review describes an unfixed issue. Include a final check that the required folders exist on main. | **Yes** (commit, push, merge, visibility, review publication). |
| F6 | **Netlify deployment.** Nothing deployed. Guide Step 10 deploys from GitHub (a connection gate); Netlify also accepts an uploaded folder (visible in FE p.22) which still needs a deploy approval. ADR-0002 (CSP for OpenCV.js) is Proposed, and `netlify.toml` sets no headers. The guide itself notes that a strict CSP breaks OpenCV.js (FE p.22). Our vendored files include several large Tesseract and OpenCV assets whose sizes Quill did not measure. Submit our own site address, not the professor's example (`cvfinal-doc-scanner`), which the Canvas page also links. | R1, R18, W14, P13 | Orion lists the gates in order: ADR-0002 decision, header file, deploy method, site name. Atlas records asset sizes. Forge reruns the network and Chrome checks against the deployed URL (Natty already asked for this). | **Yes** (deploy, Netlify and GitHub connection, CSP). |
| F7 | **DevTools and Chrome evidence.** "Visible in DevTools" and "opens in Chrome ... without errors" are rubric text. No Forge record exists for either. | R1, R8, R17 | Forge adds: a console-error capture, and a DevTools, Application, IndexedDB record of one synthetic saved assessment (screenshot of synthetic data is fine). Quill then adds a "how to inspect" note to the README, linking that file. | No. |
| F8 | **README is out of date, and the orchestrator summary is missing.** The README still says "Pre-implementation. No application code exists", lists nine specialists (no Sable or Wren), and lists the Resources page as not done. The rubric asks for the orchestrator's account of who did what in the repo or README (FE p.33). | R14, X4 | A Quill task near the end: refresh the README from final Forge evidence, and add a short "who did what" section from the handoff log (Orion states, Quill writes). Not in this task's scope. | No (privacy wording in it needs Natty). |
| F9 | **Knowledge and research gaps.** `knowledge/sable` and `knowledge/wren` say "Planned — no notes/examples yet" for both docs and examples, but FE p.13 and the rubric ask for notes, sources and examples for every agent. Research topics 2, 4 and 5 look thin (section 3.2 table). Examples elsewhere are unrun and sources summary-only. | R10, R13, X7 | Orion assigns Sable and Wren one sourced note and one small worked example each (documents, in their own folders). Quill writes short notes for topics 4 and 5 if Orion wants them (small; not a new research effort). Whether Forge may run the examples depends on the approved test scope. | Only if running examples is outside the brief. |
| F10 | **Roster detail and name collisions.** The guide's roster table has a "why this model" column; ours has none. The guide's example team reuses our names for other roles (Atlas orchestrator, Forge WebAssembly, Quill meta-agent; ours: Atlas WebAssembly, Forge QA, Quill documentation). A grader reading both could be confused. | R12, W3, D6 | Quill adds a "why this model" column to the roster (reasons from CLAUDE.md: Natty-approved models) and one sentence about the name difference. Small edit to a Quill file. | No. |
| F11 | **Model and effort instruction.** FE p.2 says to use Opus 5.5 at Medium effort for every step. Not in the Requirements list or rubric. Which session model and effort were used is not recorded in the repo. **Update 2026-11-24:** Natty stated the current orchestrator session setting; scope of the instruction analysed in section 12a, item 4. Earlier sessions remain unrecorded. | W8 | Natty decides whether to ask the instructor which reading applies. Orion may record the session setting in the milestone record if Natty wants it there. | Only if he wants the instructor's reading. |
| F12 | **Submission details.** Canvas names the URL as the deliverable (CV); the guide and Natty say URL plus repository link. Canvas value is 300 points while the rubric is 100 (scaling unknown). | S1, S3, S4 | Submit both links in the text entry box. No action on points. | No. |

## 12a. Decisions recorded 2026-11-24 (Natty's fourth set)

Source: [milestone record, "Owner decisions, fourth set"](../milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md). These are decisions, not test results.

1. **Structured-assessment storage retained.** Section 7 stands: the saved "result" is the structured assessment, saved only on an explicit Save, without images, raw OCR text or QR payloads. The schema is not expanded. (F4's question about grader-path wording is still open.)
2. **Offline reopening and service workers: excluded from this milestone** (M1, F1). Not built. Say so plainly in the README and How it works, without privacy claims. If ever wanted, it needs an ADR first.
3. **Separate Resources page retained** (R15, section 6). The remaining gap is content (links), not structure.
4. **OpenCV.js, Tesseract OCR and Cipher's assessment logic must be clearly distinguished** (R2, F3, P8). Three different parts do three different jobs: OpenCV.js (computer vision: prepares and improves the image, finds a QR code) feeds Tesseract.js (OCR: reads the words), whose text is then checked by Cipher's assessment logic (fixed rules that look for warning signs). In-app labels and docs should name which one did what. Sage owns the labels and Quill the docs; wording must match. Status: Planned for docs; Sage is applying the labels (fourth-set batch, not yet recorded).
5. **Model and effort instruction (W8, F11; FE p.2).**
   - **What the text says** (quoted in W8 from an earlier raw reading of FE p.2, 5 to 6; not re-read in this task): "Opus 5.5 with Medium effort for every step (not Fable)", in the guide's "Model and browser" box, with "Use Google Chrome."
   - **What it applies to.** The wording says "every step". It does not say "every agent". The guide is addressed to a student driving a Claude Code session, one step at a time (Steps 1 to 13). Three readings are possible: (a) the orchestrator session the student talks to; (b) every agent; (c) the demonstrated workflow only. The guide's own roster has a model column and a "why this model" column (W3, FE p.10), which suggests agents can differ, but the text read does not settle it. **Quill does not choose.** Only the instructor can say. Natty may ask. It is not in the Requirements list or the rubric (W8).
   - **What is substantiated (and only this).**

     | Setting | Source | Status |
     |---|---|---|
     | Current orchestrator session: Opus 5.5 at Medium effort | Natty's own statement in chat, 2026-11-24 (fourth set) | Stated by Natty. Not independently checked by Quill or Forge. |
     | Agent models | `.claude/agents/*.md` frontmatter, read 2026-11-24: `model: opus` for orion, vera, atlas; `model: sonnet` for cipher, cipher-review, forge, nexus, quill, sable, sage, wren. These are the aliases written in the files, with no version number. | Substantiated by the files. CLAUDE.md says Natty approved this split. |
     | Agent effort level | The frontmatter has no effort field. | Not recorded. No claim is made. |
     | Models and effort of **earlier** sessions in this build | No record in the repo | **Not claimed.** Cannot be substantiated from the repo. |
   - **Reading under each option (information only).** If (a): the stated orchestrator setting matches. If (b): eight of eleven agent files name Sonnet, which would not match; the split is approved by Natty in CLAUDE.md. If (c): nothing to match. No conclusion is drawn here.
6. **Storage evidence added** to R6, R7, P9 and P14: Tested, with the passed checks named; not Verified (Forge has not marked it). O2 and O3 (test-plan wording) were corrected in [docs/storage/schema-v2-proposal.md](../storage/schema-v2-proposal.md) section 8.
7. **O5 limitation.** Browser-level data remanence: after Reset, bytes of data written by a test can remain in the browser's own files (one profile, one file, a record written by the test itself). Natty: no forensic secure erasure, and no claim that Reset removes all browser-level traces. The Reset dialog's limit note already says "Your browser may keep traces outside the app's control". See [D4 review table](../privacy/d4-wording-review.md), section 5. Relevant to graders who compare Reset with the guide's: [departures.md](departures.md) D4.

## 13. Rule for updating this file

Statuses change only when a file in `docs/status/` or a recorded decision supports them. See [knowledge/quill/docs/03-academic-requirements-checklist.md](../../knowledge/quill/docs/03-academic-requirements-checklist.md). The owner materials are not copied into the repository; this file quotes only short phrases for citation.
