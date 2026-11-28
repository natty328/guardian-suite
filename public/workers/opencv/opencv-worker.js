// OpenCV worker (owner: Vera). Start it as a CLASSIC worker from a same-origin URL:
//   new Worker(new URL('/workers/opencv/opencv-worker.js', import.meta.url))   // no { type: 'module' }
// It lives in its own directory (/workers/opencv/) so it can get its own header rule without any
// other rule's path pattern matching it (ADR-0002 Option 2; layout approved by Natty 2026-11-25).
// Protocol, error codes and flow: js/contracts/worker-protocol.js and
// docs/architecture/extraction-pipeline.md.
//
// STATUS: an earlier version of this code was smoke-tested ONCE locally against the vendored
// OpenCV file, with NO CSP (docs/status/2026-11-22-opencv-local-smoke-test.md). The round 3
// changes (MAX_INPUT_PIXELS 12e6, input buffer references released) ran once in Forge's Tier 1
// (docs/status/2026-11-22-tier1-verification-evidence.md). This file was not changed by the later
// text() fix in index.js. Nothing here is "verified" beyond that recorded evidence.
// The optional full-size `ocrImage` field on the result message (for page-side OCR) is UNTESTED.
//
// Rules this file follows:
// - No network calls of our own (no fetch/XHR). The only load is importScripts() of ONE
//   same-origin file (OPENCV_SCRIPT_PATH). No inline/blob workers, no eval, no new Function.
// - OCR/QR/pixel data is only ever copied as data. It never builds names, code or HTML.
// - Every cv.Mat / MatVector / detector is released with .delete() in try/finally via the
//   tracker below, including error and cancel paths. Pixels are copied out BEFORE deletion.
// - Works with either ADR-0002 option: it only feature-detects what the loaded build offers.
'use strict';

// ---------------------------------------------------------------------------------------
// Configuration. All numbers are PROVISIONAL (not tuned on real screenshots).
// ---------------------------------------------------------------------------------------
// The single file this worker may load: public/vendor/opencv/opencv.js, served at
// /vendor/opencv/opencv.js (absolute-from-origin, so it does not depend on where this worker
// file lives). Provenance and SHA-256 are in public/vendor/README.md. Changing this path is a
// code change on purpose: the page cannot choose it.
var OPENCV_SCRIPT_PATH = '/vendor/opencv/opencv.js';
var DEFAULT_INIT_TIMEOUT_MS = 30000;   // load + Wasm compile + runtime ready
var MAX_INPUT_PIXELS = 12e6;           // PROVISIONAL. Must match PIPELINE_CONSTANTS.MAX_PROCESS_PIXELS (page cap; 3000x3000 = 9e6 fits)
var MAX_OCR_PIXELS = 16e6;             // upscale is skipped if the result would exceed this
var PREVIEW_MAX_SIDE = 1280;           // previews are shrunk (INTER_AREA) to at most this
var UPSCALE_MAX_FACTOR = 4;
var MAX_PLAN_STEPS = 12;
var MAX_TEXT = 300;                    // cap for reason/message strings

// ---------------------------------------------------------------------------------------
// Small helpers
// ---------------------------------------------------------------------------------------
function Failure(code, message) { this.code = code; this.message = message; this.isFailure = true; }

function clip(s, n) { s = String(s); return s.length > n ? s.slice(0, n) : s; }

function now() { return (self.performance && self.performance.now) ? self.performance.now() : Date.now(); }

function yieldToEventLoop() { return new Promise(function (r) { setTimeout(r, 0); }); }

/** Plain-text description of a thrown value. OpenCV.js may throw a number (a C++ pointer). */
function describeError(e, cv) {
  var name = '';
  var msg = '';
  try {
    if (typeof e === 'number') {
      name = 'OpenCVException';
      if (cv && typeof cv.exceptionFromPtr === 'function') {
        var ex = cv.exceptionFromPtr(e);
        msg = ex && ex.msg ? String(ex.msg) : '';
      }
    } else if (e && typeof e === 'object') {
      name = e.name ? String(e.name) : '';
      msg = e.message ? String(e.message) : '';
    } else if (e !== undefined) {
      msg = String(e);
    }
  } catch (ignore) { /* keep what we have */ }
  return clip((name ? name + (msg ? ': ' : '') : '') + msg, 200) || 'unknown error';
}

