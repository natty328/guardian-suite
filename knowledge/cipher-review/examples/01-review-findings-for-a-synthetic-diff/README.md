# Example 01: review findings for a synthetic diff

**Status: Unverified, not yet checked.** Nothing here was run. The grep commands and expected output below were written by hand from the file contents and need Natty's approval to run. Forge would run them and record the output in `docs/status/`. All code and data are **synthetic** (`example.test`, fictional names). Nothing here is project code.

## What it shows

[synthetic-change.diff](synthetic-change.diff) adds one new file with four planted problems. [model-findings.md](model-findings.md) is the findings table cipher-review would produce for it, in the format from [note 01](../../docs/01-independent-review-method.md). The checklist behind it is [note 02](../../docs/02-auditing-csp-provenance-and-untrusted-text.md), section C and D.

Line numbers in the findings are lines of `synthetic-change.diff`. The new file's own line is the diff line minus 5.

## Reproducing the evidence

Run from this folder (**requires Natty's approval**; not run by cipher-review). Each command should print exactly the lines shown.

| Finding | Command | Expected output |
|---|---|---|
| SYN-1 | `grep -n 'innerHTML' synthetic-change.diff` | `11:+    row.innerHTML = '<strong>' + sign.title + '</strong>: ' + sign.snippet;` |
| SYN-2 | `grep -nE "createElement\('a'\)\|\.href" synthetic-change.diff` | see note below |
| SYN-3 | `grep -nE 'fetch\(\|XMLHttpRequest\|sendBeacon\|WebSocket' synthetic-change.diff` | see note below |
| SYN-4 | `grep -nE 'localStorage\|sessionStorage\|indexedDB\|caches\.' synthetic-change.diff` | `28:+  localStorage.setItem('last-check', JSON.stringify(signs));` |
| SYN-5 (control) | `grep -n 'textContent' synthetic-change.diff` | see note below |

In the table the `\|` is only an escape for the markdown table. **In the real command type a plain `|`**, for example `grep -nE "createElement\('a'\)|\.href" synthetic-change.diff`.

Expected output for SYN-2:

```
13:+      const a = document.createElement('a');
14:+      a.href = sign.url;
```

Expected output for SYN-3:

```
23:+  const res = await fetch('https://reputation.example.test/check?d=' + host);
```

Expected output for SYN-5 (the plain-text lines that are fine):

```
8:+  container.textContent = '';
15:+      a.textContent = sign.url;
```

To count instead: `grep -c 'textContent' synthetic-change.diff` should print `2`.

## What these checks cannot show

Grep proves the text is on those lines. It does not show where `sign.snippet` or `sign.url` come from (no callers are in the diff), whether `lookUpDomain` is ever called, or what a browser would do. Those are the "Suspected" and "Untested concern" parts in the findings table.

## Known gaps

- Hand-written expected output; if any line differs by whitespace, the example needs fixing, not the code.
- No CSP, storage inventory or callers are supplied, so the findings are graded on the diff alone.
