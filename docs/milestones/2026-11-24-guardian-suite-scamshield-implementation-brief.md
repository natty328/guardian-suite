# Guardian Suite
## Product Vision, Design Direction & ScamShield MVP Implementation Brief

**Date:** November 24, 2026  
**Owner:** Natty  
**Repository:** guardian-suite  
**Current branch:** feat/mvp-core  
**Approved baseline:** 555c66f  
**Milestone:** Guardian Suite application shell and ScamShield MVP  
**Design system:** Warm & Wise  
**Academic submission deadline:** December 5, 2026

---

# 1. Purpose and authorization

The governance, knowledge architecture, agent configuration, and initial analysis-engine development phases are complete.

We are transitioning from establishing the development organization to building the actual product.

This milestone focuses on delivering a polished, functional, accessible, privacy-conscious ScamShield MVP within a reusable Guardian Suite application shell, satisfying the current Computer Vision final project requirements while establishing a foundation for future development.

The owner-approved governance policies, security boundaries, frozen analysis-engine contract, and escalation requirements remain in effect.

The team is expected to exercise bounded autonomy, collaborate effectively, and resolve routine implementation issues without repeatedly interrupting the owner.

This brief authorizes work within the defined implementation milestone after the owner explicitly launches that milestone.

It does not independently authorize deployment, remote pushes, destructive operations, frozen-engine changes, or material architectural or privacy changes.

---

# 2. Product identity

| Element | Approved identity |
|---|---|
| Product name | Guardian Suite |
| Repository | guardian-suite |
| First functional module | ScamShield |
| Future module | QR Guardian |
| Future module | PrivacyLens |
| Future module | RedactRight |
| Appearance preference key | guardian-suite.appearance |
| Current assessment database | scamshield |
| Design system | Warm & Wise |
| Brand identity | Original G-shield logo |

Guardian Suite is the overarching product. ScamShield is one of its four planned modules.

The application must not be presented as though ScamShield and Guardian Suite are interchangeable product names.

The shared application shell, visual system, navigation, accessibility conventions, and reusable components should support future module integration without requiring unnecessary architectural complexity.

Only ScamShield is required to be functional during this milestone.

---

# 3. Product mission

Guardian Suite exists to help people navigate digital risks with greater confidence, understanding, privacy, and independence.

Its purpose is not to control users, but to empower them to make safer, more informed decisions.

Guardian Suite should help users:

- Recognize potential digital risks.
- Understand why particular characteristics may warrant attention.
- Make informed decisions about what to do next.
- Develop greater independence and digital safety awareness over time.
- Protect their privacy without requiring advanced technical knowledge.
- Seek assistance without fear of embarrassment, judgment, or shame.

Guardian Suite is a decision-support tool, not an authority that determines whether every message, image, or interaction is safe.

It must communicate uncertainty responsibly.

---

# 4. Core product principles

These principles apply to the current MVP and should inform future Guardian Suite modules.

## 4.1 Empower, don't control

Support informed and independent decision-making rather than dictating behavior.

## 4.2 Privacy by design

Minimize data collection, exposure, and retention. Privacy protections must be understandable, technically justified, and verifiable.

## 4.3 Accessible by default

Design for diverse ages, abilities, technical experience, and circumstances from the beginning.

## 4.4 Clarity before complexity

Present essential information first, contextual education second, and technical details third.

## 4.5 Educate without lecturing

Help users recognize relevant patterns through concise, optional, contextual explanations.

## 4.6 Calibrated trust

Communicate what Guardian Suite identified, what it could not determine, and what the user can do next.

Avoid both unnecessary alarm and false reassurance.

## 4.7 Dignity without judgment

Never shame, embarrass, infantilize, or blame users for encountering suspicious content or falling victim to digital threats.

## 4.8 Consistency across the suite

Maintain familiar visual patterns, terminology, interactions, and privacy expectations across modules.

---

# 5. Intended audiences

Guardian Suite should be approachable and useful across age groups, with particular consideration for older adults and teenagers.

Adults with varying technical abilities, busy schedules, and cognitive demands should also be well served.

## Older adults

