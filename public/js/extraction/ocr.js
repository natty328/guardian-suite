// OCR step, page side (owner: Vera). Reads text from the full-resolution OCR-input image with the
// vendored Tesseract.js. STATUS: implemented, untested (lifecycle tracking, errorHandler and text
// hygiene changes applied after Forge E02/E03/E06; not yet re-run). Nothing here is "verified".
// Latest cleanup, UNTESTED: killWorker is now idempotent (WeakSet guard) so a worker is terminated
// once, not twice (stop() then finally), as seen by Forge in E02/E03/E06. Behavior is meant to be unchanged.
//
// Rules this file follows:
// - Everything is local. Every Tesseract path is set explicitly to a same-origin file under
//   /vendor/tesseract/ or /workers/tesseract/ (absolute-from-origin, so they do not depend on the page URL). Any unset
//   path would fall back to jsDelivr, so ALL THREE are always passed and nothing is started
//   without them. No fetch/XHR of our own; the only loads are the <script> for tesseract.min.js
//   and the Tesseract worker's own same-origin requests.
// - tesseract.min.js is loaded lazily by adding ONE <script src> element from here (same-origin,
//   fixed path, no inline code). It is a UMD file that sets the global `Tesseract`.
// - The Tesseract worker is ALWAYS terminated (finally), on timeout, cancel and error, including
//   while createWorker is still pending or has rejected. For that we capture the underlying raw Web
//   Worker (see captureRawWorker) and call its synchronous terminate(). The raw worker is
//   terminated INSTEAD of Tesseract's own terminate() when we have it, because Tesseract's version
//   nulls its internal worker and a queued action then throws "reading 'postMessage'" (Forge E06).
// - Text is untrusted data: returned as a plain, length-capped string with control characters and
//   invisible/bidi formatting characters STRIPPED (not replaced by a marker; see cleanOcrText).
//   Progress wording is fixed by us; Tesseract's own status strings are never forwarded.
// - If the raw worker cannot be captured we fail with PROCESSING_FAILED. There is no silent fallback.
// - Never fabricates text. Failure paths throw; the caller then leaves `ocr` as null.

/** @typedef {{width:number, height:number, rgba:ArrayBuffer}} OcrImage */

// All values PROVISIONAL (not tuned on any data).
export const OCR_CONSTANTS = Object.freeze({
  LANGUAGE: 'eng',                 // our own constant, not read from Tesseract output
  MIN_CONFIDENCE: 0.60,            // provisional; 0..1. Below this: LOW_CONFIDENCE warning
  MAX_TEXT_LENGTH: 20000,          // provisional; longer text is cut and OCR_TEXT_TRUNCATED is added
  TIMEOUT_MS: 60_000,              // provisional watchdog for loading plus recognizing
  MAX_IMAGE_PIXELS: 16e6,          // matches the OpenCV worker's MAX_OCR_PIXELS
  MAX_PROGRESS_MESSAGES: 50,
  // Same-origin, absolute-from-origin. This assumes the site is served from the origin root (as
  // public/ is by scripts/dev-server.py and Netlify). Under a sub-path these would need to change.
  SCRIPT_PATH: '/vendor/tesseract/tesseract.min.js',
  // The worker entry lives in its own directory so it can get its own header rule without any
  // /vendor/ rule matching it (ADR-0002; layout approved by Natty 2026-11-25). Same file as
  // tesseract.js 7.0.0 dist/worker.min.js, unmodified (SHA-256 in public/vendor/README.md).
  WORKER_PATH: '/workers/tesseract/worker.min.js',
  CORE_PATH: '/vendor/tesseract/core',   // a DIRECTORY: the worker picks the -lstm variant by feature detection
  LANG_PATH: '/vendor/tesseract/lang',   // no trailing slash: loads eng.traineddata.gz
});
const K = OCR_CONSTANTS;

export class OcrFailure extends Error {
  constructor(code, message) { super(message); this.code = code; }
}

// Fixed wording keyed by Tesseract's status strings (own-property lookup only). Unknown: ignored.
const STATUS_WORDING = Object.freeze(Object.assign(Object.create(null), {
  'loading tesseract core': 'Loading the text reading engine',
  'initializing tesseract': 'Loading the text reading engine',
  'initialized tesseract': 'Loading the text reading engine',
  'initializing api': 'Loading the text reading engine',
  'initialized api': 'Loading the text reading engine',
  'loading language traineddata': 'Loading the English language data',
  'loaded language traineddata': 'Loading the English language data',
  'recognizing text': 'Reading text',
}));

