// Extraction API (owner: Vera).
//
// STATUS: an earlier version of this code was smoke-tested ONCE locally against the vendored
// OpenCV file, with NO CSP (docs/status/2026-11-22-opencv-local-smoke-test.md). The round 3
// security-review changes (findings 3-8) ran once in Forge's Tier 1
// (docs/status/2026-11-22-tier1-verification-evidence.md). The later text() change (non-strings
// become '', plus fallback messages in issue() and the worker error path) is UNTESTED.
// Nothing here is "verified" beyond what that recorded evidence shows.
//
// What it does: decode the image on the page, measure it, choose preprocessing steps for THIS
// image, then hand the pixels to the classic OpenCV worker, which runs the steps, looks for a
// QR code and returns previews plus the full-size OCR-input image. Then ocr.js reads the text
// with the vendored Tesseract.js (implemented, UNTESTED: it has never been run). `ocr` is filled
// only from a real recognition. 'complete' means every extraction stage really finished; it does
// NOT mean analysis exists (analysis is still a stub). Everything runs on this device; this file
// makes no network requests of its own. Details: docs/architecture/extraction-pipeline.md.

/** @typedef {import('../contracts/extraction.js').ExtractionResult} ExtractionResult */
/** @typedef {import('../contracts/extraction.js').ExtractOptions} ExtractOptions */
/** @typedef {import('../contracts/extraction.js').PreprocessPlan} PreprocessPlan */

import { recognizeText, OcrFailure, OCR_CONSTANTS } from './ocr.js';

// ---------------------------------------------------------------------------------------
// Tunable constants. ALL PROVISIONAL: chosen by reasoning, not tuned on real screenshots.
// ---------------------------------------------------------------------------------------
export const PIPELINE_CONSTANTS = Object.freeze({
  // Upscale only when the image is narrow. Factor 3 below the second limit, otherwise 2.
  UPSCALE_BELOW_WIDTH: 800,
  UPSCALE_STRONG_BELOW_WIDTH: 400,
  UPSCALE_FACTOR: 2,
  UPSCALE_STRONG_FACTOR: 3,
  // Contrast is "low" when the 0.5th..99.5th percentile luminance range is below this (0..255).
  // Percentiles (not standard deviation) so a mostly-white page with sparse text is not
  // mistaken for low contrast.
  LOW_CONTRAST_RANGE: 80,
  CLAHE_CLIP_LIMIT: 2.0,
  CLAHE_TILE: 8,
  // Threshold only when contrast is low AND lighting is uneven: spread (max - min) of the mean
  // luminance of a 4x4 grid of regions, 0..255.
  UNEVEN_BACKGROUND_SPREAD: 40,
  THRESHOLD_BLOCK_FRACTION: 0.03, // adaptive-threshold block size as a fraction of the short side
  THRESHOLD_BLOCK_MIN: 15,
  THRESHOLD_BLOCK_MAX: 101,
  THRESHOLD_C: 10,
  // Measuring samples about this many pixels, not every pixel.
  MEASURE_MAX_SAMPLES: 1_000_000,
  // Decoding: images with a longer side than this are shrunk before processing (warning added).
  MAX_LONG_SIDE: 3000,
  // Resource limits. PROVISIONAL (reasoned, not tuned on real files).
  // Source image pixel cap, read from the file HEADER before any decode. Over this: FILE_TOO_LARGE.
  MAX_SOURCE_PIXELS: 50e6,
  // How many bytes from the start of the file are read to find the dimensions (JPEG can have
  // large metadata segments before the frame header).
  HEADER_READ_BYTES: 512 * 1024,
  // Pixels the page may hand to the worker (3000 x 3000 = 9e6 fits). The worker's
  // MAX_INPUT_PIXELS must match this.
  MAX_PROCESS_PIXELS: 12e6,
  // Worker reply limits (the worker is not trusted: it also hosts third-party opencv.js).
  MAX_PLAN_STEPS: 12,
  MAX_PARAMS: 20,
  MAX_QR_ITEMS: 1,
  MAX_QR_VALUE_LENGTH: 4096,
  MAX_PREVIEWS: 4,
  MAX_PREVIEW_SIDE: 1280,
  MAX_PREVIEW_TOTAL_PIXELS: 4 * 1280 * 1280,
  MAX_WARNINGS: 20,
  MAX_PROGRESS_MESSAGES: 50, // per awaited reply; later ones are ignored
  // Timeouts (ms).
  INIT_TIMEOUT_MS: 30_000,    // worker-side wait for OpenCV to become ready
  INIT_WATCHDOG_MARGIN_MS: 5_000, // page-side watchdog = init timeout + this
  PROCESS_TIMEOUT_MS: 60_000, // default for options.timeoutMs
  CANCEL_GRACE_MS: 1_500,     // how long a cancelled worker may take to answer before terminate
});
const C = PIPELINE_CONSTANTS;

// ---------------------------------------------------------------------------------------
// Planning (pure function: no DOM, no OpenCV)
// ---------------------------------------------------------------------------------------

/**
 * Choose preprocessing steps for this specific image (not a fixed chain). Every step is
 * recorded with a plain-language reason, whether it will run or was considered and skipped.
 * Measurements are optional; without them the contrast and threshold steps are skipped with
 * a reason saying they were not measured.
 * @param {{width:number, height:number, contrastRange?:number, backgroundSpread?:number}} imageInfo
 *   contrastRange: 0..255 percentile luminance range. backgroundSpread: 0..255 grid spread.
 * @returns {PreprocessPlan}
 */