Prioritize:

- Readability.
- Predictable navigation.
- Generous interaction targets.
- Clear instructions.
- Understandable error recovery.
- Confidence and independent use.
- Reduced cognitive burden.

Avoid visual or verbal treatments that imply older users are incapable.

## Teenagers

Prioritize:

- Modern, sophisticated presentation.
- Respect for autonomy.
- Privacy.
- Efficient interactions.
- Relevant, concise explanations.
- Non-patronizing language.

Guardian Suite must not feel like a parental surveillance or behavior-monitoring tool.

## Adults and busy users

Prioritize:

- Efficient completion of common tasks.
- Clear assessments.
- Immediately actionable recommendations.
- Low cognitive load.
- Optional access to additional information.

## Universal design

Do not create separate age-based interfaces for this milestone.

Design one inclusive experience that accommodates diverse users without stereotyping them.

The desired emotional experience is that of a knowledgeable, patient, trustworthy friend helping someone understand a potentially confusing situation.

The product should feel reassuring without making unsupported guarantees.

---

# 6. Warm & Wise visual identity

The approved visual direction is warm, sophisticated, calm, modern, and approachable.

It should not resemble an intimidating enterprise security dashboard, a fear-driven antivirus product, or an application designed exclusively for children.

## Light appearance

| Color | Hex |
|---|---|
| Warm Alabaster | #FAF8F5 |
| Forest Green | #1B4D3E |
| Soft Charcoal | #1E201E |
| Soft Mint | #A8D9C2 |

## Dark appearance

| Color | Hex |
|---|---|
| Deep Charcoal | #121417 |
| Soft Mint | #A8D9C2 |
| Muted Forest | #23372F |

Supporting colors may be selected for surfaces, borders, secondary text, warning states, errors, focus indicators, and interactive states.

Sable may refine supporting design tokens to satisfy contrast, readability, consistency, and implementation requirements.

The approved primary palette and overall visual identity should remain recognizable.

## Visual characteristics

- Generous but purposeful whitespace.
- Clear visual hierarchy.
- Rounded, sophisticated components.
- Subtle borders and restrained elevation.
- Readable typography.
- Consistent iconography.
- Calm, purposeful use of color.
- Responsive layouts.
- Clear interaction affordances.
- Limited, meaningful animation.

Avoid excessive gradients, distracting motion, unnecessary decorative elements, overly dense layouts, and visual effects that compromise accessibility.

Apple Human Interface Guidelines may inform interaction quality and usability, but Apple-style Liquid Glass is not the approved visual identity and must not replace Warm & Wise.

## Branding

Preserve the original owner-provided G-shield logo.

Sable may propose simplified or theme-compatible treatments for small application contexts while maintaining the recognizable brand identity.

Do not replace or materially redesign the original brand mark without owner approval.

---

# 7. Authoritative design references

The owner has provided 15 design reference images.

These references represent intentional product decisions, not generic inspiration.

## Primary references

Location: `docs/design/references/primary/`

- homepage-light.png
- homepage-dark.png
- scamshield-upload.png
- scamshield-assessment.png
- scamshield-processing.png

These establish the primary visual direction, sophistication, component treatment, layout, and desired presentation.

Reproduce their overall appearance as closely as reasonably possible.

## Functional references

Location: `docs/design/references/functional/`

- suite-module-hierarchy.png
- scamshield-analysis-detail.png
- scamshield-assessment-structure.png
- save-assessment-consent.png
- my-assessments.png
- scamshield-upload-initial-state.png

These establish intended workflows, information hierarchy, technical transparency, consent interactions, and application states.

## Alternative references

Location: `docs/design/references/alternatives/`

- homepage-alternative-banner.png
- homepage-alternative-centered-light.png
- homepage-alternative-centered-dark.png

These provide supplementary ideas and alternative treatments.

They must not supersede the primary references without a justified reason.

## Branding reference

Location: `docs/design/branding/`

- guardian-suite-logo-original.jpeg

## Reference handling

Inspect the actual images before producing design specifications.

Perform the approved privacy and credential checks, including relevant image metadata and visible content, before committing or publishing the assets.