function post(message, transfer) {
  if (transfer && transfer.length) self.postMessage(message, transfer);
  else self.postMessage(message);
}

function progress(id, stage, message, fraction) {
  var m = { type: 'progress', stage: stage, message: message };
  if (id !== undefined) m.id = id;
  if (typeof fraction === 'number') m.fraction = fraction;
  post(m);
}

// ---------------------------------------------------------------------------------------
// Tracked allocation. Everything that needs .delete() goes through here.
// ---------------------------------------------------------------------------------------
function makeTracker() {
  var items = [];
  function isGone(o) {
    try { return typeof o.isDeleted === 'function' && o.isDeleted(); } catch (e) { return false; }
  }
  return {
    /** Register an object that has .delete(). Returns it. */
    track: function (o) { items.push(o); return o; },
    /** Delete one object early (to cut peak memory) and stop tracking it. */
    free: function (o) {
      var i = items.indexOf(o);
      if (i >= 0) items.splice(i, 1);
      try { if (o && !isGone(o)) o.delete(); } catch (e) { /* already gone */ }
    },
    /** Delete everything still tracked, newest first. Never throws. */
    deleteAll: function () {
      for (var i = items.length - 1; i >= 0; i--) {
        try { if (!isGone(items[i])) items[i].delete(); } catch (e) { /* keep going */ }
      }
      items.length = 0;
    },
    count: function () { return items.length; },
  };
}

// ---------------------------------------------------------------------------------------
// OpenCV initialization
// ---------------------------------------------------------------------------------------
var initPromise = null;

/**
 * Load OpenCV once and wait until it is usable. Resolves { cv } (wrapped on purpose: a bare
 * Module with a .then would be "assimilated" by the Promise machinery and loop).
 * Handles: cv is a Promise/thenable; cv is a factory function (UNTESTED branch); cv is a
 * plain Module that signals readiness through onRuntimeInitialized.
 */
function initOpenCV(timeoutMs) {
  if (initPromise) return initPromise;
  var p = new Promise(function (resolve, reject) {
    var settled = false;
    var timer = null;
    var rejectionHandler = null;

    function cleanup() {
      if (timer !== null) clearTimeout(timer);
      if (rejectionHandler) self.removeEventListener('unhandledrejection', rejectionHandler);
    }
    function succeed(mod) {
      if (settled) return;
      if (!mod || typeof mod.Mat !== 'function') {
        fail(new Failure('ASSET_LOAD_FAILED', 'OpenCV loaded but is not usable (cv.Mat is missing).'));
        return;
      }
      settled = true; cleanup(); resolve({ cv: mod });
    }
    function fail(failure) {
      if (settled) return;
      settled = true; cleanup(); reject(failure);
    }
    function failFromError(e) {
      var text = describeError(e, self.cv);
      var hint = (e && e.name === 'EvalError')
        ? ' The browser blocked dynamic code; this build may need ADR-0002 Option 1 or Option 2 headers.'
        : '';
      fail(new Failure('ASSET_LOAD_FAILED', clip('OpenCV could not start (' + text + ').' + hint, MAX_TEXT)));
    }

    timer = setTimeout(function () {
      fail(new Failure('TIMEOUT', 'OpenCV did not become ready in time.'));
    }, timeoutMs);

    // An Emscripten failure can surface as an unhandled rejection instead of a rejected
    // promise we hold. Fail fast instead of waiting for the timeout.
    rejectionHandler = function (ev) {
      try { ev.preventDefault(); } catch (ignore) { /* not cancelable */ }
      failFromError(ev && ev.reason);
    };
    self.addEventListener('unhandledrejection', rejectionHandler);

    // Hook for the onRuntimeInitialized style. Set BEFORE loading so it cannot be missed.
    var runtimeReady = false;
    var onRuntimeReady = null;
    var existingModule = (self.Module && typeof self.Module === 'object') ? self.Module : {};
    existingModule.onRuntimeInitialized = function () {
      runtimeReady = true;
      if (onRuntimeReady) onRuntimeReady();
    };
    self.Module = existingModule;

    try {
      importScripts(OPENCV_SCRIPT_PATH); // blocks; throws if missing, blocked, or wrong MIME type
    } catch (e) {
      var detail = describeError(e);
      fail(new Failure('ASSET_LOAD_FAILED', clip('The OpenCV file could not be loaded (' + detail + ').', MAX_TEXT)));
      return;
    }

    try {
      var lib = self.cv;
      if (lib === undefined || lib === null) {
        fail(new Failure('ASSET_LOAD_FAILED', 'The OpenCV file loaded but did not define cv.'));
        return;
      }
      // Factory style (MODULARIZE without auto-instantiation). UNTESTED branch.
      if (typeof lib === 'function' && typeof lib.then !== 'function' && typeof lib.Mat !== 'function') {
        lib = lib();
      }
      if (lib && typeof lib.then === 'function') {
        // Promise/thenable style (the style observed in the feasibility run).
        lib.then(function (m) {
          succeed(m && typeof m.Mat === 'function' ? m : self.cv);
        }, failFromError);
      } else if (lib && typeof lib.Mat === 'function') {
        succeed(lib); // already usable
      } else if (lib) {
        // onRuntimeInitialized style.
        onRuntimeReady = function () { succeed(lib); };
        lib.onRuntimeInitialized = onRuntimeReady;
        if (runtimeReady) onRuntimeReady();
      } else {
        fail(new Failure('ASSET_LOAD_FAILED', 'OpenCV did not return a usable object.'));
      }
    } catch (e) {
      failFromError(e);
    }
  });
  initPromise = p;
  p.then(null, function () { initPromise = null; }); // allow a later retry after failure
  return p;
}

