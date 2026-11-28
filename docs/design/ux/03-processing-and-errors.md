# 03 Processing, errors and recovery

Status: Planned. Source for the real pipeline: `docs/architecture/extraction-pipeline.md` (Vera) and `docs/architecture/analysis-engine.md`. That pipeline document describes code that was only partly tested; the stage ids below are the documented ones. Sage and Vera confirm the actual `onProgress` stage ids at integration. If they differ, the stage list changes, but the rule stays: only real events, nothing invented.

## 1. Principles

- **[REQ]** Show only stages the pipeline really performs. No fabricated percentages, no "just a few seconds", no artificial delays (brief 11.4).
- **[GUIDE]** NN/g (Response Times): when the total is unknown, list each item as it is processed; use a spinner only as a last resort; waits over about 10 seconds need a clear way to interrupt. The design therefore lists real stages as text and offers Cancel from the start.
- **[REQ]** No moving content that starts automatically and lasts more than 5 seconds without a way to pause or stop it (WCAG 2.2.2). **[PREF]** The simplest way to satisfy this is to have no looping animation at all. The stage list and its text are the progress signal.
- **[GUIDE]** Calm tone. No countdown, no urgency, no blame (brief 4.7).

## 2. Stages shown to the person

| # | Stage name (C) | Pipeline events that drive it | Becomes "Done" when |
|---|---|---|---|
| 1 | Preparing the image | `decode`, `plan`, `init` | the worker reports ready and the next stage's first event arrives |
| 2 | Improving the image for reading | `preprocess` | the next stage's first event arrives |
| 3 | Looking for a QR code | `qr`, `previews` | the worker's result is received |
| 4 | Reading the text | `ocr` (fixed sub-status lines: "Loading the text reading engine", "Loading the English language data", "Reading text") | the OCR step returns (text, empty, or failed) |
| 5 | Checking for warning signs | none from the pipeline; the app marks it itself because it calls `analyze` | `analyze` returns |