Treat these images as design references, not production screenshots or evidence of implemented functionality.

Do not reproduce fabricated progress values, unsupported capabilities, fictional processing results, or unverified privacy claims simply because they appear in a mockup.

Where requirements conflict, apply the following priority:

1. Security, privacy, and frozen-engine correctness.
2. Accessibility and usability.
3. Actual functional behavior.
4. Fidelity to the approved visual direction.
5. Cross-module consistency.
6. Routine implementation convenience.

Minor accessibility and responsive-layout adjustments are within bounded autonomy.

Material visual or functional deviations require explanation and owner approval.

---

# 8. Progressive disclosure

Progressive disclosure is an approved core Guardian Suite design principle.

Assessment interfaces should support three levels of engagement.

## Layer 1 — Help me make a decision

Immediately visible:

- Assessment outcome.
- Significant warning signs.
- Material limitations.
- Relevant QR assessment status.
- Clear, actionable next steps.

A user should be able to understand the essential result without expanding additional sections.

## Layer 2 — Help me understand

Optional contextual education:

- Why a particular finding matters.
- What patterns the user may recognize in future situations.
- How to independently verify similar requests.
- Concise explanations of relevant digital safety concepts.

This content should be helpful, specific, and respectful.

Avoid long generic lessons or repetitive warnings.

Any newly introduced educational claims must be appropriately sourced and reviewed.

## Layer 3 — Show me how it works

Expandable technical information:

- Actual computer vision processing outputs.
- Original and processed images.
- Extraction results.
- Processing methodology.
- Relevant extraction quality information.
- Technical limitations.
- The distinction between extraction, assessment, and verification.

This layer supports technically curious users and the academic demonstration without overwhelming the primary experience.

Critical warnings and material limitations must never be hidden exclusively within expandable content.

---

# 9. Research and design validation

The approved design direction should be validated through focused, authoritative research.

Research should refine and strengthen the owner's vision, not unnecessarily replace it or delay implementation.

Orion should coordinate appropriate contributions from Atlas, Wren, Sable, Cipher, and other relevant specialists.

Research areas include:

- Progressive disclosure and cognitive load.
- Older adult technology usability.
- Adolescent autonomy, privacy, and usability.
- Inclusive and cognitive accessibility.
- Effective cybersecurity warning design.
- Warning fatigue and fear-based communication.
- Contextual microlearning.
- Trust calibration and communication of uncertainty.
- Understandable privacy and storage consent.
- Technical feasibility of the proposed workflows.

Prioritize authoritative and relevant sources, including where appropriate:

- W3C and WCAG guidance.
- NIST.
- CISA.
- Peer-reviewed human-computer interaction research.
- Nielsen Norman Group.
- Apple Human Interface Guidelines.
- Official browser and platform documentation.

Record sources using the installed source-recording skill and the appropriate agent knowledge directory.

Research findings should distinguish:

- Objective accessibility or technical requirements.
- Empirical research findings.
- Established design guidance.
- Design preferences.
- Assumptions requiring future human validation.

Do not claim that the interface has been proven preferable to older adults or teenagers based solely on agent evaluation or literature review.

Actual usability testing with representative users remains a future validation opportunity.

Keep research concise, actionable, and proportionate to the assignment deadline.

---

# 10. Application structure

Guardian Suite should provide a reusable application shell with:

- Shared branding.
- Consistent navigation.
- Reusable visual components.
- Shared appearance preferences.
- Accessible interaction conventions.
- Common privacy and assessment patterns.

Primary navigation should provide access to:

- Home.
- My assessments.
- About.
- Appearance controls.

The homepage should present the four-module hierarchy.

## ScamShield

Functional during this milestone.

Supports the assessment of suspicious messages and screenshots using the existing computer vision, extraction, and analysis pipeline.

## QR Guardian

Coming soon.

A future dedicated QR assessment module.

Existing ScamShield QR functionality remains within the current engine's approved capabilities.

## PrivacyLens

Coming soon.

A future module focused on identifying potentially sensitive information.

## RedactRight

Coming soon.