// ---------------------------------------------------------------------------------------
// Plan handling (the page chooses the plan; the worker executes and records what happened)
// ---------------------------------------------------------------------------------------
// Null-prototype tables, read only through hasOwn, so an id such as 'constructor' or '__proto__'
// never resolves to an inherited property.
var KNOWN_STEPS = Object.assign(Object.create(null), { grayscale: 1, upscale: 1, contrast: 1, threshold: 1 });
var STEP_LABEL = Object.assign(Object.create(null), {
  grayscale: 'grayscale', upscale: 'enlarged', contrast: 'contrast-enhanced', threshold: 'thresholded',
});
function isKnownStep(id) { return typeof id === 'string' && Object.prototype.hasOwnProperty.call(KNOWN_STEPS, id); }
function stepLabel(id) { return typeof id === 'string' && Object.prototype.hasOwnProperty.call(STEP_LABEL, id) ? STEP_LABEL[id] : 'step'; }

function copyParams(p) {
  var out = {};
  if (p && typeof p === 'object') {
    Object.keys(p).slice(0, 20).forEach(function (k) {
      var v = p[k];
      if (typeof v === 'number' || typeof v === 'boolean') out[k] = v;
      else if (typeof v === 'string') out[k] = clip(v, 60);
    });
  }
  return out;
}

/** Validate a plan from the page. Never trusts shape or size. */
function sanitizePlan(plan) {
  var steps = [];
  var chosenBy = 'auto';
  if (plan && typeof plan === 'object' && Array.isArray(plan.steps)) {
    chosenBy = plan.chosenBy === 'manual' ? 'manual' : 'auto';
    plan.steps.slice(0, MAX_PLAN_STEPS).forEach(function (s) {
      if (!s || typeof s !== 'object' || typeof s.id !== 'string') return;
      steps.push({
        id: clip(s.id, 40),
        params: copyParams(s.params),
        reason: clip(typeof s.reason === 'string' ? s.reason : '', MAX_TEXT),
        run: s.run === true,
      });
    });
  } else {
    steps.push({ id: 'grayscale', params: {}, reason: 'No plan was supplied, so only the required grayscale step runs.', run: true });
  }
  // Grayscale is the base of both QR detection and the OCR input; it always runs.
  var hasGray = steps.some(function (s) { return s.id === 'grayscale'; });
  if (!hasGray) {
    steps.unshift({ id: 'grayscale', params: {}, reason: 'Required base step (added by the worker).', run: true });
  } else {
    steps.forEach(function (s) { if (s.id === 'grayscale') s.run = true; });
  }
  return { steps: steps, chosenBy: chosenBy };
}

