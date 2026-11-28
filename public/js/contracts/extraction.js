// Contracts for extraction (owner: Vera). Types only; no runtime code.
// Shapes are from ADR-0001 ("proposed, subject to owner review") and may change by agreement
// with the owners. Changes to this file must be announced to Sage, Nexus and Cipher.

/**
 * SELECTIVE PREPROCESSING
 * Preprocessing is NOT a fixed chain. For each image, the extraction code builds a
 * PreprocessPlan: a list of steps chosen for that image, each with a human-readable
 * reason (for example "image is only 400 px wide, so upscale before OCR" or
 * "contrast already high, threshold skipped"). The plan, and what actually ran, are
 * recorded in ExtractionResult.preprocess so the "Processing steps" panel can show which
 * steps ran and why. Skipped candidates are recorded too, with a reason.
 */

/**
 * @typedef {'grayscale'|'upscale'|'denoise'|'contrast'|'threshold'|'deskew'} PreprocessStepId
 * Open list: Vera may add ids. UI must display unknown ids as plain text.
 */

/**
 * One planned step.
 * @typedef {Object} PreprocessStep
 * @property {PreprocessStepId} id
 * @property {Object<string, number|string|boolean>} [params]  e.g. { factor: 2 }
 * @property {string} reason  Plain-language reason this step was chosen (or skipped).
 * @property {boolean} run    true = planned to run; false = considered but skipped.
 */

/**
 * @typedef {Object} PreprocessPlan
 * @property {PreprocessStep[]} steps  In execution order. May be empty.
 * @property {'auto'|'manual'} chosenBy
 * @property {{width:number, height:number, contrastRange?:number, backgroundSpread?:number}} [imageInfo]
 *   Facts the plan was based on. contrastRange and backgroundSpread (both 0..255, optional,
 *   added later) are the measured values behind the contrast and threshold decisions.
 */

/**
 * Record of a step that actually ran.
 * @typedef {Object} AppliedStep
 * @property {PreprocessStepId} id
 * @property {string} reason
 * @property {Object<string, number|string|boolean>} [params]
 * @property {number} durationMs
 */

/**
 * Pixel data returned by the worker for the "Processing steps" panel. Must come from the
 * real OpenCV pipeline output (ADR-0001), never a CSS or imitation effect.
 * @typedef {Object} PreviewImage
 * @property {'original'|'grayscale'|'ocrInput'|'qrOverlay'} kind
 * @property {number} width
 * @property {number} height
 * @property {Uint8ClampedArray} rgba  RGBA pixels, width*height*4 (suitable for ImageData).
 * @property {string} altText  Text alternative for the canvas.
 */

/**
 * @typedef {Object} ExtractionError
 * @property {string} code     Known: NOT_IMPLEMENTED, BAD_FILE_TYPE, FILE_TOO_LARGE, DECODE_FAILED,
 *                             ASSET_LOAD_FAILED, NO_TEXT, LOW_CONFIDENCE, NO_QR, TIMEOUT.
 *                             Added with the image pipeline (UI shows unknown codes generically,
 *                             Sage may add wording): CANCELLED, PROCESSING_FAILED (errors);
 *                             QR_UNSUPPORTED, QR_FAILED, IMAGE_DOWNSCALED, STEP_UNAVAILABLE
 *                             (warnings). Meanings: docs/architecture/extraction-pipeline.md.
 *                             NO_TEXT, LOW_CONFIDENCE and OCR_TEXT_TRUNCATED (new) are WARNINGS on
 *                             a 'partial' result, not errors: the caller still gets what was read.
 *                             OCR_TEXT_TRUNCATED: the text was cut at the length cap (provisional).
 * @property {string} message  Plain text. Rendered with textContent only.
 */

/**
 * @typedef {Object} ExtractionResult
 * @property {'complete'|'partial'|'failed'} status
 * @property {{text:string, confidence:number, language:string}|null} ocr   confidence 0..1
 * @property {{status:'found'|'none'|'failed', items:{value:string}[]}} qr
 * @property {{plan: PreprocessPlan|null, applied: AppliedStep[]}} preprocess
 * @property {PreviewImage[]} previews
 * @property {ExtractionError[]} errors
 * @property {ExtractionError[]} warnings
 * @property {{preprocessMs:number, ocrMs:number, qrMs:number}} timings
 */

/**
 * Progress report passed to ExtractOptions.onProgress. Plain data; all text is fixed wording
 * from the extractor (never OCR/QR/file content), but render it with textContent anyway.
 * @typedef {Object} ExtractProgress
 * @property {string} stage     'decode'|'plan'|'init'|'preprocess'|'qr'|'previews'|'ocr' (open list)
 * @property {string} message   Short plain-language description.
 * @property {number} [fraction]  Rough 0..1 progress, not a promise of timing.
 */

/**
 * @typedef {Object} ExtractOptions
 * @property {PreprocessPlan} [plan]   Optional override. If absent, the extractor chooses per image.
 * @property {AbortSignal} [signal]    Abort -> result with status 'failed' and error CANCELLED.
 * @property {number} [timeoutMs]      Limit for the processing stage (default 60000, provisional).
 * @property {(info: ExtractProgress) => void} [onProgress]  Optional, backward compatible.
 *   Called from the page thread as work advances. Exceptions it throws are swallowed.
 */

export {};
