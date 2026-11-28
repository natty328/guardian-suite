---
name: safe-plain-text-rendering
description: Use when any code, test, review, or doc touches text that came from OCR, QR decoding, or a parsed URL. Keeps that text inert (plain text only, no clickable links).
---

<!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->

# Safe plain-text rendering

OCR text, QR contents, and extracted URLs are untrusted. Treat them as data, never as markup or code.

## Rules
1. Show the text with `element.textContent = value`. Never `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, or a template that builds HTML from it.
2. Extracted links are not clickable by default: no `<a href>`, no `window.open`, no `location` change. Show the link as plain text.
3. Never fetch, resolve, preview, or look up a link (network behavior needs Natty's approval).
4. Never use the text to build element names, attribute names, selectors, or code strings (`eval`, `new Function`).
5. Pipeline modules (Vera) return plain strings. Cipher owns the shared helper. Sage uses it. Do not write a second helper.
6. Describe signs, not verdicts. Never "safe", "fraud", "malicious".
7. Curated links on the static Resources page are the only allowed clickable links (`rel="noopener noreferrer"`). Extracted links never are.

## Checklist
- [ ] Search the changed files for `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`.
- [ ] Every place that shows OCR/QR/URL text uses the shared helper or `textContent`.
- [ ] No `href` is set from extracted text.
- [ ] Text has a plain-text alternative for screen readers (see accessible-ui-workflows).

## Test idea for Forge (untested)
Feed synthetic strings such as `<script>window.__x=1</script>`, `<img src=x onerror=...>`, `javascript:void(0)` through the pipeline. Expect: the strings appear as visible text, no new elements exist in the result area, `window.__x` is undefined, no link is created.

## Inputs and outputs
- In: a change or file list, or synthetic strings.
- Out: pass/fail checklist. Forge records evidence in docs/status/. cipher-review findings are reviews, not test results.

## Links
- ADR-0001 (Accepted), CLAUDE.md "Data and safety rules"
- knowledge/cipher/, knowledge/sage/, knowledge/cipher-review/