export function planPreprocessing(imageInfo) {
  const { width, height } = imageInfo;
  const range = finiteOrNull(imageInfo.contrastRange);
  const spread = finiteOrNull(imageInfo.backgroundSpread);
  /** @type {import('../contracts/extraction.js').PreprocessStep[]} */
  const steps = [];

  steps.push({
    id: 'grayscale', run: true,
    reason: 'Always done: text reading and QR detection work on brightness, not color.',
  });

  if (width < C.UPSCALE_BELOW_WIDTH) {
    const factor = width < C.UPSCALE_STRONG_BELOW_WIDTH ? C.UPSCALE_STRONG_FACTOR : C.UPSCALE_FACTOR;
    steps.push({
      id: 'upscale', run: true, params: { factor },
      reason: `The image is only ${width} pixels wide (limit for enlarging: ${C.UPSCALE_BELOW_WIDTH}), so it is enlarged ${factor}x before text reading.`,
    });
  } else {
    steps.push({
      id: 'upscale', run: false,
      reason: `The image is ${width} pixels wide, which is not small (limit for enlarging: ${C.UPSCALE_BELOW_WIDTH}), so it is not enlarged.`,
    });
  }

  const lowContrast = range !== null && range < C.LOW_CONTRAST_RANGE;
  if (range === null) {
    steps.push({ id: 'contrast', run: false, reason: 'Contrast was not measured, so no contrast step was chosen.' });
  } else if (lowContrast) {
    steps.push({
      id: 'contrast', run: true,
      params: { method: 'clahe', clipLimit: C.CLAHE_CLIP_LIMIT, tile: C.CLAHE_TILE, measuredRange: range },
      reason: `Measured brightness range is ${range} of 255, below ${C.LOW_CONTRAST_RANGE}, so local contrast is increased.`,
    });
  } else {
    steps.push({
      id: 'contrast', run: false,
      reason: `Measured brightness range is ${range} of 255, which is not low (limit ${C.LOW_CONTRAST_RANGE}), so contrast is left alone.`,
    });
  }

  if (lowContrast && spread !== null && spread > C.UNEVEN_BACKGROUND_SPREAD) {
    const shortSide = Math.min(width, height);
    let block = Math.round(shortSide * C.THRESHOLD_BLOCK_FRACTION);
    block = Math.max(C.THRESHOLD_BLOCK_MIN, Math.min(C.THRESHOLD_BLOCK_MAX, block));
    if (block % 2 === 0) block += 1;
    steps.push({
      id: 'threshold', run: true,
      params: { method: 'adaptiveGaussian', blockSize: block, c: C.THRESHOLD_C, measuredSpread: spread },
      reason: `Contrast is low and lighting is uneven (region brightness differs by ${spread}, limit ${C.UNEVEN_BACKGROUND_SPREAD}), so a local black-and-white threshold is used.`,
    });
  } else {
    let why;
    if (range === null || spread === null) why = 'Contrast and lighting were not both measured, so thresholding was not chosen.';
    else if (!lowContrast) why = 'Contrast is not low, so thresholding is not needed.';
    else why = `Lighting is fairly even (region brightness differs by ${spread}, limit ${C.UNEVEN_BACKGROUND_SPREAD}), so thresholding would not help.`;
    steps.push({ id: 'threshold', run: false, reason: why });
  }

  /** @type {PreprocessPlan} */
  const plan = { steps, chosenBy: 'auto', imageInfo: { width, height } };
  if (range !== null) plan.imageInfo.contrastRange = range;
  if (spread !== null) plan.imageInfo.backgroundSpread = spread;
  return plan;
}

function finiteOrNull(v) { return typeof v === 'number' && Number.isFinite(v) ? Math.round(v) : null; }

/**
 * Measure luminance facts from RGBA pixels by sampling. Pure; used by the planner.
 * @param {Uint8ClampedArray} data @param {number} width @param {number} height
 */
export function measureImage(data, width, height) {
  const stride = Math.max(1, Math.floor(Math.sqrt((width * height) / C.MEASURE_MAX_SAMPLES)));
  const hist = new Uint32Array(256);
  const cellSum = new Float64Array(16);
  const cellN = new Uint32Array(16);
  let n = 0;
  for (let y = 0; y < height; y += stride) {
    const gy = Math.min(3, Math.floor((y * 4) / height));
    for (let x = 0; x < width; x += stride) {
      const i = (y * width + x) * 4;
      const l = Math.round(0.299 * data[i] + 0.587 * data[i + 1] + 0.114 * data[i + 2]);
      hist[l] += 1;
      n += 1;
      const cell = gy * 4 + Math.min(3, Math.floor((x * 4) / width));
      cellSum[cell] += l;
      cellN[cell] += 1;
    }
  }
  if (n === 0) return { contrastRange: null, backgroundSpread: null };
  const pct = (p) => {
    const target = n * p;
    let acc = 0;
    for (let v = 0; v < 256; v++) { acc += hist[v]; if (acc >= target) return v; }
    return 255;
  };
  let lo = 255; let hi = 0;
  for (let c = 0; c < 16; c++) {
    if (cellN[c] === 0) continue;
    const m = cellSum[c] / cellN[c];
    if (m < lo) lo = m;
    if (m > hi) hi = m;
  }
  return { contrastRange: pct(0.995) - pct(0.005), backgroundSpread: Math.round(hi - lo) };
}

