// Example 01: promise-based saved-results store, schema v2 (UNTESTED, not yet executed).
// ES module for a browser page. No network, no images, no OCR/QR text: codes only.
// Mirrors the real design in public/js/storage/ (db.js, schema.js). Simplified: no whitelist validation here.
// Schema: v1 = store 'savedResults' (keyPath 'id'), old shape. v2 = the store is deleted and recreated
// empty with index 'scannedAt' (a v1 record cannot be converted honestly, so it is dropped, not rewritten).

export const STORE = 'savedResults';

// Open (and migrate) the database. `version` defaults to 2; pass 1 only to simulate an old install.
export function openDb(name, version = 2, onBlocked = () => {}) {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(name, version);
    req.onupgradeneeded = (event) => {
      const db = req.result;
      const old = event.oldVersion; // 0 on a fresh install
      if (old < 1 && version >= 1) {
        db.createObjectStore(STORE, { keyPath: 'id' });
      }
      if (old < 2 && version >= 2) {
        // Runs inside the same versionchange transaction, so it is atomic: if it throws, nothing changes.
        if (db.objectStoreNames.contains(STORE)) db.deleteObjectStore(STORE); // drops every v1 record
        db.createObjectStore(STORE, { keyPath: 'id' }).createIndex('scannedAt', 'scannedAt');
      }
    };
    req.onblocked = () => onBlocked(); // waiting state, not a failure
    req.onerror = () => reject(req.error);
    req.onsuccess = () => {
      const db = req.result;
      db.onversionchange = () => db.close(); // never block a newer tab or a reset
      resolve(db);
    };
  });
}

// Resolve only at transaction 'complete'; reject with the error on error/abort.
function run(db, mode, work) {
  return new Promise((resolve, reject) => {
    let tx;
    try {
      tx = db.transaction(STORE, mode);
    } catch (e) {
      reject(e); // for example InvalidStateError if the connection is closed
      return;
    }
    let value;
    tx.oncomplete = () => resolve(value);
    tx.onerror = () => reject(tx.error || new Error('transaction error'));
    tx.onabort = () => reject(tx.error || new Error('transaction aborted'));
    value = work(tx.objectStore(STORE));
  });
}

export function saveResult(db, record) {
  return run(db, 'readwrite', (store) => { store.put(record); });
}

export function deleteResult(db, id) {
  return run(db, 'readwrite', (store) => { store.delete(id); });
}

// Newest first by scannedAt (index cursor 'prev').
export function listResults(db) {
  return new Promise((resolve, reject) => {
    const out = [];
    const tx = db.transaction(STORE, 'readonly');
    tx.oncomplete = () => resolve(out);
    tx.onerror = () => reject(tx.error);
    tx.onabort = () => reject(tx.error || new Error('transaction aborted'));
    const cursorReq = tx.objectStore(STORE).index('scannedAt').openCursor(null, 'prev');
    cursorReq.onsuccess = () => {
      const cursor = cursorReq.result;
      if (cursor) { out.push(cursor.value); cursor.continue(); }
    };
  });
}

function countAll(db) {
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE, 'readonly');
    const req = tx.objectStore(STORE).count();
    tx.oncomplete = () => resolve(req.result);
    tx.onerror = () => reject(tx.error);
    tx.onabort = () => reject(tx.error || new Error('transaction aborted'));
  });
}

function deleteDb(name) {
  return new Promise((resolve, reject) => {
    const req = indexedDB.deleteDatabase(name);
    req.onsuccess = () => resolve();
    req.onerror = () => reject(req.error);
    req.onblocked = () => {}; // all our connections are closed before this call
  });
}

// Synthetic v1-style record (old shape, only to show the migration drops it). Fictional text, reserved domain.
const oldRec = (n) => ({
  id: `old-00${n}`,
  savedAt: `2026-01-0${n}T10:00:00.000Z`,
  urls: ['https://example.test/pay'],
  ocrText: `Synthetic sample text ${n}`,
});

// Synthetic v2 record: exactly 10 keys, codes only. The id is a fixed fake UUID for a repeatable output.
const rec = (n, scannedAt) => ({
  id: `00000000-0000-4000-8000-00000000000${n}`,
  scannedAt,
  assessmentState: 'strong',
  summaryCode: 'S1',
  findingIds: ['urgency-time-limit'],
  schemaVersion: 2,
  qr: 'none',
  qrKind: null,
  caveatCodes: [],
  appVersion: '0.1.0',
});

const ids = (list) => list.map((r) => r.id.slice(-1)).join(',');

// Scripted scenario. Returns the output lines (a page or test prints them).
export async function runScenario(name = 'nexus-example-01') {
  const lines = [];
  await deleteDb(name); // clean start

  let db = await openDb(name, 1);
  lines.push(`v1 opened: version=${db.version}`);
  await saveResult(db, oldRec(1));
  await saveResult(db, oldRec(2));
  lines.push(`v1 count: ${await countAll(db)}`);
  db.close();

  db = await openDb(name, 2); // runs only the v1 -> v2 step: the old records are deleted
  const idx = [...db.transaction(STORE).objectStore(STORE).indexNames];
  lines.push(`v2 opened: version=${db.version} indexes=[${idx}]`);
  lines.push(`v2 count after migration: ${await countAll(db)}`);

  await saveResult(db, rec(1, '2026-01-01T10:00:00.000Z'));
  await saveResult(db, rec(2, '2026-01-02T10:00:00.000Z'));
  await saveResult(db, rec(3, '2026-01-03T10:00:00.000Z'));
  lines.push(`after 3 saves: ${ids(await listResults(db))}`);
  await deleteResult(db, rec(2, '').id);
  lines.push(`after delete 2: ${ids(await listResults(db))}`);

  const first = (await listResults(db))[0];
  lines.push(`record keys: ${Object.keys(first).sort().join(',')}`);

  db.close();
  await deleteDb(name);
  lines.push('cleanup: deleted');
  return lines;
}
