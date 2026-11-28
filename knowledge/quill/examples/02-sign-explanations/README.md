# Example 02: user-facing sign explanations

**Status: Unverified — not yet checked.** Nobody has run the checklist below. No reader has tried the text. Forge has recorded nothing for this example. The commands were written by reading the file, not by running them (Quill has no Bash tool).

## What it shows

[sign-explanations.md](sign-explanations.md) holds three synthetic signs, each in the same four parts described in [note 01](../../docs/01-signs-not-verdicts-and-plain-language.md): **What we noticed**, **Why it can matter**, **What you can do**, **What this does not tell you**.

| Sign | Synthetic evidence shown as plain text |
|---|---|
| 1. Short deadline | `Act within 10 minutes or your account closes.` |
| 2. Link name differs from company name | `Example Bank` and a link address on a `.test` domain (a reserved, fictional ending) |
| 3. Asks you to share a code | `Reply with the 6-digit code we just sent you.` |

Rules it follows: no verdict words, no level or score (the scale is an open question owned by Cipher in ADR-0001), no clickable links (evidence sits in code spans), sentences of 20 words or fewer (a project choice, see [sources.md](../../sources.md)), active voice, and no privacy or accessibility claim.

**This is not in-app text.** Sage owns the app wording and Cipher the sign rules. User docs and in-app text must agree, so Orion should have Sage compare before any of this wording is used. Natty approves privacy wording; there is none here.

## Verification checklist

Run from the repository root. **Running these requires Natty's approval** when an agent such as Forge does it. They only read the file.

```
F=knowledge/quill/examples/02-sign-explanations/sign-explanations.md

# 1. The file exists.
ls "$F"

# 2. Three signs, and each has all four parts (expect 3, then 3 3 3 3).
grep -c '^## Sign ' "$F"
for l in "What we noticed" "Why it can matter" "What you can do" "What this does not tell you"; do
  grep -c "^\*\*$l\*\*$" "$F"
done

# 3. Banned wording is absent (verdict words, "click", unproven "verified").
grep -niwE 'safe|fraud|fraudulent|scam|scams|scammer|fake|legit|legitimate|genuine|trusted|trustworthy|malicious|dangerous|guaranteed|verified|click' "$F"

# 4. No level words (the scale is undecided).
grep -niwE 'high|medium|low|critical|severe|risk|risky' "$F"

# 5. No alarm style: exclamation marks or words in capitals of 4+ letters.
grep -nE '!|[A-Z]{4,}' "$F"

# 6. Evidence is shown as plain text in code spans (expect 3 or more).
grep -cE '^- .*`[^`]+`' "$F"

# 7. No markdown links, and "http" only inside a code span.
grep -nE '\]\(' "$F"
grep -n 'http' "$F" | grep -v '`https'

# 8. Any domain-like text ends in .test (synthetic).
grep -oE '[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+' "$F" | grep -v '\.test$'

# 9. Every bullet has 20 words or fewer (NF counts the leading "-", so subtract 1).
grep -E '^- ' "$F" | awk '{w=NF-1} w>20 {print w " words: " $0}'

# 10. No privacy promises.
grep -niE 'stays? on (your|the) device|never leaves|never sent|private|secure|encrypted' "$F"

# 11. Heuristic only: possible passive voice (a person decides; hits are not failures).
grep -niE '(^|[^a-z])(is|are|was|were|be|been|being) +[a-z]+ed([^a-z]|$)' "$F"

# 12. Heuristic only: possible hidden verbs (-ment, -tion, -sion, -ance), for a person to review.
grep -niE '[a-z]+(ment|tion|sion|ance)s?([^a-z]|$)' "$F"
```

| # | Pass when |
|---|---|
| 1 | Path printed, no error |
| 2 | `3`, then `3`, `3`, `3`, `3` |
| 3 | No output |
| 4 | No output |
| 5 | No output |
| 6 | `3` or more |
| 7 | No output from either command |
| 8 | No output |
| 9 | No output |
| 10 | No output |
| 11 | No output, or a person reads each hit and agrees the sentence names who acts |
| 12 | A person reads each hit and agrees a plainer verb would not be better (for example "mention" as a noun in "mentions" is acceptable) |

**Manual checks:**

- [ ] Each "What you can do" bullet offers an action. None tells the reader what to conclude.
- [ ] Each "What this does not tell you" bullet says what the sign cannot show.
- [ ] A reader outside the project reads it aloud and finds no confusing word. (Not done. Q2 in sources.md lists testing with readers; that guidance was not read.)
- [ ] Sage compares the wording with in-app text and reports any mismatch through Orion.
- [ ] Natty approves the wording if it is ever used publicly.

**Result log:** not run.

## Known gaps

- Banned-word grep only finds the words listed. A new verdict phrase would pass. Add words when found.
- The 20-word limit is our own choice. No reading-level score (for example Flesch) was calculated, and no source for one was read.
- Checks 11 and 12 are heuristics and need a person.
- The three signs are invented for teaching. Whether the real rules (Cipher) would raise them in these forms is not known.
- Sign 2 describes a link by its words only. Whether the app can show a link's website name this way has not been checked.
- Passing the checklist shows the wording rules were followed. It does not show readers understand the text.