// ---------------------------------------------------------------------------------------
// Failures and result builders
// ---------------------------------------------------------------------------------------
class ExtractionFailure extends Error {
  constructor(code, message) { super(message); this.code = code; }
}

function emptyTimings() { return { preprocessMs: 0, ocrMs: 0, qrMs: 0 }; }

function failedResult(code, message, warnings = []) {
  return {
    status: 'failed',
    ocr: null,
    qr: { status: 'failed', items: [] },
    preprocess: { plan: null, applied: [] },
    previews: [],
    errors: [{ code, message }],
    warnings,
    timings: emptyTimings(),
  };
}

// Only real strings pass. Objects, arrays, numbers etc. become '' (never '[object Object]').
const text = (v, n = 300) => (typeof v === 'string' ? v.slice(0, n) : '');
// Codes from the worker are untrusted. A code is passed on only if it looks like a code
// (upper-case letters, digits, underscore); anything else is replaced, never forwarded as a code.
const CODE_PATTERN = /^[A-Z][A-Z0-9_]{0,59}$/;
const safeCode = (v, fallback) => (typeof v === 'string' && CODE_PATTERN.test(v) ? v : fallback);
const issue = (i) => ({ code: safeCode(i && i.code, 'UNKNOWN'), message: text(i && i.message) || 'No details were given.' });

// Known preprocessing step ids. A null-prototype object plus Object.hasOwn, so ids such as
// 'constructor' or '__proto__' never resolve to inherited properties.
const KNOWN_STEP_IDS = Object.freeze(Object.assign(Object.create(null), { grayscale: true, upscale: true, contrast: true, threshold: true }));
const isKnownStep = (id) => typeof id === 'string' && Object.hasOwn(KNOWN_STEP_IDS, id);

// ---------------------------------------------------------------------------------------
// Worker session. One worker at a time.
//
// TERMINATE-OR-REUSE (deliberate): the worker is TERMINATED as soon as a result has been received
// (it must not sit idle holding the last image's pixels in its Wasm heap), and also on:
// disposeExtraction(), timeout, cancel grace expiry, init failure, OpenCV/processing error,
// worker crash or a failed postMessage. It is REUSED only after a cooperative cancel.
// Reason: terminating is the only way to stop a long synchronous OpenCV call and the only way to
// give back the Wasm heap (a Wasm heap never shrinks and freed pixels are not wiped).
// RETENTION WINDOW: the pixels exist in the worker from the 'process' post until the result
// reply is received (then the worker is terminated), and in the page until the decoded buffer is
// transferred. After a cooperative cancel the reused idle worker still holds its Wasm heap
// (Mats are deleted, bytes are not wiped) until the next run, disposeExtraction() or tab close.
// COST: every scan re-initializes OpenCV (about 240-310 ms measured once on one machine in the
// smoke test, with the file cached by the browser; not a benchmark).
// ---------------------------------------------------------------------------------------
/** @type {null | {worker: Worker, ready: boolean, busy: boolean, terminated: boolean, handler: null|((m:any)=>void), fatal: null|((f:ExtractionFailure)=>void)}} */
let session = null;
let runCounter = 0;
let activeRunId = null; // the one extraction allowed to proceed; a newer call or dispose replaces it
let activeController = null; // aborts the decode stage of the active run (dispose, supersede, caller abort)

function createSession() {
  // Classic worker, same-origin, stable path in its own directory (so it can get its own CSP
  // header with no overlapping rule, ADR-0002). No blob/inline.
  const worker = new Worker(new URL('/workers/opencv/opencv-worker.js', import.meta.url));
  const s = { worker, ready: false, busy: false, terminated: false, handler: null, fatal: null };
  worker.onmessage = (e) => {
    if (!s.handler) return;
    try { s.handler(e.data); } catch { /* a malformed message must not escape into the page */ }
  };
  // A crashed or broken worker is never kept: settle any pending wait, then terminate and
  // evict it, so an idle dead worker cannot be reused by the next scan.
  worker.onerror = (e) => {
    if (e && e.preventDefault) e.preventDefault();
    if (s.fatal) s.fatal(new ExtractionFailure(s.ready ? 'PROCESSING_FAILED' : 'ASSET_LOAD_FAILED',
      s.ready ? 'The image worker stopped unexpectedly.' : 'The image worker could not be started.'));
    terminateSession(s);
  };
  worker.onmessageerror = () => {
    if (s.fatal) s.fatal(new ExtractionFailure('PROCESSING_FAILED', 'The image worker sent a message that could not be read.'));
    terminateSession(s);
  };
  return s;
}

/** Idempotent: terminate() is called once per session no matter how many paths get here. */
function terminateSession(s) {
  if (!s) return;
  if (s.fatal) { const f = s.fatal; s.fatal = null; f(new ExtractionFailure('CANCELLED', 'Processing was cancelled.')); }
  s.handler = null;
  if (!s.terminated) {
    s.terminated = true;
    try { s.worker.terminate(); } catch { /* already gone */ }
  }
  if (session === s) session = null;
}

/**
 * Wait for one worker reply. Rejects with ExtractionFailure on error, timeout or cancel.
 * Cancel: sends cancelMessage (if any) and gives the worker CANCEL_GRACE_MS to answer
 * 'CANCELLED' after cleaning up; otherwise terminates it.
 */