A future module focused on protecting sensitive information before sharing.

Future modules must be clearly identified as unavailable rather than presented with misleading or simulated functionality.

---

# 11. Screen-by-screen functional requirements

## 11.1 Homepage

The homepage should closely follow the primary light and dark references.

Preferred messaging:

**A little more confidence in your digital world.**

Explain the product's purpose in approachable language.

Provide a prominent entry point into ScamShield, such as:

**Check something suspicious**

Requirements:

- Recognizable Guardian Suite branding.
- Four-module hierarchy.
- Clear distinction between available and future functionality.
- Accessible navigation.
- Responsive light and dark appearances.
- No dead or misleading interactive controls.

## 11.2 ScamShield upload

Preferred heading:

**Something feel suspicious?**

Requirements:

- Accessible file picker.
- Drag-and-drop support where appropriate.
- Clear supported file types and actual size limits.
- File validation.
- Understandable error messages.
- Bundled synthetic sample content where feasible.
- No automatic assessment storage.
- No external upload of user images.
- Accurate privacy communication.

Avoid requiring users to understand technical terminology before selecting an image.

## 11.3 Image preview

Requirements:

- Display the actual selected image.
- Allow replacement or removal.
- Show relevant file information.
- Provide a clear Analyze action.
- Prevent accidental duplicate processing.
- Clear obsolete results appropriately.
- Manage image and object URL lifecycles correctly.

Users should remain in control before analysis begins.

## 11.4 Processing experience

Communicate the actual processing stages supported by the existing pipeline.

Potential stages include:

- Preparing the image.
- Computer vision preprocessing.
- Text recognition and QR extraction.
- Assessment of extracted information.
- Preparation of results.

Requirements:

- Responsive interface during WASM and OCR operations.
- Accurate initialization and processing states.
- No fabricated progress percentages.
- No artificial processing delays.
- Accessible status announcements.
- Understandable error recovery.
- Appropriate worker and OpenCV memory lifecycle management.

Adapt stage names to the actual architecture rather than introducing unsupported processing claims.

## 11.5 Assessment results

Render the actual frozen analysis-engine contract.

Support all existing assessment states, findings, caveats, and QR statuses.

Requirements:

- Preserve assessment severity.
- Never obscure or downgrade strong warning signs.
- Prominently communicate unassessed or unsupported QR content.
- Distinguish QR decoding, assessment, and verification.
- Present significant findings and actionable recommendations.
- Preserve material limitations.
- Never imply that an absence of recognized warning signs establishes safety.
- Render extracted URLs and untrusted content safely as nonclickable text.
- Provide contextual educational information where appropriately reviewed.
- Offer Save assessment and New scan actions.

The UI must not silently rewrite or reinterpret frozen-engine outputs.

Use the approved engine documentation and headline rules, including the handling of unexamined QR content.

## 11.6 Computer vision transparency

Provide an accessible technical view that demonstrates the actual processing performed.

Requirements:

- Display the actual original image.
- Display actual computer vision output where supported.
- Explain the image-processing operations performed.
- Display actual extracted text.
- Present extraction quality information when available.
- Present QR decoding and assessment information when applicable.
- Explain the relationship between computer vision, extraction, and assessment.
- Communicate relevant limitations.

Never fabricate images, processing results, confidence values, or performance measurements.

Vera and Atlas should confirm safe and feasible integration with the existing architecture.

## 11.7 Save assessment

Implement explicit, user-initiated saving through the approved IndexedDB schema.

Provide an understandable privacy notice before saving.

The notice should explain:

- Assessments are not saved automatically.
- What information will be retained.
- Where the record will be stored.
- What information will not be retained.
- That someone with access to the same browser profile may be able to view saved records.
- How users can delete saved information.

A deliberate Save locally action is required.

Wren may evaluate whether an additional acknowledgment checkbox improves informed consent or introduces unnecessary friction.

Do not implement automatic saving.

Do not retain original images, raw OCR text, raw QR payloads, passwords, PINs, authentication codes, or other unapproved sensitive content in saved assessment records.

Use only the approved metadata, fixed summaries, and closed-list fields established in the storage proposal.

