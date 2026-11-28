# Example 02: a model escalation report to Natty

**Status: Unverified — not yet checked.** Nobody has run the checklist below. Forge has recorded nothing for this example. The commands were written by reading the file, not by running them (Quill has no Bash tool).

## What it shows

[escalation-report.md](escalation-report.md) is a report from Orion to Natty about a **made-up** unexpected security finding: a page that would ask an outside site for a font. The file, the line, and the options are synthetic and carry a banner saying so. No such finding exists.

It follows the layout in [note 02](../../docs/02-sequencing-and-escalation.md): the short one-line form first (`Needed / Why / Options / Risk / Waiting`), then **Problem**, **What we know**, **What we do not know**, **What has not been done**, **Options** (each with a risk), a one-option **Recommendation**, and **Decision needed** as separate yes/no questions.

The finding is a network question because the project requires approval for any added network behavior (CLAUDE.md). The report also keeps three things apart that are easy to blur: what a review read, what a test showed (nothing, here), and what is unknown.

## Lessons from the real process findings, kept modest

From [2026-11-21-process-findings.md](../../../../docs/status/2026-11-21-process-findings.md), which is **OPEN** and records process observations, not test results:

| What the real file did | Where it shows up in the model report |
|---|---|
| It stated the recorded impact and who confirmed it, and said the author did not re-check that confirmation | "What we know" and "What has not been done" say what is true, and nothing more |
| It said it was unknown whether the preview made a network request, and did not turn a reasonable guess into a claim | "What we do not know" lists the unknowns as unknown |
| It left the follow-up decision to Natty | "Decision needed" asks one action per question and waits |
| It said it changed no test result | The report says its finding is "not test evidence" |

These are habits to copy. They do not show that any process failed beyond what the file records, and the two findings in it caused no recorded harm.

## Verification checklist

Run from the repository root. **Running these requires Natty's approval** when an agent such as Forge does it. They only read the file.

```
F=knowledge/orion/examples/02-escalation-report/escalation-report.md

# 1. The file exists.
ls "$F"

# 2. Required headings are present (prints MISSING lines, otherwise nothing).
for h in "## Problem" "## What we know" "## What we do not know" "## What has not been done" \
         "## Options" "## Recommendation" "## Decision needed"; do
  grep -qxF "$h" "$F" || echo "MISSING: $h"
done

# 3. The synthetic banner is present.
grep -c 'SYNTHETIC EXAMPLE' "$F"
grep -c 'Nobody should act on this report' "$F"

# 4. The one-line summary has all five parts, and the closing line is present.
grep -c '^Needed: .* Why: .* Options: .* Risk: .* Waiting for Natty.s yes\.$' "$F"
grep -c "^Waiting for Natty's yes\.$" "$F"

# 5. Every option has a risk (the two numbers must match).
awk '/^## Options/{f=1;next} /^## /{f=0} f && /^- \*\*/{n++} END{print n+0}' "$F"
awk '/^## Options/{f=1;next} /^## /{f=0} f && /Risk:/{n++} END{print n+0}' "$F"

# 6. The recommendation names exactly one option.
awk '/^## Recommendation/{f=1;next} /^## /{f=0} f' "$F" | grep -oE 'Option [A-Z]' | sort -u | wc -l

# 7. Each decision is a numbered yes/no question (the two numbers must match).
awk '/^## Decision needed/{f=1;next} /^## /{f=0} f && /^[0-9]+\. /{n++} END{print n+0}' "$F"
awk '/^## Decision needed/{f=1;next} /^## /{f=0} f && /^[0-9]+\. .*Yes or no/{n++} END{print n+0}' "$F"

# 8. The finding is labeled as not test evidence.
grep -c 'not test evidence' "$F"

# 9. "What has not been done" has at least two bullets.
awk '/^## What has not been done/{f=1;next} /^## /{f=0} f && /^- /{n++} END{print n+0}' "$F"

# 10. No claim that anything is fixed or proven.
grep -niwE 'fixed|resolved|solved|already|confirmed|proven' "$F"

# 11. Verdict words are absent, and so is "verified".
grep -niwE 'safe|fraud|fraudulent|fake|legitimate|malicious|dangerous|verified' "$F"

# 12. Addresses are synthetic (.test), and the markup line sits inside a code span.
grep -oE 'https?://[^/" ]+' "$F" | grep -v '\.test$'
grep -n '<link' "$F" | grep -v '`<link'

# 13. No markdown links, and the report is short (400 words or fewer; about 360 by hand count).
grep -c '\](' "$F"
wc -w < "$F"
```

| # | Pass when |
|---|---|
| 1 | Path printed, no error |
| 2 | No output |
| 3 | `1`, then `1` |
| 4 | `1`, then `1` |
| 5 | Two equal numbers, `2` or more (this file has 3 and 3) |
| 6 | `1` |
| 7 | Two equal numbers (this file has 2 and 2) |
| 8 | `1` or more |
| 9 | `2` or more (this file has 3) |
| 10 | No output |
| 11 | No output |
| 12 | No output from either command |
| 13 | `0`, then a number of 400 or fewer |

**Manual checks** (grep cannot judge these):

- [ ] In real use, every statement under "What we know" and "What has not been done" is true, and the author can say how they know.
- [ ] Anything not checked is under "What we do not know". No guess is written as a fact.
- [ ] Each decision asks for one action. A single "yes" cannot be read as covering more.
- [ ] The recommendation leaves the choice to Natty and doesn't act before the answer.
- [ ] If the real report names a fix that Forge would test, the test is listed as a separate question, not bundled.
- [ ] A real finding goes to Natty in chat. Saving its details in a public file needs Natty's approval (CLAUDE.md and the agent files: no details of unfixed security issues in public docs without approval).

**Result log:** not run.

## Known gaps

- The checks test layout, not whether a real report would be accurate or complete.
- Check 6 only counts "Option X" phrases. A recommendation worded without that phrase would show `0` and need a person.
- The 400-word limit is a project choice for this example, not a rule from CLAUDE.md or any source.
- The sections are suggested practice. CLAUDE.md and orion.md only say: explain briefly, list the options, wait for Natty. Orion has not adopted this layout.
- The example cannot test how Natty reads it.