// ---------------------------------------------------------------------------------------
// Image helpers (all Mats are created through the tracker `t`)
// ---------------------------------------------------------------------------------------
/** Copy a Mat out as RGBA. Shrunk to PREVIEW_MAX_SIDE unless fullSize is true (used for the OCR image). Returns null if it cannot be built. */
function snapshot(cv, t, mat, kind, altText, fullSize) {
  var rgba = mat;
  var made = [];
  try {
    if (mat.channels() === 1) {
      rgba = t.track(new cv.Mat()); made.push(rgba);
      cv.cvtColor(mat, rgba, cv.COLOR_GRAY2RGBA);
    } else if (mat.channels() === 3) {
      rgba = t.track(new cv.Mat()); made.push(rgba);
      cv.cvtColor(mat, rgba, cv.COLOR_RGB2RGBA);
    }
    var longest = Math.max(rgba.cols, rgba.rows);
    if (!fullSize && longest > PREVIEW_MAX_SIDE) {
      var scale = PREVIEW_MAX_SIDE / longest;
      var small = t.track(new cv.Mat()); made.push(small);
      cv.resize(rgba, small, new cv.Size(Math.max(1, Math.round(rgba.cols * scale)), Math.max(1, Math.round(rgba.rows * scale))), 0, 0, cv.INTER_AREA);
      rgba = small;
    }
    var w = rgba.cols;
    var h = rgba.rows;
    // Typed-array constructor from a typed array COPIES, so the buffer is independent of the Wasm heap.
    var copy = new Uint8ClampedArray(rgba.data);
    if (copy.length !== w * h * 4) return null;
    return { kind: kind, width: w, height: h, rgba: copy.buffer, altText: altText };
  } finally {
    made.forEach(function (m) { t.free(m); });
  }
}

function odd(n) { n = Math.round(n); return n % 2 === 0 ? n + 1 : n; }

/**
 * Run one planned step. Returns { out, params?, reason?, skip?, warning? }.
 * `out` is a new tracked Mat (the caller frees the input), or null when nothing changed.
 */
function runStep(cv, t, step, cur) {
  var p = step.params || {};
  var out;
  switch (step.id) {
    case 'upscale': {
      var f = Number(p.factor);
      if (!(f >= 1.01 && f <= UPSCALE_MAX_FACTOR)) return { out: null, skip: 'Upscale factor was not valid, so it was skipped.' };
      var nw = Math.round(cur.cols * f);
      var nh = Math.round(cur.rows * f);
      if (nw * nh > MAX_OCR_PIXELS) return { out: null, skip: 'Enlarging would use too much memory, so it was skipped.' };
      out = t.track(new cv.Mat());
      cv.resize(cur, out, new cv.Size(nw, nh), 0, 0, cv.INTER_CUBIC);
      return { out: out, params: { factor: f, width: nw, height: nh } };
    }
    case 'contrast': {
      var clip_ = Number(p.clipLimit); if (!(clip_ > 0 && clip_ <= 40)) clip_ = 2.0;
      var tile = Math.round(Number(p.tile)); if (!(tile >= 2 && tile <= 32)) tile = 8;
      out = t.track(new cv.Mat());
      // Preferred: CLAHE (local contrast). Feature-detected; API shape is UNTESTED here.
      try {
        var clahe = null;
        if (typeof cv.CLAHE === 'function') clahe = t.track(new cv.CLAHE(clip_, new cv.Size(tile, tile)));
        else if (typeof cv.createCLAHE === 'function') clahe = t.track(cv.createCLAHE(clip_, new cv.Size(tile, tile)));
        if (clahe) {
          clahe.apply(cur, out);
          t.free(clahe);
          return { out: out, params: { method: 'clahe', clipLimit: clip_, tile: tile } };
        }
      } catch (e) { /* fall through to the global fallback */ }
      if (typeof cv.equalizeHist === 'function') {
        cv.equalizeHist(cur, out);
        return {
          out: out,
          params: { method: 'equalizeHist' },
          reason: 'CLAHE is not available in this OpenCV build, so global histogram equalization was used instead.',
          warning: new Failure('STEP_UNAVAILABLE', 'CLAHE was not available; global histogram equalization was used for contrast.'),
        };
      }
      t.free(out);
      return {
        out: null,
        skip: 'No contrast function is available in this OpenCV build, so the step was skipped.',
        warning: new Failure('STEP_UNAVAILABLE', 'No contrast enhancement function was available; the step was skipped.'),
      };
    }
    case 'threshold': {
      var maxBlock = Math.min(cur.cols, cur.rows);
      var block = odd(Number(p.blockSize));
      if (!(block >= 3)) block = 31;
      if (block > maxBlock) block = odd(maxBlock - 1);
      if (block < 3) return { out: null, skip: 'The image is too small for adaptive thresholding.' };
      var c = Number(p.c); if (!isFinite(c)) c = 10;
      out = t.track(new cv.Mat());
      cv.adaptiveThreshold(cur, out, 255, cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY, block, c);
      return { out: out, params: { method: 'adaptiveGaussian', blockSize: block, c: c } };
    }
    default:
      return { out: null, skip: 'This step is not supported by this version, so it was skipped.' };
  }
}

