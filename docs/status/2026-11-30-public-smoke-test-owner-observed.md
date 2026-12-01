Publication copy: private references and local paths removed; original preserved privately.

# Public smoke test (signed-out), owner-observed, 2026-11-30

Status: OWNER-OBSERVED, NOT AGENT-EXECUTED. Nothing in this file is Verified.

## What was tested
- Type: owner-observed signed-out smoke test after Netlify "Make public". Not executed by any agent. Forge only recorded the owner's reports.
- Deployed revision: main@ff29218
- Deploy ID: 6b0df7fa2b3c9b342a4a857c
- Date: 2026-11-30
- Scope: the 10-item smoke checklist, plus COOP/CORP and page-header observations.

## Commands (exact)
None run by Forge or any agent. Results come from the owner's browser observations (Network and Console panels) and the owner's reports to Orion, quoted or faithfully summarized below.

## Environment
Owner's signed-out browser session against the public site. Browser name and version, OS, and cache state were not recorded in Orion's records. Not recorded here.

## Results by checklist item (owner reports)

| # | Item | Owner-reported result |
|---|---|---|
| 1 | Homepage loads publicly | Loads publicly. HTTP 200, expected CSP. |
| 2 | No Netlify editing toolbar visible | No Netlify editing toolbar visible. A platform-injected `hud?variant=public` request was observed in the Network panel, from host `app.netlify.com`. |
| 3 | `/` headers | HTTP 200 with the expected page CSP. The owner reports the values as expected. The CSP line was not pasted into Orion's records, so there was no character-level comparison. |
| 4 | OpenCV worker | HTTP 200 with the expected CSP, including `'unsafe-eval'` (same caveat: no pasted line, no character-level comparison). Its console is empty. |
| 5 | Console, homepage and Resources page | Two CSP violations from `about:srcdoc`: an inline style blocked under `style-src 'self'`, and an inline script blocked under `script-src 'self'`. They are consistent with Netlify's injected public HUD. They show that inline execution was blocked, not that the external HUD resource was prevented from loading. No other application errors. |
| 6 | Practice example | Completed all five steps and showed "Strong warning signs". |
| 7 | Requests | Application requests were limited to `guardian-suite.netlify.app` and `blob:` URLs. The additional host `app.netlify.com` is associated with the Netlify HUD (platform, not application). |
| 8 | Resources page external links | 8 external links (6 new, 2 existing). |
| 9 | Unmatched route | HTTP 404 with the custom page and the "Powered by Netlify" badge visible. This route does not receive the custom CSP (F2, accepted residual risk). Its console shows only the expected 404 error. The HUD blocking observation is NOT generalized to this route. |
| 10 | Deploy permalink | Loads publicly, HTTP 200, expected CSP. |

Also reported: COOP and CORP show the expected same-origin values. The ScamShield and Resources pages return HTTP 200 with the expected CSP.

## Owner decision (quoted)
"I accept the observed Netlify platform branding and HUD behaviour for v1.0.0. Do not weaken our CSP to accommodate it."

## Classification: application vs hosting platform

| Observation | Belongs to | Notes |
|---|---|---|
| HTTP 200 and expected CSP on `/`, ScamShield, Resources, worker, permalink | Application | Owner-reported. No character-level comparison. |
| Worker CSP includes `'unsafe-eval'` | Application | As designed. Same caveat as above. |
| COOP and CORP same-origin | Application | Owner-reported. |
| Practice example, five steps, "Strong warning signs" | Application | Owner-observed behaviour only. |
| Resources page, 8 external links | Application | Static curated links. |
| Requests to `guardian-suite.netlify.app` and `blob:` | Application | Owner-observed list only. |
| `hud?variant=public` request to `app.netlify.com` | Hosting platform | Injected by Netlify. Not an application request. |
| Two CSP violations from `about:srcdoc` (inline style, inline script) | Hosting platform HUD, blocked by application CSP on CSP-protected pages | Shows inline execution blocked. Does not show that the external HUD resource was prevented from loading. Observed on the homepage and Resources page only. |
| 404 route: custom page, "Powered by Netlify" badge, no custom CSP | Hosting platform behaviour (F2, accepted residual risk) | HUD blocking not generalized to this route. |

## Observed / Interpretation / Unresolved
- Observed: the owner's reports above.
- Interpretation: the reports are consistent with the application serving expected headers on the routes checked, and with Netlify injecting a HUD that the application CSP blocks on CSP-protected pages. This is an interpretation of owner reports, not a test result.
- Unresolved: exact header strings were not compared character by character. Browser, version, OS and cache state were not recorded. Network contents beyond the reported hosts were not captured as a log. Whether the blocking applies to any route beyond the homepage and Resources page was not observed and is not claimed.

## Unchanged
The approved network sentence, the overall Strict FAIL, P1b and P12 held, and the accepted limitations are unchanged. This is a scoped owner observation, not a network verification.

## Limitations
No agent ran any test. No request log, NetLog, or header dump is attached. Forge cannot verify the owner's observations. Nothing here covers screenshot-processing network behaviour, storage, or accessibility.

## Conclusion
Release-blocking discrepancies: none found among the reported items. Nothing is Verified.
