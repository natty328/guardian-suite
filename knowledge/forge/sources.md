# Testing sources

Owner: Forge. Date checked for every entry: 2026-11-21.

**No external web page was fetched for this folder.** Every source below is a project file. Locations are paths, not links to click. "Version" is the repo state at the time: HEAD `e152066` plus untracked files (not committed).

| ID | Title | Location | Version | Supports |
|---|---|---|---|---|
| T1 | Feasibility evidence (Forge) | `docs/status/2026-11-21-opencv-feasibility-evidence.md` | untracked, 390 lines | Verdicts as emitted (L1 PASS; others FAIL or REVIEW); run IDs; hashes of raw files; Chrome switches; analyzer self-check (M6); T6a/T6b/T6c Mat results; temporary scratchpad location of raw runs. |
| T2 | Network monitoring method (Quill) | `docs/research/network-monitoring-method.md` | untracked | Loopback server design, tiers, attribution, verdict rule, known gaps, open point on the "unknown" tier. |
| T3 | Process findings | `docs/status/2026-11-21-process-findings.md` | untracked | Two unauthorized Bash calls; preview pane rendering a harness page. Process observations, not test results. |
| T4 | Skills proposal (Quill) | `docs/agents/skills-proposal.md` | untracked, status Planned | Skill names and purposes (`evidence-recording`, `network-guard-check`, `opencv-mat-lifecycle`, `static-deployment-verification`). Drafts only. |
| T5 | CSP and Web Workers research | `docs/research/csp-and-web-workers.md` | untracked | Referenced for the CSP-violation-event gap. Not re-read in detail for this folder. |
| T6 | Vision notes (Vera) | `knowledge/vera/docs/01-opencv-js-in-a-worker-and-mat-lifecycle.md` | untracked | Tracker pattern and the "stable heap is not proof" lesson, which example 02 reuses. |
| T7 | Forge agent file | `.claude/agents/forge.md` | in repo | Evidence rules and scope. |

## Chrome switch sources (added 2026-11-24, harness revision 2)

Date checked: 2026-11-24. **None is confirmed from raw text by Forge.** The first two were recorded by an earlier (interrupted) Forge run as WebFetch summaries. In the resumed run the peter.sh page (about 596,000 characters) was fetched once and the tool returned only the first 100,000 characters, which did not reach any switch of interest. Treat the descriptions as **[UNCONFIRMED]**. Used in `tests/privacy_network_check.py` `SWITCH_DOCS`; evidence: `docs/status/2026-11-24-c2-harness-revision-and-browser-baseline.md`.

| Title | URL | Version | Used for | Confidence |
|---|---|---|---|---|
| Puppeteer ChromeLauncher default args | https://raw.githubusercontent.com/puppeteer/puppeteer/main/packages/puppeteer-core/src/node/ChromeLauncher.ts | main branch, none pinned | which background-suppression switches a widely used launcher passes | summary only [UNCONFIRMED] |
| List of Chromium command line switches (community, generated from Chromium source) | https://peter.sh/experiments/chromium-command-line-switches/ | none pinned | one-line descriptions of `--disable-background-networking`, `--disable-domain-reliability`, `--disable-breakpad`, `--disable-field-trial-config`, `--disable-gaia-services` and others | summary only; this run read characters 0 to 100,000 and found none of them [UNCONFIRMED] |
| Chromium `chrome_switches.cc` (googlesource) | chromium.googlesource.com | n/a | would be first-party text | HTTP 404 to WebFetch in the earlier run; not read |

## Not covered

- **Chrome and Chromium documentation** (NetLog format and event names, headless mode, each switch in the flag list). Not fetched in this task. Statements about what a switch does are taken from how our runs behaved, not from official docs. A later task should record official sources here.
- The real Chrome NetLog JSON schema. Example 01 uses a simplified synthetic shape of our own, not Chrome's format.
- Python and Node documentation.

## axe-core (test-only, added 2026-11-26)

Date checked: 2026-11-26. Fetched with curl only (no npm). Raw registry JSON and the tarball were read by hash and by `package.json`; the library source was not reviewed.

| Title | URL | Version | Used for | Confidence |
|---|---|---|---|---|
| npm registry metadata for axe-core (dist-tags, `dist.integrity`, `dist.shasum`, `license`, `time`) | https://registry.npmjs.org/axe-core | 4.14.1 (`latest`) | which version to pin and the published integrity hashes | raw JSON read (10.5 MB, parsed with python) |
| axe-core 4.14.1 tarball | https://registry.npmjs.org/axe-core/-/axe-core-4.14.1.tgz | 4.14.1 | the vendored test-only copy in `tests/vendor/axe-core/4.14.1/`; sha256 `e6b0ce02b84d892e2e33e403485e7f3d6c29e2be6df65daf44d89ba564139745`; license MPL-2.0 | raw file hashed; sha512 and sha1 equal the published values |
| axe-core repository (named by package.json) | https://github.com/dequelabs/axe-core | none pinned | upstream project; not fetched | not read |

Not covered: the registry signature and SLSA attestation were not verified; axe-core's documentation was not fetched. `axe.min.js` contains one `XMLHttpRequest` string (cross-origin stylesheet loading); the tool must be run only on loopback pages and the network guard must stay on.
