# Note 02: static deployment on Netlify and per-path headers

Owner: Atlas. Date: 2026-11-21. Status: **Unverified**. Source IDs are in [sources.md](../sources.md). Header policy itself belongs to Cipher; this note covers mechanics only. No `netlify.toml` or `_headers` file exists in the repo, and this note changes none.

## 1. Static deploy

ScamShield is a static site with no backend (CLAUDE.md). ADR-0001 leaves open whether a small asset-preparation step is needed; Netlify itself would run no build command. A `_headers` file must end up in the publish directory (R1), so if a build step ever copies files, it must copy `_headers` too. Deploying, Netlify CLI use and connecting Netlify to GitHub each need Natty's approval; none was done.

## 2. Two ways to set headers (R1)

- A plain text `_headers` file in the publish directory. A path line, then indented `Name: value` lines. `#` starts a comment. Header names are case insensitive.
- `[[headers]]` tables in `netlify.toml` with `for = "/path"` and `[headers.values]`.

```
# illustrative layout only; values are Cipher's to decide
/index.html
  Content-Security-Policy: <page policy>

/worker.js
  Content-Security-Policy: <worker policy>
```

Pick one method per rule set so a reader sees all rules in one place (a recommendation, not from R1).

## 3. Path matching and concatenation (R1)

- Wildcard `*` "can be used at any place inside of a path segment to match any character" (R1, re-read 2026-11-25). R1 does **not** say whether `*` matches across `/` into subdirectories (correction: an earlier wording here read as "within one segment only", which R1 does not state either). `netlify.toml` (applied 2026-11-25) relies on `/js/*` covering `/js/ui/render.js` etc.; that needs Forge's deploy-preview check (spec H2). A placeholder `:name` must start a segment and matches anything except `/`. They cannot share a segment.
- Several lines with the **same header name** are concatenated into one header, per R1 citing RFC 7230. For `Cache-Control` that is harmless. For `Content-Security-Policy` it is dangerous: browsers enforce every policy they receive, so a global policy plus a path policy means both apply, and the strictest combination wins (CSP3: each policy is enforced; R7).
- R1 does **not** say how overlapping path rules are ordered or merged. Treat precedence as unknown.

## 4. Non-overlapping CSP rules (ADR-0002, Proposed)

ADR-0002's mandatory design, restated for implementers:

1. Never put a CSP on `/*`.
2. One explicit rule per HTML path (strict page policy).
3. One explicit rule for the exact worker entry file (worker policy; it adds `'unsafe-eval'` only under Option 2). Each rule matches different paths, so concatenation never combines two CSPs.
4. `opencv.js`, loaded by `importScripts`, runs under the worker's policy from the entry script's response (R6; ADR-0002), so it needs no CSP of its own. ADR-0002 test 8 still checks what it is served with.
5. Never widen the page CSP to make the worker work.

Why the worker needs its own header: a worker's policy comes from its script response, not automatically from the page (R6). ADR-0002 test 3 decides what happens with no header.

## 5. Deploy-preview verification (needs Natty's approval)

Local servers cannot prove Netlify's behavior (precedence, MIME types, concatenation). ADR-0002 test 8 asks for a deploy preview: request each HTML path, the exact worker path and adjacent files, and record the response headers. Expected: page CSP on HTML only, worker CSP on the worker only, no `'unsafe-eval'` elsewhere, no doubled CSP, none on `/*`. Creating a preview is a deploy, so it needs Natty's explicit approval and a cipher-review pass on the final rules. [Example 02](../examples/02-local-static-server/README.md) is a local rehearsal of the expected header shape, not a substitute.

## 6. Open items

Precedence of overlapping rules; Netlify's MIME type for `.wasm` and `.traineddata.gz` (R1 is silent); final page CSP text (Cipher).