/** Detect one QR code on a grayscale Mat. Returns { qr, points, warnings }. */
function detectQr(cv, t, gray) {
  if (typeof cv.QRCodeDetector !== 'function') {
    return {
      qr: { status: 'failed', items: [] }, points: null,
      warnings: [{ code: 'QR_UNSUPPORTED', message: 'This OpenCV build has no QR code detector, so QR codes were not read.' }],
    };
  }
  try {
    var detector = t.track(new cv.QRCodeDetector());
    var pts = t.track(new cv.Mat());
    var text;
    try {
      text = detector.detectAndDecode(gray, pts);
    } catch (e1) {
      text = detector.detectAndDecode(gray); // (gray) signature; no points then
    }
    text = typeof text === 'string' ? text : '';
    if (text === '') {
      return {
        qr: { status: 'none', items: [] }, points: null,
        warnings: [{ code: 'NO_QR', message: 'No QR code could be read in this image.' }],
      };
    }
    var points = null;
    var d = pts.data32F;
    if (d && d.length >= 8) {
      points = [];
      for (var i = 0; i < 8; i++) points.push(d[i]);
      for (var j = 0; j < 8; j++) if (!isFinite(points[j])) { points = null; break; }
    }
    return { qr: { status: 'found', items: [{ value: text }] }, points: points, warnings: [] };
  } catch (e) {
    return {
      qr: { status: 'failed', items: [] }, points: null,
      warnings: [{ code: 'QR_FAILED', message: clip('QR detection failed (' + describeError(e, cv) + ').', MAX_TEXT) }],
    };
  }
}

// ---------------------------------------------------------------------------------------
// Pipeline
// ---------------------------------------------------------------------------------------
var activeId = null;
var cancelRequested = false;

async function checkpoint(id, stage, message, fraction) {
  progress(id, stage, message, fraction);
  await yieldToEventLoop(); // lets a pending 'cancel' message be delivered
  if (cancelRequested) throw new Failure('CANCELLED', 'Processing was cancelled.');
}

function validateProcess(msg) {
  var w = msg.width;
  var h = msg.height;
  if (!(Number.isInteger(w) && Number.isInteger(h) && w > 0 && h > 0)) throw new Failure('PROCESSING_FAILED', 'Invalid image size in request.');
  if (w * h > MAX_INPUT_PIXELS) throw new Failure('PROCESSING_FAILED', 'The image has too many pixels to process.');
  if (!(msg.rgba instanceof ArrayBuffer) || msg.rgba.byteLength !== w * h * 4) throw new Failure('PROCESSING_FAILED', 'Invalid pixel data in request.');
}