let scriptPromise = null;

/**
 * Run `start()` while a filtered wrapper around globalThis.Worker records the raw Worker that
 * tesseract.js creates. Tesseract resolves workerPath to an absolute URL before `new Worker(...)`
 * (new URL(path, location.href).href), so we compare RESOLVED URLs on both sides. Only that URL is
 * captured, so other workers (e.g. OpenCV's) are untouched.
 * The wrapper is installed synchronously and restored in the same tick after start() returns its
 * promise; tesseract.js 7.0.0 spawns the Worker at the start of createWorker (read from the vendored
 * file, not run). If it ever spawned later, `raw` stays null and the caller FAILS (no fallback).
 * Returns { promise, raw: () => Worker|null }. UNTESTED.
 */
function captureRawWorker(start) {
  const Orig = globalThis.Worker;
  let raw = null;
  if (typeof Orig !== 'function') return { promise: start(), raw: () => null };
  let want = null;
  try { want = new URL(K.WORKER_PATH, globalThis.location.href).href; } catch { return { promise: start(), raw: () => null }; }
  const Wrapped = new Proxy(Orig, {
    construct(target, args, newTarget) {
      const w = Reflect.construct(target, args, newTarget === Wrapped ? target : newTarget);
      if (!raw) {
        let got = null;
        try { got = new URL(String(args[0]), globalThis.location.href).href; } catch { /* not a URL: ignore */ }
        if (got !== null && got === want) raw = w;
      }
      return w;
    },
  });
  globalThis.Worker = Wrapped;
  let promise;
  try { promise = start(); } finally { globalThis.Worker = Orig; }
  return { promise, raw: () => raw };
}

/** Load tesseract.min.js once (classic script, UMD global). Resolves to the global `Tesseract`. */
function loadTesseractScript() {
  if (globalThis.Tesseract && typeof globalThis.Tesseract.createWorker === 'function') return Promise.resolve(globalThis.Tesseract);
  if (scriptPromise) return scriptPromise;
  scriptPromise = new Promise((resolve, reject) => {
    const el = document.createElement('script');
    el.src = K.SCRIPT_PATH;
    el.async = true;
    el.onload = () => {
      const T = globalThis.Tesseract;
      if (T && typeof T.createWorker === 'function') resolve(T);
      else { el.remove(); reject(new OcrFailure('ASSET_LOAD_FAILED', 'The text reading engine could not be started.')); }
    };
    el.onerror = () => { el.remove(); reject(new OcrFailure('ASSET_LOAD_FAILED', 'The text reading engine could not be loaded.')); };
    document.head.append(el);
  });
  scriptPromise.catch(() => { scriptPromise = null; }); // a failed load may be retried on the next scan
  return scriptPromise;
}

/** RGBA pixels to a PNG Blob (Tesseract.js accepts a Blob). The canvas is released afterwards. */
async function toPngBlob(image) {
  const { width, height } = image;
  const data = new ImageData(new Uint8ClampedArray(image.rgba), width, height);
  if (typeof OffscreenCanvas === 'function') {
    const canvas = new OffscreenCanvas(width, height);
    try {
      const ctx = canvas.getContext('2d');
      if (!ctx) throw new Error('no context');
      ctx.putImageData(data, 0, 0);
      return await canvas.convertToBlob({ type: 'image/png' });
    } finally { canvas.width = 0; canvas.height = 0; }
  }
  const canvas = Object.assign(document.createElement('canvas'), { width, height });
  try {
    const ctx = canvas.getContext('2d');
    if (!ctx) throw new Error('no context');
    ctx.putImageData(data, 0, 0);
    return await new Promise((res, rej) => canvas.toBlob((b) => (b ? res(b) : rej(new Error('no blob'))), 'image/png'));
  } finally { canvas.width = 0; canvas.height = 0; }
}

/**
 * Plain string only, length capped. Removed (stripped, no visible marker): control characters other
 * than newline and tab, and these invisible characters that can reorder or hide displayed text:
 * bidi embeddings/overrides U+202A-202E, bidi isolates U+2066-2069, bidi marks U+200E/U+200F
 * (treated the same: they also change how neighbouring text is ordered), zero-width U+200B-200D,
 * word joiner U+2060, and U+FEFF (so a leading BOM is dropped too). All other Unicode is untouched.
 * Stripping hides that such characters were present; a count is not returned (contract unchanged).
 */
