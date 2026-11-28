# 02 Contrast, focus, target size and motion

Consolidated 2026-11-28 by Quill from the [visual specification](../../../docs/design/ui/warm-and-wise-visual-spec.md) sections 3.3, 3.5, 3.6, 6 and 10, and from [sources.md](../sources.md) (SB2, SB6). Status: **Implemented** (spec and build); results below are **Tested** with the outcome stated. Nothing is Verified, and accessibility verification is **incomplete**.

## Contrast: how the numbers were made

Sable computed contrast ratios **by hand** from the WCAG 2.2 relative-luminance formula, because no tool was available in its session (spec 3.3). The formula constants Sable used: sRGB threshold 0.04045, weights 0.2126, 0.7152 and 0.0722, and 0.05 offsets (SB2). The spec marks every figure as an estimate for Forge to recompute.

Targets used: 4.5:1 for normal text, 3:1 for large text and for non-text parts such as control boundaries and focus rings.

**What Forge recorded.** In the 2026-11-25 combined run, Forge recomputed 57 pairs (the spec's light and dark rows plus hover and pressed states) from `public/css/tokens.css`. Result: PASS, none below the threshold, every value within 0.01 of Sable's hand figure. This is **Tested, passed** for those 57 pairs, in that run's state of the stylesheet. It is not a claim about every colour combination in the app.

## Focus indicator

One style for the suite: a 3px solid ring in the brand colour with a 2px offset, shown with `:focus-visible`, never removed without a replacement. Because of the offset, the ring is judged against the page colour around the control. Hand-computed ratios were at or above 7.61:1.

- The header is not sticky and no fixed bar is used, so nothing should hide a focused control (WCAG 2.4.11 target). Sage may still add scroll padding as a safeguard.
- Stage headings receive programmatic focus on a stage change; they show no ring because they are not controls, but must scroll fully into view.

**Forge:** the ring's contrast against adjacent colours was **NOTRUN** (only the listed token pairs were recomputed). Keyboard focus behaviour was checked by script in headless Chrome, with two dialog focus-trap rows recorded as FAIL as emitted (the strict assertion is stricter than native dialog behaviour; the decision on the assertion is the owner's). See the combined verification, section 2.7.

## Target size

Design target: every control at least 44 by 44 CSS px, with at least 8px between neighbours. The WCAG 2.2 minimum (SC 2.5.8, 24 by 24 px, with exceptions) is treated as the floor. In-sentence links are exempt and are underlined.

**Forge:** one element measured below the design target (the breadcrumb "Home" link, 41 by 44 px). That row is **FAIL as emitted**; the same element meets the 24 px minimum. Everything else measured on the static pages was at least 44 by 44.

## Motion

Colour and opacity transitions only (120 to 200 ms), no parallax, no bounce, no auto-playing decoration, and **no animation of any kind in the Processing stage**. Illustrations are static. With `prefers-reduced-motion: reduce`, non-essential transitions and animations are removed.

**Forge:** reduced motion, PASS (no element with a transition or animation under "reduce"), in the 2026-11-25 run.

## Colour is never the only cue

Result state, severity, stage state, drag-over, errors and the destructive Reset button are each designed to be identifiable without colour (text plus icon shape). Whether this holds in a grayscale rendering is a manual check (UX-048 and UX-147 in Wren's criteria); no manual result is recorded yet. A [manual walkthrough](../../../docs/assignment/manual-accessibility-walkthrough.md) is prepared.

## Criteria the spec targets (not claimed)

1.3.4, 1.4.1, 1.4.3, 1.4.4, 1.4.10, 1.4.11, 1.4.12, 2.2.2, 2.3.1, 2.4.7, 2.4.11, 2.5.3, 2.5.7, 2.5.8, 3.2.3, 3.2.4, 3.2.6. Informative only: 2.4.13 (AAA) as design guidance for the ring. Numbers and levels came from a summarizing tool (SB2), and 3.2.6 is **[UNCONFIRMED]** (SB6). None is claimed as met.
