Publication copy: private references and local paths removed; original preserved privately.

# Post-deploy header check, owner-observed, 2026-11-30

Owner-observed evidence. Not agent-executed. Not Forge test evidence. Nothing in this file is marked Verified.

- **Type:** Owner-observed post-deploy check, per ADR-0002's per-deployment header confirmation requirement. Not agent-executed.
- **Deployed revision:** `main@ff29218`
- **Deploy ID:** `6b0df7fa2b3c9b342a4a857c`
- **Date:** 2026-11-30
- **Environment (as reported by the owner):** signed-in Chrome 156 Guest window, Disable cache on.
- **Forge's role:** Forge ran no command, test or request against the hosted site. Forge only read the files named below and compared text. Forge wrote no test code for this file, and the comparison is Forge's own manual reading, not a machine diff, so Natty or Orion should spot-check it.
- **Sources compared:** the `[[headers]]` rules in `netlify.toml` at commit `ff29218` (read with `git show ff29218:netlify.toml`), and the earlier owner-observed values in `docs/status/2026-11-28-hosted-verification-owner-observed.md`.

## Owner results (verbatim)

The text between the markers is exactly as given.

====
1. Deploy & Privacy Access Check
- Published `main@ff29218` (Deploy ID `6b0df7fa2b3c9b342a4a857c`) to Production while keeping visitor access strictly Private and automatic publishing off.
- Verified in a signed-out Incognito window that both https://guardian-suite.netlify.app and https://6b0df7fa2b3c9b342a4a857c--guardian-suite.netlify.app display Netlify's "This site is private" protection screen.

2. Post-Deploy Header Check (Signed-in Chrome 156 Guest window, Disable cache on)
- `/` (HTTP 200):
  - Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'none'; worker-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'
  - Cross-Origin-Resource-Policy: same-origin
- `/scamshield` (HTTP 200):
  - Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' blob:; connect-src 'self'; worker-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'
  - Cross-Origin-Resource-Policy: same-origin
- `/resources` (HTTP 200):
  - Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'none'; worker-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'
  - Cross-Origin-Resource-Policy: same-origin
- `/js/app.js` (HTTP 200):
  - Content-Security-Policy: default-src 'none'; frame-ancestors 'none'
  - Cross-Origin-Resource-Policy: same-origin
- `/workers/opencv/opencv-worker.js` (HTTP 200):
  - Content-Security-Policy: default-src 'none'; script-src 'self' 'wasm-unsafe-eval' 'unsafe-eval'; connect-src 'none'; worker-src 'none'
  - Cross-Origin-Resource-Policy: same-origin
- `/workers/tesseract/worker.min.js` (HTTP 200):
  - Content-Security-Policy: default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; connect-src 'self'; worker-src 'none'
  - Cross-Origin-Resource-Policy: same-origin
- `/vendor/opencv/opencv.js` (HTTP 200):
  - Content-Security-Policy: default-src 'none'; frame-ancestors 'none'
  - Cross-Origin-Resource-Policy: same-origin
- `/vendor/tesseract/lang/eng.traineddata.gz` (HTTP 200):
  - Content-Security-Policy: default-src 'none'; frame-ancestors 'none'; sandbox
  - Cross-Origin-Resource-Policy: same-origin
- `/this-page-does-not-exist` (HTTP 404):
  - Returned HTTP 404 with standard Netlify platform headers only (no custom Content-Security-Policy or Cross-Origin-Resource-Policy, matching the accepted F2 residual risk).

3. Resources Page & Practice Smoke Test
- Verified `/resources` displays the three new introductory paragraphs, removes both placeholders, and opens all six external links (the four US government resources + OpenCV 5.1.0 release + Tesseract.js GitHub) in a new tab with zero non-toolbar Console CSP errors.
- Smoke test: Ran the bundled practice example on `/scamshield` and confirmed it completed and displayed "Strong warning signs".

Both GitHub and Netlify remain strictly Private with automatic publishing off.
====

## Reconciliation of CSP and CORP

Method: each reported CSP and CORP string was compared character for character (by Forge reading, not a machine diff) with the value in the matching `[[headers]]` rule of `netlify.toml` at `ff29218`, and with the value Natty reported on 2026-11-28 for the same path or path group. Nothing was run against the site.

