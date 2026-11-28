# Note 01: signs not verdicts, and plain language

Owner: Quill. Date: 2026-11-21. Status: **Unverified** (see the README). Source IDs (Q1 and so on) are in [sources.md](../sources.md); all outside sources were read as summaries and are **[UNCONFIRMED]**.

Two audiences read our documents. **Users** need short, calm, plain sentences about what the tool noticed. A **course audience** (a professor, a reviewer) needs to see what is decided, what was tested, and what was not. Write for one audience per document and say which one at the top.

## 1. Signs, not verdicts

A **sign** is something the tool noticed in the text or image. A **verdict** is a conclusion about the sender or the message. We write signs only (CLAUDE.md; [quill.md](../../../.claude/agents/quill.md)).

| Instead of (verdict) | Write (sign) |
|---|---|
| "This is a scam." | "This message asks you to act within minutes. Messages that push for speed are a common warning sign." |
| "This link is fake." | "The website name in this link is different from the name in the message." |
| "This message is safe." | "We found no warning signs we check for. This does not mean the message is trustworthy." |
| "The sender is a fraudster." | Don't describe the sender at all. Describe the text. |

Every sign explanation has four parts: **what we noticed** (with the exact text shown as plain text), **why it can matter**, **what you can do**, and **what this does not tell you**. Example 02 shows the pattern.

Never write "safe", "fraud", "fake", "legitimate", "malicious", or "dangerous" about a user's message. Absence of signs is not a result either: say that the check is limited. ADR-0001 requires a "limitations" list in every analysis result for this reason. The level scale for signs is still an **open question (owner: Cipher)** in ADR-0001, so docs must not invent levels such as "high risk".

Text taken from OCR or a QR code is shown as plain text only, and extracted links are not clickable (CLAUDE.md; draft skill `safe-plain-text-rendering`). In documents, put such text in a code span and never turn it into a link.

## 2. Writing for users

- One idea per sentence. Say who does what.
- Say "you can" and name the action. Don't tell users what to conclude.
- Spell out any technical word the first time (for example "link address (URL)").
- Keep the tone calm. No capital-letter warnings, no exclamation marks.
- User docs and in-app text must agree. Sage owns in-app text; Quill coordinates wording through Orion and reports any mismatch.

## 3. Plain-language rules we follow

From the Digital.gov guide (Q3, **[UNCONFIRMED]**): write for your specific audience; use shorter words; keep sections short; use active voice; use present tense; avoid hidden verbs ("conduct an analysis" becomes "analyze"; watch for words ending in -ment, -tion, -sion, -ance).

Project choices (not from the source): sentences of 20 words or fewer in user-facing text; no passive voice unless the doer is unknown; headings that say what the section tells you. A heuristic search for passive voice is in the example 02 checklist. It finds candidates only; a person decides.

## 4. Status labels

Label every feature or claim with exactly one label (quill.md):

| Label | Means | Sentence that fits |
|---|---|---|
| **Planned** | Decided or proposed, not built | "Saving a result is Planned (ADR-0001, Accepted)." |
| **Implemented** | Built, no recorded test results | "The upload page is Implemented. No test results are recorded." |
| **Tested** | Forge recorded results, not marked Verified | "Tested, incomplete: the run covered only the no-CSP case." |
| **Verified** | Forge marked it Verified; link the evidence file in `docs/status/` | "Verified: [evidence file link]." |

Rules: with **Tested**, always say passed, failed, or incomplete; never use "Tested" alone to suggest success. When unsure, use the lower label. Never call your own work Verified.

Folder shorthand: the `knowledge/<area>/` READMEs use **Unverified** in example status tables. That is not one of the four labels. It means "not Verified". Using it in a public feature table would break the "exactly one of four labels" rule. Question for Orion: should these tables be mapped to the four labels? (Not decided here.)

## 5. Never upgrade a verdict

Copy recorded results exactly as Forge wrote them (draft skill `evidence-recording`; [docs/research/README.md](../../../docs/research/README.md) does this):

- PASS, REVIEW, FAIL, ERROR stay as emitted. **REVIEW is not PASS.** A FAIL stays a FAIL in the text even if a later run differs. Record both runs and say what changed.
- If a test or harness was changed after a failure, say so. [Vision note 01, section 4](../../vera/docs/01-opencv-js-in-a-worker-and-mat-lifecycle.md) does this: it reports a first failed run and that a gate was removed afterwards, with no second-party review recorded.
- Don't round, merge, or summarize numbers beyond the evidence. Quote the figure and link the file.
- cipher-review findings are opinions from a read-only review. Never call them test results. Label them "Security review, not test evidence".
- Scratch results that Forge has not recorded are not evidence. ADR-0002 shows the right wording: runs "**not yet recorded as Forge evidence**".

## 6. Privacy and accessibility claims

- A privacy or accessibility claim needs a link to Forge's evidence. Until then, call it a **design goal** or **target**.
- Do not write "images stay on your device" (or similar) anywhere public until Forge verifies it. Privacy wording for users needs Natty's approval of the exact words.
- Internal wording that is allowed now, as in ADR-0001: "**Design goal, not verified:** images are processed only in the browser. No evidence file exists yet."
- Memory and deletion: ADR-0001 says "Clear current scan" cannot guarantee immediate erasure from browser or device memory. Don't promise erasure.
- Don't publish details of unfixed security issues in public docs without Natty's approval. Say that a review is pending, and link the saved review file instead.

## 7. Quick self-check before handing a document over

1. Every feature and claim has one of the four labels.
2. No verdict words about a message or sender.
3. Every privacy or accessibility sentence has an evidence link or says "design goal".
4. Test results are copied, with pass/fail/incomplete stated.
5. Every outside fact has a source entry; unconfirmed facts are marked.
6. Every code example is labeled "untested" unless Forge recorded a run.
7. Links resolve (example checklists show how to check).

## 8. Not established

Whether real readers understand example 02 (not tested with anyone). Exact sign wording for the app (Sage and Cipher decide; Natty approves privacy wording). Whether the 20-word limit suits the final interface.