function awaitReply(s, { accept, onProgress, timeoutMs, signal, cancelMessage, matchId }) {
  return new Promise((resolve, reject) => {
    let done = false;
    let timer = null;
    let graceTimer = null;
    const finish = (fn, v) => {
      if (done) return;
      done = true;
      clearTimeout(timer); clearTimeout(graceTimer);
      s.handler = null; s.fatal = null;
      if (signal) signal.removeEventListener('abort', onAbort);
      fn(v);
    };
    // Settle first (this clears s.fatal), then terminate, so the caller sees the right code.
    const kill = (failure) => { finish(reject, failure); terminateSession(s); };
    const onAbort = () => {
      if (done || graceTimer) return;
      if (!cancelMessage) { kill(new ExtractionFailure('CANCELLED', 'Processing was cancelled.')); return; }
      try { s.worker.postMessage(cancelMessage); } catch { /* handled by grace timer */ }
      graceTimer = setTimeout(() => kill(new ExtractionFailure('CANCELLED', 'Processing was cancelled.')), C.CANCEL_GRACE_MS);
    };
    s.fatal = (f) => finish(reject, f);
    let progressCount = 0;
    s.handler = (m) => {
      // Validate the shape of EVERY message before using it.
      if (!m || typeof m !== 'object' || Array.isArray(m) || typeof m.type !== 'string') return;
      // Id gate: while waiting for a 'process' reply every message (progress, result, error) must
      // carry exactly that run's id. While waiting for init (no matchId) none may carry an id.
      // So a stale or id-less message can never be taken as this run's answer.
      if (matchId === undefined ? m.id !== undefined : m.id !== matchId) return;
      if (m.type === 'progress') {
        if (!onProgress || progressCount >= C.MAX_PROGRESS_MESSAGES) return; // capped, not throttled by time
        progressCount += 1;
        const fraction = typeof m.fraction === 'number' && Number.isFinite(m.fraction) ? Math.min(1, Math.max(0, m.fraction)) : undefined;
        safeProgress(onProgress, { stage: text(m.stage, 30), message: text(m.message, 120), fraction });
      } else if (m.type === 'error') {
        finish(reject, new ExtractionFailure(safeCode(m.code, 'PROCESSING_FAILED'), text(m.message) || 'Processing failed.'));
      } else if (accept(m)) {
        finish(resolve, m);
      }
    };
    timer = setTimeout(() => kill(new ExtractionFailure('TIMEOUT', 'Processing took too long and was stopped.')), timeoutMs);
    if (signal) {
      if (signal.aborted) onAbort();
      else signal.addEventListener('abort', onAbort, { once: true });
    }
  });
}

function safeProgress(cb, info) {
  try { cb(info); } catch { /* a faulty UI callback must not break extraction */ }
}

// ---------------------------------------------------------------------------------------
// Decoding (page side)
// ---------------------------------------------------------------------------------------

/**
 * Read width and height from the first bytes of a PNG, JPEG or WebP file, with plain JS and no
 * decoding. Returns null when the format is not recognized or the header is incomplete or
 * implausible. Pure function. UNTESTED (never run).
 * @param {Uint8Array} b
 * @returns {{width:number, height:number, format:'png'|'jpeg'|'webp'} | null}
 */
export function parseImageSize(b) {
  const n = b.length;
  const be16 = (i) => (b[i] << 8) | b[i + 1];
  const be32 = (i) => ((b[i] << 24) | (b[i + 1] << 16) | (b[i + 2] << 8) | b[i + 3]) >>> 0;
  const le16 = (i) => b[i] | (b[i + 1] << 8);
  const le24 = (i) => b[i] | (b[i + 1] << 8) | (b[i + 2] << 16);
  const ok = (width, height, format) => (width > 0 && height > 0 ? { width, height, format } : null);

  // PNG: 8-byte signature, then the IHDR chunk (length, 'IHDR', width, height as big-endian 32-bit).
  if (n >= 24 && b[0] === 0x89 && b[1] === 0x50 && b[2] === 0x4e && b[3] === 0x47 &&
      b[4] === 0x0d && b[5] === 0x0a && b[6] === 0x1a && b[7] === 0x0a &&
      b[12] === 0x49 && b[13] === 0x48 && b[14] === 0x44 && b[15] === 0x52) {
    return ok(be32(16), be32(20), 'png');
  }

  // JPEG: walk the marker segments until a Start-Of-Frame (SOF) marker.
  if (n >= 4 && b[0] === 0xff && b[1] === 0xd8) {
    let i = 2;
    while (i + 4 <= n) {
      if (b[i] !== 0xff) { i += 1; continue; }
      const marker = b[i + 1];
      if (marker === 0xff) { i += 1; continue; }                      // fill byte
      if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) { i += 2; continue; } // no length
      if (marker === 0xd9 || marker === 0xda) return null;            // end / scan before any frame header
      const len = be16(i + 2);
      if (len < 2) return null;
      const isSof = marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc;
      if (isSof) {
        if (i + 9 > n) return null;
        return ok(be16(i + 7), be16(i + 5), 'jpeg');                  // SOF: precision(1), height(2), width(2)
      }
      i += 2 + len;
    }
    return null;
  }

  // WebP: 'RIFF' size 'WEBP', then the first chunk: 'VP8 ' (lossy), 'VP8L' (lossless) or 'VP8X' (extended).
  if (n >= 30 && b[0] === 0x52 && b[1] === 0x49 && b[2] === 0x46 && b[3] === 0x46 &&
      b[8] === 0x57 && b[9] === 0x45 && b[10] === 0x42 && b[11] === 0x50) {
    const tag = String.fromCharCode(b[12], b[13], b[14], b[15]);
    if (tag === 'VP8 ') {
      if (b[23] !== 0x9d || b[24] !== 0x01 || b[25] !== 0x2a) return null;
      return ok(le16(26) & 0x3fff, le16(28) & 0x3fff, 'webp');
    }
    if (tag === 'VP8L') {
      if (b[20] !== 0x2f) return null;
      const bits = (b[21] | (b[22] << 8) | (b[23] << 16) | (b[24] << 24)) >>> 0;
      return ok((bits & 0x3fff) + 1, ((bits >>> 14) & 0x3fff) + 1, 'webp');
    }
    if (tag === 'VP8X') return ok(le24(24) + 1, le24(27) + 1, 'webp'); // canvas size, each minus one
  }
  return null;
}

