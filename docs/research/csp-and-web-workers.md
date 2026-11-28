# Research note: running OpenCV.js in a Web Worker under a strict CSP

Author: Quill (documentation). Date: 2026-11-21.

> **Status labels.** The CSP failure below is **Tested, FAILED** (one run, one machine). The root-cause explanation is a combination of cipher-review static inspection (review, not test) and source reading, and much of it is **unconfirmed**. ADR-0002 is **Proposed**, not adopted. Nothing here is **Verified**. This note contains no privacy claim. Details of unfixed security issues are not described beyond what ADR-0002 already records.

## 1. Question

ScamShield is meant to be a static Netlify site with a strict Content Security Policy (CSP), with no `'unsafe-eval'`. A CSP is a set of browser rules, sent as a header, about which scripts and connections a page may use. Can OpenCV.js run in a Web Worker under such a policy, and if not, what are the options?

## 2. Method

1. Run the harness `csp` phase: serve the page and the worker with the candidate policy and see whether OpenCV.js initializes ([harness details](opencv-js-feasibility.md)).
2. Ask cipher-review to inspect the file and the sources read-only.
3. Read the official sources (Emscripten, OpenCV build files, W3C CSP3, WHATWG workers, Netlify headers).
4. Cipher drafted [ADR-0002](../adr/0002-opencv-js-csp-strategy.md) from these, cipher-review reviewed it (eight findings), and Cipher revised it.

Candidate policy used in the run (served on the page and the worker script):

```
default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'; connect-src 'self'; img-src 'self' blob: data:; style-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'
```

## 3. Findings

### 3.1 Initialization fails under the strict policy

**Observed** (run `20261121T224448Z`, harness revision 3, verdict as emitted **FAIL**)
- Initialization threw an `EvalError`: "Evaluating a string as JavaScript violates the following Content Security Policy directive because 'unsafe-eval' is not an allowed source of script: script-src 'self' 'wasm-unsafe-eval'".
- Tests that depend on initialization were `error` or `notrun`. P1 (policy compatibility) failed.
- N2 also failed, but because the harness's allowlist omitted `/qr/manifest.json`. Per Orion this is a harness issue, not an application finding. The verdict stays FAIL as emitted.
- No `securitypolicyviolation` events were captured (`violations []`) even though a CSP error occurred.

Evidence: [2026-11-21-opencv-feasibility-evidence.md](../status/2026-11-21-opencv-feasibility-evidence.md), section 6.6.

**Interpretation**
- With `'wasm-unsafe-eval'` alone, this file did not initialize in this run. That keyword allows WebAssembly compilation only. Evaluating JavaScript strings needs `'unsafe-eval'`.
- The run does not show whether the page or the worker raised the error.

### 3.2 Root cause (partly unconfirmed)

**Observed (cipher-review static inspection, not a test)**
- The file contains four places that build functions from text with `new Function`, and no `eval(`. They are in Emscripten's "embind" glue (the code that connects C++ to JavaScript), not in OpenCV's image algorithms.

**Interpretation**
- Embind builds small helper functions at run time, so a policy without `'unsafe-eval'` blocks them. This matches the `EvalError`.

**Unresolved**
- Which exact call raised the error in the test was not traced.

### 3.3 The `DYNAMIC_EXECUTION=0` build flag

**Observed (from sources)**
- Emscripten's `settings.js` says `DYNAMIC_EXECUTION=0` means "we do not emit eval() and new Function()". Default is 1. It does not mention embind.
- Emscripten 1.38.30's `embind.js` has `#if DYNAMIC_EXECUTION == 0` branches at four places, so embind handled the flag in that old version.
- OpenCV's `build_js.py` accepts `--build_flags`, which end up in the compiler flags. It already uses the same route for `-s SINGLE_FILE=1`, so the flag *probably* reaches the link step. That is an inference, not proof.

**Unresolved**
- Whether embind in Emscripten 3.1.54 / 4.0.20 and later (what OpenCV 5.1.0 targets) builds without `new Function` when the flag is set. Only 1.38.30 and the current main branch were read.
- A real build with a pinned toolchain is the only way to confirm.

### 3.4 Workers have their own policy

**Observed (from sources)**
- WHATWG: a worker started from a URL builds its policy from its own script response (workers.html, lines 1573-1577). CSP3 says every policy that applies is enforced (line 1622).

**Interpretation (cipher-review F6, a review finding)**
- A worker script served with no CSP header is likely not covered by the page's CSP, so the page's `connect-src` would not limit it. Hence ADR-0002 says the worker response must carry its own strict policy. Whether Chrome behaves this way is an untested question (ADR-0002 test 3).
- A policy that adds `'unsafe-eval'` to the worker response should not change the page's policy.

**Unresolved**
- How blob: and data: workers inherit policy (rule is in a spec page that was not fetched). The page's `worker-src 'self'` should block them. ADR-0002 test 4.

### 3.5 Netlify header concatenation risk

