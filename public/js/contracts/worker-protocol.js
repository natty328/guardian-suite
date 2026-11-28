// Message protocol between the page and the OpenCV worker (owner: Vera).
// The worker is a CLASSIC worker (workers/opencv/opencv-worker.js, stable same-origin path so it
// can receive its own CSP header, ADR-0002). It loads OpenCV with importScripts from ONE fixed
// same-origin path. The page cannot choose that path. All messages are plain objects with a
// `type`. Full explanation: docs/architecture/extraction-pipeline.md.
//
// Page -> worker
//   { type: 'init', timeoutMs? }
//       Load OpenCV and report readiness. timeoutMs (1000..300000) overrides the default 30000
//       (provisional). Optional and additive.
//   { type: 'process', id, width, height, rgba, plan? }
//       id: caller-chosen string echoed in replies. rgba: ArrayBuffer of width*height*4 RGBA
//       bytes, TRANSFERRED (the page loses access). plan: PreprocessPlan chosen by the page's
//       planPreprocessing(); the worker executes it. If absent the worker runs grayscale only.
//       (The worker has no planner of its own; classic workers cannot import the page's ES module.)
//       The worker starts init itself if it has not run yet.
//   { type: 'cancel', id }
//       Cooperative: honored at the next checkpoint between steps. The worker cleans up and
//       answers { type:'error', code:'CANCELLED' }. A long single OpenCV call cannot be
//       interrupted; the page then terminates the worker after a grace period.
//
// Worker -> page
//   { type: 'ready', capabilities? }
//       capabilities (additive): { qr: boolean, clahe: boolean }, what the loaded build offers.
//   { type: 'progress', id?, stage, message, fraction? }
//       id is absent during init. stage: 'init'|'preprocess'|'qr'|'previews' (open list).
//       message: fixed wording from the worker, never image/OCR/QR content. fraction: rough 0..1.
//   { type: 'result', id, preprocess, previews, qr, warnings?, timings }
//       preprocess: { plan, applied } where plan is the plan AS RUN (each step's `run` and
//       `reason` updated if a step was skipped at runtime). previews: PreviewImage-like objects
//       whose `rgba` is an ArrayBuffer (TRANSFERRED; the page wraps it in Uint8ClampedArray),
//       in the order original, grayscale, ocrInput, qrOverlay (the last only if a QR was found).
//       qr: { status, items:[{value}] }. warnings (additive): [{code, message}].
//       ocrImage (additive, OPTIONAL): { width, height, rgba: ArrayBuffer } the same ocrInput image
//       at FULL processed resolution (not shrunk like the preview), RGBA, TRANSFERRED. The page
//       validates it, hands it to Tesseract.js and drops it; it is never put in ExtractionResult.
//       Absent if it could not be built. Pages that ignore it keep working.
//       OCR is NOT done in this worker; Tesseract runs page-side (js/extraction/ocr.js).
//   { type: 'error', id?, code, message }
//       id absent for init errors. See "Error codes" below.
//
// Error codes the worker sends (page maps them into ExtractionResult.errors):
//   ASSET_LOAD_FAILED  importScripts failed (missing/blocked/wrong type), OpenCV did not define cv,
//                      or OpenCV failed to start (for example EvalError under a strict CSP).
//   TIMEOUT            OpenCV did not become ready within the init timeout.
//   CANCELLED          cancel honored (NEW).
//   PROCESSING_FAILED  invalid request or an exception in the pipeline, incl. an OpenCV
//                      exception (NEW).
// Warning codes in result.warnings: NO_QR, QR_UNSUPPORTED (no cv.QRCodeDetector in this build),
//   QR_FAILED (detector threw), STEP_UNAVAILABLE (for example no CLAHE). All NEW except NO_QR.
// Page-only codes: DECODE_FAILED, TIMEOUT (processing watchdog and OCR watchdog), CANCELLED
//   (abort/dispose), IMAGE_DOWNSCALED, LOW_CONFIDENCE, NO_TEXT and OCR_TEXT_TRUNCATED (warnings).
//
// Mat conventions (ADR-0001, MUST): every cv.Mat (and MatVector, detector, CLAHE object) is
// released with .delete() inside try/finally, including error paths. The worker uses a small
// tracker (makeTracker) for this. Copy pixels out (for previews) BEFORE deleting the Mat. Never
// post a Mat or a view into the WASM heap to the page.
// Data from OCR/QR/pixels must never be used to build code strings (see ADR-0002).

/**
 * @typedef {{type:'init', timeoutMs?:number}
 *  | {type:'process', id:string, width:number, height:number, rgba:ArrayBuffer, plan?:import('./extraction.js').PreprocessPlan}
 *  | {type:'cancel', id:string}} WorkerRequest
 */

/**
 * @typedef {{type:'ready', capabilities?:{qr:boolean, clahe:boolean}}
 *  | {type:'progress', id?:string, stage:string, message:string, fraction?:number}
 *  | {type:'result', id:string, preprocess:{plan:import('./extraction.js').PreprocessPlan, applied:import('./extraction.js').AppliedStep[]}, previews:{kind:string, width:number, height:number, rgba:ArrayBuffer, altText:string}[], ocrImage?:{width:number, height:number, rgba:ArrayBuffer}, qr:{status:'found'|'none'|'failed', items:{value:string}[]}, warnings?:{code:string, message:string}[], timings:{preprocessMs:number, qrMs:number}}
 *  | {type:'error', id?:string, code:string, message:string}} WorkerResponse
 */

export {};
