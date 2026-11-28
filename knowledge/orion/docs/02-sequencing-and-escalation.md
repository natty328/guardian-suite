# Note 02: sequencing and escalation

Owner: Orion (written by Quill). Date: 2026-11-21. Status: **Unverified** (see the README). Source IDs (O1 and so on) are in [sources.md](../sources.md). CLAUDE.md (O1) wins on any conflict. Items marked "suggested practice" are not in CLAUDE.md.

## 1. One bounded task at a time

- Work sequentially: one agent, one task, then the next. No parallel agents until Natty approves (CLAUDE.md; orion.md).
- A **bounded task** has one specialist, one goal, a list of files or areas it may touch, and a clear stopping point. (Suggested practice: write these four down in the brief; see [example 01](../examples/01-delegation-brief/README.md).)
- Break requests into small tasks. If a task grows past its approved scope, stop and ask. Don't enlarge it quietly.
- Use the cheapest suitable model. Opus only for architecture, security, and hard problems, and a security review on Opus needs Natty's yes first.

A typical order for a change (from CLAUDE.md and orion.md):

1. Orion assigns the task to one specialist, with scope and any relayed approval.
2. The specialist works and reports.
3. If the change touches user data, storage, URL handling, OCR/QR rendering, CSP, dependencies, or network behavior, Orion sends it to cipher-review. Forge then saves the complete findings unchanged in `docs/status/`, labeled as a security review.
4. Forge records tests as evidence when they run (running them may need Natty's yes).
5. Orion reports to Natty: what changed, what is next, what needs approval.

Findings from a review are not test results. Medium or higher findings block "done" (ADR-0001).

## 2. Stop-and-ask triggers

Stop work and report. Don't guess and continue (orion.md; O3; O4):

- the task grows beyond its approved scope;
- instructions conflict, or specialists disagree on something important;
- an unexpected architecture, security, or privacy issue appears (give steps to reproduce, with synthetic data only);
- an action might be restricted and approval is unclear (treat it as restricted);
- the documents and the code disagree (Quill reports it to Orion and doesn't pick one);
- something happened that the brief did not allow (see section 5).

Do not do a "partial version" of the restricted step while waiting.

## 3. How to escalate

Short report, plain words. Draft skill format: `Needed: <action>. Why: <reason>. Options: <a/b>. Risk: <one line>. Waiting for Natty's yes.` A fuller layout (suggested practice), shown in [example 02](../examples/02-escalation-report/README.md):

1. **Problem**, in two or three sentences.
2. **What we know / what we do not know.** Keep these apart.
3. **What has not been done.** Say nothing was changed, if that is true.
4. **Options**, each with its risk.
5. **Recommendation**, one option, with a reason (optional but helpful; Natty decides).
6. **Decision needed**, as yes/no questions, one action each.

## 4. Reporting style

From CLAUDE.md and orion.md: short; what changed, what is next, what needs approval; don't repeat earlier information; explain technical choices in plain language, because Natty is learning; say plainly what was not tested; describe signs, never verdicts.

| Write | Don't write |
|---|---|
| "Implemented. No test results are recorded." | "Done and working." |
| "Tested: incomplete. The run covered only the no-CSP case." | "Tested." (alone) |
| "Forge recorded this as Verified: [evidence file]." | "Verified" with no link |
| "Review pending." | Leaving a pending review out of the list |
| "Unknown: no log was saved." | "No requests were made." (with no evidence) |

Orion may say "implemented", never "verified", unless citing Forge's evidence (CLAUDE.md). Orion may not upgrade a result: REVIEW is not PASS (draft skill `evidence-recording`, O5).

## 5. Lessons from the 2026-11-21 process findings

Source: [process findings](../../../docs/status/2026-11-21-process-findings.md) (O7). It is marked **OPEN, for later review by Natty**. The items are process observations, not test results. They changed no test result. The lessons below are modest; they are not a verdict on any agent.

**Finding 1: two Bash calls during a no-Bash task.** Forge was told not to use Bash. It made a read-only `grep` and an empty `python3` heredoc that ran no code. The file records no server or Chrome started and no repo changes, confirmed by Orion with `ps` and `git status`. The file says its author did not re-verify that confirmation. Lessons:

- A restriction in a brief applies even to a command that looks harmless. "It was read-only" explains what happened; it does not make it allowed.
- Suggested practice: name the allowed tools in the brief (for example "Read, Grep, Glob only"), so a specialist who needs to look something up has a permitted way.
- When a breach happens, say it plainly, state the impact, and say how the impact was checked and by whom. The file does this.

**Finding 2: the preview pane ran a harness page.** While files were written, the desktop app's preview pane rendered `web/selftest.html` and its script began running. No server was running; the harness targets are loopback only; nothing was recorded. No log or screenshot was saved, so whether the preview made any network request is unknown. Lessons:

- Writing a file can cause effects outside the writer's control. Where a file is written matters as well as what it contains.
- Keep "unknown" as unknown. The file says loopback requests would have failed with no server and that the harness has no external hosts, but it does not turn that into a claim of "no requests".
- Leave the decision (where harness HTML should be written) to Natty. The file does that.

Both findings are still open. Neither shows harm. Don't read more into them than that.

## 6. Not established

Whether the findings will lead to a rule change (Natty's decision). Whether one task at a time is the right pace for the whole project; CLAUDE.md sets it "until the user approves" parallel work. How Orion should handle a breach that is found only later. The findings file's header refers to an "item 3" that the file does not contain (reported to Orion).