**Observed (Netlify docs, line numbers from the fetched copy)**
- Wildcards match within a path segment. Same-name headers in `_headers` are concatenated into one header. The page does not say which path rule wins when rules overlap.

**Interpretation (cipher-review F5, Suspected, Medium)**
- A strict CSP on `/*` plus a relaxed worker-path rule could be combined, so the worker would keep the strict policy and still block eval. A loose pattern could instead leak the relaxed policy to other files. ADR-0002 therefore requires separate, non-overlapping rules, not a global CSP.

**Unresolved**
- How Netlify actually combines overlapping rules. Only a deploy-preview test can answer this. No deploy was done, and any deploy needs Natty's approval.

## 4. ADR-0002 in brief (Proposed, not adopted)

[ADR-0002](../adr/0002-opencv-js-csp-strategy.md) was written by Cipher. Its status is **Proposed**. It needs a follow-up cipher-review (pending when this note was written (security review retained privately)) and Natty's decision. No CSP or build change has been made.

| | Option 1: custom build with `-sDYNAMIC_EXECUTION=0` | Option 2: vendored prebuilt file, `'unsafe-eval'` only on the worker |
|---|---|---|
| Idea | Build OpenCV.js ourselves so no `new Function` is emitted | Self-host the downloaded file and let only the worker script use `'unsafe-eval'` |
| Page CSP | Strict | Strict |
| Cost | High: needs a pinned toolchain; conflicts with the no-build MVP | Low: no toolchain; needs path-scoped headers |
| Main risk | Embind behaviour with newer toolchains unconfirmed | Unsigned file of unverified provenance running with `'unsafe-eval'`; 15.86 MB size; header mistakes |
| Needs from Natty | Approval to install the toolchain | Explicit acceptance of the provenance risk |

Rules common to both: the worker response carries its own full strict CSP including `connect-src 'none'`; no CSP on `/*`; never widen the page CSP.

ADR-0002's proposed (not decided) path: Option 2 only after Forge records tests 1-9 and 11 and Natty accepts the risk, with an Option 1 spike in parallel. Eleven tests are listed in the ADR.

## 5. Limitations

- One CSP run, one browser (headless Chrome 157), one machine.
- The harness could not capture violation events, so it cannot say which directive or context blocked what.
- The diag phase and any Netlify header test were not run.
- ADR-0002 notes that its Context section describes the scratch runs as "not yet recorded as Forge evidence". Forge has since recorded them in the file linked above.
- The ADR relies in part on summaries for the MDN `script-src` page, marked unconfirmed in the ADR.

## 6. Sources

Checked 2026-11-21. "Version" is the branch or tag actually fetched.

| Title | URL | Version | Date checked |
|---|---|---|---|
| Emscripten `src/settings.js` | https://raw.githubusercontent.com/emscripten-core/emscripten/main/src/settings.js | main (no release pinned) | 2026-11-21 |
| Emscripten `src/embind/embind.js` | https://raw.githubusercontent.com/emscripten-core/emscripten/1.38.30/src/embind/embind.js | 1.38.30 | 2026-11-21 |
| Emscripten `src/lib/libembind.js` (fetched, not relied on) | https://raw.githubusercontent.com/emscripten-core/emscripten/main/src/lib/libembind.js | main | 2026-11-21 |
| Emscripten ChangeLog (fetched, not relied on; newest entry dated today, not treated as an established release) | https://raw.githubusercontent.com/emscripten-core/emscripten/main/ChangeLog.md | main | 2026-11-21 |
| OpenCV `platforms/js/build_js.py` | https://raw.githubusercontent.com/opencv/opencv/5.1.0/platforms/js/build_js.py | tag 5.1.0 | 2026-11-21 |
| OpenCV `modules/js/CMakeLists.txt` | https://raw.githubusercontent.com/opencv/opencv/5.1.0/modules/js/CMakeLists.txt | tag 5.1.0 | 2026-11-21 |
| W3C Content Security Policy Level 3 | https://www.w3.org/TR/CSP3/ | Working Draft as served | 2026-11-21 |
| WHATWG HTML Living Standard, Web workers | https://html.spec.whatwg.org/multipage/workers.html | Living Standard as served | 2026-11-21 |
| Netlify Docs, Headers | https://docs.netlify.com/manage/routing/headers/ | as served | 2026-11-21 |
| MDN, CSP `script-src` (cited by ADR-0002; read via summary, unconfirmed against raw text) | https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/script-src | as served | 2026-11-21 |

## 7. Evidence and related files

- Forge evidence: [2026-11-21-opencv-feasibility-evidence.md](../status/2026-11-21-opencv-feasibility-evidence.md)
- cipher-review (review, not test): draft review (security review retained privately), follow-up (security review retained privately)
- Decisions: [ADR-0001](../adr/0001-scamshield-mvp-architecture.md), [ADR-0002](../adr/0002-opencv-js-csp-strategy.md)
- Related notes: [opencv-js-feasibility.md](opencv-js-feasibility.md), [network-monitoring-method.md](network-monitoring-method.md)
