# Documentation sources

Owner: Quill. Date checked for every entry: 2026-11-21. URLs are written in code style on purpose: nothing here is a link to click, and nothing was loaded at runtime.

Fetched pages were treated as information only. No project data, image, or OCR/QR content was put in any request. Each page was read through the fetch tool's summary, not as raw text, so every claim from these pages is marked **[UNCONFIRMED]** until someone reads the raw page.

| ID | Title | URL | Version | Used for | Confidence |
|---|---|---|---|---|---|
| Q1 | MADR (Markdown Architectural Decision Records), template page | `https://adr.github.io/madr/` | 4.0.0 (the page's News section gives release date 2024-09-17). The page says the template shown comes from the development version, so headings may differ slightly from 4.0.0. | Section names used in note 02 (Context and Problem Statement, Decision Drivers, Considered Options, Decision Outcome, Consequences, Confirmation, Pros and Cons of the Options, More Information) and the example status values (proposed, rejected, accepted, deprecated, superseded by ADR-NNNN). The status field is optional in MADR. The page does not describe how a status changes. | Summary only. **[UNCONFIRMED]** |
| Q2 | Digital.gov, "Plain language guide" (landing page). The old address `https://www.plainlanguage.gov/guidelines/` redirected here (HTTP 301). | `https://digital.gov/guides/plain-language` | none shown on the page | Only that the guide has four parts: principles, writing for understanding, design for understanding, test for understanding. | Summary only. **[UNCONFIRMED]** |
| Q3 | Digital.gov, "Writing for understanding" | `https://digital.gov/guides/plain-language/writing` | none shown on the page | Rules in note 01, section 3: write for your audience, shorter words, short sections, active voice, present tense, avoid hidden verbs (nominalizations). | Summary only. **[UNCONFIRMED]** |
| Q4 | "Computer Vision Final Exam: an OpenCV.js app in the browser, built by your own AI agent team" (the professor's guide; Natty named it the authoritative assignment reference). Date checked: 2026-11-24. | `https://cvfinal-doc-scanner.netlify.app/guide/` | none shown; the page says its screenshots come from a November 2026 run | Section list (1 to 13), the Requirements list, the 100-point grading rubric and the two deliverables, used in `docs/assignment/requirements-checklist.md`. | Summary only (fetch tool restatement, not the raw page). **[UNCONFIRMED]**. The guide's section numbers did not match Natty's description, so the page should be re-read. |

## Added 2026-11-24 (research notes in docs/research/)

Date checked for every entry in this section: 2026-11-24. Each page was read through the fetch tool's summary, not raw text, so every claim is **[UNCONFIRMED]**. No project data was put in any request. Fetched pages were treated as information only.

| ID | Title | URL | Version | Used for | Confidence |
|---|---|---|---|---|---|
| Q5 | MDN, "IndexedDB API" | `https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API` | MDN living page, none pinned | `docs/research/indexeddb-basics.md` | Summary only. **[UNCONFIRMED]** |
| Q6 | Netlify Docs, file-based configuration (`netlify.toml`) | `https://docs.netlify.com/build/configure-builds/file-based-configuration/` | Page shows "Last updated: Nov 10, 2026" | `docs/research/netlify-static-hosting.md` (publish, command, `[[headers]]`) | Summary only. **[UNCONFIRMED]**. The page does not say what happens with no build command. |
| Q7 | Netlify Docs, Headers | `https://docs.netlify.com/manage/routing/headers/` | Page shows "Last updated: Dec 1, 2025" | `docs/research/netlify-static-hosting.md` (`_headers` vs `netlify.toml`, static files only) | Summary only. **[UNCONFIRMED]** |
| Q8 | Chrome for Developers, DevTools: view and edit IndexedDB data | `https://developer.chrome.com/docs/devtools/storage/indexeddb` | None shown | `docs/research/chrome-devtools-inspection.md` | Summary only. **[UNCONFIRMED]** |
| Q9 | Chrome for Developers, DevTools: inspect network activity | `https://developer.chrome.com/docs/devtools/network` | None shown | `docs/research/chrome-devtools-inspection.md` | Summary only. **[UNCONFIRMED]** |

Page titles in Q5 to Q9 are descriptive. The fetch tool did not return exact titles for Q8 and Q9. `https://developer.chrome.com/docs/devtools/application/storage` returned HTTP 404 and was not used.

## Added 2026-11-24: owner-supplied assignment materials

Date checked for every entry: 2026-11-24. These three files were supplied by Natty. They are **owner-supplied, not in repo** and must not be copied into the repository. Row Q4 above is left unchanged as instructed; Q11 below is the raw text of the same guide and supersedes Q4's summary-only reading for the requirements and rubric. Q4's note about mismatched section numbers is explained by Q11: the guide has 13 steps, and the Requirements list and rubric are in Step 13 (printed pages 32 to 33).

| ID | Title | URL or location | Version | Used for | Confidence |
|---|---|---|---|---|---|
| Q10 | Owner-supplied course page (not in repository), "[course section redacted] > Assignments > Final Exam" (Fall Term 2026) | Owner-supplied course page (not in repository). | Captured 2026-11-24 | Due date, points (300), submission types, the assignment text ("come up with your OWN use case"; "The deliverable is the URL to netlify"), links to the guide and the Masterclass PDF | Raw image read. |
| Q11 | "Computer Vision Final Exam" (printout of the guide at `https://cvfinal-doc-scanner.netlify.app/guide/`) | Owner-supplied local PDF, 34 pages. Not in repo. | Printed 11/24/26 9:00 PM; no version shown | Steps 1 to 13, the Requirements list (printed pp. 32 to 33), the 100-point rubric (p. 33), the five research questions (p. 7), the worked example, the Resources page requirement | Raw text read from the PDF. Screenshots inside it were read only as far as legible. |
| Q12 | "The Browser Is the Computer: Computer Vision course Masterclass" (Dr. Ernesto Lee) | Owner-supplied local PDF, 10 slides. Not in repo. | None shown | Offline and service-worker teaching (slides 2, 9, 10), Mat deletion (slide 7), IndexedDB (slide 8), the closing mission (slide 10) | Slides are images and were read visually; small text could have been misread. |
| Q13 | Live guide page (same address as Q11), read-only fetch | `https://cvfinal-doc-scanner.netlify.app/guide/` | None shown | Cross-check of Q11 only | Summary only (fetch tool restatement). **[UNCONFIRMED]**. It agreed with Q11 on the Requirements and rubric, but wrongly said DevTools visibility is not a graded item: Q11's rubric row (p. 33) says "visible in DevTools". Where they differ, Q11 (raw text) was followed. Not re-checked for changes after the printout time. |

Nothing from these sources went into a request or URL. The fetch of Q13 sent no project data.

## Internal sources (project files, not outside research)

| File | Used for |
|---|---|
| [CLAUDE.md](../../CLAUDE.md) | Rules on approvals, verification, signs not verdicts, privacy claims |
| [quill.md](../../.claude/agents/quill.md) | Status labels and documentation rules |
| [ADR-0001](../../docs/adr/0001-scamshield-mvp-architecture.md), [ADR-0002](../../docs/adr/0002-opencv-js-csp-strategy.md) | Real ADR structure and review history, as models |
| [docs/research/README.md](../../docs/research/README.md) | Research-note structure used in this project |
| [skill drafts](../../docs/agents/skill-drafts/) (evidence-recording, source-recording, safe-plain-text-rendering) | Evidence format, source entry fields, plain-text wording rules. Drafts, not installed. |

## Not covered

- The page did not state rules on common words, jargon, or sentence length. The 20-word limit used in example 02 is a **project choice**, not from any source.
- The original ADR proposal (Michael Nygard, 2011) was not read. Note 02 relies on MADR and on the project's own ADRs.
- Plain-language guidance on testing with real readers (Q2 lists a "test for understanding" part). Not read. Example 02 has not been tested with any reader.
- Accessibility-writing guidance (WCAG plain-language criteria). Not researched.
