# Model audit of _headers.synthetic

**Unverified model answer on synthetic input. Not a finding about the project.** cipher-review ran nothing. Line numbers are lines of `_headers.synthetic`. The audit is judged against ADR-0002's mandatory header design (Proposed, not adopted), applied to the fictional worker `/js/check-worker.js`.

## Rule overlap matrix

| URL | Rules that match | CSP-bearing rules |
|---|---|---|
| `/index.html` | `/*`, `/index.html` | 2 (should be 1) |
| `/js/check-worker.js` | `/*`, `/js/*` | 2 (should be 1, on the exact path) |

## Findings

| ID | Status | Severity | Finding | Evidence | Recommendation |
|---|---|---|---|---|---|
| HDR-1 | Confirmed (overlap); effect Untested concern | Medium | A CSP is set on `/*`, so it overlaps the page rule and the worker rule. Same-name headers are concatenated (SR3 line 275) and each policy is enforced (SR2 line 1622), so the page may get two policies, and the worker may keep the strict `script-src 'self'` and still block eval. Path-rule precedence is undocumented. | lines 2-3: `/*` then `Content-Security-Policy: default-src 'self'; script-src 'self'` | Atlas via Orion: remove the CSP from `/*`. Non-CSP headers (line 4) may stay. Forge: deploy-preview test (ADR test 8). |
| HDR-2 | Confirmed | Medium | `/js/*` is a loose glob that grants `'unsafe-eval'` to every file under `/js/` that is used as a worker entry. ADR-0002 confines it to one exact URL. | lines 9-10: `/js/*` then `... script-src 'self' 'wasm-unsafe-eval' 'unsafe-eval'`. No `check-worker` anywhere in the file. | Replace with a rule on the exact path `/js/check-worker.js`. |
| HDR-3 | Confirmed | Medium | The worker-side rule is not the full strict policy: `default-src 'self'` instead of `'none'`, no `connect-src`, no `base-uri`, no `form-action`. If `connect-src` is absent it falls back to `default-src` (general, unsourced), so same-origin requests stay allowed. ADR-0002 requires `connect-src 'none'`. | line 10 has no `connect-src`; only line 7 does (`grep -c` prints 1). | Use `default-src 'none'; script-src 'self' 'wasm-unsafe-eval' 'unsafe-eval'; connect-src 'none'; base-uri 'none'; form-action 'none'`. |
| HDR-4 | Untested concern | Medium (provisional) | The page rule is on `/index.html`. Whether a request for `/` matches it is not stated in the recorded sources. After HDR-1 is fixed, an unmatched `/` would have no page CSP at all. | line 6: `/index.html` | Forge: request `/` and `/index.html` on a deploy preview and record the headers. |
| HDR-5 | Confirmed | Info | The page rule matches the design: no `'unsafe-eval'`, only `'wasm-unsafe-eval'`, `worker-src 'self'`, `base-uri` and `form-action` set to `'none'`. `img-src blob:` is allowed only if previews need it (ADR-0001, line 169). | line 7 | None. Confirm `blob:` is needed. |
| HDR-6 | Confirmed | Info | `X-Content-Type-Options: nosniff` is repeated on `/*` and `/js/*`. It is not a CSP. Whether the duplicated value matters on Netlify is not stated in the recorded sources. | lines 4 and 11 | Optional: keep one copy. |

**Blocks "done" (ADR-0001, line 204):** HDR-1, HDR-2, HDR-3, and HDR-4 until tested. This review resolves nothing; a fix needs a new review pass and Forge's recorded test.

## Suggested shape (untested)

```
/index.html
  Content-Security-Policy: <page policy as line 7>

/js/check-worker.js
  Content-Security-Policy: default-src 'none'; script-src 'self' 'wasm-unsafe-eval' 'unsafe-eval'; connect-src 'none'; base-uri 'none'; form-action 'none'
```

Include `/` for the page if the preview shows it is not matched. The `'unsafe-eval'` part exists only for ADR Option 2, and only after Natty accepts that risk.

## Not reviewed

- Real Netlify behavior (matching, precedence, `/` mapping). Only a deploy preview answers it.
- What the site actually loads, since the synthetic site has no HTML or code.
- Browser enforcement of any of these policies, and violation reporting.
- `netlify.toml` headers, which are out of this example's scope.
