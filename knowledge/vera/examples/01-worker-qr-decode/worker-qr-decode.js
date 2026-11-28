// Example 01: decode a QR code from RGBA pixels inside a classic Web Worker.
// STATUS: Unverified -- not yet executed. Written from the observed API shapes in
// docs/status/2026-11-21-opencv-feasibility-evidence.md; nothing here has been run.
//
// Input message : { cmd: 'decode', width, height, buffer }   buffer = ArrayBuffer of RGBA bytes
// Output message: { status: 'found' | 'none' | 'error', value: string, error: string | null }
//   found : value is the decoded text (untrusted; keep it a plain string)
//   none  : nothing decoded, value is ''
//   error : value is '', error is a short message that never contains decoded text
// Send one decode message at a time and wait for the reply before sending the next.
//
// No DOM, no innerHTML, no network calls. opencv.js is loaded from a LOCAL bundled file.
'use strict';

// Local, bundled path, resolved against this worker's own URL. The file is NOT in the repo yet.
// Which opencv.js to vendor (and under which CSP) is undecided: see ADR-0002 (Proposed).
const OPENCV_PATH = './vendor/opencv.js';

// Placeholder limit only. Real size limits are an open question in ADR-0001.
const MAX_PIXELS = 16 * 1000 * 1000;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let cvPromise = null;

// Load OpenCV.js once. Readiness path observed in our runs: self.cv is a thenable and
// cv.then(callback) fires. The other two branches were never taken in our runs (untested).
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
          // Resolving a promise with a thenable that resolves to itself can loop; drop `then`.
          if (ready && ready.then) delete ready.then;
          resolve(ready || self.cv);
        });
      });
    } else if (typeof cv === 'function') {
      cv = await cv(); // untested branch
    } // else: plain object, rely on the Mat probe below (untested branch)

    // Wait until a Mat can really be constructed.
    const deadline = performance.now() + 60000;
    for (;;) {
      try {
        if (cv && cv.Mat) { new cv.Mat().delete(); break; }
      } catch (e) { /* runtime not ready yet */ }
      if (performance.now() > deadline) throw new Error('cv.Mat not usable within 60 s');
      await sleep(50);
    }
    return cv;
  })();
  cvPromise.catch(() => { cvPromise = null; }); // allow a retry after a failed load
  return cvPromise;
}

// Tracker: every OpenCV object goes through track(); disposeAll() runs in `finally`.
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

function decode(cv, imageData) {
  const T = makeTracker();
  try {
    const src = T.track(cv.matFromImageData(imageData));
    const gray = T.track(new cv.Mat());
    cv.cvtColor(src, gray, cv.COLOR_RGBA2GRAY);
    const detector = T.track(new cv.QRCodeDetector());
    const points = T.track(new cv.Mat());
    const out = detector.detectAndDecode(gray, points); // signature observed to work: (gray, pts)
    if (typeof out !== 'string') throw new Error('detectAndDecode returned a non-string');
    return out;
  } finally {
    T.disposeAll();
  }
}

function checkInput(d) {
  const w = d.width, h = d.height;
  if (!Number.isInteger(w) || !Number.isInteger(h) || w < 1 || h < 1) throw new Error('bad width or height');
  if (w * h > MAX_PIXELS) throw new Error('image too large');
  if (!(d.buffer instanceof ArrayBuffer) || d.buffer.byteLength !== w * h * 4) {
    throw new Error('buffer length does not match width * height * 4');
  }
}

self.onmessage = async (event) => {
  const d = event.data;
  if (!d || d.cmd !== 'decode') return;
  try {
    checkInput(d);
    const cv = await loadCv();
    const imageData = new ImageData(new Uint8ClampedArray(d.buffer), d.width, d.height);
    const value = decode(cv, imageData);
    self.postMessage(value === ''
      ? { status: 'none', value: '', error: null }
      : { status: 'found', value, error: null });
  } catch (e) {
    // OpenCV.js can throw non-Error values; keep the message short and free of decoded text.
    self.postMessage({ status: 'error', value: '', error: String((e && e.message) || e).slice(0, 200) });
  }
};