Nexus must resolve the outstanding migration decision before executing any potentially destructive migration.

## 11.8 My assessments

Requirements:

- Retrieve actual saved records from IndexedDB.
- Display approved date, assessment outcome, and summary information.
- Allow users to inspect individual records.
- Allow individual deletion.
- Allow deletion of all saved assessment data with appropriate confirmation.
- Provide an understandable empty state.
- Handle storage failures.
- Verify persistence after refresh and browser reopening.
- Preserve the appearance preference during assessment Reset.
- Never clear unrelated browser storage indiscriminately.

Do not present synthetic records as actual user history.

## 11.9 About and educational resources

Provide concise, accessible information covering:

- Guardian Suite's mission.
- How ScamShield works.
- Privacy and local processing.
- Assessment limitations.
- Trusted digital safety resources.
- Approved data-management controls.
- Relevant academic context and acknowledgments.

Verify external resource links before inclusion.

Trusted educational links must be clearly distinguished from untrusted URLs extracted from user content.

Do not claim certifications, detection accuracy, universal compatibility, or privacy guarantees that have not been established.

---

# 12. Accessibility requirements

Target WCAG 2.2 Level AA.

Apply accessibility requirements across the complete workflow, including both appearance modes.

Requirements include:

- At least 4.5:1 contrast for normal text.
- At least 3:1 contrast for large text and applicable non-text UI components.
- Readable typography, preferably 16–18px for body text.
- Generous interaction targets, preferably 44 × 44 CSS pixels where practical.
- Complete keyboard navigation.
- Visible keyboard focus indicators.
- Meaningful accessible names and labels.
- Appropriate semantic structure.
- Accessible processing and error announcements.
- Accessible dialogs and focus management.
- Usability at 200% browser zoom.
- Responsive layouts without unnecessary horizontal scrolling.
- Respect for reduced-motion preferences.
- No reliance on color alone to communicate assessment severity.
- Clear and accessible error recovery.
- Consistent navigation and terminology.

Use the applicable WCAG requirements rather than treating these examples as an exhaustive conformance checklist.

Automated accessibility checks should be supplemented by appropriate manual verification.

Do not claim formal WCAG conformance without sufficient supporting evaluation.

---

# 13. Browser compatibility

The current assignment prioritizes a functioning application in Chrome.

Primary verification targets:

- Chrome on macOS.
- Chrome on Windows where a suitable test environment is available.
- Edge on desktop, consistent with existing support.

Additional compatibility targets:

- Safari on macOS.
- Safari on iPhone.
- Chrome on Android.

Design responsively from the beginning.

Do not claim browser or platform support without testing the relevant computer vision, WASM, OCR, QR, and IndexedDB workflows.

Report unavailable test environments transparently rather than fabricating compatibility evidence.

Additional mobile and Safari work should not unnecessarily jeopardize the required Chrome-based academic deliverable.

Material compatibility-related architecture changes require owner approval.

---

# 14. Privacy and security boundaries

All previously approved security and privacy requirements remain in effect.

In particular:

- Preserve the frozen analysis engine and its verified hashes.
- Preserve the existing security architecture and permission safeguards.
- Do not introduce a backend, cloud processing, analytics, telemetry, or external data transmission.
- Do not automatically retain user images or assessment content.
- Render untrusted content safely.
- Do not create clickable links from suspicious extracted content.
- Use synthetic or appropriately sanitized test fixtures.
- Avoid introducing real personal information into evidence, screenshots, logs, or repository files.
- Verify relevant network behavior.
- Preserve approved worker, object URL, and OpenCV memory lifecycle protections.
- Respect the approved storage schema and Reset boundaries.
- Escalate material security and privacy decisions.

Privacy statements in the interface must reflect actual verified behavior.

Distinguish local processing from ordinary application asset loading and any deliberate navigation to external educational resources.

Do not make broader claims about browser-level storage, operating-system behavior, or confidentiality than the application can support.

---

# 15. Frozen analysis engine

The current analysis engine is an approved MVP baseline.

Its deterministic assessment behavior, wording contract, documented limitations, and eight frozen hashes must be preserved.

