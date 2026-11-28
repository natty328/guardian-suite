# Note 02: URL warning signs with the WHATWG URL API

Owner: Cipher. Date: 2026-11-21. Status: **Unverified**. Source IDs are in [sources.md](../sources.md).

**Rule.** Parse a detected string locally and report signs. A sign is a reason to look closer, not a verdict: never call a link "safe", "malicious", or "fraud". Never open, fetch, resolve (no DNS), preview, or look the link up. No reputation or blocklist service.

## 1. Why the standard parser

The browser's `new URL(string)` follows the WHATWG URL Standard (S1), so we read a link the way the browser would, instead of using regular expressions that can disagree with it. It throws on strings it cannot parse. Parsing alone makes no network request.

What S1 says about hosts: a host that ends in a number is run through the IPv4 parser and serialized as dotted decimal; a domain is processed with UTS #46 and serialized as ASCII, so non-ASCII names appear in punycode (`xn--...`). Details of the `URL` properties (`hostname`, `username`, `protocol`) were not read (S1 gap), so the example's use of them is **unconfirmed** until Forge runs it.

## 2. Signs the example reports

| id | What it looks at | Why it can matter |
|---|---|---|
| `unparsable` | `new URL` throws, or input is over the length cap | The text may not be a link; show it as plain text only |
| `non-https-scheme` | scheme other than `https` (`http`, `javascript`, ...) | Not encrypted, or not a web link at all |
| `ip-host` | host is an IPv4 address or an IPv6 literal | Legitimate services seldom send people to a bare address |
| `punycode-host` | a host label starts with `xn--` | The name may use look-alike characters; the browser shows it as ASCII |
| `userinfo` | username or password present (the `@` form) | `https://trusted-name@elsewhere.test/` goes to the part after `@`. The value is never echoed. |
| `many-subdomains` | 3 or more labels before the last two | Long names can hide the real domain at the end |
| `known-shortener` | host is in a short, synthetic list | The destination is hidden. We do not expand it (that needs a request). |
| `lookalike-domain` | last two labels differ from a synthetic reference list by one edit, or match after swapping `0`/`1`/`rn` for `o`/`l`/`m` | May imitate a name the reader trusts |

Limits: "last two labels" is a crude stand-in for the registrable domain (no Public Suffix List, so `example.co.uk` is mis-split). The reference and shortener lists are synthetic `example.test` names for the example; a real list is a product decision. Mismatched link text (text says one thing, the link another) is not covered: ScamShield renders no clickable links, so it applies only if a source gives text plus target.

Absence of signs means only that these checks found none. It says nothing about the link being trustworthy.

## 3. Failure handling

- Wrap `new URL` in `try`/`catch`; on failure return `url: null` and an `unparsable` sign. Do not retry with guessed prefixes such as adding `https://`; guessing changes what the user sees.
- Reject over-long input before parsing.
- Output holds only plain strings built by us; display them with [note 01](01-untrusted-ocr-qr-text-plain-rendering.md) rules (the host and path still come from the attacker).
- Never put userinfo values in the output.

## 4. Not established

Parser behavior on edge cases (backslashes, whitespace, tab and newline stripping, very long input) was not tested; fuzzing is not done; behavior in browsers other than Forge's; the `xn--exmple-cua.test` sample must be accepted by the parser's punycode validation, which is unconfirmed.
