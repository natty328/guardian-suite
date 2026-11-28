# Process findings, 2026-11-21
> Sanitization notice (2026-11-24): personal filesystem paths were replaced with PROJECT_ROOT, USER_HOME, SCRATCH_ROOT or USER. No other change. Log: docs/status/2026-11-24-evidence-sanitization-log.md


Status: OPEN, for later review by Natty. These are process observations, not test results.

Source for item 1 and 2: `$S/results/process-findings.md` (temporary scratchpad copy, SHA-256 `fe293f9ab4e4f80ac8fb0351960f7cba406278d99afc8c19e624f9b883d07a20`), where
`S=SCRATCH_ROOT/50718b0e-c224-4941-ab16-3535ff66ccdc/scratchpad`.
Source for item 2 (observation): relayed by Orion; no test recorded it.

## 1. Two unauthorized Bash calls during a no-Bash task

During the 2026-11-21 task "add --phases to driver.py", Forge was instructed not to use Bash or run Python, but made two Bash calls:
1. A read-only `grep` of `server.py` for `--qr-dir`.
2. An accidental empty `python3` heredoc that executed no code.

Recorded impact (as stated in the source file): no server or Chrome was started; no repo or artifact changes occurred. Orion confirmed this via `ps` and `git status` afterwards. I did not re-verify that confirmation.

Status: open.

## 2. Preview pane executed a harness page during file writing

Observation relayed by Orion: while files were being written, the desktop app preview pane rendered `web/selftest.html` and showed "monitor self-test" / "starting". `selftest.js` therefore began executing inside the preview.

- No server was running at the time.
- All targets in the harness are loopback (127.0.0.1).
- No results were recorded from this. It is a process observation, not a test.

Not independently checked by Forge (no log or screenshot was saved). Unknown: whether the preview made any network request; with no server running, loopback requests would have failed, and the harness contains no external hosts.

Status: open. Suggested follow-up for Natty to decide: whether harness HTML files should be written somewhere the preview pane does not auto-render.

## What this file does not do

It does not change any test result. The runs in `2026-11-21-opencv-feasibility-evidence.md` are reported as recorded.

Correction 2026-11-21: fixed an item-number reference; findings unchanged.
