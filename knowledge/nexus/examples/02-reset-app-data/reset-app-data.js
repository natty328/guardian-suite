// Example 02: resetAppData() with blocked handling (UNTESTED, not yet executed).
// ES module for a browser page. No network. Synthetic data only.

// Resolves {status: 'deleted'} | {status: 'blocked'} | {status: 'error', name}.
// 'blocked' is not a failure: the request stays pending and the delete still
// completes when the other connection closes. `factory` is injectable only so
// the scenario can simulate errors; the app passes nothing.
export function resetAppData(name, factory = globalThis.indexedDB) {
  return new Promise((resolve) => {
    let req;
    try {
      req = factory.deleteDatabase(name);
    } catch (e) {
      resolve({ status: 'error', name: (e && e.name) || 'UnknownError' });
      return;
    }
    req.onsuccess = () => resolve({ status: 'deleted' });
    req.onblocked = () => resolve({ status: 'blocked' }); // later success is ignored
    req.onerror = () => resolve({
      status: 'error',
      name: (req.error && req.error.name) || 'UnknownError',
    });
  });
}

// ---- scenario helpers (not part of the app) ----

function openConn(name, closeOnVersionChange) {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(name, 1);
    req.onupgradeneeded = () => {
      // One synthetic schema v2 record (codes only; same 10 keys as public/js/storage/schema.js).
      req.result.createObjectStore('savedResults', { keyPath: 'id' }).put({
        id: '00000000-0000-4000-8000-000000000001', scannedAt: '2026-01-01T10:00:00.000Z',
        assessmentState: 'none', summaryCode: 'N1', findingIds: [], schemaVersion: 2,
        qr: 'none', qrKind: null, caveatCodes: [], appVersion: '0.1.0',
      });
    };
    req.onerror = () => reject(req.error);
    req.onsuccess = () => {
      const db = req.result;
      if (closeOnVersionChange) db.onversionchange = () => db.close();
      resolve(db);
    };
  });
}

async function listed(name) {
  const all = await indexedDB.databases(); // support UNCONFIRMED (see sources.md)
  return all.some((d) => d.name === name);
}

async function waitUntilGone(name, ms = 2000) {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    if (!(await listed(name))) return true;
    await new Promise((r) => setTimeout(r, 50));
  }
  return false;
}

// Fake factory whose deleteDatabase request fails asynchronously.
const failingRequestFactory = {
  deleteDatabase() {
    const req = { error: { name: 'UnknownError' } };
    setTimeout(() => req.onerror && req.onerror({}), 0);
    return req;
  },
};
// Fake factory that throws, like storage blocked by browser settings.
const throwingFactory = {
  deleteDatabase() { throw Object.assign(new Error('blocked'), { name: 'SecurityError' }); },
};

// Returns the output lines. Run in a fresh profile.
export async function runScenario(prefix = 'nexus-example-02') {
  const lines = [];

  // A: no other connection.
  const a = `${prefix}-a`;
  (await openConn(a, false)).close();
  let r = await resetAppData(a);
  lines.push(`A no other connection: ${JSON.stringify(r)} listed=${await listed(a)}`);

  // B: second connection with NO versionchange handler stays open.
  const b = `${prefix}-b`;
  const held = await openConn(b, false);
  r = await resetAppData(b);
  held.close(); // the pending delete can now finish
  lines.push(`B open connection, no versionchange handler: ${JSON.stringify(r)} after close gone=${await waitUntilGone(b)}`);

  // C: second connection closes itself on versionchange.
  const c = `${prefix}-c`;
  const polite = await openConn(c, true);
  r = await resetAppData(c);
  lines.push(`C open connection closes on versionchange: ${JSON.stringify(r)} listed=${await listed(c)}`);
  polite.close(); // already closed by the handler; close() again is harmless

  // D, E: simulated failures.
  r = await resetAppData('x', failingRequestFactory);
  lines.push(`D simulated request error: ${JSON.stringify(r)}`);
  r = await resetAppData('x', throwingFactory);
  lines.push(`E simulated factory throws: ${JSON.stringify(r)}`);
  return lines;
}