/** @returns {Promise<{message:object, transfer:ArrayBuffer[]}>} */
async function runPipeline(cv, msg) {
  validateProcess(msg);
  var id = msg.id;
  var plan = sanitizePlan(msg.plan);
  var t = makeTracker();
  var previews = [];
  var warnings = [];
  var applied = [];
  var outSteps = [];
  var timings = { preprocessMs: 0, qrMs: 0 };

  try {
    var src = t.track(new cv.Mat(msg.height, msg.width, cv.CV_8UC4));
    var inputView = new Uint8Array(msg.rgba);
    src.data.set(inputView);
    inputView = null;
    msg.rgba = null; // release our reference to the input buffer as soon as it is copied into the Wasm heap

    await checkpoint(id, 'preprocess', 'Preparing the original image', 0.05);
    var origW = src.cols;
    var origH = src.rows;
    var original = snapshot(cv, t, src, 'original',
      'Original screenshot, ' + origW + ' by ' + origH + ' pixels, as it entered the processing pipeline.');
    if (original) previews.push(original);

    // Grayscale (always).
    var t0 = now();
    var gray = t.track(new cv.Mat());
    cv.cvtColor(src, gray, cv.COLOR_RGBA2GRAY);
    var grayMs = now() - t0;
    timings.preprocessMs += grayMs;
    var grayPrev = snapshot(cv, t, gray, 'grayscale',
      'Grayscale version of the screenshot, ' + origW + ' by ' + origH + ' pixels.');
    if (grayPrev) previews.push(grayPrev);

    // QR detection on the original-resolution grayscale.
    await checkpoint(id, 'qr', 'Looking for a QR code', 0.3);
    t0 = now();
    var q = detectQr(cv, t, gray);
    timings.qrMs = now() - t0;
    warnings = warnings.concat(q.warnings);
    var qrPreview = null;
    if (q.qr.status === 'found' && q.points) {
      var pts = q.points;
      var thick = Math.max(2, Math.round(Math.max(origW, origH) / 400));
      var white = new cv.Scalar(255, 255, 255, 255);
      var mark = new cv.Scalar(220, 0, 120, 255);
      // Two passes: a wide light halo, then the colored line, so it shows on dark or light areas.
      [[white, thick + 4], [mark, thick]].forEach(function (style) {
        for (var k = 0; k < 4; k++) {
          var a = (k * 2) % 8;
          var b = ((k + 1) * 2) % 8;
          cv.line(src, new cv.Point(Math.round(pts[a]), Math.round(pts[a + 1])),
            new cv.Point(Math.round(pts[b]), Math.round(pts[b + 1])), style[0], style[1]);
        }
      });
      qrPreview = snapshot(cv, t, src, 'qrOverlay',
        'Original screenshot with an outline drawn around the detected QR code.');
    }
    t.free(src); // no longer needed; reduces peak memory

    // OCR-input steps, in plan order, starting from the grayscale image.
    var cur = gray;
    for (var i = 0; i < plan.steps.length; i++) {
      var step = plan.steps[i];
      var rec = { id: step.id, params: step.params, reason: step.reason, run: step.run };
      if (step.id === 'grayscale') {
        applied.push({ id: 'grayscale', reason: step.reason, params: step.params, durationMs: Math.round(grayMs) });
        outSteps.push(rec);
        continue;
      }
      if (!step.run) { outSteps.push(rec); continue; }
      if (!isKnownStep(step.id)) {
        rec.run = false; rec.reason = 'This step is not supported by this version, so it was skipped.';
        outSteps.push(rec);
        continue;
      }
      await checkpoint(id, 'preprocess', 'Running step ' + (i + 1) + ' of ' + plan.steps.length, 0.4 + 0.4 * (i / plan.steps.length));
      t0 = now();
      var res = runStep(cv, t, step, cur);
      var dur = now() - t0;
      timings.preprocessMs += dur;
      if (res.warning) warnings.push({ code: res.warning.code, message: res.warning.message });
      if (res.out) {
        if (cur !== gray) t.free(cur);
        cur = res.out;
        var ap = { id: step.id, reason: res.reason || step.reason, durationMs: Math.round(dur) };
        if (res.params) ap.params = res.params;
        applied.push(ap);
        rec.reason = ap.reason; if (res.params) rec.params = res.params;
        outSteps.push(rec);
      } else {
        rec.run = false; rec.reason = res.skip || 'Skipped.';
        outSteps.push(rec);
      }
    }

    await checkpoint(id, 'previews', 'Preparing previews', 0.9);
    var words = applied.map(function (a) { return stepLabel(a.id); }).join(', ');
    var ocrPrev = snapshot(cv, t, cur, 'ocrInput',
      'Image prepared for text reading (' + words + '), ' + cur.cols + ' by ' + cur.rows + ' pixels.');
    if (ocrPrev) previews.push(ocrPrev);
    if (qrPreview) previews.push(qrPreview);
    // Full-resolution copy of the same OCR-input image for the page-side Tesseract step (optional
    // additive field; see worker-protocol.js). Plain pixel data, transferred, never a Mat or heap view.
    var ocrFull = snapshot(cv, t, cur, 'ocrInput', 'Full-size image prepared for text reading.', true);
    var ocrImage = ocrFull ? { width: ocrFull.width, height: ocrFull.height, rgba: ocrFull.rgba } : undefined;

    timings.preprocessMs = Math.round(timings.preprocessMs);
    timings.qrMs = Math.round(timings.qrMs);
    return {
      message: {
        type: 'result',
        id: id,
        preprocess: { plan: { steps: outSteps, chosenBy: plan.chosenBy }, applied: applied },
        previews: previews,
        ocrImage: ocrImage,
        qr: q.qr,
        warnings: warnings,
        timings: timings,
      },
      transfer: previews.map(function (p) { return p.rgba; }).concat(ocrImage ? [ocrImage.rgba] : []),
    };
  } finally {
    t.deleteAll(); // every Mat, detector and CLAHE object, on every path
  }
}

