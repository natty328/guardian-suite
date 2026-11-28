// IndexedDB connection, schema versioning and transaction helper (owner: Nexus).
//
// Database: "scamshield", object store: "savedResults" (keyPath "id"), index "scannedAt" (schema v2).
// Only schema-v2 assessment records (see schema.js and contracts/storage.js) are ever written.
// No images, thumbnails, blobs, canvases, pixel data, file names, OCR text, QR contents or links.
//
// VERSIONS
//   1  store savedResults + index savedAt (old shape: held OCR text, QR values, links).
//   2  Option A migration (docs/storage/schema-v2-proposal.md section 4; D2 in the milestone record):
//      delete the store savedResults (and with it every v1 record) and recreate it, empty, with the
//      v2 index scannedAt. Touches ONLY this store in this database. The upgrade is one versionchange
//      transaction: if it throws or is aborted, nothing changes, v1 data stays, and the upgrade is
//      retried on the next open (code ABORTED). A fresh install runs step 1 then step 2 (harmless).
//
// HOW TO ADD A SCHEMA UPGRADE LATER
//   1. Raise DB_VERSION by one. 2. Add MIGRATIONS[n] = (db, tx) => { ... }.
//   3. Never edit or remove an older migration: a user can still be on an older version.
//   4. Any new kind of persistent user data needs Natty's approval first and a line in
//      docs/storage/inventory.md. Migrations run in order. A throw aborts and rolls back.
//
// RESET INTERACTION: while a Reset (deleteDatabase) is queued behind other open connections, a new
// open() would queue behind it and hang silently. pendingResets makes openDb() fail fast with BLOCKED
// until the delete finishes.
//
// OPEN TIMEOUT (D1): an open() queued behind a blocked upgrade or delete in another tab gets no
// "blocked" event and would wait silently. openDb() therefore gives up after OPEN_TIMEOUT_MS (5 s)
// and rejects with the existing BLOCKED error (same fixed message, no new code). The browser request
// stays queued. If it later succeeds, onsuccess sees settled = true and closes that connection, so no
// stale connection is kept. dbPromise is cleared on rejection, so the next call retries cleanly.
// Stored fields, migration steps and Reset scope are unchanged.

import { StorageError, mapError } from './errors.js';

export const DB_NAME = 'scamshield';
export const STORE_NAME = 'savedResults';
export const DB_VERSION = 2;
/** Longest openDb() waits for the browser before failing with BLOCKED (D1). */
export const OPEN_TIMEOUT_MS = 5000;

/** @type {Record<number, (db: IDBDatabase, tx: IDBTransaction) => void>} */
const MIGRATIONS = {
  1: (db) => {
    const store = db.createObjectStore(STORE_NAME, { keyPath: 'id' });
    store.createIndex('savedAt', 'savedAt', { unique: false });
  },
  // Option A (approved by Natty, D2). Deletes legacy v1 assessment records, nothing else.
  2: (db) => {
    if (db.objectStoreNames.contains(STORE_NAME)) db.deleteObjectStore(STORE_NAME);
    const store = db.createObjectStore(STORE_NAME, { keyPath: 'id' });
    store.createIndex('scannedAt', 'scannedAt', { unique: false });
  },
};

/** @param {IDBDatabase} db @param {IDBTransaction} tx @param {number} from @param {number} to */
function runMigrations(db, tx, from, to) {
  for (let v = from + 1; v <= to; v += 1) {
    const step = MIGRATIONS[v];
    if (!step) throw new Error('missing migration');
    step(db, tx);
  }
}

/** @returns {IDBFactory|null} null when missing or when merely reading it throws (storage blocked). */
export function getFactory() {
  try {
    return globalThis.indexedDB || null;
  } catch {
    return null;
  }
}

/** @type {Promise<IDBDatabase>|null} */
let dbPromise = null;