**Stage 5 runs on the main thread (resolution R2, from code reading by Vera and Atlas, not tested).** The engine's `analyze` call is synchronous and has no progress events. While it runs, the page cannot repaint or react to input. So, honestly:
- Stages 1 to 4 run in the worker. The page stays responsive and Cancel works.
- Stage 5 is expected to be brief. Its "In progress" state may never be painted, and the stage may go from "Waiting" straight to "Done" together with the results. This is acceptable. The design must not depend on seeing it.
- Cancel is not guaranteed to work during stage 5. The spec does not hide or disable it (no control disappears under the person's hand; no disabled controls, 01). If a Cancel press is handled only after `analyze` has returned, the finished result is shown (nothing is thrown away) and the status region says "The check had already finished, so here is the result." (C). That is not an error.
- If real runs show stage 5 holding the page for a noticeable time, report it to Orion as an engineering question (a worker call would be an architecture change and needs an ADR first). This spec does not assume it.

There is no sixth "Preparing your results" line. Showing it would be a stage that does no measurable work.

Stage state text (never color or icon alone, 1.4.1): "Waiting", "In progress", "Done", "Couldn't finish". Rules:
- **[REQ]** A stage is never shown "Done" before its real completion event, and never shown as in progress before its first event.
- **[REQ]** The sub-status lines in stage 4 are exactly the fixed wording the pipeline supplies. Unknown statuses are ignored.
- A stage that fails shows "Couldn't finish" and the run continues to stage 5 if the pipeline continues (a partial result), or ends in the error stage if it does not.
- The list is an ordered list, so the order and count are exposed to assistive technology.
- Numeric progress (`fraction`) exists for OCR but jumps between sub-steps and is throttled by the pipeline, so **[PREF]** it is not shown as a percentage or bar. This is a preference; it can be revisited if Vera confirms a steady, meaningful value.

Time wording: none promised. The page may say "This can take a moment." (C). **[PREF]** If processing is still running 10 seconds after it started, add one line, once: "Still working. You can stop at any time." (C). Cancel is already visible; the line only reassures.

Decorative artwork (R4, default, Natty may override): none is used in this stage. If Natty ever wants it, it must be a new approved asset, static, and hidden from assistive technology.

## 3. Processing screen behavior

| Item | Behavior |
|---|---|
| Entry | The stage replaces the preview. Focus moves to the stage H2 "Checking your image" (C). |
| Controls | One button: "Cancel". It is the only focusable control in the stage (plus the page header, which keeps working). |
| Image | The preview thumbnail may stay for orientation; it has the same alternative text as in the Preview stage. |
| Announcements | One polite status region (present from page load). Message when each of stages 1 to 4 starts, for example "Step 3 of 5: Looking for a QR code." (C). The count is real (always five stages). "Step 5 of 5: Checking for warning signs." is sent when stage 5 starts, but because the page may not repaint or speak during it, it is best effort and nothing depends on it being heard (R2). Sub-status lines inside stage 4 are visible but are not announced separately, to avoid chatter. |
| Responsiveness | During stages 1 to 4 the page stays operable while the worker runs (Cancel receives focus and can be activated). During stage 5 it may pause briefly (see above). Heavy work stays in workers where the pipeline already does so (brief 11.4). |
| Cancel | Available and working during stages 1 to 4; not guaranteed during stage 5 (see above). Stops the run, releases the worker, returns to the Preview stage with the image still chosen, moves focus to the Preview H2, and says "Checking was stopped." in the status region. Cancel is not shown as an error. |
| Completion | Results replace the stage and focus moves to the results headline (the headline H2 is announced by the screen reader on focus). No extra live-region message, to avoid a double announcement. |
| Page leave | Leaving the page cancels the run and releases everything (object URLs, worker, memory). |
| Reduced motion | No animation at all in this stage (see 05). |
| Time | No artificial delay is added anywhere. Results render as soon as `analyze` returns. |

## 4. Error stage (the run could not produce a result)

The engine's own "Unable to assess" is a result, not an error, and is shown in the results stage. The error stage is for failures before an assessment exists.

Entry: the stage replaces processing, the H2 "We couldn't check this image" (C) receives focus (the focus move announces it; no separate alert, per WCAG 4.1.3 advice that a role of alert is only needed where context does not change). Content, in order: one sentence saying what happened, one sentence saying what to try, the buttons, a small "Error code: X" line. Buttons: "Try again" (re-runs on the same chosen image), "Choose a different image". The error code is a fixed string from our own set, safe to display, useful to Forge. The person's image stays chosen; the message says so.

| Pipeline code | Message (C, second sentence is the next step) |
|---|---|
| `DECODE_FAILED` | "We couldn't open this image. It may be damaged or in a format we don't support. Try a different image." Buttons: Choose a different image only. |
| `FILE_TOO_LARGE` | "This image is too large to check here. Try a smaller screenshot." Buttons: Choose a different image only. |
| `ASSET_LOAD_FAILED` | "The tools that read images didn't start. Try again, and if it happens again, reload the page." |
| `TIMEOUT` | "This took longer than expected, so we stopped. Try again, or try a smaller image." |
| `PROCESSING_FAILED` | "Something went wrong while checking this image. Try again, or choose a different image." |
| `CANCELLED` caused by the person | Not an error (see Cancel above). |
| `CANCELLED` not caused by the person | Treated as `PROCESSING_FAILED`. |
| any unknown code | Same as `PROCESSING_FAILED`, with the code shown. |

**[REQ]** Messages say what happened and what to do (WCAG 3.3.1 error identification, 3.3.3 error suggestion), use plain words, and never blame the person.

## 5. Upload-time rejections (before any processing)

Shown beside the drop area and in the alert region, no stage change, focus unchanged.

| Situation | Message (C) |
|---|---|
| Unsupported type | "That file isn't a type we can check. Please choose [supported types, from the validator]." |
| Empty file | "That file is empty. Please choose a different image." |
| More than one file | "Please choose one image at a time." No file is accepted. |
| Larger than the limit | "That image is larger than [limit, from the validator]. Try a smaller screenshot." |
| Image cannot be opened | "We couldn't open that image. It may be damaged. Please choose a different one." |

**[REQ]** The types and the limit shown in these messages and on the Upload stage come from the same constants the validator uses, so the page can never say one thing and enforce another. The real size limit is still open (ADR-0001, pipeline doc, section "Image limits"). Until it is set, the spec uses a slot, not a number.

## 6. Partial results

When the pipeline returns `partial`, the result still renders from the engine's state. The incomplete-check notice (02, section 6) lists what worked and what did not. The five-stage record is in layer 3 (resolution R5), in the section "What we did, in order" (02 section 9), in its final states, as text only. It shows "Couldn't finish" against the stage that failed. It is the one place the person can see where an incomplete check stopped.

## 7. Unsupported environment

**[REQ]** Do not claim browser support that has not been tested (brief 13). If the environment lacks what the tools need, ScamShield shows a calm message in place of the Upload stage: "This browser may not support the tools ScamShield needs. Try a current version of your browser." (C). It does not name browsers as supported until Forge has verified them. Other pages stay usable.