async function handleProcess(msg) {
  var id = typeof msg.id === 'string' ? msg.id : undefined;
  if (activeId !== null) {
    post({ type: 'error', id: id, code: 'PROCESSING_FAILED', message: 'The worker is already processing an image.' });
    return;
  }
  activeId = id === undefined ? '' : id;
  cancelRequested = false;
  var cv = null;
  try {
    var ready = await initOpenCV(DEFAULT_INIT_TIMEOUT_MS);
    cv = ready.cv;
    var out = await runPipeline(cv, msg);
    post(out.message, out.transfer);
  } catch (e) {
    if (e && e.isFailure) {
      post({ type: 'error', id: id, code: e.code, message: e.message });
    } else {
      post({ type: 'error', id: id, code: 'PROCESSING_FAILED', message: clip('Image processing failed (' + describeError(e, cv) + ').', MAX_TEXT) });
    }
  } finally {
    msg.rgba = null; // also on validation failure or an early error
    activeId = null;
    cancelRequested = false;
  }
}

function handleInit(msg) {
  var timeout = Number(msg.timeoutMs);
  if (!(timeout >= 1000 && timeout <= 300000)) timeout = DEFAULT_INIT_TIMEOUT_MS;
  progress(undefined, 'init', 'Loading the image engine', 0);
  initOpenCV(timeout).then(function (ready) {
    var cv = ready.cv;
    post({
      type: 'ready',
      capabilities: {
        qr: typeof cv.QRCodeDetector === 'function',
        clahe: typeof cv.CLAHE === 'function' || typeof cv.createCLAHE === 'function',
      },
    });
  }, function (e) {
    var f = e && e.isFailure ? e : new Failure('ASSET_LOAD_FAILED', clip('OpenCV could not start (' + describeError(e) + ').', MAX_TEXT));
    post({ type: 'error', code: f.code, message: f.message });
  });
}

self.onmessage = function (event) {
  var msg = event.data;
  if (!msg || typeof msg !== 'object') return;
  switch (msg.type) {
    case 'init': handleInit(msg); break;
    case 'process': handleProcess(msg); break;
    case 'cancel':
      // Only the running job can be cancelled. Honored at the next checkpoint.
      if (activeId !== null && msg.id === activeId) cancelRequested = true;
      break;
    default: break; // unknown message types are ignored
  }
};
