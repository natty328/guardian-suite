# Research note: Netlify static hosting and headers

Author: Quill. Date: 2026-11-24. Type: research note, not test evidence. Nothing is deployed, and deploying needs Natty's separate approval.

## Question

How does Netlify serve a static site with no build step, and how are response headers set?

## Method

Two official Netlify pages were read with the fetch tool (summaries, not raw text), so claims are marked **[UNCONFIRMED]**. The project's current `netlify.toml` was read for comparison. No project data was put in any request.

## Findings (what the sources say)

- In `netlify.toml`, `[build] publish` names the folder of finished files that Netlify deploys. `[build] command` is what runs before deploying. [N1]
- The configuration page does not say what happens when no build command is given. That is a gap. It must be checked on a real deploy preview, not assumed. [N1]
- Custom headers can be set in two ways: a plain `_headers` file in the publish directory, or `[[headers]]` tables in `netlify.toml`. Header names are case-insensitive. Paths allow `*` wildcards and `:name` placeholders. [N1, N2]
- Custom headers apply only to files Netlify serves itself. They do not apply to proxied content or to Functions and Edge Functions. [N2]
- Multi-value headers are written as repeated lines in `_headers` or a multi-line string in `netlify.toml`, and are collapsed into one header. [N2]
- Headers are global across builds and cannot be scoped to a branch or deploy context by default. [N1, N2]
- Some headers are ignored because Netlify manages them (for example `Set-Cookie`, `Content-Length`, `Server`, `Date`). [N2]

## What the project does today

`netlify.toml` contains only `[build]` with `publish = "public"`. It sets no headers on purpose, because the CSP strategy (ADR-0002) is still Proposed. That means no security headers are served yet. Status: **Implemented (config only), not deployed, not tested on Netlify**.

Existing related notes: [csp-and-web-workers.md](csp-and-web-workers.md), and Cipher's note on how Netlify joins same-name headers in [knowledge/cipher/sources.md](../../knowledge/cipher/sources.md) (S5, S15, mostly unconfirmed).

## Unresolved

- Behavior with no build command (see above).
- Rule precedence when `_headers` and `netlify.toml` both set headers, and how overlapping paths are chosen. Not stated in the pages read.
- Content types served for `.wasm` and worker files. Not read.

## Sources

| ID | Title | URL | Version | Date checked | Confidence |
|---|---|---|---|---|---|
| N1 | Netlify Docs, file-based configuration (`netlify.toml`) | `https://docs.netlify.com/build/configure-builds/file-based-configuration/` | page shows "Last updated: Nov 10, 2026"; no software version | 2026-11-24 | Summary only **[UNCONFIRMED]** |
| N2 | Netlify Docs, Headers | `https://docs.netlify.com/manage/routing/headers/` | page shows "Last updated: Dec 1, 2025"; no software version | 2026-11-24 | Summary only **[UNCONFIRMED]** |