Existing regression results demonstrate consistency against the approved fixtures, not independently established real-world detection accuracy.

Do not reopen the engine to pursue additional edge cases during this milestone.

If integration reveals a material security or correctness issue:

1. Document the issue and reproducible evidence.
2. Explain its impact.
3. Present a proportionate proposed resolution.
4. Obtain owner approval before modifying frozen files.

Machine learning, NLP classification, and broader real-world detection validation remain future development opportunities.

---

# 16. Agent responsibilities

Use the existing 11-agent architecture.

Do not introduce additional permanent agents or restructure the organization during this milestone without a compelling, approved reason.

## Orion — Orchestrator

Coordinate workstreams, dependencies, handoffs, decisions, and milestone verification.

Remain the owner's primary interface.

Apply the approved bounded-autonomy framework.

## Vera — OpenCV.js

Validate computer vision integration, actual processing outputs, and OpenCV lifecycle requirements.

## Atlas — WebAssembly and runtime

Validate WASM and worker behavior, technical feasibility, performance considerations, and relevant deployment constraints.

Contribute focused technical research as appropriate.

## Nexus — IndexedDB

Implement and verify approved persistence, schema behavior, retrieval, deletion, migration, and Reset requirements.

## Sable — Visual design

Produce the Warm & Wise visual design specification.

Define reusable visual tokens, components, responsive treatments, and theme behavior.

Preserve fidelity to the owner-provided references.

Sable produces design specifications rather than directly implementing the application.

## Wren — UX and accessibility

Produce the complementary interaction, usability, accessibility, information hierarchy, and user-flow specification.

Evaluate the needs of the intended audiences and the progressive disclosure approach.

Wren produces design specifications rather than directly implementing the application.

## Sage — Frontend

Implement the approved visual and UX specifications.

Build the reusable Guardian Suite shell and integrate the existing ScamShield functionality.

Coordinate with Nexus, Vera, and Atlas where necessary.

## Cipher — Security logic

Review relevant security-facing interface behavior, educational explanations, and integration questions within the approved frozen-engine boundary.

## cipher-review — Independent security review

Independently evaluate material security and privacy risks associated with the integrated application.

Maintain the approved separation from implementation.

## Forge — Quality assurance

Verify functionality, accessibility, compatibility, security-related behavior, storage, and actual engine integration.

Record reproducible evidence and disclose limitations.

## Quill — Documentation

Maintain product specifications, research records, architecture documentation, academic deliverables, evidence references, and handoff records.

---

# 17. Execution and parallel workstreams

Use the approved parallel-execution and handoff policies.

Parallel work should be meaningful, coordinated, and free from conflicting file ownership.

## Workstream A — Product design

Sable and Wren:

- Inspect the 15 references.
- Conduct focused research and validation.
- Produce complementary design specifications.
- Identify material concerns or conflicts.
- Define reusable visual and interaction patterns.

Coordinate their specifications before implementation.

Routine design decisions within the approved brief do not require individual owner approval.

## Workstream B — Academic research and documentation

Quill and relevant specialists:

- Complete required agent knowledge documentation.
- Verify sources and working examples.
- Update the assignment requirements checklist.
- Maintain roster, architecture, and handoff documentation.
- Resolve known documentation inconsistencies.
- Prepare the required academic evidence.

This workstream may proceed alongside product design when file ownership is clearly separated.

## Workstream C — Application implementation

Sage, Nexus, Vera, and Atlas as needed:

- Implement the reusable shell.
- Integrate ScamShield.
- Implement the approved assessment presentation.
- Implement approved persistence and history functionality.
- Expose actual computer vision outputs.
- Resolve routine integration defects.

Begin implementation when the necessary specifications and technical dependencies are ready.

Do not introduce a new owner approval gate for every routine component.

## Workstream D — Verification

Forge and cipher-review:

- Perform appropriate functional, integration, accessibility, privacy, and security checks.
- Verify actual behavior rather than mockup appearance alone.
- Record reproducible evidence.
- Distinguish confirmed findings from assumptions.
- Report unresolved issues and limitations.