/**
 * Race a promise against an abort signal. If the abort wins, a value that arrives later is
 * handed to onLate (used to close a late ImageBitmap so it does not stay in memory).
 */
function abortable(promise, signal, onLate) {
  return new Promise((resolve, reject) => {
    let abortedFirst = false;
    const onAbort = () => { abortedFirst = true; reject(new ExtractionFailure('CANCELLED', 'Processing was cancelled.')); };
    if (signal) {
      if (signal.aborted) onAbort(); else signal.addEventListener('abort', onAbort, { once: true });
    }
    promise.then((v) => {
      if (signal) signal.removeEventListener('abort', onAbort);
      if (abortedFirst) { try { onLate(v); } catch { /* ignore */ } } else resolve(v);
    }, (e) => {
      if (signal) signal.removeEventListener('abort', onAbort);
      if (!abortedFirst) reject(e);
    });
  });
}

async function decodeImage(file, signal) {
  if (typeof createImageBitmap !== 'function') {
    throw new ExtractionFailure('DECODE_FAILED', 'This browser cannot decode images here.');
  }
  const cancelledCheck = () => { if (signal && signal.aborted) throw new ExtractionFailure('CANCELLED', 'Processing was cancelled.'); };

  // 1. Read the size from the header bytes BEFORE any decode (best-effort early rejection only; see the note at step 2).
  let size = null;
  try {
    const head = new Uint8Array(await abortable(file.slice(0, C.HEADER_READ_BYTES).arrayBuffer(), signal, () => {}));
    size = parseImageSize(head);
  } catch (err) {
    if (err instanceof ExtractionFailure) throw err;
    throw new ExtractionFailure('DECODE_FAILED', 'The file could not be decoded as an image.');
  }
  cancelledCheck();
  if (!size) throw new ExtractionFailure('DECODE_FAILED', 'The image size could not be read from the file header.');
  if (size.width * size.height > C.MAX_SOURCE_PIXELS) {
    throw new ExtractionFailure('FILE_TOO_LARGE', `The image has too many pixels (${size.width} by ${size.height}).`);
  }

  // 2. Decode. If the image is larger than MAX_LONG_SIDE, ask the browser to decode it at the
  // reduced size. The browser may ignore these resize options; if it does, a full-size decode
  // (up to about 200 MB for 50e6 pixels at 4 bytes each) happens BEFORE the fallback downscale below.
  // NOTE: the header check above is a best-effort early rejection, not a bound on decode memory.
  // The header can disagree with the real image data (for example the WebP VP8X canvas size versus
  // the actual bitstream, or a PNG/JPEG body that does not match its header). Decompression-bomb
  // and memory-exhaustion protection is NOT guaranteed here; the browser's own decoder limits are
  // the real backstop.
  // imageOrientation 'none' is used with an explicit size so the header size and the output
  // size cannot disagree for rotated JPEGs: EXIF rotation is NOT applied for these huge images.
  const longHeader = Math.max(size.width, size.height);
  const preScale = longHeader > C.MAX_LONG_SIDE ? C.MAX_LONG_SIDE / longHeader : 1;
  let bitmap;
  try {
    let pending;
    if (preScale < 1) {
      const opts = {
        resizeWidth: Math.max(1, Math.round(size.width * preScale)),
        resizeHeight: Math.max(1, Math.round(size.height * preScale)),
        resizeQuality: 'high',
        imageOrientation: 'none',
      };
      pending = createImageBitmap(file, opts);
    } else {
      pending = createImageBitmap(file);
    }
    bitmap = await abortable(pending, signal, (late) => late.close());
  } catch (err) {
    if (err instanceof ExtractionFailure) throw err;
    throw new ExtractionFailure('DECODE_FAILED', 'The file could not be decoded as an image.');
  }
  let canvas = null;
  try {
    cancelledCheck();
    if (!(bitmap.width > 0 && bitmap.height > 0)) throw new ExtractionFailure('DECODE_FAILED', 'The image has no pixels.');
    // Fallback scale: used when the browser ignored the resize options (bitmap still large).
    const longSide = Math.max(bitmap.width, bitmap.height);
    const scale = longSide > C.MAX_LONG_SIDE ? C.MAX_LONG_SIDE / longSide : 1;
    const width = Math.max(1, Math.round(bitmap.width * scale));
    const height = Math.max(1, Math.round(bitmap.height * scale));
    if (width * height > C.MAX_PROCESS_PIXELS) throw new ExtractionFailure('FILE_TOO_LARGE', 'The image has too many pixels to process.');
    canvas = typeof OffscreenCanvas === 'function' ? new OffscreenCanvas(width, height) : Object.assign(document.createElement('canvas'), { width, height });
    const ctx = canvas.getContext('2d', { willReadFrequently: true });
    if (!ctx) throw new ExtractionFailure('DECODE_FAILED', 'A drawing surface could not be created.');
    ctx.fillStyle = '#ffffff'; // transparent pixels become white, not black
    ctx.fillRect(0, 0, width, height);
    ctx.drawImage(bitmap, 0, 0, width, height);
    const imageData = ctx.getImageData(0, 0, width, height);
    // "Original" size is the header size (what the file says), not the possibly reduced bitmap.
    return {
      width, height, data: imageData.data,
      originalWidth: size.width, originalHeight: size.height,
      downscaled: preScale < 1 || scale < 1,
    };
  } catch (err) {
    if (err instanceof ExtractionFailure) throw err;
    throw new ExtractionFailure('DECODE_FAILED', 'The image could not be read into memory.');
  } finally {
    bitmap.close();
    if (canvas) { canvas.width = 0; canvas.height = 0; } // release the backing store
  }
}

