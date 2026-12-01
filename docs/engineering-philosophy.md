# Engineering philosophy: human-led, AI-assisted

[Back to the README](../README.md) · [Documentation map](README.md) · [Verification overview](verification.md)

Status of this page: a description of how the project is run. It describes intent and process. It does not claim that any property of the application has been verified.

## The idea

Technology should extend what people are capable of, not diminish who they are. Curiosity and collaboration matter more than knowing everything in advance. AI can extend learning, creativity and productivity, but productivity without verification is dangerous, especially in cybersecurity. So this project is built around human accountability, approval boundaries, independent review, recorded evidence and honest limitations. The same idea applies to the product: it tries to help people understand and decide for themselves, not to decide for them.

## Who did what

Guardian Suite was conceived and directed by Natty Martinez, a cybersecurity student at Miami Dade College with a focus on AI and network security. It was originally developed as part of a Computer Vision course taught by Dr. Ernesto Lee, building on an academic framework that incorporates specialized AI agents into computer vision and software development. This project extends that foundation into a structured, human-led workflow using Claude's multi-agent capabilities, with defined responsibilities, approval boundaries, independent security reviews, human-in-the-loop validation and evidence-based verification.

AI agents contributed substantially to research, architecture, implementation, testing and documentation. Product direction, priorities, approval decisions and project oversight remained human-led. The original logo and several of the design reference images were produced with AI-assisted tools (details of the logo's origin are pending owner confirmation). The assessment engine is a fixed rule set, not generative AI.

Two clarifications. Independent AI review (the `cipher-review` agent) is not an external human audit. And acknowledgment of a teacher or course is not endorsement. This documentation makes no claim about which AI model ran in any earlier working session, and it does not name models, because they change.

## The team and its responsibilities

Eleven AI agents (one orchestrator and ten specialists), directed by one human project lead. Each agent works only in its own area.

| Who | Responsibility |
|---|---|
| **Natty Martinez** (human) | Project lead. Sets direction, makes the decisions and holds final accountability. |
| **Orion** | Lead orchestrator. Plans and coordinates the work, relays questions to the project lead and reports back. |
| **Vera** | Computer vision: the OpenCV.js image pipeline and QR detection. |
| **Atlas** | WebAssembly, runtime, performance, build and third-party licences. |
| **Nexus** | Browser storage (IndexedDB), retention and deletion. |
| **Sage** | Frontend and accessibility implementation. |
| **Cipher** | Security rules: safe handling of untrusted text, headers and Content Security Policy design. |
| **cipher-review** | Independent, read-only security review. Its findings are opinions, not test results. |
| **Sable** | Visual design specifications. Writes no application code. |
| **Wren** | UX and accessibility design specifications. Writes no application code. |
| **Forge** | Testing and recorded evidence. The only agent that can mark work verified, and only from recorded commands and real output. |
| **Quill** | Documentation. |

The full roster is in [docs/agents/roster.md](agents/roster.md). Its structural check is recorded in the [governance verification](status/2026-11-24-governance-amendment-2-verification.md): **Tested, passed (structural only)**; runtime loading was not observed.

## How decisions are made

An agent's message is never approval. Only the project lead's own explicit "yes" counts, and one "yes" covers one action (or one approved milestone's routine work). Some decisions always need the project lead's own yes, inside or outside a milestone:

- decisions about security and privacy, including what is stored, what leaves the device, security headers, privacy wording shown to users, accepting a risk, and the status of a decision record;
- changes to the architecture;
- anything beyond the agreed scope;
- keeping any sensitive data;
- deleting existing work;
- saving to the shared history, publishing, deploying and connecting any hosting or code-sharing service;
- installing or upgrading tools and adding third-party files, and any new network behavior;
- using the more costly review model, and moving to a next phase;
- any change to the frozen assessment-engine files; and
- any outside service or remote asset.

Milestone records, with a log of who handed what to whom, are in [docs/milestones/](milestones/).

## How evidence is kept

- Only Forge's recorded command and real output can mark work verified. Nothing in this project is marked verified yet.
- Every feature is labeled **Planned**, **Implemented**, **Tested** (with passed, failed or incomplete stated) or **Verified**. When unsure, the lower label is used.
- Failures stay recorded. A rerun does not erase an earlier run; both are kept.
- Owner-performed manual testing and agent-executed testing are kept apart and labeled as such. See the [verification overview](verification.md).
- Independent AI security reviews are kept private and are not presented as test results.
- Test data is synthetic: fictional names, numbers and domains.

## What this page does not claim

- It does not claim that a human-led, AI-assisted process makes the software correct or secure.
- It does not claim that any privacy or accessibility property has been verified. See the [limitations](limitations.md).
- It does not claim endorsement by Miami Dade College or by the course instructor.
