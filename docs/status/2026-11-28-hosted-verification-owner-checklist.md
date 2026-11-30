Publication copy: private references and local paths removed; original preserved privately.

Procedure prepared by Forge. Not evidence. Results will be recorded separately as owner-observed evidence.

Order: this can be done in one sitting, in this order: preconditions (§1), then headers (§2-4), Netlify (§5), runtime and network (§6-7), storage (§8), inventory (§9), keyboard/VoiceOver/responsiveness (§10), recording (§11).

# Hosted verification, owner checklist for 2026-11-30 (prepared 2026-11-28)

Site: https://guardian-suite.netlify.app (private Netlify deployment of commit `60eedd8`, behind Netlify team login). Method: Natty's own signed-in Chrome and DevTools ("Option A", approved 2026-11-28). No agent touches the site, and no agent receives credentials, cookies, tokens or authorization headers.

Sources of expected results (read, not re-run): `guardian-suite-publication/netlify.toml` (25 `[[headers]]` rules); [2026-11-25 combined verification section 2.3](2026-11-25-combined-verification.md) (storage steps); [2026-11-25 combined verification 2](2026-11-25-combined-verification-2.md) (header model, F1/F2 unconfirmed, D4 wording); [2026-11-26 targeted verification](2026-11-26-targeted-verification.md) (P14/P14b, P9); [2026-11-26 C2 final rerun](2026-11-26-c2-final-rerun.md) (network characterization); [manual accessibility walkthrough](../assignment/manual-accessibility-walkthrough.md) (not duplicated here).

Status labels: every expected result below is a prediction from files and local models. Nothing here is verified on the hosted site. Fill Result with PASS, FAIL or Observation. Observation means "differs or is not covered; I am writing down what I saw", and it is never counted as PASS.