// ---------------------------------------------------------------------------------------
// Worker reply sanitizing. The worker also hosts third-party opencv.js, so its replies are
// treated as untrusted: every field the UI sees is rebuilt here from an allow-list.
// ---------------------------------------------------------------------------------------
const boundedMs = (v) => (typeof v === 'number' && Number.isFinite(v) ? Math.min(1e7, Math.max(0, Math.round(v))) : 0);

function sanitizeParams(p) {
  const out = {};
  if (p && typeof p === 'object' && !Array.isArray(p)) {
    for (const k of Object.keys(p).slice(0, C.MAX_PARAMS)) {
      const v = p[k];
      if (typeof v === 'number') { if (Number.isFinite(v)) out[text(k, 40)] = v; }
      else if (typeof v === 'boolean') out[text(k, 40)] = v;
      else if (typeof v === 'string') out[text(k, 40)] = text(v, 60);
    }
  }
  return out;
}

/** @param {any} raw @param {PreprocessPlan} sentPlan the plan this page sent (its imageInfo is trusted) */
function sanitizePreprocess(raw, sentPlan) {
  const pre = raw && typeof raw === 'object' ? raw : {};
  const rawPlan = pre.plan && typeof pre.plan === 'object' ? pre.plan : null;
  let plan = null;
  if (rawPlan && Array.isArray(rawPlan.steps)) {
    const steps = [];
    for (const st of rawPlan.steps.slice(0, C.MAX_PLAN_STEPS)) {
      if (!st || typeof st !== 'object' || !isKnownStep(st.id)) continue; // unknown ids are dropped
      steps.push({ id: text(st.id, 40), run: st.run === true, reason: text(st.reason), params: sanitizeParams(st.params) });
    }
    plan = { steps, chosenBy: rawPlan.chosenBy === 'manual' ? 'manual' : 'auto' };
    if (sentPlan && sentPlan.imageInfo) plan.imageInfo = { ...sentPlan.imageInfo };
  }
  const applied = [];
  for (const a of (Array.isArray(pre.applied) ? pre.applied : []).slice(0, C.MAX_PLAN_STEPS)) {
    if (!a || typeof a !== 'object' || !isKnownStep(a.id)) continue; // unknown ids are dropped
    applied.push({ id: text(a.id, 40), reason: text(a.reason), params: sanitizeParams(a.params), durationMs: boundedMs(a.durationMs) });
  }
  return { plan, applied };
}

const PREVIEW_KINDS = ['original', 'grayscale', 'ocrInput', 'qrOverlay'];

/**
 * At most one preview per known kind, each side and the total area capped. Does NOT copy the
 * pixels: `new Uint8ClampedArray(buffer)` is a view over the received (transferred) buffer.
 * That is safe because the buffer was moved to this page and nothing else holds it.
 */
function sanitizePreviews(raw) {
  const previews = [];
  const seen = new Set();
  let totalPixels = 0;
  for (const p of (Array.isArray(raw) ? raw : []).slice(0, C.MAX_PREVIEWS)) {
    if (!(p && typeof p === 'object' && p.rgba instanceof ArrayBuffer)) continue;
    if (!PREVIEW_KINDS.includes(p.kind) || seen.has(p.kind)) continue;
    const { width, height } = p;
    if (!(Number.isInteger(width) && Number.isInteger(height) && width > 0 && height > 0)) continue;
    if (width > C.MAX_PREVIEW_SIDE || height > C.MAX_PREVIEW_SIDE) continue;
    if (totalPixels + width * height > C.MAX_PREVIEW_TOTAL_PIXELS) continue;
    if (p.rgba.byteLength !== width * height * 4) continue;
    seen.add(p.kind);
    totalPixels += width * height;
    previews.push({ kind: p.kind, width, height, rgba: new Uint8ClampedArray(p.rgba), altText: text(p.altText) });
  }
  return previews;
}

// ---------------------------------------------------------------------------------------
// Public API
// ---------------------------------------------------------------------------------------

/**
 * Validate the optional full-resolution OCR image from the worker (untrusted reply). Returns
 * { width, height, rgba } (rgba an ArrayBuffer, not copied) or null. Same style of checks as previews.
 */
function sanitizeOcrImage(raw) {
  if (!(raw && typeof raw === 'object' && raw.rgba instanceof ArrayBuffer)) return null;
  const { width, height } = raw;
  if (!(Number.isInteger(width) && Number.isInteger(height) && width > 0 && height > 0)) return null;
  if (width * height > OCR_CONSTANTS.MAX_IMAGE_PIXELS) return null;
  if (raw.rgba.byteLength !== width * height * 4) return null;
  return { width, height, rgba: raw.rgba };
}