/** Number of deleteDatabase requests issued by this tab that have not finished yet (see resetAppData). */
let pendingResets = 0;
export function markResetPending() { pendingResets += 1; }
export function markResetDone() { pendingResets = Math.max(0, pendingResets - 1); }
export function isResetPending() { return pendingResets > 0; }

export function blockedError() {
  return new StorageError('BLOCKED', 'Another tab is holding the database open. Close other tabs of this app and try again.');
}

function unsupported() {
  return new StorageError('UNSUPPORTED', 'This browser does not provide local storage for this app.');
}

/** Open (or reuse) this tab's single connection. */
export function openDb() {
  if (dbPromise) return dbPromise;
  if (pendingResets > 0) return Promise.reject(blockedError());
  /** @type {Promise<IDBDatabase>} */
  const p = new Promise((resolve, reject) => {
    const factory = getFactory();
    if (!factory) {
      reject(unsupported());
      return;
    }
    let req;
    try {
      req = factory.open(DB_NAME, DB_VERSION);
    } catch (e) {
      reject(mapError(e));
      return;
    }
    let settled = false;
    // D1: a request queued behind a blocked upgrade/delete gets no blocked event. Give up after a bound.
    const timer = setTimeout(() => {
      if (settled) return;
      settled = true; // a late success below closes its connection instead of keeping it
      reject(blockedError());
    }, OPEN_TIMEOUT_MS);
    req.onupgradeneeded = (event) => {
      try {
        runMigrations(req.result, req.transaction, event.oldVersion, DB_VERSION);
      } catch {
        try { req.transaction.abort(); } catch { /* already finished */ }
      }
    };
    req.onsuccess = () => {
      const db = req.result;
      if (settled) { // we already gave up (blocked); do not leak a connection
        db.close();
        return;
      }
      settled = true;
      clearTimeout(timer);
      // Another tab is resetting or upgrading the database: let go of ours so it can proceed.
      const release = () => {
        db.close();
        if (dbPromise === p) dbPromise = null;
      };
      db.onversionchange = release;
      db.onclose = release; // browser closed it abnormally
      resolve(db);
    };
    req.onerror = () => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      reject(mapError(req.error));
    };
    req.onblocked = () => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      reject(blockedError());
    };
  });
  dbPromise = p;
  p.catch(() => { if (dbPromise === p) dbPromise = null; }); // allow a later retry
  return p;
}

/** Close this tab's connection (if any) and forget it. Never rejects. */
export async function closeDb() {
  const p = dbPromise;
  dbPromise = null;
  if (!p) return;
  try {
    (await p).close();
  } catch { /* it never opened, nothing to close */ }
}

/**
 * Run one transaction on the store and resolve only after it has committed.
 * `work(store, setResult)` issues requests; call setResult(v) to choose the resolved value.
 * Any failure rolls the transaction back and rejects with a StorageError.
 * @template T
 * @param {'readonly'|'readwrite'} mode
 * @param {(store: IDBObjectStore, setResult: (v: T) => void) => void} work
 * @returns {Promise<T|undefined>}
 */
export async function runTx(mode, work) {
  for (let attempt = 0; ; attempt += 1) {
    const db = await openDb();
    let tx;
    try {
      tx = db.transaction(STORE_NAME, mode);
    } catch (e) {
      // The connection was closed under us (another tab upgraded or reset). Reopen once.
      if (e && e.name === 'InvalidStateError' && attempt === 0) {
        await closeDb();
        continue;
      }
      throw mapError(e);
    }
    return new Promise((resolve, reject) => {
      /** @type {T|undefined} */
      let result;
      tx.oncomplete = () => resolve(result);
      tx.onabort = () => reject(mapError(tx.error || { name: 'AbortError' }));
      try {
        work(tx.objectStore(STORE_NAME), (v) => { result = v; });
      } catch (e) {
        reject(mapError(e));
        try { tx.abort(); } catch { /* already finished */ }
      }
    });
  }
}
