# Example 01: a filled ADR for a small synthetic decision

**Status: Unverified — not yet checked.** Nobody has run the checklist below. Forge has recorded nothing for this example. The commands were written by reading the file, not by running them (Quill has no Bash tool).

## What it shows

[adr-example-english-only-ocr.md](adr-example-english-only-ocr.md) is a filled ADR for a made-up question: "use English-only text recognition for the MVP". It shows:

- the header block (Status, Date, Author, Decision owner) and a warning box saying what is not done;
- the MADR section names (Context and Problem Statement, Decision Drivers, Considered Options, Decision Outcome, Consequences, Confirmation, More Information) described in [note 02](../../docs/02-adrs-and-research-notes.md);
- the project additions: Review history (with **pending** entries), Approvals needed, and **OPEN QUESTION (owner: X)** marks;
- one source recorded with title, URL, version, and date.

It is **not a project decision.** ADR-0001 (Accepted) already sets English-only OCR. The example does not change ADR-0001 and must not be cited as a decision. It lives under `knowledge/quill/`, not `docs/adr/`, so nobody mistakes it for one. Synthetic data only; no code in it.

## Verification checklist

Anyone can apply this mechanically. Run the commands from the repository root. **Running them requires Natty's approval** when an agent such as Forge does it. They only read files (grep, ls, awk, sed); nothing is changed.

```
D=knowledge/quill/examples/01-adr-english-only-ocr
F=$D/adr-example-english-only-ocr.md

# 1. The file exists.
ls "$F"

# 2. Required headings are present (prints MISSING lines, otherwise nothing).
for h in "## Review history" "## Context and Problem Statement" "## Decision Drivers" \
         "## Considered Options" "## Decision Outcome" "## Consequences" "## Confirmation" \
         "## Approvals needed" "## More Information" "### Sources" "### Open questions"; do
  grep -qxF "$h" "$F" || echo "MISSING: $h"
done

# 3. All four header fields are present.
grep -cE '^- \*\*(Status|Date|Author|Decision owner):\*\*' "$F"

# 4. Status is one allowed value.
grep -E '^- \*\*Status:\*\* (Proposed|Accepted|Rejected|Superseded by ADR-[0-9]{4})' "$F"

# 5. Date uses YYYY-MM-DD.
grep -cE '^- \*\*Date:\*\* [0-9]{4}-[0-9]{2}-[0-9]{2}$' "$F"

# 6. At least two numbered options under Considered Options.
awk '/^## Considered Options/{f=1;next} /^## /{f=0} f && /^[0-9]+\. /{n++} END{print n+0}' "$F"

# 7. Verdict words are absent.
grep -niwE 'safe|fraud|fraudulent|fake|legitimate|malicious|dangerous' "$F"

# 8. "verified" appears only on a line with a docs/status/ link.
grep -niw 'verified' "$F" | grep -v 'docs/status/'

# 9. No privacy promises (any hit must be labeled "design goal" on the same line).
grep -niE 'stays? on (your|the) device|never leaves|never sent|private|secure|encrypted' "$F"

# 10. Every relative link resolves (prints MISSING lines, otherwise nothing).
grep -oE '\]\([^)#]+' "$F" | sed 's/^](//' | grep -v ':' | while read -r p; do
  test -e "$D/$p" || echo "MISSING LINK: $p"
done

# 11. Sources table has the four columns, and at least one row ends in a date.
grep -c '^| Title | URL | Version | Date checked |$' "$F"
grep -cE '\| [0-9]{4}-[0-9]{2}-[0-9]{2} \|$' "$F"

# 12. Unfinished reviews are shown as pending, and unrun checks say so.
grep -c '\*\*pending\*\*' "$F"
grep -c 'not run' "$F"

# 13. The example was not placed among real ADRs.
ls docs/adr | grep -c 'EX'
```

| # | Pass when |
|---|---|
| 1 | The path is printed with no error |
| 2 | No output |
| 3 | `4` |
| 4 | Exactly one line, with the value `Proposed` for this example |
| 5 | `1` |
| 6 | `2` or more (this file has 3) |
| 7 | No output |
| 8 | No output |
| 9 | No output |
| 10 | No output |
| 11 | First command `1`; second `1` or more |
| 12 | Both `1` or more |
| 13 | `0` |

**Manual checks** (a person, because grep cannot judge them):

- [ ] The "Decision Outcome" names one option and gives a reason.
- [ ] Every item the author could not confirm is marked **OPEN QUESTION** with an owner, or **[UNCONFIRMED]**.
- [ ] The text does not claim anything is built or tested.
- [ ] It does not contradict ADR-0001. If it does, report to Orion; do not choose between them.

**Result log:** not run. If Forge runs these, the exact commands and real output go in a `docs/status/` file. Until then this example stays Unverified. Passing the checklist would show the *form* is right. It would say nothing about whether the decision is good.

## Known gaps

- The checks test layout and wording rules. They cannot tell if the reasoning is sound.
- Check 4 accepts "Accepted" even though that needs Natty's recorded yes. A person must confirm any Accepted ADR has the date and "by Natty" noted.
- The link check skips any link containing a colon, so outside URLs are not checked, and neither is the claim that a URL works.
- Superseded and Rejected ADRs have never been used in this project, so the lifecycle's later steps are untested.
- Sources: the source in the example was read by Vera as a summary of a web page and is not re-read here.
