// Example 01: load OpenCV.js in a classic Web Worker with robust readiness detection.
// STATUS: Unverified -- not yet executed. Written from the readiness shapes described in
// knowledge/vera/docs/01 and the OpenCV 5.1.0 "Using OpenCV.js" tutorial.
//
// Input message : { cmd: 'init', timeoutMs? }   timeoutMs: integer 1..120000, default 60000
// Output message: { status: 'ready' | 'error', ms: integer, version: string | null, error?: string }
//   ready : version is the OpenCV version parsed from cv.getBuildInformation(), or 'unknown'
//   error : version is null; error is one of the fixed strings
//           'bad timeout', 'script load failed', 'timeout', 'init failed'
// Only plain data is posted. No DOM, no innerHTML, no network call of our own.
// The script path is a constant, never taken from a message.
'use strict';

const OPENCV_PATH = './vendor/opencv.js'; // local file; not in the repo yet (ADR-0002)
const DEFAULT_TIMEOUT_MS = 60000;
const POLL_MS = 50;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// True only if the runtime can really build a Mat (the final readiness proof).
function isUsable(cv) {
  try {
    if (cv && typeof cv.Mat === 'function') { new cv.Mat().delete(); return true; }
  } catch (e) { /* runtime not ready yet */ }
  return false;
}

// Resolve with the usable cv object, or reject with Error('timeout').
async function waitUntilReady(timeoutMs) {
  const deadline = performance.now() + timeoutMs;
  const timeLeft = () => Math.max(0, deadline - performance.now());
  const timeout = () => new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), timeLeft()));

  let cv = self.cv;

  // Shape 1: already ready (plain object whose Mat works).
  if (isUsable(cv)) return cv;

  // Shape 2: thenable (what our earlier runs took). Drop `then` from the result,
  // otherwise resolving a promise with a thenable that returns itself can loop.
  if (cv && typeof cv.then === 'function') {
    const ready = await Promise.race([
      new Promise((resolve) => cv.then((r) => {
        if (r && r.then) delete r.then;
        resolve(r || self.cv);
      })),
      timeout(),
    ]);
    cv = ready;
  } else if (typeof cv === 'function') {
    // Shape 3: factory function returning a promise or object.
    cv = await Promise.race([Promise.resolve(cv()), timeout()]);
  } else if (cv && typeof cv === 'object') {
    // Shape 4: Emscripten-style hook. Set it, then also poll in case it already fired.
    let stop = false; // ends the backup poll once the race is over
    try {
      await Promise.race([
        new Promise((resolve) => {
          const prev = cv.onRuntimeInitialized;
          cv.onRuntimeInitialized = () => { if (typeof prev === 'function') prev(); resolve(); };
        }),
        (async () => { while (!stop && !isUsable(self.cv)) await sleep(POLL_MS); })(),
        timeout(),
      ]);
    } finally {
      stop = true;
    }
    cv = self.cv;
  }

  // Final proof for every shape, still bounded by the same deadline.
  cv = cv || self.cv;
  while (!isUsable(cv)) {
    if (timeLeft() <= 0) throw new Error('timeout');
    await sleep(POLL_MS);
    cv = self.cv && self.cv.Mat ? self.cv : cv;
  }
  return cv;
}

function readVersion(cv) {
  try {
    const m = /OpenCV\s+(\d+\.\d+\.\d+)/.exec(String(cv.getBuildInformation()));
    return m ? m[1] : 'unknown';
  } catch (e) { return 'unknown'; }
}

let loading = null; // one load per worker; repeated 'init' messages reuse it

function load(timeoutMs) {
  if (loading) return loading;
  loading = (async () => {
    try {
      importScripts(OPENCV_PATH);
    } catch (e) {
      throw new Error('script load failed');
    }
    const cv = await waitUntilReady(timeoutMs);
    return readVersion(cv);
  })();
  loading.catch(() => { loading = null; }); // allow a retry after a failure
  return loading;
}

self.onmessage = async (ev) => {
  const d = ev.data || {};
  const start = performance.now();
  const ms = () => Math.round(performance.now() - start);
  if (d.cmd !== 'init') return;
  const t = d.timeoutMs === undefined ? DEFAULT_TIMEOUT_MS : d.timeoutMs;
  if (!Number.isInteger(t) || t < 1 || t > 120000) {
    self.postMessage({ status: 'error', ms: ms(), version: null, error: 'bad timeout' });
    return;
  }
  try {
    const version = await load(t);
    self.postMessage({ status: 'ready', ms: ms(), version });
  } catch (e) {
    const msg = e && (e.message === 'timeout' || e.message === 'script load failed') ? e.message : 'init failed';
    self.postMessage({ status: 'error', ms: ms(), version: null, error: msg });
  }
};