export function cleanOcrText(v) {
  let t = typeof v === 'string' ? v : '';
  // eslint-disable-next-line no-control-regex
  t = t.replace(/[\u0000-\u0008\u000B-\u001F\u007F-\u009F\u200B-\u200F\u202A-\u202E\u2060\u2066-\u2069\uFEFF]/g, '');
  let truncated = false;
  if (t.length > K.MAX_TEXT_LENGTH) {
    t = t.slice(0, K.MAX_TEXT_LENGTH);
    const last = t.charCodeAt(t.length - 1);
    if (last >= 0xD800 && last <= 0xDBFF) t = t.slice(0, -1); // do not leave half a surrogate pair
    truncated = true;
  }
  return { text: t, truncated };
}

/**
 * Read text from one image. Always terminates the Tesseract worker before settling.
 * @param {{image: OcrImage, signal?: AbortSignal, timeoutMs?: number, onProgress?: (p:{stage:string,message:string,fraction?:number})=>void}} args
 * @returns {Promise<{text:string, confidence:number, language:string, truncated:boolean, ms:number}>}
 * @throws {OcrFailure} code ASSET_LOAD_FAILED | TIMEOUT | CANCELLED | PROCESSING_FAILED
 */
export async function recognizeText({ image, signal, timeoutMs, onProgress }) {
  const started = performance.now();
  const limit = Number.isFinite(timeoutMs) && timeoutMs > 0 ? timeoutMs : K.TIMEOUT_MS;
  let worker = null;
  let blob = null;
  let getRaw = () => null;
  let stopped = false;
  let timer = null;
  let onAbort = null;

  const say = (info) => { if (onProgress) { try { onProgress(info); } catch { /* a faulty UI callback must not break OCR */ } } };
  // Prefer the raw Worker (synchronous, no null postMessage). Fall back to Tesseract's terminate().
  // Idempotent: each worker object is terminated at most once (stop() and finally both reach here).
  const killed = new WeakSet();
  const killWorker = (rawW, tessW) => {
    if (rawW) {
      if (killed.has(rawW)) return;
      killed.add(rawW);
      try { rawW.terminate(); } catch { /* already gone */ }
      return;
    }
    if (tessW && !killed.has(tessW)) {
      killed.add(tessW);
      try { Promise.resolve(tessW.terminate()).catch(() => {}); } catch { /* already gone */ }
    }
  };
  const stop = () => {
    stopped = true;
    killWorker(getRaw(), worker);
    worker = null;
  };

  // Settles with an OcrFailure on timeout or abort. Raced against the real work, because a
  // terminated Tesseract worker never answers its pending promises.
  const interrupt = new Promise((_, reject) => {
    timer = setTimeout(() => { stop(); reject(new OcrFailure('TIMEOUT', 'Text reading took too long and was stopped.')); }, limit);
    onAbort = () => { stop(); reject(new OcrFailure('CANCELLED', 'Processing was cancelled.')); };
    if (signal) { if (signal.aborted) onAbort(); else signal.addEventListener('abort', onAbort, { once: true }); }
  });
  interrupt.catch(() => {}); // the race below consumes it; this avoids an unhandled rejection if work wins

  let lastMessage = '';
  let lastFraction = -1;
  let sent = 0;
  const logger = (m) => {
    if (stopped || !m || typeof m !== 'object') return;
    const message = typeof m.status === 'string' ? STATUS_WORDING[m.status] : undefined;
    if (!message) return;
    const f = typeof m.progress === 'number' && Number.isFinite(m.progress) ? Math.min(1, Math.max(0, m.progress)) : undefined;
    const changed = message !== lastMessage;
    const moved = f !== undefined && (f === 1 || f - lastFraction >= 0.05);
    if (!(changed || moved) || sent >= K.MAX_PROGRESS_MESSAGES) return;
    sent += 1; lastMessage = message; if (f !== undefined) lastFraction = f;
    say({ stage: 'ocr', message, fraction: f });
  };

  try {
    if (signal && signal.aborted) throw new OcrFailure('CANCELLED', 'Processing was cancelled.');
    // 1. Script, then Blob; both raced against timeout/cancel.
    const T = await Promise.race([loadTesseractScript(), interrupt]);
    blob = await Promise.race([toPngBlob(image).catch(() => { throw new OcrFailure('PROCESSING_FAILED', 'The image could not be prepared for text reading.'); }), interrupt]);
    image.rgba = null; // the full-size pixel buffer is only needed to make the PNG; drop our reference now

    // 2. Worker. ALL THREE paths set; oem 1 = LSTM only. `lstmOnly: true` is passed as requested;
    // tesseract.js 7.0.0 also derives it from oem (read from the vendored file), so both agree.
    // Only -lstm core files are vendored: a non-LSTM request would 404.
    say({ stage: 'ocr', message: 'Loading the text reading engine', fraction: 0 });
    // Genuine worker failures settle `fatal` once (fixed wording; Tesseract's own text is never forwarded).
    // A failure while the worker is still being created is an asset problem, later it is a processing one.
    let creationDone = false;
    let failFatal = () => {};
    const fatal = new Promise((_, reject) => { failFatal = (why) => reject(why); });
    fatal.catch(() => {});
    const fail = () => {
      if (stopped) return; // expected: we already cancelled or terminated
      const f = creationDone
        ? new OcrFailure('PROCESSING_FAILED', 'Text reading did not finish.')
        : new OcrFailure('ASSET_LOAD_FAILED', 'The text reading engine or its language data could not be loaded.');
      stop(); // terminate first, then report
      failFatal(f);
    };
    // errorHandler replaces Tesseract's `throw Error(...)` inside its onmessage. It ignores rejections
    // that follow our own stop() (expected) and treats any other as a real failure.
    const cap = captureRawWorker(() => T.createWorker(K.LANGUAGE, 1, {
      workerPath: K.WORKER_PATH,
      corePath: K.CORE_PATH,
      langPath: K.LANG_PATH,
      gzip: true,
      cacheMethod: 'none',
      workerBlobURL: false,
      lstmOnly: true,
      logger,
      errorHandler: () => { fail(); },
    }));
    getRaw = cap.raw;
    const creating = Promise.resolve(cap.promise);
    const rw = getRaw();
    if (!rw) {
      // Fail explicitly: no raw worker means we could not guarantee termination. Clean up what we can.
      stopped = true;
      creating.then((w) => killWorker(null, w), () => {});
      throw new OcrFailure('PROCESSING_FAILED', 'The text reading engine could not be tracked safely, so it was not used.');
    }
    rw.addEventListener('error', fail);
    rw.addEventListener('messageerror', fail);
    rw.addEventListener('message', (e) => { const d = e && e.data; if (d && typeof d === 'object' && d.status === 'reject') fail(); });
    // If we gave up while creation was still running, terminate the worker the moment it appears.
    creating.then((w) => { creationDone = true; if (stopped) killWorker(getRaw(), w); }, () => { creationDone = true; });
    try {
      worker = await Promise.race([creating, interrupt, fatal]);
    } catch (err) {
      if (err instanceof OcrFailure) throw err;
      throw new OcrFailure('ASSET_LOAD_FAILED', 'The text reading engine or its language data could not be loaded.');
    }
    if (stopped) throw new OcrFailure(signal && signal.aborted ? 'CANCELLED' : 'TIMEOUT', 'Text reading was stopped.');

    // 3. Recognize.
    let data;
    try {
      const out = await Promise.race([worker.recognize(blob), interrupt, fatal]);
      data = out && out.data;
    } catch (err) {
      if (err instanceof OcrFailure) throw err;
      throw new OcrFailure('PROCESSING_FAILED', 'Text reading did not finish.');
    }
    if (!data || typeof data !== 'object') throw new OcrFailure('PROCESSING_FAILED', 'Text reading returned nothing usable.');

    blob = null; // recognition is done: release the PNG reference
    const { text, truncated } = cleanOcrText(data.text);
    // Tesseract reports 0..100; we report 0..1. A missing or non-numeric value becomes 0 (never invented high).
    const conf = typeof data.confidence === 'number' && Number.isFinite(data.confidence) ? Math.min(1, Math.max(0, data.confidence / 100)) : 0;
    return { text, confidence: conf, language: K.LANGUAGE, truncated, ms: Math.min(1e7, Math.max(0, Math.round(performance.now() - started))) };
  } finally {
    clearTimeout(timer);
    if (signal && onAbort) signal.removeEventListener('abort', onAbort);
    blob = null;
    stop(); // always terminate
  }
}