Only the CSP and CORP lines were reported this time. The other headers in each set were not re-reported: `X-Content-Type-Options`, `Referrer-Policy`, `Cross-Origin-Opener-Policy`, `X-Frame-Options` and `Permissions-Policy` for the page rules, and `X-Content-Type-Options` and `Referrer-Policy` for the worker, script and asset rules. This record therefore says nothing new about those headers. The 2026-11-28 record is the only owner-reported source for them, and it was taken at `60eedd8`.

| URL | HTTP | Matching rule in `netlify.toml` at `ff29218` | CSP vs toml | CORP vs toml | CSP and CORP vs 2026-11-28 owner values |
|---|---|---|---|---|---|
| `/` | 200 | `for = "/"` (page set) | Match | Match (`same-origin`) | Match (2.1) |
| `/scamshield` | 200 | `for = "/scamshield"` (scan page set) | Match | Match | Match (2.7; CSP only was pasted then) |
| `/resources` | 200 | `for = "/resources"` (page set) | Match | Match | Match (2.6) |
| `/js/app.js` | 200 | `for = "/js/*"` (script set) | Match | Match | Match (2.8, 3.1) |
| `/workers/opencv/opencv-worker.js` | 200 | `for = "/workers/opencv/*"` | Match (contains `'unsafe-eval'`) | Match | Match (2.9; CSP only was pasted then) |
| `/workers/tesseract/worker.min.js` | 200 | `for = "/workers/tesseract/worker.min.js"` | Match (no `'unsafe-eval'`) | Match | Match (2.10; CSP only was pasted then) |
| `/vendor/opencv/opencv.js` | 200 | `for = "/vendor/opencv/*"` (script set) | Match | Match | Match (2.8 and 2.11 script set) |
| `/vendor/tesseract/lang/eng.traineddata.gz` | 200 | `for = "/vendor/tesseract/lang/*"` (asset set, `sandbox`) | Match | Match | Match (the 2026-11-28 record's later supplementary entry for 2.12 pasted this CSP and CORP; the first owner text gave only availability) |

Count: 8 Match, 0 Discrepancy (8 URLs, each compared on CSP and CORP).

`unsafe-eval` appears only in the OpenCV worker response among the eight reported here, which matches the toml. This does not cover URLs that were not reported.

## 404 line

`/this-page-does-not-exist` returned HTTP 404 with standard Netlify platform headers only, with no custom CSP or CORP. The toml has no rule that matches a missing path (no `/*` rule, by design), so this agrees with the toml. It is consistent with the owner-accepted F2 residual risk. Not a new finding. Only the owner's summary was given: the actual header list was not pasted, so Forge cannot check "platform headers only" beyond the owner's statement.

## Resources page and smoke test (owner-observed)

- `/resources` shows the three new introductory paragraphs, both placeholders are gone, and all six external links (four US government resources, the OpenCV 5.1.0 release, the Tesseract.js GitHub page) open in a new tab, with zero non-toolbar Console CSP errors. Owner-observed. Not reproduced by Forge. The link destinations and the Console output were not pasted.
- Practice example on `/scamshield` completed and displayed "Strong warning signs". Owner-observed. Not reproduced by Forge.
- Signed-out Incognito check showed Netlify's "This site is private" screen for both the production and the deploy-ID URLs. Owner-observed.

## Observed / Interpretation / Unresolved

- **Observed:** the eight reported CSP and CORP pairs equal the `netlify.toml` rules at `ff29218` and the 2026-11-28 owner values. The 404 had platform headers only, as reported.
- **Interpretation:** for these eight URLs, the deployed CSP and CORP agree with the approved header specification as written in `netlify.toml`.
- **Unresolved:**
  - The non-CSP, non-CORP headers were not re-reported for this deploy.
  - Paths not listed above (for example `/about`, `/how-it-works`, `/assessments`, the `.html` variants, `/404.html`, `/css/*`, `/assets/*`, `/samples/*`, the other vendor files) were not re-checked at `ff29218`.
  - The 404 header list was not pasted.
  - The Resources page claims and the smoke test have no pasted output.

## Limitations

- Owner-reported, not independently reproduced. No Forge command, request or browser run.
- Manual string comparison, not a machine diff.
- Minor note, not a header discrepancy: the comment block at the top of `netlify.toml` at `ff29218` still says "deployed from main@60eedd8". This is a stale comment and does not affect any header.
- Applies only to the URLs listed, at `main@ff29218`, Deploy ID `6b0df7fa2b3c9b342a4a857c`, in the owner's reported Chrome 156 session.

## Conclusion

No material discrepancy found, within the limits above. Nothing in this file is marked Verified.