## Workstream E — Deployment readiness

Relevant specialists should prepare and resolve deployment requirements within approved boundaries.

Known outstanding considerations include:

- Reproducible OpenCV and Tesseract asset provisioning.
- OCR language-data licensing and attribution.
- ADR-0002 and CSP resolution.
- Netlify configuration and deployed asset behavior.
- Verification of the production build.

Deployment readiness does not authorize deployment itself.

---

# 18. Academic requirements

The professor's actual assignment requirements take precedence over assumptions derived from his worked example.

The project should satisfy the following grading categories:

| Category | Weight |
|---|---:|
| Live application functioning in Chrome without errors | 20% |
| Meaningful OpenCV.js computer vision feature | 20% |
| WASM worker behavior, responsiveness, and memory management | 15% |
| IndexedDB persistence and Reset functionality | 15% |
| Agent team, skills, models, personalities, and orchestration | 20% |
| Knowledge, research, sources, examples, and repository deliverables | 10% |

The four required agent responsibilities are already represented:

- Orchestrator.
- OpenCV.js expert.
- WebAssembly expert.
- IndexedDB expert.

The remaining specialists are intentionally tailored to Guardian Suite's use case.

Do not unnecessarily replicate the professor's example organization.

Claude Desktop is an acceptable and instructor-recommended workflow for this project.

The current approved OpenCV.js version is acceptable based on the owner's clarification.

Quill should maintain a traceable requirements checklist distinguishing:

- Explicit assignment requirements.
- Instructor clarifications.
- Worked-example suggestions.
- Guardian Suite-specific product requirements.
- Optional enhancements.

The application, agent configuration, knowledge documentation, sources, examples, and required evidence must ultimately be available through the appropriate submitted repository state.

The final repository and deployment process remains subject to owner approval.

A polished optional presentation may be prepared after the functional application and required deliverables are secure.

---

# 19. Acceptance criteria and definition of done

The implementation milestone is ready for owner review when the following conditions are satisfied or transparently documented as outstanding.

## Product and visual experience

- Guardian Suite branding is consistent.
- The approved Warm & Wise design is recognizable.
- Primary reference fidelity is demonstrated.
- Light and dark appearances function correctly.
- The shared shell supports the planned module hierarchy.
- Future modules are clearly marked as unavailable.
- No misleading or fabricated functionality is present.

## ScamShield functionality

- A user can select, preview, replace, and analyze a supported image.
- The existing processing pipeline executes successfully.
- Actual computer vision outputs can be inspected.
- Actual assessment results are rendered.
- All supported assessment and QR states are handled.
- Material limitations remain visible.
- Processing failures have understandable recovery paths.
- New scan behavior works correctly.

## Persistence

- Explicit Save works using the approved schema.
- Saved assessments survive refresh.
- History displays actual saved records.
- Individual deletion works.
- Approved Reset behavior works.
- Appearance preferences are preserved.
- Sensitive unapproved content is not retained.

## Accessibility

- Keyboard workflows are usable.
- Focus indicators are visible.
- Contrast requirements are evaluated.
- Assessment meaning is not conveyed through color alone.
- Processing and error states are accessible.
- Responsive and zoomed layouts are evaluated.
- Both appearance modes are evaluated.

## Security and privacy

- Frozen-engine hashes remain unchanged.
- Existing permission safeguards remain intact.
- Untrusted content is rendered safely.
- Suspicious extracted URLs are nonclickable.
- Network behavior is verified.
- Storage boundaries are verified.
- Evidence and repository privacy checks pass.
- Material security findings are resolved or escalated.

## Academic and technical evidence

- Required OpenCV functionality is demonstrated.
- WASM and worker responsiveness are verified.
- Memory lifecycle behavior is evaluated.
- IndexedDB behavior is demonstrated.
- Required agent and knowledge documentation is complete.
- Sources and examples are verified.
- The assignment checklist is current.
- Test results and limitations are documented honestly.

## Deployment readiness