/**
 * Extract text, QR values and previews from an image file, entirely in the browser. `ocr` is
 * filled only from a real Tesseract run. 'complete' means every extraction stage finished (it
 * does not mean analysis exists). Missing or failed OCR gives `ocr: null` and a 'partial' result.
 * Never rejects for expected problems (decode, asset, timeout, cancel, OpenCV errors): those
 * come back as status 'failed' with an error code. See the error code list in
 * contracts/extraction.js.
 * @param {Blob} file
 * @param {ExtractOptions} [options]
 * @returns {Promise<ExtractionResult>}
 */
export async function extractFromImage(file, options = {}) {
  const { signal, onProgress } = options;
  const cancelled = () => failedResult('CANCELLED', 'Processing was cancelled.');
  const report = (stage, message, fraction) => { if (onProgress) safeProgress(onProgress, { stage, message, fraction }); };

  // One extraction at a time: a new call supersedes (cancels) any earlier one. A finished run
  // terminates its worker, so an idle worker exists only after a cooperative cancel.
  if (session && session.busy) terminateSession(session);
  if (signal && signal.aborted) return cancelled();
  if (activeController) activeController.abort(); // a still-decoding earlier run stops decoding

  const id = `run-${(runCounter += 1)}`;
  activeRunId = id;
  // One controller per run, so dispose, a newer call or the caller's abort all reach the decode stage.
  const controller = new AbortController();
  activeController = controller;
  const forwardAbort = () => controller.abort();
  if (signal) signal.addEventListener('abort', forwardAbort, { once: true });
  let s = null;
  try {
    report('decode', 'Reading the image', 0);
    const img = await decodeImage(file, controller.signal);
    if ((signal && signal.aborted) || activeRunId !== id) return cancelled();

    report('plan', 'Choosing processing steps for this image', 0.05);
    let plan;
    if (options.plan && Array.isArray(options.plan.steps)) {
      plan = { ...options.plan, chosenBy: 'manual', imageInfo: { width: img.width, height: img.height } };
    } else {
      const m = measureImage(img.data, img.width, img.height);
      plan = planPreprocessing({ width: img.width, height: img.height, ...m });
    }

    // Start (or reuse) the worker and wait until OpenCV is ready.
    s = session || (session = createSession());
    s.busy = true;
    if (!s.ready) {
      report('init', 'Loading the image engine', 0.1);
      try {
        s.worker.postMessage({ type: 'init', timeoutMs: C.INIT_TIMEOUT_MS });
        await awaitReply(s, {
          accept: (m) => m.type === 'ready',
          onProgress,
          timeoutMs: C.INIT_TIMEOUT_MS + C.INIT_WATCHDOG_MARGIN_MS,
          signal,
        });
        s.ready = true;
      } catch (err) {
        terminateSession(s); // a failed or cancelled init is never reused
        throw err;
      }
    }
    if (signal && signal.aborted) { terminateSession(s); return cancelled(); }

    // Process. The pixel buffer is transferred (moved), not copied. If posting fails, the
    // session is not kept (the buffer may already be detached) and the run fails cleanly.
    try {
      const buffer = img.data.buffer;
      s.worker.postMessage({ type: 'process', id, width: img.width, height: img.height, rgba: buffer, plan }, [buffer]);
    } catch {
      terminateSession(s);
      throw new ExtractionFailure('PROCESSING_FAILED', 'The image could not be sent to the image worker.');
    }
    let reply;
    try {
      reply = await awaitReply(s, {
        accept: (m) => m.type === 'result' && m.id === id,
        matchId: id,
        onProgress,
        timeoutMs: Number.isFinite(options.timeoutMs) && options.timeoutMs > 0 ? options.timeoutMs : C.PROCESS_TIMEOUT_MS,
        signal,
        cancelMessage: { type: 'cancel', id },
      });
    } catch (err) {
      // Reuse the worker only after a cooperative cancel that THIS page requested (the caller's
      // signal aborted, or the run was superseded/disposed). A 'CANCELLED' code alone is not enough:
      // the worker hosts third-party code and could send it unprompted. Everything else (timeout,
      // error, crash, unrequested CANCELLED) terminates the worker: its Wasm state is not trusted.
      const pageRequestedCancel = (signal && signal.aborted) || activeRunId !== id;
      if (!(err instanceof ExtractionFailure && err.code === 'CANCELLED' && pageRequestedCancel && session === s)) terminateSession(s);
      throw err;
    }
    // The result is in (a copy, not shared with the worker): do not keep the worker idle with the
    // image's pixels in its Wasm heap. Re-initializing on the next scan is the cost.
    terminateSession(s);
    // Cancelled while the reply was arriving (inside the grace window, or a late abort)? Return the
    // cancelled result and drop the previews, never partial data after an abort.
    if ((signal && signal.aborted) || activeRunId !== id) { reply = null; return cancelled(); }

    const warnings = [];
    if (img.downscaled) {
      warnings.push({
        code: 'IMAGE_DOWNSCALED',
        message: `The image (${img.originalWidth} by ${img.originalHeight} pixels) was shrunk to ${img.width} by ${img.height} before processing.`,
      });
    }
    for (const w of (Array.isArray(reply.warnings) ? reply.warnings : []).slice(0, C.MAX_WARNINGS)) warnings.push(issue(w));
    const previews = sanitizePreviews(reply.previews);
    let ocrImage = sanitizeOcrImage(reply.ocrImage);
    reply.ocrImage = null; // the page-internal buffer lives only in `ocrImage` from here

    // QR: plain strings only, capped in count and length. A value over the cap is dropped (not
    // silently cut short) and reported with the existing QR_FAILED code.
    const qrIn = reply.qr && typeof reply.qr === 'object' ? reply.qr : {};
    let qrStatus = ['found', 'none', 'failed'].includes(qrIn.status) ? qrIn.status : 'failed';
    const items = [];
    let qrDropped = false;
    for (const it of (Array.isArray(qrIn.items) ? qrIn.items : []).slice(0, C.MAX_QR_ITEMS)) {
      const v = it && typeof it === 'object' ? it.value : undefined;
      if (typeof v !== 'string') { qrDropped = true; continue; } // never produce the text "undefined"
      if (v.length > C.MAX_QR_VALUE_LENGTH) { qrDropped = true; continue; }
      items.push({ value: v });
    }
    if (qrStatus === 'found' && items.length === 0) qrStatus = 'failed';
    if (qrStatus !== 'found' && items.length > 0) qrStatus = 'found';
    if (qrDropped) warnings.push({ code: 'QR_FAILED', message: 'A QR code value was missing or too long to show, so it was not included.' });

    const tm = reply.timings && typeof reply.timings === 'object' ? reply.timings : {};
    const preprocess = sanitizePreprocess(reply.preprocess, plan);
    reply = null;

    // OCR (Tesseract.js, its own worker, always terminated by ocr.js). `ocr` stays null on any
    // failure: never placeholder text. Cancel here gives the same CANCELLED result as elsewhere.
    const errors = [];
    let ocr = null;
    let ocrMs = 0;
    let truncated = false;
    if (!ocrImage) {
      errors.push({ code: 'PROCESSING_FAILED', message: 'No image was available for text reading, so no text was read.' });
    } else {
      report('ocr', 'Reading text', 0.9);
      try {
        const r = await recognizeText({
          image: ocrImage,
          signal: controller.signal, // caller abort, dispose and supersede all abort this
          timeoutMs: Number.isFinite(options.timeoutMs) && options.timeoutMs > 0 ? options.timeoutMs : OCR_CONSTANTS.TIMEOUT_MS,
          onProgress: onProgress ? (p) => safeProgress(onProgress, p) : undefined,
        });
        ocrImage = null; // release the full-size pixel buffer now that OCR is done
        ocr = { text: r.text, confidence: r.confidence, language: r.language };
        ocrMs = boundedMs(r.ms);
        truncated = r.truncated;
      } catch (err) {
        ocrImage = null;
        if (err instanceof OcrFailure && err.code !== 'CANCELLED') {
          errors.push({ code: safeCode(err.code, 'PROCESSING_FAILED'), message: text(err.message) || 'Text reading failed.' });
        } else if (!(err instanceof OcrFailure)) {
          errors.push({ code: 'PROCESSING_FAILED', message: 'Text reading failed unexpectedly.' });
        } else {
          return cancelled();
        }
      }
    }
    if ((signal && signal.aborted) || activeRunId !== id) return cancelled();

    if (ocr) {
      if (ocr.text.trim() === '') {
        warnings.push({ code: 'NO_TEXT', message: 'No text was found in this image.' });
      } else if (ocr.confidence < OCR_CONSTANTS.MIN_CONFIDENCE) {
        warnings.push({
          code: 'LOW_CONFIDENCE',
          message: `Text reading confidence was about ${Math.round(ocr.confidence * 100)}%, below the ${Math.round(OCR_CONSTANTS.MIN_CONFIDENCE * 100)}% level used here, so the text may contain mistakes.`,
        });
      }
      if (truncated) {
        warnings.push({ code: 'OCR_TEXT_TRUNCATED', message: `The text was longer than ${OCR_CONSTANTS.MAX_TEXT_LENGTH} characters and was cut short.` });
      }
    }

    // 'complete' only when every real stage finished: OCR gave non-empty text at or above the
    // confidence level, was not truncated, no stage reported an error, and the QR stage answered
    // (found or none). Otherwise 'partial'. This says nothing about analysis (still a stub).
    const complete = errors.length === 0 && ocr !== null && ocr.text.trim() !== '' &&
      ocr.confidence >= OCR_CONSTANTS.MIN_CONFIDENCE && !truncated && qrStatus !== 'failed';

    return {
      status: complete ? 'complete' : 'partial',
      ocr,
      qr: { status: qrStatus, items },
      preprocess,
      previews,
      errors,
      warnings,
      timings: { preprocessMs: boundedMs(tm.preprocessMs), ocrMs, qrMs: boundedMs(tm.qrMs) },
    };
  } catch (err) {
    if (err instanceof ExtractionFailure) return failedResult(err.code, err.message);
    return failedResult('PROCESSING_FAILED', 'Processing failed unexpectedly.');
  } finally {
    if (signal) signal.removeEventListener('abort', forwardAbort);
    if (activeController === controller) activeController = null;
    if (s) s.busy = false;
    if (activeRunId === id) activeRunId = null;
  }
}

/**
 * Release the worker (terminates it, which frees its Wasm memory), cancel any extraction in
 * progress (its promise settles with CANCELLED), and drop references.
 */
export function disposeExtraction() {
  activeRunId = null; // a run still decoding will return CANCELLED instead of starting a worker
  if (activeController) { activeController.abort(); activeController = null; } // and its decode stops
  if (session) terminateSession(session);
  session = null;
}
