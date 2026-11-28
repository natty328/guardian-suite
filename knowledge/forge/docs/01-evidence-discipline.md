# Note 01: evidence discipline

Owner: Forge. Date: 2026-11-21. Status: **Unverified** (a description of method, not a test result). Source IDs (T1 and so on) are in [sources.md](../sources.md). Skill draft: `evidence-recording` (pending governance).

## 1. What counts as evidence

Evidence is the exact command that was run plus its real output, saved under `docs/status/<YYYY-MM-DD>-<topic>.md` (CLAUDE.md "Verification"; T7). Also record: environment (OS, browser and version, commit), and limitations. A summary such as "it passed" is not evidence. If the output is too long, paste the load-bearing part and give the hash of the full raw file.

## 2. Observed / Interpretation / Unresolved

Keep three kinds of statement apart (used throughout T1):
- **Observed:** what the tool printed. Example: N1 ended `review`, with 1 unattributed and 3 browser-background attempts, all failed (T1 section 6.4).
- **Interpretation:** what we think it means, labeled as such. Example: "Chrome tries background names even on a blank page."
- **Unresolved:** what we could not settle. Example: which Chrome switch, if any, removed the fourth background request (T2 section 3).

## 3. Verdicts are never upgraded

Report the verdict exactly as the tool emitted it. REVIEW is not PASS; it means a human must look (T2 section 2.4). In T1, only the L1 self-test ended PASS; the other five phase runs ended FAIL or REVIEW, and the file says "Nothing was upgraded". A failed test caused by a harness problem (N2, a missing allowlist entry) stays FAIL as emitted, with the cause written next to it. Never weaken, skip or delete a test to get a pass without Natty's approval.

## 4. Record what was NOT tested

Every evidence file lists limits. T1 lists: IP-literal destinations not prevented; no IPv6 on the machine; one machine and one browser; harness not independently reviewed and changed between runs; artifact provenance unverified. "Verified" applies only to what was tested, where it was tested.

## 5. Preserve the raw evidence

Lesson from 2026-11-21: the raw runs (NetLogs, results, harness) live in a temporary scratchpad folder, and the repo holds only their SHA-256 hashes (T1 sections 5 and 6). A reboot or routine cleanup can delete the scratchpad. Then the hashes can prove a copy is genuine but cannot recreate it, so a reader can no longer re-examine the NetLog. Also, hashes of harness revisions before revision 3 were not kept, so those runs cannot be tied to an exact file. Practice going forward: decide with Natty, before a run, where raw output will be kept; copy it there (only after approval, since it goes into the repo or elsewhere); record hash and size at that time; hash the harness at the time of each run.

## 6. Your own tests are not proof

Forge cannot verify its own test code. The analyzer self-check (T1 6.3a, 23 sub-checks all true) shows the analyzer matches its author's expectations, not that the expectations are right. Ask for an independent review of harness and tests.

## 7. Not established

Whether any evidence file format has been reviewed by anyone but its author; whether the scratchpad raw files still exist.
