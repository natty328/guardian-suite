# Escalation to Natty: outside font request in a page (synthetic)

**SYNTHETIC EXAMPLE. The file, the finding, and the options are made up.** Nobody should act on this report.

Needed: your decision on one page. Why: a review found a line that asks an outside site for a font. Options: remove it, host the font ourselves, or keep it. Risk: keeping it adds network behavior. Waiting for Natty's yes.

## Problem

A read-only security review found this line in the made-up file `demo/results.html`: `<link rel="stylesheet" href="https://fonts.example.test/css?family=Demo">`.

If a browser loads the page, it would ask an outside site for a font. ADR-0001 allows no app network behavior beyond the site's own files.

This is a finding from reading a file. It is not test evidence.

## What we know

- The line is in the file. cipher-review read it.
- The review is an opinion from a read-only pass, not a test.

## What we do not know

- Whether any page the app serves uses this file.
- Whether any browser has asked for the font. No page was loaded and no network test has run.

## What has not been done

- No file was changed. No fix was tried. No test was run.
- Nothing was committed or pushed.
- The Sage task "demo results page" is paused. Nothing else is paused.

## Options

- **A. Remove the line and use the system font.** Risk: the page looks a little different. Needs: a Sage edit task.
- **B. Host the font file on our own site.** Risk: adds a file and a licence check. Needs: your yes before any file is added.
- **C. Keep the line.** Risk: adds network behavior, and the network-guard check would be expected to fail on it. Needs: your explicit yes.

## Recommendation

Option A. It is the smallest change, and it removes the outside request without adding anything new.

## Decision needed

1. May Sage remove that one line? Yes or no.
2. After that, may Forge run the network-guard check once on that page and record the result? Yes or no. This is a separate question.

Waiting for Natty's yes.