- Required assets can be provisioned reproducibly.
- Licensing and attribution requirements are addressed.
- CSP and ADR-0002 decisions are resolved through the appropriate approval process.
- The production build is ready for verification.
- Remaining deployment blockers are clearly identified.

Passing implementation acceptance does not independently authorize publication or deployment.

---

# 20. Bounded autonomy

The owner does not want to approve every routine implementation decision.

Within the approved milestone, agents should autonomously handle:

- Routine component implementation.
- CSS and responsive-layout adjustments.
- Supporting design tokens.
- Accessibility improvements.
- Nonmaterial interaction refinements.
- Routine integration fixes.
- Appropriate tests and corrective iterations within approved testing boundaries.
- Documentation updates.
- Local builds and verification.
- Coordinated handoffs.
- Routine research and source recording.

Follow the existing escalation policies.

Escalate when work requires:

- A material change to the approved product vision.
- A material visual redesign.
- Expanded feature scope.
- A new external service or material dependency.
- A material architectural change.
- A change to security or privacy policy.
- Sensitive-data retention.
- A frozen-engine modification.
- A destructive operation or unapproved migration.
- A commit, remote push, or deployment requiring owner approval.
- A material unresolved security issue.
- A decision that could jeopardize the academic deadline.

Avoid repeatedly attempting the same unsuccessful approach.

If an issue cannot be resolved through a reasonable number of bounded corrective iterations, report the blocker, attempted approaches, and recommended decision.

Orion should consolidate routine progress into meaningful milestone updates.

Do not repeatedly interrupt the owner with minor implementation details that fall within the approved autonomy boundaries.

---

# 21. Explicitly out of scope

The following are not part of the current implementation milestone:

- Functional QR Guardian, PrivacyLens, or RedactRight modules.
- Machine learning or NLP classification.
- A replacement analysis engine.
- User accounts.
- Cloud synchronization.
- Backend processing services.
- Parental monitoring or remote surveillance.
- New analytics or telemetry.
- Additional organizational restructuring.
- Unapproved sensitive-data retention.
- Unapproved remote publication.

These may be considered in future milestones.

Do not allow future product ambitions to jeopardize the current assignment.

---

# 22. Reporting expectations

At meaningful checkpoints, Orion should report:

- What was completed.
- Which agents contributed.
- Relevant evidence and documentation.
- Acceptance criteria satisfied.
- Material deviations from the brief.
- Outstanding issues and risks.
- Decisions genuinely requiring owner approval.
- The next planned workstream.

Clearly distinguish implemented, verified, proposed, and deferred work.

Do not report simulated functionality, unperformed tests, unverified browser compatibility, or unsupported claims as completed.

Maintain the approved handoff records so work can continue efficiently across sessions.

---

# 23. Deadline and prioritization

The academic submission deadline is December 5, 2026.

Prioritize a functioning, verified, deployable ScamShield MVP and the required academic deliverables.

Recommended execution sequence:

1. Complete design asset intake and milestone handoff.
2. Validate and document the approved visual and UX specifications.
3. Implement the shared shell and ScamShield workflows.
4. Complete approved persistence and history functionality.
5. Perform integrated functional, accessibility, privacy, and security verification.
6. Resolve deployment blockers.
7. Obtain approval for repository publication and deployment.
8. Verify the deployed application.
9. Finalize academic documentation and presentation.

Parallelize independent academic work where appropriate.

Preserve sufficient time for deployment verification and submission preparation.

Do not pursue optional enhancements at the expense of the required deliverable.

---

# 24. Desired outcome

The completed application should feel like the beginning of a genuine, thoughtfully designed cybersecurity product rather than merely a technical demonstration.

An older adult should be able to independently assess a suspicious message without feeling intimidated.

A teenager should be able to use the application privately without feeling monitored or lectured.

A busy or exhausted adult should be able to quickly understand what was identified and what they can do next.

A technically curious user or academic evaluator should be able to inspect the actual computer vision and assessment process.

Guardian Suite should demonstrate that meaningful cybersecurity tools can be approachable, educational, respectful, privacy-conscious, and technically credible at the same time.

Build toward that vision while remaining disciplined about the current milestone.

The foundation is established. The priority now is execution.
