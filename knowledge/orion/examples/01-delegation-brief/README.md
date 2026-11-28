# Example 01: a model delegation brief

**Status: Unverified — not yet checked.** Nobody has run the checklist below. Forge has recorded nothing for this example. The commands were written by reading the file, not by running them (Quill has no Bash tool).

## What it shows

[delegation-brief.md](delegation-brief.md) is a brief from Orion to Forge for a **made-up** task: run one demo network check and save the evidence. The page, the tool, the command, and Natty's quoted words are all synthetic. The brief carries a banner saying so, so nobody mistakes the quoted "yes" for a real approval.

Parts of a good brief, as explained in [note 01](../../docs/01-approval-gates-and-delegation.md) and [note 02](../../docs/02-sequencing-and-escalation.md):

| Part | Why it is there |
|---|---|
| Task, Scope | One bounded task, with the files the specialist may and may not touch |
| Approved action (relayed) | The exact action, scope, conditions, Natty's own words with the date, and "valid for" one action |
| Not approved | Restricted actions the task does not cover, listed so no one has to guess |
| Prohibitions | Including which tools are allowed (a lesson from [process finding 1](../../../../docs/status/2026-11-21-process-findings.md)) |
| Stop and ask if | When to halt and report instead of continuing |
| Report format | Command, real output, Observed / Interpretation / Unresolved, verdicts as emitted, and anything outside the brief |

The words-in-quotes line and the "valid for" line are **suggested practice**, not CLAUDE.md rules. The rules themselves (only Natty's yes counts, one action per approval, delegation is not approval) come from CLAUDE.md and orion.md.

## Verification checklist

Run from the repository root. **Running these requires Natty's approval** when an agent such as Forge does it. They only read the file.

```
F=knowledge/orion/examples/01-delegation-brief/delegation-brief.md

# 1. The file exists.
ls "$F"

# 2. Required headings are present (prints MISSING lines, otherwise nothing).
for h in "## Task" "## Scope" "## Approved action (relayed)" "## Not approved" \
         "## Prohibitions" "## Stop and ask if" "## Report format"; do
  grep -qxF "$h" "$F" || echo "MISSING: $h"
done

# 3. The synthetic banner is present.
grep -c 'SYNTHETIC EXAMPLE' "$F"
grep -c 'Nobody should act on this brief' "$F"

# 4. The five approval fields are each present once (expect 1 five times).
for f in "Action" "Scope" "Conditions" "Natty's words" "Valid for"; do
  grep -c "^- \*\*$f:\*\*" "$F"
done

# 5. Natty's words are in quotes and followed by a source and a YYYY-MM-DD date.
grep -E '^- \*\*Natty.s words:\*\* ".+" \(Natty, .*[0-9]{4}-[0-9]{2}-[0-9]{2}' "$F"

# 6. "Valid for" says one or single.
grep -E '^- \*\*Valid for:\*\*.*(one|single)' "$F"

# 7. The delegation rule is stated.
grep -c 'Delegation is not approval' "$F"

# 8. The Not approved section covers the main restricted actions.
for k in 'install' 'commit' 'deploy' 'network' 'second run' 'opus'; do
  awk '/^## Not approved/{f=1;next} /^## /{f=0} f' "$F" | grep -qi "$k" || echo "MISSING in Not approved: $k"
done

# 9. At least four stop conditions.
awk '/^## Stop and ask if/{f=1;next} /^## /{f=0} f && /^- /{n++} END{print n+0}' "$F"

# 10. The report format asks for the evidence parts.
for k in 'Observed' 'Interpretation' 'Unresolved' 'exactly as emitted' 'outside this brief'; do
  awk '/^## Report format/{f=1;next} /^## /{f=0} f' "$F" | grep -q "$k" || echo "MISSING in Report format: $k"
done

# 11. Vague approval wording is absent.
grep -niE 'assum|presumabl|should be fine|probably|implied|implicit|as discussed|as usual|etc\.|whatever' "$F"

# 12. Verdict words are absent.
grep -niwE 'safe|fraud|fraudulent|fake|legitimate|malicious|dangerous' "$F"

# 13. "verified" appears only inside the Report format section.
awk '/^## /{s=$0} tolower($0) ~ /(^|[^a-z])verified([^a-z]|$)/ && s !~ /Report format/ {print NR": "$0}' "$F"

# 14. The command appears once (exact command, one time).
grep -c 'python3 -I tools/ex_check.py' "$F"

# 15. The brief contains no markdown links (nothing to go stale).
grep -c '\](' "$F"
```

| # | Pass when |
|---|---|
| 1 | Path printed, no error |
| 2 | No output |
| 3 | `1`, then `1` |
| 4 | `1`, `1`, `1`, `1`, `1` |
| 5 | Exactly one line printed |
| 6 | Exactly one line printed |
| 7 | `1` |
| 8 | No output |
| 9 | `4` or more (this file has 6) |
| 10 | No output |
| 11 | No output |
| 12 | No output |
| 13 | No output |
| 14 | `1` |
| 15 | `0` |

**Manual checks** (grep cannot judge these):

- [ ] In real use, the quoted words match what Natty wrote in chat, and the action is not wider than those words.
- [ ] Every restricted action in the task is either approved in "Approved action" or listed in "Not approved".
- [ ] The scope does not quietly add something (a second file, a re-run, a different option).
- [ ] The allowed tools are named, so the specialist has a permitted way to look things up.

**Result log:** not run.

## Known gaps

- The checks test the form of the brief. They cannot tell if Natty really said the quoted words. Only a person comparing with the chat can.
- Nothing enforces the brief. A specialist can still act outside it, as [process finding 1](../../../../docs/status/2026-11-21-process-findings.md) shows for a past task. The brief makes a breach easier to see; it does not prevent one.
- The tool, page, and command are fictional, so no one can run the brief's task.
- Check 8 uses plain keywords. A synonym such as "set up" for "install" would fail it even if the meaning is covered.
- Quoting Natty's words is suggested practice. Orion has not adopted it.
