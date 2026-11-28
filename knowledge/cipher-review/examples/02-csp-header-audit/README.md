# Example 02: CSP header audit

**Status: Unverified, not yet checked.** Nothing here was run. The grep commands and expected output were written by hand and need Natty's approval to run. Forge would run them and record the output in `docs/status/`. The file and paths are **synthetic** and fictional. Nothing here is project config, and the file is named `_headers.synthetic` so a build never picks it up as a real `_headers`.

## What it shows

[_headers.synthetic](_headers.synthetic) imitates a Netlify `_headers` file for a fictional site whose worker entry script is `/js/check-worker.js`. It has three deliberate issues: a CSP on `/*` that overlaps every other rule, a loose `/js/*` glob that grants `'unsafe-eval'`, and a worker-side rule with no `connect-src`. [model-audit.md](model-audit.md) is the audit result. The checklist behind it is [note 02](../../docs/02-auditing-csp-provenance-and-untrusted-text.md), section A, and ADR-0002's mandatory header design.

## Reproducing the evidence

Run from this folder (**requires Natty's approval**; not run by cipher-review). Line numbers are lines of `_headers.synthetic`.

**1. Rule paths** (`grep -n '^/' _headers.synthetic`):

```
2:/*
6:/index.html
9:/js/*
```

**2. CSP on `/*`** (`grep -n -A1 '^/\*$' _headers.synthetic`):

```
2:/*
3-  Content-Security-Policy: default-src 'self'; script-src 'self'
```

**3. Loose glob** (`grep -n -A1 '^/js/\*$' _headers.synthetic`):

```
9:/js/*
10-  Content-Security-Policy: default-src 'self'; script-src 'self' 'wasm-unsafe-eval' 'unsafe-eval'
```

**4. Keyword grep, quoted versus unquoted.** Quoted matches only the exact keyword (`grep -n "'unsafe-eval'" _headers.synthetic`):

```
10:  Content-Security-Policy: default-src 'self'; script-src 'self' 'wasm-unsafe-eval' 'unsafe-eval'
```

Unquoted (`grep -n 'unsafe-eval' _headers.synthetic`) also matches the page rule, because of `'wasm-unsafe-eval'`:

```
7:  Content-Security-Policy: default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'; connect-src 'self'; img-src 'self' blob:; style-src 'self'; base-uri 'none'; form-action 'none'
10:  Content-Security-Policy: default-src 'self'; script-src 'self' 'wasm-unsafe-eval' 'unsafe-eval'
```

**5. connect-src present only on the page rule** (`grep -n 'connect-src' _headers.synthetic`):

```
7:  Content-Security-Policy: default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'; connect-src 'self'; img-src 'self' blob:; style-src 'self'; base-uri 'none'; form-action 'none'
```

`grep -c 'connect-src' _headers.synthetic` should print `1`. `grep -c 'Content-Security-Policy' _headers.synthetic` should print `3`.

**6. No exact rule for the worker file** (`grep -n 'check-worker' _headers.synthetic`): no output. The exit status is 1 (`echo $?` prints `1`).

## What these checks cannot show

Grep reads text. It cannot show which rule Netlify applies, how overlapping rules combine, whether `/` matches `/index.html`, or what a browser enforces. Those need a deploy preview and Forge (ADR-0002 test 8). They appear as Untested concerns in the audit.

## Known gaps

- Hand-written expected output; if a line differs by whitespace, fix the example, not the audit.
- The `connect-src` fallback to `default-src` is general CSP knowledge with no recorded source ([sources.md](../../sources.md), "Not covered").
