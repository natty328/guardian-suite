# Example 02: warning signs for a detected URL

**Status: Unverified -- not yet executed.** Forge has recorded nothing for this file. Expected outputs were worked out by hand from the code and from S1's description of host parsing, not by running it. The `URL` class properties it uses (`protocol`, `hostname`, `username`, `password`, `pathname`) were not read in the standard (see [sources](../../sources.md), S1).

## What it shows

[extract-url-signs.js](extract-url-signs.js) defines `extractUrlSigns(rawString)` returning `{url: {scheme, host, path} | null, signs: [{id, explanation}]}`:

- parses with `new URL(...)` inside `try`/`catch`; on failure `url` is `null` with an `unparsable` sign (no guessing of prefixes);
- reports signs only: `non-https-scheme`, `ip-host`, `punycode-host`, `userinfo`, `many-subdomains`, `known-shortener`, `lookalike-domain`, plus `unparsable` and `too-long` (over 2,048 characters);
- uses synthetic lists: shorteners `short.example.test`, `go.example.test`; reference domains `example.test`, `bank-example.test`;
- never opens, fetches, resolves or looks up anything, never echoes userinfo, never uses "safe", "malicious", or "fraud". Explanations end with "This is a sign to look closer." where a sign applies.

Sign order is fixed: scheme, IP, punycode, userinfo, subdomains, shortener, lookalike. See [note 02](../../docs/02-url-warning-signs-with-whatwg-url.md).

## Inputs and exact expected outputs

`url` is shown as `{scheme, host, path}`; `signs` lists ids in order (explanation texts are the constants in the file).

| Input | url | sign ids |
|---|---|---|
| `http://203.0.113.7/login` | `{scheme:"http", host:"203.0.113.7", path:"/login"}` | `non-https-scheme`, `ip-host` |
| `https://xn--exmple-cua.test/` | `{scheme:"https", host:"xn--exmple-cua.test", path:"/"}` | `punycode-host` |
| `https://user@pay.example.test/` | `{scheme:"https", host:"pay.example.test", path:"/"}` | `userinfo` |
| `https://a.b.c.d.example.test/` | `{scheme:"https", host:"a.b.c.d.example.test", path:"/"}` | `many-subdomains` (4 labels before `example.test`) |
| `https://short.example.test/abc` | `{scheme:"https", host:"short.example.test", path:"/abc"}` | `known-shortener` |
| `https://examp1e.test/` | `{scheme:"https", host:"examp1e.test", path:"/"}` | `lookalike-domain` (`1` read as `l` gives `example.test`) |
| `https://example.test/` | `{scheme:"https", host:"example.test", path:"/"}` | none (means only that these checks found nothing) |
| `javascript:alert(1)` | `{scheme:"javascript", host:"", path:"alert(1)"}` | `non-https-scheme` |
| `not-a-url` | `null` | `unparsable` |

**Risk to the table.** If the parser rejects the punycode sample `xn--exmple-cua.test` as invalid, row 2 would instead return `null` and `unparsable`. That is why Forge must run it, not trust this table. If it fails, replace the sample with one the parser accepts and record the change.

## How Forge could verify it

Existing approach: Python local static server plus headless Chrome. Serve a blank page that loads `extract-url-signs.js`, call `extractUrlSignsChecks()`, and record the JSON. Every record's `pass` should be `true`. Also compare full `explanation` strings if exact text matters, and record the network log (loopback only; nothing for `203.0.113.7` or any other host). Save the exact command and real output under `docs/status/`.

**Requires Natty's approval to run.** This task did not run it.

## Known gaps

- "Last two labels" stands in for the registrable domain (no Public Suffix List).
- Lists, the 3-subdomain threshold, and the 2,048 cap are placeholders.
- Mismatched link text is not covered (no clickable links in ScamShield).
- Odd-port sign was not requested here and is not implemented.
- The output strings must still be rendered with [example 01](../01-render-plain-text/README.md).
- Needs a cipher-review pass before it counts as done (it handles URL text). Cipher wrote it and may not review it.
