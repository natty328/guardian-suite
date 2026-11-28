# Guardian Suite and ScamShield: use cases

Author: Quill (documentation). Date: 2026-11-21.

## How to read the status labels

Every feature below carries exactly one label.

- **Planned**: decided or proposed, not built.
- **Implemented**: built, no recorded test results.
- **Tested**: Forge recorded results, not marked verified (pass/fail/incomplete is always stated).
- **Verified**: Forge marked it verified, with an evidence file in `docs/status/`.

**Current state: no application code exists yet.** All ScamShield features in this document are **Planned**. The only recorded test results are for a throwaway OpenCV.js harness (see [section 5, Feasibility status](#5-feasibility-status)). No privacy claim in this document is verified.

## 1. Purpose

Guardian Suite is a set of privacy-first browser tools that help people notice scam warning signs. **ScamShield** is module 1: a person gives it a screenshot, and it points out warning signs in plain language.

Planned design (ADR-0001, Accepted):

- A static site on Netlify. No backend.
- Image processing in the browser: OpenCV.js runs in a Web Worker, and Tesseract.js (English only) does OCR.
- Results are "signs" (risk indicators) with explanations. Never verdicts.

**Privacy statements are design goals, not verified facts.** The goal is that images and extracted text are processed only on the user's device and never sent anywhere, and that images are never saved. Forge has not verified this. Do not repeat it publicly as a fact. User-facing privacy wording needs Natty's approval.

## 2. Shared pipeline (all four scenarios)

Status of everything in this section: **Planned** (ADR-0001).

1. The user picks or drops an image. It is held in memory only.
2. The Web Worker decodes it to a `cv.Mat` and runs preprocessing: grayscale, upscaling of small images, contrast/threshold.
3. OCR (Tesseract.js, English) reads the enhanced image. QR detection uses `QRCodeDetector.detectAndDecode`. If a QR code is found, an outline is drawn on the preview.
4. Extraction produces an `ExtractionResult` (status, OCR text and confidence, QR items, errors, warnings, timings).
5. Analysis turns that into an `AnalysisResult` (signs, parsed URLs, limitations).
6. The page shows everything with `textContent` only. Extracted links are plain text, not clickable.
7. A "Processing steps" panel shows the original, grayscale, enhanced/thresholded image (what OCR receives) and the QR outline. These previews must come from the real worker output, not imitation effects.
8. Saving is optional and explicit ("Save this result"). Nothing is saved automatically, and no image or thumbnail is saved.

The data shapes in ADR-0001 are illustrative, not a final schema.

## 3. Scenarios

All names, numbers and domains are fictional (`example.test` and similar).

### 3a. QR inspection

**Scenario.** Dana sees a poster on a lamp post: "Pay for parking: scan here." She photographs it and wants to know what the code points to before opening anything. The code contains `http://parking-pay.example.test/pay` (fictional).

**Input.** A screenshot or photo containing one QR code.

**OpenCV involvement (Planned).** Decode image to `Mat`, convert to grayscale, upscale if small, contrast/threshold if needed, run `QRCodeDetector.detectAndDecode`, return the corner points and draw the outline overlay. The "Processing steps" panel shows the real intermediate images.

**Local OCR (Planned).** Optional. OCR may read the poster's printed text ("Pay for parking") so the page can show it beside the QR result.

**Output (Planned).** `ExtractionResult.qr` holds the decoded value. `AnalysisResult.urls` holds the parsed scheme, host and path. Signs may include, each with a plain-language explanation and a plain-text evidence snippet:

- the address uses a look-alike of a well-known name;
- the address uses a URL shortener;
- the address is not HTTPS;
- the host is an IP address instead of a name;
- the host uses punycode (an encoded form that can hide look-alike characters).

The decoded text is shown with `textContent`. The link is not clickable. The result says what was noticed, not what to conclude.

**Limitations.**

- No online lookup, so ScamShield cannot tell whether the site is known to be harmful.
- A blurry or partial code may not decode.
- Only the QR content and its form are examined, not the destination page.
- Look-alike detection compares against a small built-in list, if any (Cipher to define).

**Acceptance criteria (for Forge to test).**

1. A synthetic QR image with a known payload decodes to exactly that payload.
2. Each listed sign appears for a matching synthetic URL and does not appear for a plain, ordinary synthetic URL.
3. A QR payload containing `<img src=...>` or `<script>` appears as inert text (no elements created).
4. No request leaves the site's own origin during load, processing, save, delete and reset (network-guard test).
5. Every `cv.Mat` created is deleted, including when an error is thrown (Mat cleanup check; method is still an open question in ADR-0001).
6. A blank image, an image with no QR, and a corrupt image each produce a clear "no QR found" or error state, not a crash.
7. The outline preview is built from worker output.
8. No result text contains verdict words.

### 3b. Phishing screenshot

**Scenario.** Sam receives an email, "Your account will be locked in 24 hours," from `support@mail.example.test`, with a button reading `www.mybank.example.test` that actually points somewhere else. Sam screenshots the email and drops it into ScamShield.

**Input.** A screenshot of an email or web page, mostly text.

**OpenCV involvement (Planned).** Decode to `Mat`, grayscale, upscale small or low-resolution captures, contrast/threshold to help OCR. Previews come from the real pipeline.

**Local OCR (Planned).** Tesseract.js, English. Confidence is reported. Low confidence produces a warning.

**Output (Planned).** Signs with explanations and evidence snippets, for example:

- urgency or deadline language ("locked in 24 hours");
- a request to sign in, confirm or enter credentials or payment details;
- link text that shows one domain while another address is visible elsewhere in the text.

Link text versus actual destination can only be compared when both appear in the screenshot text. A screenshot does not contain a hidden link target. Cipher defines the exact rule.

**Limitations.**

- OCR can misread characters, which can create or hide signs.
- English only.
- Urgency wording also appears in genuine messages. Signs are prompts to look closer.
- Hidden link targets are invisible in an image.

**Acceptance criteria.**

1. A synthetic screenshot containing known phrases produces the matching signs, and a neutral synthetic screenshot produces none of them.
2. OCR text and evidence snippets are rendered as plain text (planted `<script>` and `javascript:` strings stay inert).
3. Low OCR confidence and "no text found" each show their own state.
4. No requests to any other origin (network-guard test).
5. All `Mat` objects are released, including on error paths.
6. Wrong file type, oversized file, decode failure and timeout each show a clear message.
7. Extracted URLs are not clickable.
8. No verdict wording.

### 3c. Impersonation message

**Scenario.** Priya gets a text screenshot from "Mum (new number)": "My phone broke. Can you buy gift cards and send me the codes? I'll pay you back." She wonders whether it is genuine. Names and numbers are fictional.

**Input.** A screenshot of a chat or SMS conversation, possibly with sender name or number visible.

**OpenCV involvement (Planned).** Decode to `Mat`, grayscale, upscale (chat screenshots often have small text), threshold for light-on-dark text. Previews from real pipeline output.

**Local OCR (Planned).** Tesseract.js, English.

**Output (Planned).** Signs with explanations and evidence snippets, for example:

- a request for gift cards or for codes/PINs to be sent;
- pressure to pay or act quickly, or to keep it secret;
- a claim to be a bank, relative or government body combined with a payment request;
- unusual sender details visible in the image, such as "new number" or a sender name that does not match the claim.

**Limitations.**

- ScamShield cannot confirm who actually sent the message.
- Chat bubbles, emoji and colored backgrounds reduce OCR accuracy.
- Only visible text is read. Context outside the screenshot is unknown.
- English only.

**Acceptance criteria.**

1. A synthetic conversation with a gift-card request produces the matching sign with a snippet from the OCR text.
2. A neutral synthetic conversation does not produce that sign.
3. Rendering is plain text only.
4. No network requests beyond the site's own origin.
5. `Mat` cleanup on success and on error.
6. Empty OCR result shows a "no text found" state.
7. If saved, only text results are stored (no image or thumbnail) after the user clicks "Save this result", and "Reset app data" removes them (storage test).
8. No verdict wording.

### 3d. Mixed-content screenshot

**Scenario.** Lee screenshots a "delivery notice" web page: a logo, a paragraph about a missed parcel and a QR code labelled "reschedule here" pointing to `http://short.example.test/abc` (fictional).

**Input.** One image with text, a QR code and logos.

**OpenCV involvement (Planned).** Same operations as 3a and 3b on the one image: `Mat` decode, grayscale, upscale, threshold, QR detection with outline overlay. Logos are not interpreted (no logo recognition is planned).

**Local OCR (Planned).** Tesseract.js reads the text regions. The QR pipeline and the OCR pipeline both run.

**Output (Planned).** One `ExtractionResult` and one `AnalysisResult`. Signs from both sources are combined, each tagged with its source (`ocr` or `qr`). Examples: urgency wording from OCR, plus URL shortener from the QR. If one part fails, the result is **partial**: the working part is shown, and the failed part is explained (for example, "text read, but no QR code found").

**Limitations.**

- Text inside logos may be misread.
- A QR code surrounded by dense text or artwork may not be detected.
- Combined signs are a list. ScamShield does not add them into a score or a verdict.

**Acceptance criteria.**

1. A synthetic image with both text and QR produces signs from both sources, labelled by source.
2. With the QR removed, the result is `partial` or `complete` with `qr.status = none`, and the text signs still appear.
3. With unreadable text but a valid QR, the QR signs still appear and the OCR problem is reported.
4. Both failing gives a `failed` state with a clear message.
5. Plain-text rendering for both sources.
6. No external network requests.
7. All `Mat` objects released on every path, including partial failure.
8. No verdict wording.

## 4. What ScamShield does not do

All of this is the **Planned** design (ADR-0001, "Out of scope"):

- No verdicts. Results never say a message, link or image is trustworthy or harmful. They describe signs.
- No online reputation lookups.
- No automatic saving. Saving is optional and explicit.
- No images or thumbnails are saved.
- No analytics and no app network behavior beyond loading the site's own files.
- Extracted links are never clickable.
- No languages other than English, and no camera capture, in the first version.

## 5. Feasibility status

Source: [`docs/status/2026-11-21-opencv-feasibility-evidence.md`](status/2026-11-21-opencv-feasibility-evidence.md), recorded by Forge. It tests a throwaway harness on one machine (Chrome 157 headless, macOS), not ScamShield. It supports no privacy claim.

| Question | Label and result |
|---|---|
| OpenCV.js 5.1.0 loads in a Web Worker and decodes synthetic QR images (no CSP) | **Tested, incomplete overall.** The latest main-phase run ended **REVIEW** (12 pass, 1 review). The earlier run ended **FAIL** (a memory test failed and was later changed). Verdicts are kept as emitted. |
| No network requests during that run | **Tested, REVIEW verdict.** Chrome made blocked or failed background attempts to external names and one IPv6 address. They were not attributed to the page. This is not a pass. |
| Initialization under the strict candidate CSP (`script-src 'self' 'wasm-unsafe-eval'`) | **Tested, FAILED.** Init threw an `EvalError` because `'unsafe-eval'` is not allowed. |
| Strategy for running OpenCV.js under a strict CSP | **Planned, pending.** [ADR-0002](adr/0002-opencv-js-csp-strategy.md) is **Proposed**, not adopted. |

Other limits recorded in the evidence: the harness was revised between runs, one memory check was changed after a failure, one CSP-run failure was a harness allowlist issue, and no app, deployed Netlify site, other browser or accessibility check has been tested.

Nothing in this document is **Verified**.

## 6. Open items for owners (reported through Orion)

- OpenCV.js artifact choice and CSP strategy: pending Natty (ADR-0002 is Proposed).
- Indicator level scale and the exact sign rules: Cipher.
- Save-notice wording and any user-facing privacy wording: Natty's approval.
- In-app text must match this document's sign wording: to be coordinated with Sage.
