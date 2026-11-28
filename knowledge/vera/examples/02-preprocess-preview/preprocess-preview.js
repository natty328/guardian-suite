// Example 02: RGBA -> grayscale -> (optional upscale) -> adaptive threshold, returning
// ImageData previews for the "Processing steps" panel.
// STATUS: Unverified -- not yet executed. cv.adaptiveThreshold and cv.resize were not in the
// API list the earlier harness checked (T1), so their presence in the 5.1.0 file is untested.
//
// Input message : { cmd: 'preprocess', width, height, buffer, options? }  buffer = RGBA ArrayBuffer
// Output message: { status: 'ok' | 'error', previews, meta, error }
//   previews.gray     : ImageData, grayscale at the ORIGINAL size
//   previews.enhanced : ImageData, thresholded at the PROCESSED size (what OCR would receive)
//   meta              : { scale, upscaled, original:{width,height}, processed:{width,height} }
// The previews are real pipeline output, not CSS or imitation effects.
//
// Same loader as example 01 (copied so each example stands alone). No DOM, no network calls.
'use strict';

const OPENCV_PATH = './vendor/opencv.js'; // local bundled file; not in the repo yet (ADR-0002)

// PLACEHOLDER defaults: not tuned, never tried on real screenshots.
const DEFAULTS = { minSide: 300, maxScale: 4, blockSize: 31, c: 10 };
const MAX_PIXELS = 16 * 1000 * 1000; // placeholder; limits are an open question in ADR-0001

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let cvPromise = null;

function loadCv() {
  if (cvPromise) return cvPromise;
  cvPromise = (async () => {
    importScripts(OPENCV_PATH);
    let cv = self.cv;
    if (cv && typeof cv.then === 'function') {
      cv = await new Promise((resolve, reject) => {
        const timer = setTimeout(() => reject(new Error('OpenCV did not become ready in 60 s')), 60000);
        cv.then((ready) => {
          clearTimeout(timer);
          if (ready && ready.then) delete ready.then;
          resolve(ready || self.cv);
        });
      });
    } else if (typeof cv === 'function') {
      cv = await cv(); // untested branch
    }
    const deadline = performance.now() + 60000;
    for (;;) {
      try { if (cv && cv.Mat) { new cv.Mat().delete(); break; } } catch (e) { /* not ready */ }
      if (performance.now() > deadline) throw new Error('cv.Mat not usable within 60 s');
      await sleep(50);
    }
    return cv;
  })();
  cvPromise.catch(() => { cvPromise = null; });
  return cvPromise;
}

function makeTracker() {
  const objects = [];
  return {
    track(o) { objects.push(o); return o; },
    disposeAll() {
      for (let i = objects.length - 1; i >= 0; i--) {
        try { if (!objects[i].isDeleted()) objects[i].delete(); } catch (e) { /* keep going */ }
      }
      objects.length = 0;
    },
  };
}

// Copy a single-channel 8-bit Mat into a new RGBA ImageData (R = G = B = value, alpha 255).
// The pixels are copied out before the Mats are deleted.
function grayToImageData(cv, gray, T) {
  const rgba = T.track(new cv.Mat());
  cv.cvtColor(gray, rgba, cv.COLOR_GRAY2RGBA);
  return new ImageData(new Uint8ClampedArray(rgba.data), rgba.cols, rgba.rows); // copy
}

function preprocessPreview(cv, imageData, options) {
  const o = Object.assign({}, DEFAULTS, options || {});
  if (!(o.blockSize > 1 && o.blockSize % 2 === 1)) throw new Error('blockSize must be odd and greater than 1');
  const T = makeTracker();
  try {
    const src = T.track(cv.matFromImageData(imageData));
    const gray = T.track(new cv.Mat());
    cv.cvtColor(src, gray, cv.COLOR_RGBA2GRAY);
    const grayPreview = grayToImageData(cv, gray, T);

    // Upscale by a whole-number factor only if the shorter side is below minSide.
    const shortSide = Math.min(gray.cols, gray.rows);
    const scale = shortSide >= o.minSide ? 1 : Math.min(o.maxScale, Math.ceil(o.minSide / shortSide));
    let work = gray;
    if (scale > 1) {
      work = T.track(new cv.Mat());
      cv.resize(gray, work, new cv.Size(gray.cols * scale, gray.rows * scale), 0, 0, cv.INTER_CUBIC);
    }

    // Input must be 8-bit, single-channel (V3). Output pixels are only 0 or 255.
    const bin = T.track(new cv.Mat());
    cv.adaptiveThreshold(work, bin, 255, cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY, o.blockSize, o.c);
    const enhancedPreview = grayToImageData(cv, bin, T);

    return {
      previews: { gray: grayPreview, enhanced: enhancedPreview },
      meta: { scale, upscaled: scale > 1,
              original: { width: gray.cols, height: gray.rows },
              processed: { width: work.cols, height: work.rows } },
    };
  } finally {
    T.disposeAll();
  }
}

self.onmessage = async (event) => {
  const d = event.data;
  if (!d || d.cmd !== 'preprocess') return;
  try {
    const w = d.width, h = d.height;
    if (!Number.isInteger(w) || !Number.isInteger(h) || w < 1 || h < 1) throw new Error('bad width or height');
    if (w * h > MAX_PIXELS) throw new Error('image too large');
    if (!(d.buffer instanceof ArrayBuffer) || d.buffer.byteLength !== w * h * 4) {
      throw new Error('buffer length does not match width * height * 4');
    }
    const cv = await loadCv();
    const r = preprocessPreview(cv, new ImageData(new Uint8ClampedArray(d.buffer), w, h), d.options);
    self.postMessage({ status: 'ok', previews: r.previews, meta: r.meta, error: null });
  } catch (e) {
    self.postMessage({ status: 'error', previews: null, meta: null, error: String((e && e.message) || e).slice(0, 200) });
  }
};