Release impact (Forge's proposed classification, for Natty to confirm; it does not change any expected result). Each section below has a "Release impact" line using one of three values:
- **Blocks public release**: security header or CSP mismatch against netlify.toml; `'unsafe-eval'` outside `/workers/opencv/*`; any app-initiated request to a non-same-origin host; user content (image, OCR text, URLs found) visible in any request; internal or excluded files served (docs/, tests/, .claude, netlify.toml, internal notes); the core workflow failing (OpenCV/WASM/OCR load, analysis, plain-text rendering); storage consent, delete or Reset not behaving as approved; a keyboard trap, unreachable controls, or VoiceOver unable to complete the core flow; the deploy permalink or primary URL reachable without login before release.
- **Owner decision** (risk acceptance; Natty decides): for example F2 missing 404 headers; CSP violations or requests caused only by Netlify's badge or platform; anything the D4 conditional wording depends on.
- **Can be deferred** (recorded limitation): cosmetic layout (including the deferred 2x2 module-card layout), responsiveness notes that do not block use, minor VoiceOver wording, Netlify login-wall behaviour.

Previously documented limitations that still apply (not weakened by this checklist):
- Local evidence used Forge's own header model (wildcard depth and 404 headers were assumed, not confirmed: F1, F2).
- The C2 Strict network verdict is FAIL (one pre-load `chrome://theme/colors.css` browser_ui row). Nothing below reinterprets it.
- Accessibility verification is INCOMPLETE until the walkthrough is done and recorded; no screen reader had been used before.
- P14 can be reached on My assessments only after a re-read (bfcache or reload shows P14b instead); D-1 breadcrumb "Home" link is 41 x 44 px (below the 44 px target, meets 24 px).
- One machine, one Chrome build; Firefox and Safari not covered.
- `netlify.toml` still carries the comment "LOCAL TESTING ONLY - NOT APPROVED FOR DEPLOYMENT" and ADR-0002 is Proposed. This checklist does not change either status.

## Header sets (copied from netlify.toml; compare character for character)

Common to pages and workers: `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `Cross-Origin-Resource-Policy: same-origin`.

- **H-PAGE** (`/`, `/index.html`, `/about(.html)`, `/how-it-works(.html)`, `/assessments(.html)`, `/resources(.html)`, `/404.html`):
  `Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'none'; worker-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`
  plus common three, plus `Cross-Origin-Opener-Policy: same-origin`, `X-Frame-Options: DENY`, `Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=(), serial=(), hid=(), bluetooth=(), display-capture=(), browsing-topics=()`.
- **H-SCAN** (`/scamshield`, `/scamshield.html`): as H-PAGE but CSP is
  `default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' blob:; connect-src 'self'; worker-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`.
- **H-OCV** (`/workers/opencv/*`): CSP `default-src 'none'; script-src 'self' 'wasm-unsafe-eval' 'unsafe-eval'; connect-src 'none'; worker-src 'none'` plus common three only (no COOP, XFO, Permissions-Policy).
- **H-OCR** (`/workers/tesseract/worker.min.js`): CSP `default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; connect-src 'self'; worker-src 'none'` plus common three.
- **H-SCRIPT** (`/js/*`, `/vendor/opencv/*`, `/vendor/tesseract/tesseract.min.js`, `/vendor/tesseract/core/*`): CSP `default-src 'none'; frame-ancestors 'none'` plus common three.
- **H-ASSET** (`/vendor/tesseract/lang/*`, `/vendor/README.md`, `/vendor/THIRD-PARTY-NOTICES.md`, `/css/*`, `/assets/*`, `/samples/*`): CSP `default-src 'none'; frame-ancestors 'none'; sandbox` plus common three.

Rule: `'unsafe-eval'` appears only in H-OCV. Any other response containing it is a FAIL.

## 1. Preconditions

Release impact (proposed): 1.4 commit mismatch is a stop (nothing below applies to the wrong build). 1.8 Drawer enabled or 1.9 branch deploys or Deploy Previews on: **Owner decision** (Netlify-side configuration, extra reachable URLs). 1.1-1.3, 1.5-1.7 unmet: not a release item; it limits what the evidence can show and is recorded.

Write answers in the Result lines. If 1.1 to 1.9 are not all done, stop and report.

1. Chrome version: open `chrome://version`. Record version, OS. Result: ____
2. Use a fresh profile or a guest window, signed into Netlify only (no other accounts). Result: ____
3. Extensions: none enabled (`chrome://extensions` empty, or the window is a guest window). Result: ____
4. Confirm the deployed commit is `60eedd8`: Netlify dashboard > Site > Deploys > the published deploy > the commit shown (and the deploy time). Result: ____ (if different, stop)
5. DevTools (Cmd+Option+I) > Network tab > tick **Disable cache** (DevTools must stay open for it to apply). Also tick **Preserve log**. Result: ____
6. Do NOT export HAR files, and do NOT take screenshots or copy "Copy as cURL" output that include cookies, `authorization` or any request headers. Copy only the named **response** header values and paste them as text. Result: acknowledged ____
7. Use only synthetic images (the bundled demo sample and one image you make from text you wrote). No real messages. Result: ____
8. Netlify Drawer / collaboration toolbar: in the Netlify UI (site settings, collaboration or deploy-preview toolbar options), confirm and record whether it is disabled or not applicable. Not explicitly reported in the owner's deployment checkpoint. Record the setting name and value as shown. Result: ____
9. Branch deploys and Deploy Previews: in the Netlify UI (Site configuration > Build and deploy > Branches and deploy contexts), confirm and record that branch deploys are "production branch only" and Deploy Previews are off. Not explicitly reported in the owner's deployment checkpoint. Result: ____

## 2. Response headers and effective CSP

Release impact (proposed): any CSP or security header missing, doubled or different from netlify.toml (2.1-2.16), and any `unsafe-eval` outside H-OCV (2.17): **Blocks public release**. Extra Netlify-added headers only: **Owner decision**. Redirect between `/about` and `/about.html` only: **Can be deferred**.

How to read: Network tab > click the request > **Headers** > **Response Headers**. Use the filter box for the path. Reload (Cmd+R) after opening DevTools so the document request is captured. Record the nine named headers (CSP, X-Content-Type-Options, Referrer-Policy, Cross-Origin-Resource-Policy, Cross-Origin-Opener-Policy, X-Frame-Options, Permissions-Policy) and the HTTP status. Ignore Netlify's own extra headers here (section 5 covers them). Expected = the set in the table.

Open each URL in its own tab (documents), or find it in the Network list while ScamShield runs (scripts and workers). The scripts and workers listed are the ones the page loads; nested `/js/` paths are in section 3.

| # | URL (append to https://guardian-suite.netlify.app) | Expected | Result |
|---|---|---|---|
| 2.1 | `/` | 200, H-PAGE | ____ |
| 2.2 | `/index.html` | 200, H-PAGE | ____ |
| 2.3 | `/about` and `/about.html` | 200, H-PAGE (record both; a redirect between them is an Observation) | ____ |
| 2.4 | `/how-it-works` and `/how-it-works.html` | 200, H-PAGE | ____ |
| 2.5 | `/assessments` and `/assessments.html` | 200, H-PAGE | ____ |
| 2.6 | `/resources` and `/resources.html` | 200, H-PAGE | ____ |
| 2.7 | `/scamshield` and `/scamshield.html` | 200, H-SCAN (the only pages with `blob:`, `connect-src 'self'`, `worker-src 'self'`) | ____ |
| 2.8 | `/js/app.js` | 200, H-SCRIPT | ____ |
| 2.9 | `/workers/opencv/opencv-worker.js` | 200, H-OCV, contains `'unsafe-eval'` | ____ |
| 2.10 | `/workers/tesseract/worker.min.js` | 200, H-OCR, no `'unsafe-eval'` | ____ |
| 2.11 | `/vendor/opencv/opencv.js`, `/vendor/tesseract/tesseract.min.js`, `/vendor/tesseract/core/tesseract-core-simd-lstm.wasm.js` | 200, H-SCRIPT | ____ |
| 2.12 | `/vendor/tesseract/lang/eng.traineddata.gz` | 200, H-ASSET (`sandbox`) | ____ |
| 2.13 | `/css/base.css`, `/css/tokens.css` | 200, H-ASSET | ____ |
| 2.14 | `/assets/guardian-suite-mark-light.svg` | 200, H-ASSET | ____ |
| 2.15 | `/samples/demo-message.png` | 200, H-ASSET | ____ |
| 2.16 | `/vendor/THIRD-PARTY-NOTICES.md` (the notices file) and `/vendor/README.md` | 200, H-ASSET | ____ |
| 2.17 | Count the responses (over 2.1 to 2.16 plus the scan in section 6) whose CSP contains `unsafe-eval` | exactly one URL: the OpenCV worker | ____ |

Record under each: the CSP string as shown (paste), and any header missing, duplicated or different. A doubled CSP (two policies joined by a comma) is a FAIL. Missing header, different value, or added Netlify header: describe exactly.

## 3. F1, wildcard and nested-path coverage (open item)

Release impact (proposed): **Blocks public release** if any nested script or asset (3.2-3.7) lacks the CSP netlify.toml intends (header mismatch, fail-open). 3.1 is the control.

Question: does Netlify apply `dir/*` rules to files in subfolders? Local evidence assumed yes; Netlify may match only one path segment (ADR-0002 notes this conflict). If not, nested scripts have no CSP (fail-open). Expected (if "any depth"): H-SCRIPT on every URL; "any depth" is what netlify.toml assumes.

Open each in a tab and read the response headers. Do not expect these to render; scripts show as text.

| # | URL | Depth | Expected | Result |
|---|---|---|---|---|
| 3.1 | `/js/app.js` (control) | 1 | H-SCRIPT | ____ |
| 3.2 | `/js/shell/` : find a real nested file name in Network during page load (for example any `/js/shell/*.js`) | 2 | H-SCRIPT | ____ |
| 3.3 | a `/js/ui/*.js` file seen in Network on `/scamshield` | 2 | H-SCRIPT | ____ |
| 3.4 | a `/js/analysis/*.js` or `/js/extraction/*.js` file (one more level if present: `/js/contracts/...`, `/js/storage/...`) | 2 or 3 | H-SCRIPT | ____ |
| 3.5 | `/vendor/tesseract/core/tesseract-core-simd-lstm.wasm.js` | 3 | H-SCRIPT | ____ |
| 3.6 | `/vendor/tesseract/lang/eng.traineddata.gz` | 3 | H-ASSET | ____ |
| 3.7 | `/vendor/opencv/opencv.js` | 2 | H-SCRIPT | ____ |

Do not guess nested file names: copy them from the Network list (filter `/js/`). Write the names you used. If a nested URL has no CSP, record FAIL with the headers shown, and stop 3.x; the fix is per-directory rules (Atlas), decided by Natty.

## 4. F2, custom 404 (open item)

Release impact (proposed): 4.3-4.4 missing headers on 404 responses: **Owner decision** (F2). 4.1, 4.2: **Owner decision** if the status is not 404 or the typed URL is echoed; 4.5 status 200 vs 404: **Can be deferred**. A 404 response that shows user content or internal files would be **Blocks public release**.

| # | Step | Expected | Result |
|---|---|---|---|
| 4.1 | Open `/this-page-does-not-exist-test` (synthetic). In Network, click the document request. Record HTTP status. | Status 404 | ____ |
| 4.2 | Page shown | The custom 404 page (`404.html`), no echo of the typed URL in the page text | ____ |
| 4.3 | Response headers on this 404 response | If Netlify applies the `/404.html` rule: H-PAGE. If it matches on the requested path (the likely reading): no CSP and no other security headers. Record exactly which. | ____ |
| 4.4 | Same for a nested missing URL: `/js/missing-test.js` | Status 404; headers: record. H-SCRIPT here would mean the `/js/*` rule applies to 404s | ____ |
| 4.5 | `/404.html` opened directly | Status: record (200 or 404). Headers H-PAGE | ____ |

If 4.3 shows no headers: write Observation. Whether this is accepted residual risk is Natty's decision (assessed as low risk: static page, no inline code, no URL echo). Forge does not decide it.

## 5. Netlify behaviour versus app behaviour

Purpose: keep what the host adds separate from what the app does. Label every item "Netlify" or "App".

Release impact (proposed), per step:
- 5.1, 5.2: **Can be deferred** (Netlify headers and cookies are recorded, not app failures). A cookie set by the app itself: **Owner decision**.
- 5.3: login page shown: **Can be deferred** (Netlify login-wall behaviour). Guardian Suite content shown while signed out, before release: **Blocks public release**.
- 5.4, 5.5, 5.6: **Owner decision** (badge, platform requests, CSP violations caused only by Netlify). A request to another host that the app itself initiated: **Blocks public release**.
- 5.7: **Blocks public release** if the badge causes a keyboard trap or makes controls unreachable; otherwise **Can be deferred**.
- 5.8: **Can be deferred** (VoiceOver wording of the badge); **Blocks public release** only if VoiceOver cannot complete the core flow.

| # | Step | What to record | Result |
|---|---|---|---|
| 5.1 | On the `/` document, list every response header not named in section 2 (for example `Server`, `x-nf-request-id`, `Cache-Control`, `Age`, `Date`, `ETag`). Paste names and values; for `Set-Cookie`, record only that it exists and the cookie name, never the value. | Names only. Netlify headers are expected; none counts as an app failure. | ____ |
| 5.2 | Application > Storage > **Cookies** > the site origin. Record cookie names, `Secure`, `HttpOnly`, `SameSite`, and expiry. Never copy values. | Cookies come from Netlify's login/team protection, not the app. The app sets no cookie. If a cookie exists, mark "Netlify (presumed)" and note the name. | ____ |
| 5.3 | Open the site in a **new incognito window** (signed out). Record only: what page appears (title or heading), and the address-bar host. Do not sign in. Close it. | Expected: Netlify's login or team-protection page, not Guardian Suite content. This shows the protection is Netlify's and the app is not publicly reachable. | ____ |
| 5.4 | "Powered by Netlify" badge: on each of `/`, `/scamshield`, `/about`, look at the bottom-right of the page and in Elements (Cmd+Option+C, then inspect the badge). Record: present or not; whether it is in the served HTML (Network > document > **Response** tab: search for "netlify") or added later; the element and its host (inline, iframe, script, link); Elements tree path. | Not predicted. Local `public/*.html` has no badge, so any badge on the hosted page is injected by Netlify. Mark "Netlify". | ____ |
| 5.5 | Badge requests: in Network, with the badge visible, record any request whose domain is not `guardian-suite.netlify.app` (domain, type, status). Reload with an empty Network list first. | Record each; classify "Netlify platform" or "other". | ____ |
| 5.6 | Badge and CSP: Console tab, record any message starting "Refused to ..." or "Content Security Policy". Paste the text of each message. | Expected for local builds: none. A CSP violation caused by the badge is an Observation about Netlify, not an app defect; the app CSP must not be widened to allow it (decision for Natty). | ____ |
| 5.7 | Badge keyboard: click the address bar, then press Tab repeatedly through the whole page including the footer. Does the badge take focus? Does the focus order, skip link or "no keyboard trap" check from the walkthrough change? | Record yes/no and where focus lands. | ____ |
| 5.8 | Badge VoiceOver (Cmd+F5): with VO+Right Arrow move to the end of the page. Does VoiceOver announce the badge? What does it read? | Record the exact words heard, or "not announced". | ____ |

## 6. Runtime (ScamShield on the hosted site)

Release impact (proposed): **Blocks public release** for 6.1-6.5 and 6.8 failing (OpenCV/WASM/OCR not loading, analysis not reaching results, CSP refusal on a worker), for 6.6 if the QR text is clickable or `example.test` is requested, and for any non-same-origin app request. 6.7 verdict wording ("safe", "fraud"): **Owner decision**. Cosmetic layout notes: **Can be deferred**.

Open `/scamshield` with DevTools open, Network cleared, Disable cache on, Console cleared.

| # | Step | Expected | Result |
|---|---|---|---|
| 6.1 | Choose "practice example" (the bundled demo sample) and start the check. | Reaches results. Headline for the demo sample in local evidence: "Strong warning signs". Note what you see. | ____ |
| 6.2 | Network: find `opencv-worker.js`, `opencv.js` (about 10 MB or more) and any `.wasm`-related files. Record status and size of each. | 200 each, same-origin only | ____ |
| 6.3 | Workers: Sources tab > left panel **Page** and **Threads** (or click the "Threads" pane). Record the dedicated worker names shown while processing (OpenCV worker, Tesseract worker). Application > Service workers: expect "No service workers". | Two dedicated workers at `/workers/opencv/opencv-worker.js` and `/workers/tesseract/worker.min.js` (the names can differ; record them). No service worker. | ____ |
| 6.4 | Console: any error, warning, or "Refused to ..." CSP message during 6.1. Paste the text. | None. A CSP refusal on a worker is a FAIL (it would show OpenCV or OCR blocked). | ____ |
| 6.5 | OCR: confirm text was recognized (the results show the OCR step done). In Network find `eng.traineddata.gz` and the Tesseract core file loaded (`tesseract-core-*.wasm.js`). Record sizes and statuses. | 200, same-origin. No request to any other host for language data. | ____ |
| 6.6 | QR: use your own synthetic image containing a QR code that encodes only `https://example.test/synthetic` (make it yourself). Run the check. | QR section says a QR code was found, shows outline, and the text appears as plain text, not a clickable link. Nothing is fetched from `example.test` (check Network for that host). | ____ |
| 6.7 | Own synthetic image with fictional text only (for example "Your parcel is held, pay now at example.test"). Run the check. | Reaches results, plain-language wording, no verdict words ("safe", "fraud"). | ____ |
| 6.8 | Confirm which worker file carries `unsafe-eval`: only OpenCV (section 2.17). | Matches 2.17 | ____ |

## 7. Network and console, classification

Release impact (proposed), per row 7.a-7.g: any "Other" request, any app-initiated non-same-origin request, or user content (image, OCR text, URLs found) in any request: **Blocks public release**. "Netlify platform" entries, and CSP violations or requests caused only by Netlify's badge or platform: **Owner decision**.

Do this for each of these scenarios, each with the Network list cleared first and Preserve log on:
(a) load `/` and navigate to each page; (b) load `/scamshield`; (c) 6.1 demo sample; (d) 6.7 own image; (e) 6.6 QR image; (f) Save, delete, Reset (section 8); (g) Resources page.

For every row in Network, classify: **Same-origin app** (host `guardian-suite.netlify.app`, a file from `public/`), **Netlify platform** (any other Netlify host, login, analytics beacons, the badge), or **Other** (anything else). Record the count per class and list each non-same-origin request: host, type, status, which scenario. Hosts only; no query strings, cookies, tokens, or headers.

| # | Scenario | Same-origin count | Netlify platform (list) | Other (list) | Console errors / CSP violations | Result |
|---|---|---|---|---|---|---|
| 7.a | load and pages | | | | | ____ |
| 7.b | /scamshield load | | | | | ____ |
| 7.c | demo sample | | | | | ____ |
| 7.d | own image | | | | | ____ |
| 7.e | QR image | | | | | ____ |
| 7.f | save/delete/reset | | | | | ____ |
| 7.g | Resources page (do not click the external guide links) | | | | | ____ |

Expected: Other = none in every row. "Netlify platform" entries are recorded, not hidden (they come from the host, see section 5). Anything in "Other" is a stop: report to Orion at once, with the host only.

Wording. The approved characterization stays exactly as worded: "No external network traffic attributable to the application was observed during the tested scenarios. The overall Strict network verification result is FAIL." The historical Strict FAIL (one `chrome://theme/colors.css` row before any app page loaded) is not reinterpreted by your observations. Forge records your results as a separate hosted DevTools observation, not as a rerun of the Strict check and not as a privacy verification. Limits of your method: the Network panel does not show browser-internal or operating-system traffic; it is one signed-in session on a host that adds its own requests; and the public privacy claim stays unmade until Forge's evidence supports it.

## 8. IndexedDB, storage, deletion

Release impact (proposed): **Blocks public release** for 8.1-8.10 not behaving as approved (storage before Save, consent dialog, row contents beyond the 10 properties, delete or Reset behaviour) and for 8.11 if image data or user content is stored. 8.12: **Owner decision** (D4 conditional wording depends on it). Other 8.11 entries (for example a Netlify cookie): **Can be deferred**.

Steps follow section 2.3 of [2026-11-25 combined verification](2026-11-25-combined-verification.md). Use Application > Storage > IndexedDB; refresh with the refresh icon after each step.

| # | Step | Expected | Result |
|---|---|---|---|
| 8.1 | Before any scan: IndexedDB; Local storage for the site | No `scamshield` database. Local storage empty, or only `guardian-suite.appearance` if you chose an appearance. | ____ |
| 8.2 | Run the demo sample, then try to save | "Practice result": no Save button; the notice says only assessments of your own images can be saved. IndexedDB still has no `scamshield`. | ____ |
| 8.3 | Run your own synthetic image (6.7). Before pressing Save: refresh IndexedDB | Still no `scamshield` (nothing stored before Save) | ____ |
| 8.4 | Consent: press **Save assessment** | A dialog explaining what is saved, with Save locally and Cancel. Read the wording; record it in your notes. Cancel once: still no `scamshield`. | ____ |
| 8.5 | Press Save assessment, then **Save locally** | Database `scamshield` > store `savedResults` > 1 row | ____ |
| 8.6 | Click the row. Count and list the properties. | Exactly 10: `id`, `scannedAt`, `assessmentState`, `summaryCode`, `findingIds`, `schemaVersion`, `qr`, `qrKind`, `caveatCodes`, `appVersion` (`schemaVersion` 2). No OCR text, address, file name or image data. Paste the values as text (they are synthetic). | ____ |
| 8.7 | Reload (Cmd+R); refresh IndexedDB; open My assessments | Same row, same `id`, listed | ____ |
| 8.8 | Save a second synthetic result, then delete one on My assessments (confirm) | Only that row is gone; the other remains | ____ |
| 8.9 | Appearance: choose Dark, refresh Local storage | `guardian-suite.appearance` = `dark` (only key) | ____ |
| 8.10 | **Reset app data** on My assessments, confirm | `scamshield` database gone or empty; Local storage still has `guardian-suite.appearance` | ____ |
| 8.11 | Check Cache storage and Application > Storage overview | Record anything under Cache storage, Service workers, Cookies, Session storage. Expected: no Cache storage entries from the app; no image data stored. | ____ |
| 8.12 | D4 conditional wording (only if easy, otherwise mark NOT RUN): with two tabs open you cannot easily force the blocked states; do NOT try. Record only any storage message that appears on its own, with its exact text. | No blocked-state message appears in normal use. The blocked texts P9blocked, P9b, P14 and P14b were tested locally only ([targeted verification, section 3](../status/2026-11-26-targeted-verification.md)). | ____ |

Known limitations to preserve: P14 appears on My assessments only after a re-read of the list (a real reload of the same tab shows P14b); D-1 (breadcrumb target 41 x 44 px). These are not retested here.

## 9. Published asset inventory

Release impact (proposed): **Blocks public release** for 9.1-9.7 and 9.11 not returning 404 (excluded files or a directory listing served), and for 9.8 or 9.10 containing internal notes. 9.9 or 9.8 missing (404 instead of 200): **Owner decision**.

Expect only `public/` to be published. The publication tree has 67 files in `public/`. Each URL below is typed by hand; record status and what is shown. For "404" rows, "the custom 404 page, status 404" is the expected result (see section 4 for headers). Do not paste page contents beyond the title or first line.

| # | URL | Expected | Result |
|---|---|---|---|
| 9.1 | `/netlify.toml` | 404 | ____ |
| 9.2 | `/docs/` and `/docs/README.md` | 404 | ____ |
| 9.3 | `/tests/` and `/tests/privacy_network_check.py` | 404 | ____ |
| 9.4 | `/.claude/` and `/.claude/agents/forge.md` | 404 | ____ |
| 9.5 | `/CLAUDE.md`, `/README.md`, `/.git/config`, `/.gitignore` | 404 | ____ |
| 9.6 | `/.DS_Store` | 404 | ____ |
| 9.7 | `/public/index.html` | 404 | ____ |
| 9.8 | `/vendor/README.md` | **200**, H-ASSET. Read it: it must be a user-facing component table only. Internal notes (agent names, file system paths like `/Users`, "Forge", "Orion", milestones, status words, hashes) are gone. Record any such text exactly. | ____ |
| 9.9 | `/vendor/THIRD-PARTY-NOTICES.md` | 200, H-ASSET; licence notices | ____ |
| 9.10 | `/samples/README.md` | 200, H-ASSET; user-facing description only, no agent or internal wording (the recheck says this file is user-facing) | ____ |
| 9.11 | `/vendor/` and `/js/` and `/css/` (directory URLs) | 404 or the custom 404; no directory listing | ____ |

Note: the request said "/vendor/README internal notes are gone". In the publication tree `public/vendor/README.md` is present (a rewritten user-facing file with an exact header rule), so 9.8 expects 200 with clean content, not 404. If you expected it to be absent, this is a mismatch between the request and the tree, reported to Orion.

## 10. Keyboard and VoiceOver walkthrough, and responsiveness

Release impact (proposed): **Blocks public release** for a keyboard trap, unreachable controls, VoiceOver unable to complete the core flow, or Cancel not working (10.1, 10.2). **Can be deferred**: minor VoiceOver wording, responsiveness notes that do not block use (10.1), cosmetic layout including the deferred 2x2 module-card layout, and the known D-1 breadcrumb size. Any check not done keeps accessibility INCOMPLETE regardless of class.

1. Run [docs/assignment/manual-accessibility-walkthrough.md](../assignment/manual-accessibility-walkthrough.md) sections A, B and C against the hosted URL (replace `http://127.0.0.1:8080/index.html` with the hosted URL; use the same synthetic-data rules). For each check record who performed it, macOS version, Chrome version, VoiceOver, and zoom. If any check is not done, accessibility stays INCOMPLETE and Forge lists the gaps.
2. Include the badge checks 5.7 and 5.8 in the same pass.

| # | Responsiveness (owner-observed, not measured) | Result |
|---|---|---|
| 10.1 | Start a check on your own synthetic image (6.7). While the stages show progress, try: scroll the page; press Tab and Shift+Tab (does focus move, is the focus ring visible?); press **Cancel** with mouse; repeat with Cancel by keyboard (Tab to Cancel, Enter). Write what happened: did the page freeze, how long did it feel unresponsive (rough words only, "none", "a second or two", "several seconds"), did Cancel work and say "Checking was stopped."? | ____ |
| 10.2 | After Cancel: choose the same image again and complete a check. | ____ |

## 11. Recording

Release impact (proposed): the stop conditions in step 6 (an "Other" request, `unsafe-eval` outside the OpenCV worker, a nested script without CSP) are **Blocks public release** items. Missing or incomplete recording: not a release class; Forge lists unrun rows and marks nothing verified for them.

1. Fill the Result fields. Where a header or text was observed, paste the exact text. Nothing else.
2. Send the filled checklist to Orion in chat. Include: Chrome version and OS, the deploy commit confirmed (1.4), and notes for every FAIL and Observation.
3. Paste only: URLs on this site, header names and values from the named list, HTTP statuses, request hosts, console message text, IndexedDB property names and synthetic values, and what you saw or heard.
4. Never paste: cookie values, session or CSRF tokens, `Authorization`, `Cookie` or `Set-Cookie` values, HAR files, screenshots showing a request header pane, your Netlify account details, or anything from a real message. If you pasted one by mistake, say so and Orion will have it removed before it is saved.
5. Forge records the pasted results in a new file `docs/status/<date>-hosted-verification-owner-observed.md`, labelled "owner-observed evidence", separate from agent-run evidence (none exists for the hosted site). Forge does not re-execute anything against the hosted site. Forge marks as verified only what your pasted observations show, in your environment, and lists every unrun or "Observation" row. Forge cannot verify this procedure itself.
6. If any request in section 7 is classified "Other", or any `unsafe-eval` appears outside the OpenCV worker, or a nested script has no CSP, stop and report immediately (stop conditions in CLAUDE.md).

## Session 2 workflow guide (2026-11-30)

Procedure, not evidence. Nothing here is a result. The earlier checklist content above is unchanged. Site: https://guardian-suite.netlify.app (private deployment, `main@60eedd8`), same setup as session 1 (Chrome Guest window, no extensions, DevTools open before you navigate, Disable cache and Preserve log on). Forge does not touch the site and has not run any of this.

**What this covers.** All 40 rows still open after the 2026-11-30 reconciliation correction: 18 "Not addressed" plus 22 "Owner observation" rows with a missing part. Not included, nothing to do: ASSET_LOAD_FAILED (cause stays unconfirmed; note it only if it happens again, with the asset name from the Network list) and row 11 (your sanitization statement stands).

**Labels** (Forge's proposal from the checklist's release-impact lines; Natty confirms): **[B]** release-blocking if it fails; **[D]** owner decision; **[S]** supplementary or deferrable; **[A]** previously accepted limitation (do not re-test).

**Privacy rules (unchanged).** Paste text only: URLs on this site, response header names and values from the named lists, statuses, request hosts, console message text, IndexedDB property names and synthetic values, and what you saw or heard. Never paste or screenshot: cookie values, tokens, `Authorization` or `Cookie` headers, request header panes, HAR files, "Copy as cURL", Netlify account details. For cookies, write names and flags only. A request to any host other than the site and Netlify's own is a stop: report the host to Orion at once.

**Your earlier observations still count** (do not repeat): 1.1-1.9; 2.1-2.11 and 2.17 (for the responses you inspected); 3.1-3.5 and 3.7; 4.1, 4.2, 4.5; 5.3, 5.6 (toolbar CSP violations, accepted), 5.7; 6.1, 6.2, 6.5, 6.7; 8.3, 8.5, 8.7, 8.10; 9.1-9.7, 9.11; 2.11 and 3.5 (core file `tesseract-core-relaxedsimd-lstm.wasm.js`, correct for Chrome 156; wording corrected in the reconciliation). Accepted limitations [A]: 1.8 Drawer; the two `about:srcdoc` toolbar console messages (if you see exactly those two, note "same as session 1"; any other console message is new, paste it); the historical Strict network FAIL; P14 and D-1; Firefox and Safari not covered.

### Workflow 1. Direct-URL probes (6 rows: 4.3, 4.4, 2.16, 9.8, 9.9, 9.10)

1. Open DevTools, Network tab, then go to `/this-page-does-not-exist-test`. Click the document request, Headers, Response Headers. **4.3 [D]:** paste every security header shown (CSP, X-Content-Type-Options, Referrer-Policy, CORP, COOP, X-Frame-Options, Permissions-Policy), or write "none of these present". Expected, from the checklist: H-PAGE or none; record which.
2. Clear Network. Go to `/js/missing-test.js`. **4.4 [D]:** paste the same response headers (H-SCRIPT would mean the `/js/*` rule applies to 404s), the HTTP status, and every Console message text (look for "Refused to load the stylesheet"). In Network, note the status of the `/css/...` request(s) the error page makes. Cosmetic styling alone is [S].
3. Go to `/vendor/THIRD-PARTY-NOTICES.md` then `/vendor/README.md`. **2.16, 9.9, 9.8:** for each, paste status and response headers. Expected H-ASSET: CSP `default-src 'none'; frame-ancestors 'none'; sandbox`, plus X-Content-Type-Options `nosniff`, Referrer-Policy `no-referrer`, CORP `same-origin`. 9.8 and 9.9 content you already reported; no repeat. 2.16 [B], 9.8 [B], 9.9 [D].
4. Go to `/samples/README.md`. **9.10 [B]:** paste status and the same H-ASSET headers (content you already reported).
- Evidence to capture: pasted header text per URL, statuses, Console text for step 2. Report rows: 4.3, 4.4, 2.16, 9.8, 9.9, 9.10.

### Workflow 2. `/scamshield` load and practice example, one run (12 rows: 2.12, 2.13, 2.14, 2.15, 3.6, 6.3, 6.4, 6.8, 7.b, 7.c, 8.1, 8.2)

1. Before loading: Application > IndexedDB and Local storage for the site. **8.1 [B]:** write whether a `scamshield` database exists (expected none) and the Local storage keys (expected none, or only `guardian-suite.appearance`).
2. Clear Network and Console. Load `/scamshield` and wait until it is idle. **7.b [B]:** add the Domain column (right-click the column header). Count same-origin rows; list every other host (Netlify platform) or write "none". Note Console text.
3. Same list: click `/css/base.css`, `/css/tokens.css` (**2.13**), `/assets/guardian-suite-mark-light.svg` (**2.14**) and read Response Headers. Expected H-ASSET (as in Workflow 1 step 3). All [B].
4. Press the practice example and run the check to the results. **8.2 [B]:** record whether a Save button is shown (expected none) and paste the notice text (expected: "This is a practice assessment. Only assessments of your own images can be saved."). Re-check IndexedDB: still no `scamshield`.
5. In the same Network list, read Response Headers for `/samples/demo-message.png` (**2.15**), `/vendor/tesseract/lang/eng.traineddata.gz` (**2.12** and **3.6**, depth 3; click it in the list, do not open it in a tab, it is 10 MB). Expected H-ASSET. All [B].
6. **6.8 and 2.17 [B]:** while you read the headers above, note whether any CSP contains `unsafe-eval`. Expected: only `/workers/opencv/opencv-worker.js`.
7. **6.3 [B]:** Sources tab, Threads pane, while the check runs: write the dedicated worker names. Expected `/workers/opencv/opencv-worker.js` and `/workers/tesseract/worker.min.js` (names may differ; record them). Service workers: you already reported none.
8. **6.4 [B] and 7.c [B]:** paste every Console message during the run (the two accepted toolbar messages may be abbreviated "same as session 1"). For 7.c give the same-origin count, platform host list and "Other: none".
- Reuse: 6.1, 6.2, 6.5, 2.8-2.11. Report rows: as listed above.

### Workflow 3. Own images, QR fixtures and Cancel (5 rows: 6.6, 7.d, 7.e, 10.1, 10.2)

Test images (no new tool needed). The repository already has synthetic QR fixtures, generated for tests and not published on the site (the hosted `/tests/` returns 404, so pick them from your local copy of the repository in the file picker): `tests/fixtures/qr_benign.png` (encodes `https://example.test/verify`, `.test` domain, fictional) and `tests/fixtures/qr_hostile.png` (encodes the text `<img src="/xss-probe">`, plain text, no link). Their payloads are listed in `tests/fixtures/qr_manifest.json`. The checklist's 6.6 wording ("encodes only `https://example.test/synthetic`") is equivalent: any `.test` URL serves the same purpose, so use the fixture instead of making a QR. For the text-only image use the same image as 6.7, or one you write from fictional text.

1. Clear Network and Console. Choose `qr_benign.png` and run the check. **6.6 [B]:** QR found? outline shown? Is the URL plain text? Inspect it (right-click, Inspect): write the element tag and say whether it has an `href` (expected: no link). Network: any request to `example.test`? (expected none). **7.e [B]:** same-origin count, platform list, "Other", Console text.
2. Optional **[S]:** repeat with `qr_hostile.png`. Expected: the text `<img src="/xss-probe">` appears literally, no new `<img>` element, and no request for `/xss-probe` in Network.
3. Clear Network. Run your text-only image. **7.d [B]:** same-origin count, platform list, "Other", Console text. (6.7 wording you already reported.)
4. **10.1 [B]:** start a check on your own image (Disable cache gives you time while the 10 MB data loads). Press Tab until Cancel has focus (note whether the focus ring is visible), press Enter. Write whether the page stayed responsive and whether the text "Checking was stopped." appeared. If the check finished before you could cancel, repeat. (Cancel by mouse you already reported.)
5. **10.2 [B]:** choose the same image again and complete a check. Write the result.
- Evidence: yes/no per question above, Console and host lists. Report rows: 6.6, 7.d, 7.e, 10.1, 10.2.

### Workflow 4. Save, delete, Reset, appearance and storage, one run (8 rows: 8.4, 8.6, 8.8, 8.9, 8.11, 8.12, 7.f, 5.2)

Run this with Application tab open and, if you can, VoiceOver on, so Workflow 6's dialog announcements come from the same pass.

1. Clear Network. Run your text-only image to results. Press **Save assessment**. **8.4 [B]:** copy the dialog text exactly, confirm the buttons are Save locally and Cancel. Press **Cancel**. Refresh IndexedDB: expected no `scamshield` database.
2. Save assessment, then Save locally. **8.6 [B]:** click the row, write the property names and count (expected exactly 10: `id`, `scannedAt`, `assessmentState`, `summaryCode`, `findingIds`, `schemaVersion`, `qr`, `qrKind`, `caveatCodes`, `appVersion`; `schemaVersion` 2). You may leave out `id` and `scannedAt` values as before. Any OCR text, address, file name or image data is a stop.
3. Save a second result. On My assessments delete one (confirm). **8.8 [B]:** write that only that row is gone and the other remains (count before and after).
4. Choose Dark appearance. **8.9 [B]:** Local storage: write the keys and the `guardian-suite.appearance` value (expected `dark`, only key).
5. **8.11 [B] and 5.2 [S]:** Application > Storage: record Cache storage, Service workers, Session storage (names only). Cookies: names and flags (`Secure`, `HttpOnly`, `SameSite`) only, never values; expected only Netlify's team-protection cookie. Any image data stored is a stop.
6. Press Reset app data, confirm. **7.f [B]:** from the cleared Network list, give the same-origin count, platform list and "Other" for the whole save, delete, reset sequence, plus Console text. (Reset result itself you already reported.)
7. **8.12 [D]:** write any storage message that appeared by itself, with its exact text, or "none seen". Do not try to force blocked states; if unsure, write NOT RUN.
- Reuse: 8.3, 8.5, 8.7, 8.10. Report rows: as listed above.

### Workflow 5. Page tour and Netlify extras (5 rows: 7.a, 7.g, 5.1, 5.4, 5.5)

1. Clear Network. Load `/`, then About, How it works, Assessments (use the nav). **7.a [B]:** same-origin count, platform host list, "Other: none", Console text.
2. On the `/` document request, list response header names not in the checklist's section 2 (for example `Server`, `Cache-Control`, `Age`, `Date`, `ETag`). **5.1 [S]:** names only. If your session 1 screenshots already show the names, say "see session 1".
3. Clear Network. Open Resources. Do not click any external link. **7.g [B]:** same-origin count, platform host list, "Other", Console text.
4. With the toolbar visible: **5.4 [D]:** right-click it, Inspect, write the element tag, its host if it is an iframe, and where it sits in the Elements tree (no values). **5.5 [D]:** from the Domain column of steps 1 and 3, list every host other than the site: host, type, status, and whether it is Netlify. "None" is a valid answer.
- Report rows: 7.a, 7.g, 5.1, 5.4, 5.5.

### Workflow 6. Keyboard and VoiceOver (4 rows: walkthrough A, walkthrough B, walkthrough C, 5.8)

1. Run [docs/assignment/manual-accessibility-walkthrough.md](../assignment/manual-accessibility-walkthrough.md) against the hosted URL. For each check A1-A5 write PASS, FAIL or NOT DONE, with who did it, macOS version, Chrome version, VoiceOver on, and the zoom level (A5 asks for zoom and small screens). Your session 1 summary (visible focus, no traps) stands as the summary; the per-check results are what is missing. **A [B]**.
2. **B [B]:** for B1-B4, write the words VoiceOver read for the Save dialog, My assessments and the Reset confirmation dialog. If you did these in Workflow 4, say so. Level-two result heading, Appearance label and landmarks: already reported.
3. **5.8 [S]:** VO+Right Arrow to the end of the page: write the words VoiceOver reads for the toolbar, or "not announced".
4. **C [S]:** nothing to test; section C lists what is out of scope by design (other readers, browsers, devices, switch or voice control, user testing). Just write "acknowledged".
- If any A or B check is not done, accessibility stays INCOMPLETE and Forge lists the gaps.

### Row coverage check

W1 6 + W2 12 + W3 5 + W4 8 + W5 5 + W6 4 = 40 rows. Release-blocking [B] rows: 2.12-2.16, 3.6, 6.3, 6.4, 6.6, 6.8, 7.a-7.g, 8.1, 8.2, 8.4, 8.6, 8.8, 8.9, 8.11, 9.8, 9.10, 10.1, 10.2, walkthrough A and B. Owner decisions [D]: 4.3, 4.4, 5.4, 5.5, 8.12, 9.9. Supplementary [S]: 5.1, 5.2, 5.8, walkthrough C, hostile QR, 4.4 styling. Accepted [A]: listed under "Your earlier observations still count".

Reporting template (one line per row): `Row <id>: <PASS|FAIL|Observation>; status <code>; <pasted header, text or count; no cookies, tokens or HARs>; <note, or "NOT DONE">`
