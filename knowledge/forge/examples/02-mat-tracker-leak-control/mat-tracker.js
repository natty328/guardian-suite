// Mat-tracker test pattern with a planted-leak control, against a FAKE cv stub.
// No OpenCV needed. Plain JS, no imports.
// Run: in headless Chrome, via a minimal local page that loads this file with a
//      <script> tag from the loopback server; capture the console lines.
//      Running requires Natty's approval. (UNVERIFIED: never executed)
// Result: console lines, plus window.__matTrackerResult = { ok, exitCode } in a
//      browser. process.exitCode is set only if `process` exists (not in Chrome).

const HEAP_BYTES = 134217728; // fake, constant: stands in for a 128 MiB WASM heap

function makeFakeCv() {
  let created = 0;
  let deleted = 0;
  class Mat {
    constructor() { created++; this.gone = false; }
    delete() { if (!this.gone) { this.gone = true; deleted++; } }
  }
  return { cv: { Mat }, counts: () => ({ created, deleted }) };
}

function makeTracker() {
  const live = new Set();
  return {
    track(obj) { live.add(obj); return obj; },
    disposeAll() { for (const o of live) { o.delete(); } live.clear(); },
    liveCount() { return live.size; },
  };
}

// Correct pattern: track every creation, delete in finally.
function goodOp(cv, t, n, shouldThrow) {
  try {
    for (let i = 0; i < n; i++) t.track(new cv.Mat());
    if (shouldThrow) throw new Error("planned error");
  } finally {
    t.disposeAll();
  }
}

// Planted leak (control): same work, but the cleanup is missing.
function leakyOp(cv, t, n) {
  for (let i = 0; i < n; i++) t.track(new cv.Mat());
}

let ok = true;
function section(label, fn) {
  const { cv, counts } = makeFakeCv();
  const t = makeTracker();
  fn(cv, t);
  const c = counts();
  console.log(`${label}: created=${c.created} deleted=${c.deleted} live=${t.liveCount()}`);
  return { c, live: t.liveCount() };
}

const a = section("good op x10", (cv, t) => { for (let i = 0; i < 10; i++) goodOp(cv, t, 3, false); });
const b = section("error-path op x5", (cv, t) => {
  for (let i = 0; i < 5; i++) { try { goodOp(cv, t, 2, true); } catch (e) { /* expected */ } }
});
const heapBefore = HEAP_BYTES;
const c = section("planted leak x20", (cv, t) => leakyOp(cv, t, 20));
const heapAfter = HEAP_BYTES; // the fake Mat never touches the heap, as a roomy real heap did in T6c

console.log(`heap bytes before=${heapBefore} after=${heapAfter} growth=${heapAfter - heapBefore}`);
const heapSaw = heapAfter > heapBefore;
const trackerSaw = c.live > 0;
console.log(`heap-size check detected leak: ${heapSaw ? "yes" : "no"}`);
console.log(`tracker check detected leak: ${trackerSaw ? "yes" : "no"}`);

ok = a.live === 0 && b.live === 0 && a.c.created === a.c.deleted && b.c.created === b.c.deleted
  && trackerSaw && !heapSaw;
console.log(`self-check: ${ok ? "OK" : "NOT OK"}`);
const exitCode = ok ? 0 : 1;
if (typeof globalThis !== "undefined") globalThis.__matTrackerResult = { ok, exitCode };
if (typeof process !== "undefined") process.exitCode = exitCode;
