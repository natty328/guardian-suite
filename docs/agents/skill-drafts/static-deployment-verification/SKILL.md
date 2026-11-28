---
name: static-deployment-verification
description: Use when preparing, configuring, or checking the Netlify static deployment, its headers (_headers / CSP rules), deploy previews, or the Chrome check of the live site.
---

<!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->

# Static deployment verification (Netlify)

Decisions: ADR-0001 (Accepted): static site, no build command, publish folder served as-is, Chrome required, Firefox and Safari best-effort. ADR-0002 (Proposed at time of writing: confirm its status) sets the header design.

## Approvals
Each Netlify-GitHub connection, each deploy, each push to `main`, and each deploy preview use needs its own explicit yes from Natty. Do not run Netlify CLI commands without it. Editing config is not a deploy, but report every change.

## Configuration
1. No build command. Publish folder is the repo's site folder. Atlas owns netlify.toml.
2. Cipher defines headers in docs/security/headers.md. Atlas applies them through Orion. cipher-review reviews. Forge verifies.
3. CSP rules must not overlap (ADR-0002 mandatory design):
   - No CSP on `/*`.
   - One explicit rule per HTML path (strict page CSP).
   - One rule for the exact worker file path (its own full strict CSP).
   - Same-name headers are concatenated and precedence between overlapping paths is undocumented, so overlap can give a combined policy nobody intended.
   - Never widen the page CSP to make the worker work.
4. No external requests at runtime: no CDN, remote fonts, analytics, or third-party scripts.

## Deploy-preview checks (Forge, Chrome)
- [ ] Request each HTML path: it has the page CSP.
- [ ] Request the exact worker path: it has the worker CSP.
- [ ] Request adjacent and other paths: none carries a relaxed policy.
- [ ] No doubled or combined CSP surprises.
- [ ] Network guard check against the deployed URL (see network-guard-check).
- [ ] Core flow works in Chrome: load, upload a synthetic image, process, save, reload, delete, reset.
- [ ] Resources page loads with no outside requests on load.
- Record exact commands, output, Chrome version, and the URL in docs/status/ (evidence-recording).

## Outputs
Evidence file, list of any header mismatches for Cipher/Atlas via Orion, and the Netlify URL plus GitHub link for submission once Natty approves.

## Links
- ADR-0001, ADR-0002; docs/research/csp-and-web-workers.md
- knowledge/atlas/, knowledge/cipher/, knowledge/forge/
- cipher-review pass needed for any CSP or header change.
