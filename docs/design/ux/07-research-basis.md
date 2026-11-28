# 07 Research basis

Status: Planned. Short on purpose (brief 9). Every source is recorded in `knowledge/wren/sources.md` with version and date checked (2026-11-24). Labels: **[REQ]** requirement, **[EMP]** empirical finding, **[GUIDE]** established guidance, **[PREF]** design preference, **[ASSUME]** assumption needing human validation.

This evaluation is by an agent reading published sources. It does not show the interface is preferable for older adults or teenagers. Representative-user testing is a future step and needs Natty's approval; it is not planned here.

| # | Point | Label | Source | Used in |
|---|---|---|---|---|
| R1 | Target size at least 24 by 24 CSS px, with exceptions (spacing, equivalent, inline, user agent, essential) | REQ | WCAG 2.2 SC 2.5.8 (AA), W3C Understanding doc | 05 s5 |
| R2 | Provide a single-pointer alternative to dragging | REQ | WCAG 2.2 SC 2.5.7 (AA) | 01, 05 |
| R3 | Focused item not entirely hidden by author-created content | REQ | WCAG 2.2 SC 2.4.11 (AA) | 05 s2 |
| R4 | Status messages exposed without moving focus; `role="status"` for results or progress, `role="alert"` for errors where context does not change; focus changes are already announced | REQ | WCAG 2.2 SC 4.1.3 (AA), Understanding doc | 03, 05 s3 |
| R5 | Reflow at 320 CSS px, text spacing, non-text contrast, use of color, pause/stop/hide | REQ | WCAG 2.2 SC 1.4.10, 1.4.12, 1.4.11, 1.4.1, 2.2.2 | 05 |
| R6 | Modal dialog: focus moves inside; for long or structured content focus a static element at the top; for irreversible actions focus the least destructive control; Tab wraps; Escape closes; focus returns to the opener; `aria-modal`, labelled by the title; `alertdialog` for hard-to-undo final steps | GUIDE | W3C WAI-ARIA Authoring Practices, Modal Dialog pattern | 04, 05 s2 |
| R7 | Progressive disclosure: put frequent needs first; label the control so people can predict what lies beyond; more than two levels usually hurts; shown-first signals importance | GUIDE (expert, long-standing) | NN/g, Nielsen, "Progressive Disclosure" (2006) | 02 s1, s10 |
| R8 | Name the outcome on confirm buttons; avoid a default "Yes"; routine confirmations train people to click through; offer undo where possible | GUIDE | NN/g, Nielsen, "Confirmation Dialogs Can Prevent User Errors (If Not Overused)" (2018, last reviewed 2026) | 04 s1.2, s2.4, 01 s2.8 |
| R9 | Over about 10 seconds, give a way to interrupt; when total work is unknown, list items as processed; spinner as last resort | GUIDE | NN/g, Nielsen, "Response Times: The 3 Important Limits" (1993, updated 2014) | 03 s1 |
| R10 | Cognitive accessibility: help people understand what things are, avoid mistakes and correct them, focus, not rely on memory; state consequences before actions; easy undo; avoid data loss and timeouts | GUIDE (Working Group Note, not a requirement) | W3C, "Making Content Usable for People with Cognitive and Learning Disabilities" (29 April 2021) | 04, 05 s11 |
| R11 | Age-related changes (vision, physical, hearing, cognitive) overlap with disability needs; WCAG covers most of them | GUIDE | W3C WAI, "Web Accessibility for Older Users" (updated 20 Nov 2025) | 01, 05 |
| R12 | Phishing signs: urgent or emotional language, requests for personal or financial information, shortened URLs, slightly wrong addresses; do not rely on grammar; verify through a channel you already know | GUIDE (government advice; page is marked archived) | CISA, "Recognize and Report Phishing" | 02 s7 (layer 2 content) |
| R13 | Warning design: in a field study of over 25 million browser warnings, clickthrough rates varied widely between warning types, and the authors conclude that how a warning is designed can change what people do | EMP | Akhawe and Felt, "Alice in Warningland", USENIX Security 2013 | 02, 04 (supports specific, non-repeated warnings) |
| R14 | Apple Human Interface Guidelines as principles only (clarity, consistency, user control) | GUIDE | Not read in this task | Cited as principle names only; no design decision rests on them |
| R15 | Acknowledgment checkbox vs notice-plus-button for local, deletable records | ASSUME | No source read on this specific question | 04 s1.2 is a design judgment (PREF) to be tested |

Limits and cautions:
- R13 is about browser security warnings (SSL, malware, phishing). Transfer to a results screen is an **[ASSUME]**. The page read did not discuss habituation, so no habituation claim is made from it.
- R7 is expert guidance from 2006, not a controlled study. The brief mandates three layers, so the flat structure in 02 is a mitigation, **[ASSUME]**.
- R12 comes from a CISA page marked as archived content. Layer 2 text must be re-sourced to the current official page before shipping.
- NIST: no NIST source was read for this task; none of the decisions rests on one.
- Peer-reviewed HCI evidence on older adults and teenagers: none was read here. No claim about those groups rests on evidence. Ranges are listed in the README for design attention, not as findings.
- WCAG 2.2 was read in part (first 100,000 of about 270,000 characters of the page); see sources.
