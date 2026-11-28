# Sable sources

Owner: Sable. Status: **Planned** for anything marked "not consulted". Only rows with a date checked were actually consulted. Nothing here is **Verified** (Verified means Forge evidence in docs/status/).

Reviewed 2026-11-28 by Quill for publication: rows and dates below are unchanged, no new source was fetched, and no entry was added or upgraded. SB1 and SB3 remain not consulted; SB2 and SB6 remain summary-level **[UNCONFIRMED]**. The named gaps are listed in [docs/README.md](docs/README.md). Wren's recorded sources (WR1 to WR13) are in [../wren/sources.md](../wren/sources.md).

| ID | Title | URL | Version | Date checked | Used for | Confidence |
|---|---|---|---|---|---|---|
| SB1 | Apple Human Interface Guidelines | `https://developer.apple.com/design/human-interface-guidelines/` | none pinned | not consulted | Design principles only (clarity, consistency, user control), never a theme | Not read in this session; principles used from general knowledge only |
| SB2 | Web Content Accessibility Guidelines (WCAG) 2.2 | `https://www.w3.org/TR/WCAG22/` | W3C Recommendation, 12 December 2024 (`https://www.w3.org/TR/2024/REC-WCAG22-20241212/`) | 2026-11-24 | SC numbers, titles and levels: 1.3.4, 1.4.1, 1.4.3, 1.4.4, 1.4.10 (320 CSS px), 1.4.11 (3:1), 1.4.12, 1.4.13, 2.2.2, 2.3.1, 2.4.7, 2.4.11, 2.4.12, 2.4.13 (AAA), 2.5.3, 2.5.7, 2.5.8 (24 by 24 CSS px, with exceptions), 3.2.3, 3.2.4; relative luminance and contrast ratio formulas (threshold 0.04045, constants 0.2126/0.7152/0.0722, 0.05 offsets) | Summary only: read through a fetch tool that summarises the page in chunks; raw text not read. Treat as **[UNCONFIRMED]** until read directly. The page is about 270,000 characters and the final ~20,000 were not read |
| SB3 | W3C Web Accessibility Initiative (WAI) guidance | `https://www.w3.org/WAI/` | none pinned | not consulted | Accessible design guidance | Planned |

Internal sources used in wave 2 (2026-11-24; not external, no network request)

| ID | Title | Path | Date checked | Used for | Confidence |
|---|---|---|---|---|---|
| SB4 | Wren's UX specification, files 01 to 06 and 09 | `docs/design/ux/` | 2026-11-24 | Answers to Sable's open questions, remaining conflicts (section 9 of the UI spec) | Raw text read; Planned, not Verified |
| SB5 | Pipeline facts (stage ids `decode`, `plan`, `init`, `preprocess`, `qr`, `previews`, `ocr`; QR before OCR; synchronous analysis with no progress; previews `original`, `grayscale`, `qrOverlay`, `ocrInput` at most 1280 px; hard-coded fractions; typical screenshots run only grayscale) | relayed by Orion from Vera and Atlas code reading | 2026-11-24 | UI consequences in section 9.2 | Second-hand, **[UNCONFIRMED]**, not tested; Sable did not read the code |
| SB6 | WCAG 3.2.6 Consistent Help (A) | taken from Wren's list in `docs/design/ux/05-interaction-and-accessibility.md` | 2026-11-24 | Footer links stay in the same place | **[UNCONFIRMED]** by Sable; not read in the W3C text |

Internal sources used for the branding addendum (2026-11-24; no network request)

| ID | Title | Path | Date checked | Used for | Confidence |
|---|---|---|---|---|---|
| SB7 | Natty's branding decisions 1 to 4 (chat), relayed by Orion in the task | not a file | 2026-11-24 | Section 13 of the UI spec (no navy, faithful vector mark, optional illustration, sun/moon icon kept) | Quoted by Orion; Natty's own words are the authority |
| SB8 | Original logo (owner reference) | `docs/design/branding/guardian-suite-logo-original.jpeg` | 2026-11-24 | Geometry traced by eye (view scaled 2000 by 1116) for the hand-written SVG mark; the vector is an approximation, not a pixel trace | Image inspected directly; the SVGs were not rendered by Sable, **untested** |
| SB9 | Wren, UX 05 section 4a and 09 Q15 (Appearance control with icon) | `docs/design/ux/05-interaction-and-accessibility.md` | 2026-11-24 | Conditions for the sun/moon icon; Sable supplies the neutral "Match my device" shape | Raw text read |

Notes
- Contrast ratios for the mark and illustrations in section 13 were also computed by hand (relative luminance from SB2) and must be recomputed by Forge.
- Contrast ratios in `docs/design/ui/warm-and-wise-visual-spec.md` were computed by hand from the SB2 formula (no tool available in the session) and must be recomputed by Forge.
- Reference images were inspected directly (all 15 plus the logo); they are owner design references, not external sources.
