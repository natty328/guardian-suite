# Delegation brief: EX-DEL-01

**SYNTHETIC EXAMPLE. No approval below is real. Nobody should act on this brief.** The task, the files, the command, and the quoted words are made up to show the form.

- **To:** Forge
- **From:** Orion
- **Date:** 2026-11-21 (synthetic)

## Task

Run the demo network check once against the made-up page `demo/index.html`, and save the evidence. One task, one run.

## Scope

- You may create one file: `docs/status/2026-11-21-ex-network-check.md`.
- You may read: the `demo/` folder and `tools/ex_check.py`.
- You may not touch: application code, `demo/` files, `.claude/`, `CLAUDE.md`, or any other file in `docs/status/`.

## Approved action (relayed)

- **Action:** run exactly this one command, one time: `python3 -I tools/ex_check.py --page demo/index.html --out scratch/`
- **Scope:** loopback addresses only (127.0.0.1). The headless Chrome that is already installed. Output goes to `scratch/` only.
- **Conditions:** synthetic fixtures only. No install or upgrade. No change to the demo files or to the tool.
- **Natty's words:** "Yes, run the demo network check once." (Natty, in chat, 2026-11-21, synthetic quote)
- **Valid for:** that one run. It does not carry over to a second run.

Delegation is not approval. This brief approves only the action above.

## Not approved

- Installing or upgrading anything.
- A second run, a retry after a failure, or different options on the command.
- A commit, a push, or a pull request.
- A deploy.
- Any network use beyond loopback.
- Editing application code, the demo page, or the tool.
- Running a security review on Opus.

## Prohibitions

- Use Bash for the one command above and for nothing else, not even a read-only command.
- For looking things up, use Read, Grep, and Glob.
- Use synthetic data only. No real screenshots or personal data. No secrets.
- Do not write any verdict word about a page (CLAUDE.md lists them). Describe what the output shows.

## Stop and ask if

- the command needs anything not listed here (a password, an install, a different path);
- the output shows a request to any address other than loopback. Report it. Do not change anything to investigate;
- the command fails or the tool seems to need editing;
- you are unsure whether something is approved;
- you notice an unexpected security or privacy issue;
- the task starts to grow past this scope.

Stop means: do nothing further on that step, and report to Orion with `Needed`, `Why`, `Options`, `Risk`.

## Report format

Short and plain. Include, in this order:

1. The exact command you ran, copied.
2. The real output, pasted. No summary in its place.
3. **Observed** (what the output shows), **Interpretation** (what you think it means), **Unresolved** (what is still unknown).
4. Verdicts exactly as emitted (PASS, REVIEW, FAIL, ERROR). Do not upgrade them.
5. Anything that happened outside this brief, including any call you made that the brief did not allow.
6. The files you wrote.

Use the status labels. Say Tested (passed, failed, or incomplete) unless your recorded evidence supports Verified.
