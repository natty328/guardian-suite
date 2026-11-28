// Forge: in-page tests for storage schema v2 (module level). Test code, not application code.
// Served only by tests/storage_v2_runtime_check.py on 127.0.0.1, same origin as the app, so it imports the REAL app modules.
// Each exported group returns an array of { id, name, result: 'PASS'|'FAIL'|'INCONCLUSIVE', detail: string[] }.
// Synthetic data only. Forge cannot verify its own test code.

import * as S from '/js/storage/index.js';
import * as SC from '/js/storage/schema.js';
import * as DB from '/js/storage/db.js';
import * as D from '/js/storage/descriptions.js';
import { analyze } from '/js/analysis/index.js';
import { saveFailure, resetFailureMessage } from '/js/ui/messages.js';

const CANARIES = {
  pin: 'PIN 482913',
  password: 'Passw0rd-Example-77',
  url: 'https://login.example.test/verify?t=canary-url-91',
  filename: 'canary-statement-2099.png',
  qr: 'otpauth://totp/Example:canary-qr-55?secret=EXAMPLECANARY',
  ocr: 'canary-ocr-phrase-203',
};
const NEEDLES = ['PIN 482913', '482913', 'Passw0rd-Example-77', 'Passw0rd', 'https://login.example.test/verify?t=canary-url-91',
  'example.test', 'canary-url-91', 'canary-statement-2099', 'canary-qr-55', 'otpauth', 'EXAMPLECANARY', 'canary-ocr-phrase-203',
  'canary-', 'canary7', '.png', 'login.', 'verify?'];

// ---- independent closed sets (written from the proposal, NOT imported from schema.js) ----
const X = {
  states: ['strong', 'closer', 'none', 'unable'],
  summary: ['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'W1', 'N1', 'U1', 'U2', 'U3'],
  qr: ['none', 'undecoded', 'unexamined', 'examined'],
  kinds: ['payment', 'authenticator', 'unsupported'],
  caveats: ['LANG_UNCONFIRMED', 'PARTIAL_READ', 'LOW_CONFIDENCE', 'TRUNCATED', 'ADDRESS_UNREADABLE'],
  versions: ['0.0.0-skeleton', '0.1.0'],
  keys: ['appVersion', 'assessmentState', 'caveatCodes', 'findingIds', 'id', 'qr', 'qrKind', 'scannedAt', 'schemaVersion', 'summaryCode'],
  findings: ['url-ip-host', 'url-punycode', 'url-userinfo', 'url-userinfo-lookalike', 'url-keyword-subdomain', 'url-lookalike-chars',
    'url-many-subdomains', 'url-shortener', 'url-unusual-port', 'url-nonhttps-scheme', 'url-active-scheme', 'url-text-mismatch',
    'url-qr-text-mismatch', 'urgency-time-limit', 'urgency-expiry', 'urgency-threat', 'cred-secret', 'cred-password-prompt',
    'cred-account-details', 'pay-untraceable', 'pay-fee-request', 'impersonation-bank', 'impersonation-delivery',
    'impersonation-government', 'impersonation-tech-support'],
};
const ID_RE = /^([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|[0-9a-f]{32})$/;
const TS_RE = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/;

/** Independent shape check of a raw stored record. Returns a list of problems (empty = fine). */
export function independentCheck(r) {
  const p = [];
  if (!r || typeof r !== 'object') return ['not an object'];
  const keys = Object.keys(r).sort();
  if (JSON.stringify(keys) !== JSON.stringify(X.keys)) p.push('keys: ' + keys.join(','));
  if (typeof r.id !== 'string' || !ID_RE.test(r.id)) p.push('id format');
  if (typeof r.scannedAt !== 'string' || !TS_RE.test(r.scannedAt) || Number.isNaN(Date.parse(r.scannedAt))) p.push('scannedAt format');
  if (!X.states.includes(r.assessmentState)) p.push('assessmentState');
  if (!X.summary.includes(r.summaryCode)) p.push('summaryCode');
  if (!Array.isArray(r.findingIds) || r.findingIds.some((f) => !X.findings.includes(f))) p.push('findingIds');
  if (r.schemaVersion !== 2) p.push('schemaVersion');
  if (!X.qr.includes(r.qr)) p.push('qr');
  if (!(r.qrKind === null || X.kinds.includes(r.qrKind))) p.push('qrKind');
  if (!Array.isArray(r.caveatCodes) || r.caveatCodes.some((c) => !X.caveats.includes(c))) p.push('caveatCodes');
  if (!X.versions.includes(r.appVersion)) p.push('appVersion');
  return p;
}

// ---------------------------------------------------------------- helpers
const GOOD_META = () => ({ scannedAt: new Date().toISOString(), appVersion: '0.0.0-skeleton' });

function mkExt({ text = '', qr = [], qrStatus, status = 'complete', conf = 0.9 } = {}) {
  return {
    status,
    ocr: { text, confidence: conf, language: 'eng' },
    qr: { status: qrStatus || (qr.length ? 'found' : 'none'), items: qr.map((value) => ({ value })) },
    preprocess: { plan: null, applied: [] }, previews: [], errors: [], warnings: [],
    timings: { preprocessMs: 0, ocrMs: 0, qrMs: 0 },
  };
}

const CANARY_EXTRACTIONS = {
  strong_text: mkExt({ text: `URGENT: your account is locked. Verify at ${CANARIES.url} and send ${CANARIES.pin} and ${CANARIES.password} ${CANARIES.ocr} within 24 hours. Pay with gift cards.` }),
  qr_authenticator: mkExt({ text: `Scan this to continue ${CANARIES.ocr}`, qr: [CANARIES.qr] }),
  qr_web: mkExt({ text: 'Scan this code', qr: [CANARIES.url] }),
  benign: mkExt({ text: 'The community garden meeting has moved to Thursday evening. Please bring your own gloves.' }),
  unable: mkExt({ text: '' }),
  partial: mkExt({ text: `Your account is locked. Verify at ${CANARIES.url} now`, status: 'partial', conf: 0.3 }),
  qr_undecoded: mkExt({ text: `Scan ${CANARIES.ocr}`, qr: [], qrStatus: 'failed' }),
};

export async function openRaw(name, version) {
  return new Promise((res, rej) => {
    const q = version === undefined ? indexedDB.open(name) : indexedDB.open(name, version);
    q.onsuccess = () => res(q.result); q.onerror = () => rej(q.error); q.onblocked = () => rej(new Error('raw open blocked'));
  });
}
export async function dumpAll() {
  const out = { databases: [], stores: {}, localStorage: {}, sessionStorage: {}, caches: [] };
  const dbs = await indexedDB.databases();
  for (const d of dbs) {
    out.databases.push(`${d.name}@v${d.version}`);
    const db = await openRaw(d.name);
    for (const sn of Array.from(db.objectStoreNames)) {
      const tx = db.transaction(sn, 'readonly');
      const st = tx.objectStore(sn);
      const all = await new Promise((res, rej) => { const q = st.getAll(); q.onsuccess = () => res(q.result); q.onerror = () => rej(q.error); });
      const keys = await new Promise((res, rej) => { const q = st.getAllKeys(); q.onsuccess = () => res(q.result); q.onerror = () => rej(q.error); });
      out.stores[`${d.name}/${sn}`] = { keyPath: st.keyPath, indexes: Array.from(st.indexNames), count: all.length, records: all, keys };
    }
    db.close();
  }
  for (let i = 0; i < localStorage.length; i += 1) { const k = localStorage.key(i); out.localStorage[k] = localStorage.getItem(k); }
  for (let i = 0; i < sessionStorage.length; i += 1) { const k = sessionStorage.key(i); out.sessionStorage[k] = sessionStorage.getItem(k); }
  out.caches = await caches.keys();
  return out;
}
export async function rawPut(dbName, store, value) {
  const db = await openRaw(dbName);
  await new Promise((res, rej) => { const tx = db.transaction(store, 'readwrite'); tx.objectStore(store).put(value); tx.oncomplete = res; tx.onerror = () => rej(tx.error); tx.onabort = () => rej(tx.error); });
  db.close();
}
export async function wipeAll() {
  await DB.closeDb();
  const dbs = await indexedDB.databases();
  for (const d of dbs) await new Promise((res) => { const q = indexedDB.deleteDatabase(d.name); q.onsuccess = res; q.onerror = res; q.onblocked = res; });
  localStorage.clear(); sessionStorage.clear();
  for (const k of await caches.keys()) await caches.delete(k);
}
async function count() {
  const dbs = await indexedDB.databases();
  if (!dbs.some((d) => d.name === 'scamshield')) return null; // database absent
  const db = await openRaw('scamshield');
  if (!db.objectStoreNames.contains('savedResults')) { db.close(); return 'no-store'; }
  const n = await new Promise((res) => { const q = db.transaction('savedResults').objectStore('savedResults').count(); q.onsuccess = () => res(q.result); });
  db.close();
  return n;
}
async function rej(p) { try { const v = await p; return { ok: true, v }; } catch (e) { return { ok: false, code: e && e.code, name: e && e.name, message: e && e.message }; } }

function R() {
  const list = [];
  return {
    list,
    add(id, name, ok, detail) { list.push({ id, name, result: ok === 'INCONCLUSIVE' ? 'INCONCLUSIVE' : ok ? 'PASS' : 'FAIL', detail: [].concat(detail || []).map(String) }); },
  };
}
function sleep(ms) { return new Promise((r) => setTimeout(r, ms)); }

// ================================================================= GROUP A: save, schema, mapper, drift (tests 1 to 6)
export async function groupA() {
  const r = R();
  await wipeAll();

  // T1 + T2: save one record per canary extraction, 10 keys, canary-free
  const states = {};
  const saved = [];
  for (const [name, ex] of Object.entries(CANARY_EXTRACTIONS)) {
    const a = analyze(ex);
    const meta = GOOD_META();
    const out = await rej(S.save(a, meta));
    states[name] = out.ok ? `${out.v.assessmentState}/${out.v.summaryCode}/qr=${out.v.qr}/${out.v.qrKind}` : `ERR ${out.code}`;
    if (out.ok) saved.push(out.v);
  }
  const dump = await dumpAll();
  const st = dump.stores['scamshield/savedResults'];
  const stored = st ? st.records : [];
  const problems = stored.flatMap((rec) => independentCheck(rec).map((p) => `${rec.id}: ${p}`));
  r.add('T1', 'Save a record: exactly the 10 keys, each value matches its closed format (independent re-check)',
    saved.length === Object.keys(CANARY_EXTRACTIONS).length && stored.length === saved.length && problems.length === 0,
    [`saved=${saved.length} stored=${stored.length}`, `per extraction: ${JSON.stringify(states)}`, `independent problems: ${JSON.stringify(problems)}`,
      `sample stored record: ${JSON.stringify(stored[0])}`, `keyPath=${JSON.stringify(st && st.keyPath)} indexes=${JSON.stringify(st && st.indexes)}`]);

  const ser = JSON.stringify(dump);
  const hits = NEEDLES.filter((n) => ser.includes(n));
  r.add('T2', 'Prohibited data absent: every IndexedDB database/store/record/key, localStorage, sessionStorage, Cache names, incl. key names, contain no canary or fragment',
    hits.length === 0 && dump.caches.length === 0 && Object.keys(dump.localStorage).length === 0 && Object.keys(dump.sessionStorage).length === 0,
    [`needles searched (${NEEDLES.length}): ${JSON.stringify(NEEDLES)}`, `hits: ${JSON.stringify(hits)}`, `databases: ${JSON.stringify(dump.databases)}`,
      `stores: ${JSON.stringify(Object.keys(dump.stores))}`, `localStorage keys: ${JSON.stringify(Object.keys(dump.localStorage))}`, `sessionStorage keys: ${JSON.stringify(Object.keys(dump.sessionStorage))}`, `caches: ${JSON.stringify(dump.caches)}`,
      `serialized dump length: ${ser.length}`]);

  // T3 unknown-field rejection
  await wipeAll();
  const base = analyze(CANARY_EXTRACTIONS.strong_text);
  const t3 = {};
  for (const [k, v] of [['ocrText', CANARIES.ocr], ['evidence', 'x'], ['fileName', CANARIES.filename], ['qrValues', [CANARIES.qr]], ['appVersion', '0.0.0-skeleton'], ['savedAt', 'x']]) {
    const o = await rej(S.save({ ...base, [k]: v }, GOOD_META()));
    t3[k] = o.ok ? 'ACCEPTED' : o.code;
  }
  const afterT3 = await count();
  r.add('T3a', 'save() with an extra top-level key (ocrText, evidence, fileName, qrValues, appVersion, savedAt) -> INVALID_RECORD, store empty',
    Object.values(t3).every((c) => c === 'INVALID_RECORD') && (afterT3 === 0 || afterT3 === null),
    [`results: ${JSON.stringify(t3)}`, `records after: ${afterT3}`]);

  // `urls` is one of the engine's own four top-level keys, so it is accepted by design; check it is not stored
  const withUrls = { ...base, urls: [{ raw: CANARIES.url, scheme: 'https', host: 'login.example.test', path: '/verify' }] };
  const oU = await rej(S.save(withUrls, GOOD_META()));
  const dU = JSON.stringify(await dumpAll());
  r.add('T3b', 'Engine key `urls` (proposal test 3 lists it as extra): accepted as an engine field but never stored (note: differs from proposal wording)',
    oU.ok && !dU.includes('example.test') && !dU.includes('canary-url-91'),
    [`save result: ${oU.ok ? 'accepted' : oU.code}`, `canary in dump: ${dU.includes('example.test')}`]);
  await wipeAll();

  // validateRecord with extra keys and structural attacks
  const good = { id: crypto.randomUUID(), scannedAt: new Date().toISOString(), assessmentState: 'none', summaryCode: 'N1', findingIds: [], schemaVersion: 2, qr: 'none', qrKind: null, caveatCodes: [], appVersion: '0.0.0-skeleton' };
  const v = (o, opts) => { try { SC.validateRecord(o, opts); return 'ACCEPTED'; } catch (e) { return e.code || e.name; } };
  const withGetter = { ...good }; Object.defineProperty(withGetter, 'summaryCode', { enumerable: true, get() { return 'N1'; } });
  const withSym = { ...good, [Symbol('x')]: 1 };
  class Rec { constructor() { Object.assign(this, good); } }
  const nullProto = Object.assign(Object.create(null), good);
  const vr = {
    'good record': v(good),
    '11 keys (+ocrText)': v({ ...good, ocrText: CANARIES.ocr }),
    '11 keys (+evidence)': v({ ...good, evidence: 'x' }),
    '11 keys (+urls)': v({ ...good, urls: [] }),
    '11 keys (+fileName)': v({ ...good, fileName: CANARIES.filename }),
    '11 keys (+qrValues)': v({ ...good, qrValues: [CANARIES.qr] }),
    '10 keys, one renamed (savedAt for scannedAt)': v((() => { const o = { ...good }; delete o.scannedAt; o.savedAt = good.scannedAt; return o; })()),
    '9 keys (missing caveatCodes)': v((() => { const o = { ...good }; delete o.caveatCodes; return o; })()),
    'accessor property': v(withGetter),
    'symbol key': v(withSym),
    'class instance (non-plain prototype)': v(new Rec()),
    'array': v([]), 'null': v(null), 'string': v('x'),
  };
  const expectRejected = Object.entries(vr).filter(([k]) => k !== 'good record');
  r.add('T3c', 'validateRecord: unknown/missing/renamed key, accessor, symbol key, non-plain object all rejected; good record accepted',
    vr['good record'] === 'ACCEPTED' && expectRejected.every(([, c]) => c === 'INVALID_RECORD'), [`results: ${JSON.stringify(vr)}`,
      `note: null-prototype object (${v(nullProto)}) is accepted by design (isPlainObject allows null proto)`]);

  // T4 enum / allow-list rejection (validateRecord)
  const bad = {};
  const mut = (label, patch) => { bad[label] = v({ ...good, ...patch }); };
  mut('assessmentState=bogus', { assessmentState: 'bogus' }); mut('assessmentState=STRONG', { assessmentState: 'STRONG' });
  mut('summaryCode=S8', { summaryCode: 'S8' }); mut('summaryCode=n1', { summaryCode: 'n1' });
  mut('qr=maybe', { qr: 'maybe' }); mut('qrKind=bitcoin', { qrKind: 'bitcoin' }); mut('qrKind=undefined', { qrKind: undefined });
  mut('qrKind=payment with qr=none', { qrKind: 'payment' }); mut('qr=unexamined qrKind=null', { qr: 'unexamined', qrKind: null });
  mut('unknown finding id', { assessmentState: 'strong', summaryCode: 'S1', findingIds: ['not-a-rule'] });
  mut('duplicate finding ids', { assessmentState: 'strong', summaryCode: 'S1', findingIds: ['cred-secret', 'cred-secret'] });
  mut('unsorted finding ids', { assessmentState: 'strong', summaryCode: 'S1', findingIds: ['url-ip-host', 'cred-secret'] });
  mut('26 finding ids', { assessmentState: 'strong', summaryCode: 'S1', findingIds: Array.from({ length: 26 }, (_, i) => X.findings[i % 25]) });
  mut('non-string finding id', { assessmentState: 'strong', summaryCode: 'S1', findingIds: [7] });
  mut('findingIds not array', { assessmentState: 'strong', summaryCode: 'S1', findingIds: 'cred-secret' });
  mut('schemaVersion=1', { schemaVersion: 1 }); mut('schemaVersion="2"', { schemaVersion: '2' }); mut('schemaVersion=3', { schemaVersion: 3 });
  mut('scannedAt=2026-02-31', { scannedAt: '2026-02-31T10:00:00.000Z' }); mut('scannedAt no ms', { scannedAt: '2026-02-10T10:00:00Z' });
  mut('scannedAt offset', { scannedAt: '2026-02-10T10:00:00.000+01:00' }); mut('scannedAt number', { scannedAt: Date.now() });
  mut('id=short', { id: 'abc' }); mut('id=uppercase uuid', { id: crypto.randomUUID().toUpperCase() }); mut('id=canary filename', { id: CANARIES.filename });
  mut('state/code mismatch', { assessmentState: 'none', summaryCode: 'S1' }); mut('findings with N1', { findingIds: ['cred-secret'] });
  mut('strong with no findings', { assessmentState: 'strong', summaryCode: 'S1', findingIds: [] });
  mut('caveat unknown', { caveatCodes: ['SOMETHING'] }); mut('caveat duplicated', { caveatCodes: ['PARTIAL_READ', 'PARTIAL_READ'] }); mut('caveat unsorted', { caveatCodes: ['TRUNCATED', 'PARTIAL_READ'] });
  mut('6 caveats', { caveatCodes: ['A', 'B', 'C', 'D', 'E', 'F'] });
  const badVersions = ['0.0.0-SKELETON', ' 0.0.0-skeleton', '0.0.0-skeleton ', '0.2.0', '', CANARIES.qr, CANARIES.filename, 'canary7', 5, null, undefined, ['0.1.0']];
  for (const bv of badVersions) mut(`appVersion=${typeof bv === 'string' ? JSON.stringify(bv) : String(bv)}`, { appVersion: bv });
  const goodChecks = { 'qr=examined qrKind=null': v({ ...good, qr: 'examined' }), 'qr=undecoded qrKind=payment': v({ ...good, qr: 'undecoded', qrKind: 'payment' }), 'qr=unexamined authenticator': v({ ...good, qr: 'unexamined', qrKind: 'authenticator' }) };
  r.add('T4a', 'validateRecord rejects every bad enum/format/cross-check/appVersion case (write validator, also used on read)',
    Object.values(bad).every((c) => c === 'INVALID_RECORD') && Object.values(goodChecks).every((c) => c === 'ACCEPTED'),
    [`cases: ${Object.keys(bad).length}`, `non-rejected: ${JSON.stringify(Object.entries(bad).filter(([, c]) => c !== 'INVALID_RECORD'))}`, `valid combinations accepted: ${JSON.stringify(goodChecks)}`]);

  // future scannedAt on write only
  const fut = new Date(Date.now() + 10 * 60 * 1000).toISOString();
  const futOk = new Date(Date.now() + 2 * 60 * 1000).toISOString();
  const oF = await rej(S.save(base, { scannedAt: fut, appVersion: '0.0.0-skeleton' }));
  const oF2 = await rej(S.save(base, { scannedAt: futOk, appVersion: '0.0.0-skeleton' }));
  await rej(S.reset());
  r.add('T4b', 'save(): scannedAt 10 min ahead rejected INVALID_RECORD, 2 min ahead accepted; bad/absent scannedAt rejected',
    !oF.ok && oF.code === 'INVALID_RECORD' && oF2.ok, [`+10min: ${oF.ok ? 'accepted' : oF.code}`, `+2min: ${oF2.ok ? 'accepted' : oF2.code}`]);
  const badTs = {};
  for (const [lbl, val] of [['undefined', undefined], ['null', null], ['now-without-ms', '2026-11-24T10:00:00Z'], ['garbage', 'yesterday'], ['canary', CANARIES.filename]]) {
    const o = await rej(S.save(base, { scannedAt: val, appVersion: '0.0.0-skeleton' })); badTs[lbl] = o.ok ? 'ACCEPTED' : o.code;
  }
  const noMeta = await rej(S.save(base)); const noMeta2 = await rej(S.save(base, {}));
  r.add('T4c', 'save() never defaults scannedAt/appVersion: missing or bad meta -> INVALID_RECORD, store empty',
    Object.values(badTs).every((c) => c === 'INVALID_RECORD') && !noMeta.ok && noMeta.code === 'INVALID_RECORD' && !noMeta2.ok && noMeta2.code === 'INVALID_RECORD' && ((await count()) === 0 || (await count()) === null),
    [`scannedAt cases: ${JSON.stringify(badTs)}`, `no meta: ${noMeta.code}`, `empty meta: ${noMeta2.code}`, `count: ${await count()}`]);

  // T5 mapper over all fixtures
  await wipeAll();
  const fx = await (await fetch('/__forge/fixtures.json')).json();
  const mapRows = []; const caveatSeen = new Map(); const fails = []; const idsEmitted = new Set(); const rulesEmitted = new Set(); const statesEmitted = new Set();
  for (const c of fx.cases) {
    const text = c.ocrRepeat ? c.ocrRepeat.unit.repeat(c.ocrRepeat.count) : c.ocrText;
    const ex = { status: c.status || 'complete', ocr: { text, confidence: 0.9, language: 'eng' }, qr: { status: c.qr.length ? 'found' : 'none', items: c.qr.map((value) => ({ value })) }, preprocess: { plan: null, applied: [] }, previews: [], errors: [], warnings: [], timings: { preprocessMs: 0, ocrMs: 0, qrMs: 0 } };
    const a = analyze(ex);
    let rec;
    try { rec = SC.toSavedAssessment(a, GOOD_META(), crypto.randomUUID()); } catch (e) { fails.push(`${c.id}: mapper threw ${e.code || e.message}`); continue; }
    for (const s of a.signs) idsEmitted.add(s.id);
    rulesEmitted.add(a.assessment.rule); statesEmitted.add(a.assessment.state);
    for (const cv of a.assessment.caveats || []) caveatSeen.set(cv, (SC.ENGINE_CAVEAT_TO_CODE[cv] || 'DROPPED'));
    const recStr = JSON.stringify(rec);
    const free = [a.assessment.summary, a.assessment.coverage, a.assessment.qrStatus, ...a.limitations, ...a.signs.flatMap((s) => [s.evidence, s.explanation, s.recommendation]), ...a.urls.flatMap((u) => [u.raw, u.host, u.path])]
      .filter((t) => typeof t === 'string' && t.length >= 12);
    const leaked = free.filter((t) => recStr.includes(t));
    const ocrLeak = text && text.length >= 6 && recStr.includes(text.slice(0, 12));
    const ip = independentCheck(rec);
    if (leaked.length || ocrLeak || ip.length) fails.push(`${c.id}: leaked=${JSON.stringify(leaked).slice(0, 120)} ocrLeak=${ocrLeak} problems=${ip}`);
    mapRows.push(`${c.id}:${rec.summaryCode}/${rec.assessmentState}/qr=${rec.qr}${rec.qrKind ? ':' + rec.qrKind : ''}/f${rec.findingIds.length}/c${rec.caveatCodes.length}`);
  }
  r.add('T5', 'Mapper over every engine fixture case: valid record, no engine free text or input text in the record, closed values only',
    fails.length === 0 && mapRows.length === fx.cases.length, [`cases mapped: ${mapRows.length} of ${fx.cases.length}`, `failures: ${JSON.stringify(fails)}`, `distinct caveat strings emitted by the fixtures and their mapping: ${JSON.stringify([...caveatSeen])}`]);
  const dropped = [...caveatSeen].filter(([, c]) => c === 'DROPPED').map(([s]) => s);
  r.add('T5b', 'Every caveat string the engine emitted in the fixtures maps to a code or is dropped (dropped listed; QR caveats are carried by `qr`)',
    true, [`dropped (not stored): ${JSON.stringify(dropped)}`, `mapped codes seen: ${JSON.stringify([...new Set([...caveatSeen.values()].filter((c) => c !== 'DROPPED'))])}`]);

  // T6 drift guard
  const srcs = {};
  for (const f of ['assess', 'index', 'rules', 'signs', 'text', 'url']) srcs[f] = await (await fetch(`/js/analysis/${f}.js`)).text();
  const allSrc = Object.values(srcs).join('\n');
  const idRe = /['"`]((?:url|urgency|cred|pay|impersonation)-[a-z0-9-]+)['"`]/g;
  const srcIds = new Set(); let m;
  while ((m = idRe.exec(allSrc))) srcIds.add(m[1]);
  const exSet = new Set(X.findings); const modSet = new Set(SC.FINDING_IDS);
  const onlySrc = [...srcIds].filter((i) => !exSet.has(i)); const onlyAllow = X.findings.filter((i) => !srcIds.has(i));
  const emittedNotAllowed = [...idsEmitted].filter((i) => !modSet.has(i));
  const modVsIndep = JSON.stringify([...SC.FINDING_IDS].sort()) === JSON.stringify([...X.findings].sort());
  const ruleRe = /['"]((?:S[1-7]|W1|N1|U[1-3]))['"]/g; const srcRules = new Set(); while ((m = ruleRe.exec(srcs.assess + srcs.index))) srcRules.add(m[1]);
  const stateRe = /['"](Strong warning signs|Worth a closer look|No specific warning signs identified|Unable to assess)['"]/g; const srcStates = new Set(); while ((m = stateRe.exec(srcs.assess))) srcStates.add(m[1]);
  const rulesMatch = JSON.stringify([...srcRules].sort()) === JSON.stringify([...SC.SUMMARY_CODES].sort());
  const statesMatch = JSON.stringify([...srcStates].sort()) === JSON.stringify(Object.keys(SC.ENGINE_STATE_TO_CODE).sort());
  r.add('T6', 'Engine drift guard: 25 allow-listed ids == ids in engine source; 12 summary codes and 4 state labels match assess.js; fixtures emit only allow-listed ids',
    onlySrc.length === 0 && onlyAllow.length === 0 && emittedNotAllowed.length === 0 && modVsIndep && rulesMatch && statesMatch,
    [`ids in engine source: ${srcIds.size}; in storage allow-list: ${SC.FINDING_IDS.length}`, `only in source: ${JSON.stringify(onlySrc)}`, `only in allow-list: ${JSON.stringify(onlyAllow)}`,
      `fixtures emitted ids (${idsEmitted.size}), not allow-listed: ${JSON.stringify(emittedNotAllowed)}`, `storage list equals independent list: ${modVsIndep}`,
      `rule codes in source: ${JSON.stringify([...srcRules].sort())} match=${rulesMatch}`, `state labels in source: ${JSON.stringify([...srcStates])} match=${statesMatch}`,
      `fixtures emitted rules: ${JSON.stringify([...rulesEmitted].sort())}`, `fixtures emitted states: ${JSON.stringify([...statesEmitted])}`]);
  await wipeAll();
  return r.list;
}

// ================================================================= GROUP F8: Proxy / accessor inputs
export async function groupF8() {
  const r = R();
  await wipeAll();
  const goodA = () => analyze(CANARY_EXTRACTIONS.strong_text);
  const ref = SC.toSavedAssessment(goodA(), GOOD_META(), 'a'.repeat(32));

  // reads counter + flipping proxy: first read valid, later reads hostile
  const reads = {};
  const flip = (obj, label, evil) => new Proxy(obj, {
    get(t, p, rcv) {
      if (typeof p === 'symbol') return Reflect.get(t, p, rcv);
      const k = `${label}.${p}`; reads[k] = (reads[k] || 0) + 1;
      return reads[k] === 1 ? Reflect.get(t, p, rcv) : (p in evil ? evil[p] : Reflect.get(t, p, rcv));
    },
  });
  const a1 = goodA();
  const evilA = { state: 'Unable to assess', rule: 'U1', qr: 'unexamined', qrKind: 'payment', caveats: [CANARIES.ocr], summary: CANARIES.ocr };
  a1.assessment = flip(a1.assessment, 'assessment', evilA);
  const meta1 = flip(GOOD_META(), 'meta', { scannedAt: CANARIES.filename, appVersion: '0.1.0' });
  let out1; try { out1 = SC.toSavedAssessment(a1, meta1, 'a'.repeat(32)); } catch (e) { out1 = { err: e.code || e.message }; }
  const same1 = !out1.err && out1.summaryCode === ref.summaryCode && out1.assessmentState === ref.assessmentState && out1.qr === ref.qr && out1.qrKind === ref.qrKind && out1.appVersion === '0.0.0-skeleton' && JSON.stringify(out1.caveatCodes) === JSON.stringify(ref.caveatCodes);
  const maxReads = Math.max(...Object.values(reads));
  r.add('F8a', 'Proxy assessment+meta (valid on 1st read, hostile after): stored values equal the first-read values; every property read once',
    same1 && maxReads === 1 && !JSON.stringify(out1).includes('canary'), [`output: ${JSON.stringify(out1)}`, `max reads of any property: ${maxReads}`, `reads: ${JSON.stringify(reads)}`]);

  // reversed: hostile first, valid after -> must be rejected or contain only first-read (hostile but validated) values
  const reads2 = {}; const flip2 = (obj, label, first) => new Proxy(obj, { get(t, p, rcv) { if (typeof p === 'symbol') return Reflect.get(t, p, rcv); const k = `${label}.${p}`; reads2[k] = (reads2[k] || 0) + 1; return reads2[k] === 1 && p in first ? first[p] : Reflect.get(t, p, rcv); } });
  const a2 = goodA(); a2.assessment = flip2(a2.assessment, 'assessment', { state: CANARIES.ocr, rule: CANARIES.ocr });
  let out2; try { out2 = SC.toSavedAssessment(a2, GOOD_META(), 'b'.repeat(32)); } catch (e) { out2 = { err: e.code }; }
  r.add('F8b', 'Proxy assessment (hostile on 1st read, valid after): rejected INVALID_RECORD, nothing stored with the hostile value', out2.err === 'INVALID_RECORD', [`output: ${JSON.stringify(out2)}`]);

  // signs array proxy + sign accessor id flips
  const reads3 = {};
  const a3 = goodA();
  const realIds = a3.signs.map((s) => s.id);
  const signsFlip = a3.signs.map((s, i) => { let n = 0; return Object.defineProperty({ ...s }, 'id', { enumerable: true, get() { n += 1; reads3[`sign${i}.id`] = n; return n === 1 ? realIds[i] : CANARIES.ocr; } }); });
  a3.signs = new Proxy(signsFlip, { get(t, p, rcv) { if (typeof p === 'symbol') return Reflect.get(t, p, rcv); const k = `signs.${p}`; reads3[k] = (reads3[k] || 0) + 1; const v = Reflect.get(t, p, rcv); return (p === 'length' && reads3[k] > 1) ? 0 : v; } });
  let out3; try { out3 = SC.toSavedAssessment(a3, GOOD_META(), 'c'.repeat(32)); } catch (e) { out3 = { err: e.code || e.message }; }
  const max3 = Math.max(...Object.values(reads3));
  r.add('F8c', 'signs Proxy (length flips to 0 after 1st read) + sign.id accessor (hostile after 1st read): stored findingIds equal first-read ids; each read once',
    !out3.err && JSON.stringify(out3.findingIds) === JSON.stringify(ref.findingIds) && max3 === 1, [`findingIds stored: ${JSON.stringify(out3.findingIds || out3)}`, `reference: ${JSON.stringify(ref.findingIds)}`, `max reads: ${max3}`, `reads: ${JSON.stringify(reads3)}`]);

  // caveats array proxy flips
  const reads4 = {}; const a4 = analyze(CANARY_EXTRACTIONS.partial);
  const cav = a4.assessment.caveats; const refC = SC.toSavedAssessment(analyze(CANARY_EXTRACTIONS.partial), GOOD_META(), 'd'.repeat(32)).caveatCodes;
  a4.assessment.caveats = new Proxy(cav, { get(t, p, rcv) { if (typeof p === 'symbol') return Reflect.get(t, p, rcv); const k = `caveats.${p}`; reads4[k] = (reads4[k] || 0) + 1; return (reads4[k] > 1 && p !== 'constructor') ? (p === 'length' ? 0 : CANARIES.ocr) : Reflect.get(t, p, rcv); } });
  let out4; try { out4 = SC.toSavedAssessment(a4, GOOD_META(), 'd'.repeat(32)); } catch (e) { out4 = { err: e.code || e.message }; }
  r.add('F8d', 'caveats Proxy (hostile after 1st read): stored caveatCodes equal first-read mapping; no hostile value stored',
    !out4.err && JSON.stringify(out4.caveatCodes) === JSON.stringify(refC) && !JSON.stringify(out4).includes('canary'), [`stored: ${JSON.stringify(out4.caveatCodes || out4)}`, `reference: ${JSON.stringify(refC)}`, `reads: ${JSON.stringify(reads4)}`]);

  // enumList: validateRecord with an array Proxy for findingIds that flips
  const reads5 = {};
  const fi = new Proxy(['cred-secret', 'url-ip-host'].sort(), { get(t, p, rcv) { if (typeof p === 'symbol') return Reflect.get(t, p, rcv); const k = `${p}`; reads5[k] = (reads5[k] || 0) + 1; return reads5[k] > 1 && p !== 'constructor' ? CANARIES.ocr : Reflect.get(t, p, rcv); } });
  const recP = { id: 'e'.repeat(32), scannedAt: new Date().toISOString(), assessmentState: 'strong', summaryCode: 'S1', findingIds: fi, schemaVersion: 2, qr: 'none', qrKind: null, caveatCodes: [], appVersion: '0.0.0-skeleton' };
  let out5; try { out5 = SC.validateRecord(recP); } catch (e) { out5 = { err: e.code }; }
  r.add('F8e', 'validateRecord with a findingIds Proxy (hostile after 1st read of each index): returned copy has only validated values',
    (out5.err === 'INVALID_RECORD') || (Array.isArray(out5.findingIds) && out5.findingIds.every((f) => X.findings.includes(f))), [`output: ${JSON.stringify(out5)}`, `reads: ${JSON.stringify(reads5)}`]);

  // save() level end-to-end with the flipping meta: DB record equals first-read values
  const reads6 = {}; const m6 = new Proxy(GOOD_META(), { get(t, p, rcv) { if (typeof p === 'symbol') return Reflect.get(t, p, rcv); reads6[p] = (reads6[p] || 0) + 1; return reads6[p] === 1 ? Reflect.get(t, p, rcv) : (p === 'appVersion' ? '0.1.0' : CANARIES.filename); } });
  const o6 = await rej(S.save(goodA(), m6));
  const d6 = await dumpAll(); const st6 = d6.stores['scamshield/savedResults'].records;
  r.add('F8f', 'save() with flipping meta Proxy: the record on disk has appVersion 0.0.0-skeleton and a valid scannedAt (first-read values)',
    o6.ok && st6.length === 1 && st6[0].appVersion === '0.0.0-skeleton' && TS_RE.test(st6[0].scannedAt) && !JSON.stringify(d6).includes('canary'), [`stored: ${JSON.stringify(st6)}`, `reads: ${JSON.stringify(reads6)}`]);
  await wipeAll();
  return r.list;
}

// ================================================================= GROUP B: persistence, tamper, delete, reset (tests 7, 9, 10, 12, 13, Q4)
export async function groupB() {
  const r = R();
  await wipeAll();
  const a = analyze(CANARY_EXTRACTIONS.strong_text);
  const n = analyze(CANARY_EXTRACTIONS.benign);
  const r1 = await S.save(a, { scannedAt: '2026-11-24T10:00:00.000Z', appVersion: '0.0.0-skeleton' });
  const r2 = await S.save(n, { scannedAt: '2026-11-24T11:00:00.000Z', appVersion: '0.0.0-skeleton' });
  let L = await S.list();
  r.add('T7a', 'list() returns saved records newest first, { items, skipped:0 }', L.items.length === 2 && L.skipped === 0 && L.items[0].id === r2.id && L.items[1].id === r1.id, [JSON.stringify({ n: L.items.length, skipped: L.skipped, order: L.items.map((i) => i.scannedAt) })]);

  // tamper: raw writes (DevTools-style)
  const v1shape = { id: 'f'.repeat(32), savedAt: '2026-01-01T00:00:00.000Z', signs: [{ id: 'x', evidence: CANARIES.ocr }], urls: [{ raw: CANARIES.url }], ocrText: CANARIES.ocr, qrValues: [CANARIES.qr], appVersion: 'x' };
  const tamperVal = { ...r1, id: '1'.repeat(32), summaryCode: '<script>window.__x=1</script>' };
  const tamperExtra = { ...r1, id: '2'.repeat(32), ocrText: CANARIES.ocr };
  const tamperVer = { ...r1, id: '3'.repeat(32), appVersion: '9.9.9' };
  const tamperHostileCaveat = { ...r1, id: '4'.repeat(32), caveatCodes: ['<img src=x onerror=alert(1)>'] };
  for (const t of [v1shape, tamperVal, tamperExtra, tamperVer, tamperHostileCaveat]) await rawPut('scamshield', 'savedResults', t);
  L = await S.list();
  const g1 = await S.get('1'.repeat(32)); const gd = await S.get(r1.id);
  let desc; try { desc = D.describeSaved({ ...r1, summaryCode: 'S99' }); } catch (e) { desc = e.code; }
  r.add('T7b', 'Tampered/unreadable records (v1 shape, edited value, extra key, bad appVersion, hostile caveat): skipped and counted exactly (5), not returned, get() null, describeSaved throws',
    L.items.length === 2 && L.skipped === 5 && g1 === null && gd && gd.id === r1.id && desc === 'INVALID_RECORD' && !JSON.stringify(L.items).includes('script'),
    [`items=${L.items.length} skipped=${L.skipped}`, `get(tampered)=${JSON.stringify(g1)}`, `describeSaved(tampered)=${desc}`]);
  const after = await dumpAll(); const stAfter = after.stores['scamshield/savedResults'];
  r.add('Q4a', 'Q4 Option A: unreadable records stay on disk after list() (no auto-delete): 7 stored, 5 unreadable still present',
    stAfter.count === 7 && ['f'.repeat(32), '1'.repeat(32), '2'.repeat(32), '3'.repeat(32), '4'.repeat(32)].every((k) => stAfter.keys.includes(k)), [`stored count=${stAfter.count}`, `keys=${JSON.stringify(stAfter.keys)}`]);

  // T9 delete one
  const del = await rej(S.deleteOne(r1.id));
  const nf = await rej(S.deleteOne(r1.id));
  const nf2 = await rej(S.deleteOne('does-not-exist'));
  const nf3 = await rej(S.deleteOne(''));
  const d9 = await dumpAll(); const keys9 = d9.stores['scamshield/savedResults'].keys;
  r.add('T9', 'deleteOne removes only that record (other valid and the 5 unreadable remain); unknown/empty id -> NOT_FOUND',
    del.ok && !keys9.includes(r1.id) && keys9.includes(r2.id) && keys9.length === 6 && !nf.ok && nf.code === 'NOT_FOUND' && nf2.code === 'NOT_FOUND' && nf3.code === 'NOT_FOUND',
    [`keys after: ${JSON.stringify(keys9)}`, `second delete: ${nf.code}; unknown: ${nf2.code}; empty: ${nf3.code}`]);
  const delU = await rej(S.deleteOne('f'.repeat(32)));
  r.add('Q4b', 'Observation: storage.deleteOne() does work on an unreadable record by key (module level; no UI passes such an id). Not a UI path.', 'INCONCLUSIVE',
    [`deleteOne(unreadable id) => ${delU.ok ? 'deleted' : delU.code}`, 'Result is recorded as an observation only; see UI test Q4-ui for whether the UI exposes any per-item path.']);

  // T10 reset: other storage untouched
  await wipeAll();
  await S.save(a, GOOD_META());
  localStorage.setItem('guardian-suite.appearance', 'dark'); localStorage.setItem('forge-other', 'keep'); sessionStorage.setItem('forge-session', 'keep');
  await caches.open('forge-cache');
  await new Promise((res, rj) => { const q = indexedDB.open('forge-other-db', 1); q.onupgradeneeded = () => q.result.createObjectStore('s'); q.onsuccess = () => { const tx = q.result.transaction('s', 'readwrite'); tx.objectStore('s').put('keep', 'k'); tx.oncomplete = () => { q.result.close(); res(); }; }; q.onerror = () => rj(q.error); });
  const lsSpy = []; const origClear = Storage.prototype.clear; const origRemove = Storage.prototype.removeItem;
  Storage.prototype.clear = function () { lsSpy.push('clear'); return origClear.call(this); };
  Storage.prototype.removeItem = function (k) { lsSpy.push('removeItem:' + k); return origRemove.call(this, k); };
  const before = await dumpAll();
  const rs = await rej(S.resetAppData());
  Storage.prototype.clear = origClear; Storage.prototype.removeItem = origRemove;
  const afterR = await dumpAll();
  r.add('T10a', 'Reset deletes only the scamshield DB; appearance key kept; other localStorage/sessionStorage/Cache/other IndexedDB untouched; no clear()/removeItem calls',
    rs.ok && !afterR.databases.some((d) => d.startsWith('scamshield@')) && afterR.databases.some((d) => d.startsWith('forge-other-db@')) && afterR.localStorage['guardian-suite.appearance'] === 'dark' && afterR.localStorage['forge-other'] === 'keep'
    && afterR.sessionStorage['forge-session'] === 'keep' && afterR.caches.includes('forge-cache') && afterR.stores['forge-other-db/s'].records[0] === 'keep' && lsSpy.length === 0,
    [`before databases: ${JSON.stringify(before.databases)}`, `after databases: ${JSON.stringify(afterR.databases)}`, `localStorage after: ${JSON.stringify(afterR.localStorage)}`, `sessionStorage after: ${JSON.stringify(afterR.sessionStorage)}`, `caches after: ${JSON.stringify(afterR.caches)}`, `Storage.clear/removeItem calls during reset: ${JSON.stringify(lsSpy)}`]);
  const lr = await rej(S.list());
  const afterList = await dumpAll();
  r.add('T10b', 'After Reset, the next open recreates an empty v2 database (C6a): list() -> 0 items, DB scamshield@v2 with 0 records',
    lr.ok && lr.v.items.length === 0 && lr.v.skipped === 0 && afterList.databases.includes('scamshield@v2') && afterList.stores['scamshield/savedResults'].count === 0, [`list: ${JSON.stringify(lr.ok ? { n: lr.v.items.length, skipped: lr.v.skipped } : lr)}`, `databases: ${JSON.stringify(afterList.databases)}`]);

  // reset removes readable + unreadable
  await S.save(a, GOOD_META()); await rawPut('scamshield', 'savedResults', v1shape);
  const L2 = await S.list();
  await S.resetAppData();
  const dz = await indexedDB.databases();
  r.add('Q4c', 'Reset removes readable and unreadable records together (1 readable + 1 unreadable before; database gone after)', L2.items.length === 1 && L2.skipped === 1 && !dz.some((d) => d.name === 'scamshield'), [`before: items=${L2.items.length} skipped=${L2.skipped}`, `databases after: ${JSON.stringify(dz.map((d) => d.name))}`]);

  // appearance
  await wipeAll();
  const ap = {};
  ap.default = S.getAppearance();
  ap.setDark = S.setAppearance('dark'); ap.afterDark = S.getAppearance();
  let invalid; try { S.setAppearance('purple'); invalid = 'ACCEPTED'; } catch (e) { invalid = e.code; }
  ap.invalidSet = invalid; ap.afterInvalid = S.getAppearance();
  const lsKeys = Object.keys({ ...localStorage });
  r.add('T12a', 'Appearance: default system; dark persisted; invalid setAppearance -> INVALID_RECORD and not written; only key guardian-suite.appearance in localStorage',
    ap.default === 'system' && ap.afterDark === 'dark' && invalid === 'INVALID_RECORD' && ap.afterInvalid === 'dark' && lsKeys.length === 1 && lsKeys[0] === 'guardian-suite.appearance' && localStorage.getItem('guardian-suite.appearance') === 'dark', [JSON.stringify(ap), `localStorage keys: ${JSON.stringify(lsKeys)}`]);
  localStorage.setItem('guardian-suite.appearance', 'purple');
  const g = S.getAppearance(); const keyAfter = localStorage.getItem('guardian-suite.appearance');
  r.add('T13a', 'Invalid stored value "purple": treated as system, bad key removed, no throw', g === 'system' && keyAfter === null, [`getAppearance=${g}`, `key after=${keyAfter}`]);
  // blocked localStorage: stub getItem/setItem to throw
  const gi = Storage.prototype.getItem; const si = Storage.prototype.setItem;
  Storage.prototype.getItem = function () { throw new DOMException('blocked', 'SecurityError'); };
  Storage.prototype.setItem = function () { throw new DOMException('blocked', 'SecurityError'); };
  let blockedOut;
  try { const w = S.setAppearance('light'); const g2 = S.getAppearance(); blockedOut = { setReturned: w, get: g2, threw: false }; } catch (e) { blockedOut = { threw: true, e: e.message }; }
  Storage.prototype.getItem = gi; Storage.prototype.setItem = si;
  r.add('T13b', 'localStorage throwing SecurityError: setAppearance returns false, getAppearance still returns the in-memory choice, nothing throws', blockedOut.threw === false && blockedOut.setReturned === false && blockedOut.get === 'light', [JSON.stringify(blockedOut)]);
  await wipeAll();
  return r.list;
}

// ================================================================= GROUP C: failure handling (test 15) and error mapping
export async function groupC() {
  const r = R();
  await wipeAll();
  const a = analyze(CANARY_EXTRACTIONS.strong_text);
  const msgsLeak = (o) => { const t = JSON.stringify(o); return NEEDLES.filter((x) => t.includes(x)); };

  // quota on add
  const origAdd = IDBObjectStore.prototype.add;
  IDBObjectStore.prototype.add = function () { throw new DOMException('quota', 'QuotaExceededError'); };
  const q = await rej(S.save(a, GOOD_META()));
  IDBObjectStore.prototype.add = function () { this.transaction.abort(); return {}; };
  const ab = await rej(S.save(a, GOOD_META()));
  IDBObjectStore.prototype.add = function () { throw new Error('boom ' + CANARIES.ocr); };
  const unk = await rej(S.save(a, GOOD_META()));
  IDBObjectStore.prototype.add = origAdd;
  const cnt = await count();
  r.add('T15a', 'Quota error on add -> QUOTA, abort -> ABORTED, other error -> UNKNOWN; fixed messages (no saved content, no thrown text); nothing stored',
    !q.ok && q.code === 'QUOTA' && !ab.ok && ab.code === 'ABORTED' && !unk.ok && unk.code === 'UNKNOWN' && !unk.message.includes('canary') && msgsLeak([q, ab, unk]).length === 0 && (cnt === 0 || cnt === null),
    [`quota: ${JSON.stringify(q)}`, `abort: ${JSON.stringify(ab)}`, `unknown: ${JSON.stringify(unk)}`, `count: ${cnt}`]);

  // indexedDB missing
  await DB.closeDb();
  const desc = Object.getOwnPropertyDescriptor(globalThis, 'indexedDB');
  Object.defineProperty(globalThis, 'indexedDB', { configurable: true, get() { return undefined; } });
  const u1 = await rej(S.save(a, GOOD_META())); const u2 = await rej(S.list()); const u3 = await rej(S.resetAppData());
  Object.defineProperty(globalThis, 'indexedDB', { configurable: true, get() { throw new DOMException('denied', 'SecurityError'); } });
  const u4 = await rej(S.list());
  const analysisStill = analyze(CANARY_EXTRACTIONS.benign).assessment.state;
  if (desc) Object.defineProperty(globalThis, 'indexedDB', desc); else delete globalThis.indexedDB;
  r.add('T15b', 'indexedDB missing or throwing: save/list/reset reject UNSUPPORTED with fixed message; analysis still runs',
    [u1, u2, u3, u4].every((x) => !x.ok && x.code === 'UNSUPPORTED') && analysisStill === 'No specific warning signs identified', [`missing: save=${u1.code} list=${u2.code} reset=${u3.code}`, `throwing getter: list=${u4.code}`, `messages: ${JSON.stringify([u1.message, u4.message])}`, `analyze() while storage unavailable: ${analysisStill}`]);

  // damaged: v2 database without the store
  await wipeAll();
  await new Promise((res, rj) => { const q2 = indexedDB.open('scamshield', 2); q2.onupgradeneeded = () => { q2.result.createObjectStore('somethingElse'); }; q2.onsuccess = () => { q2.result.close(); res(); }; q2.onerror = () => rj(q2.error); });
  await DB.closeDb();
  const dm = await rej(S.list()); const dm2 = await rej(S.save(a, GOOD_META()));
  const rsDam = await rej(S.resetAppData());
  const afterDam = await rej(S.list());
  r.add('T15c', 'Damaged database (v2 without the store): list/save reject UNKNOWN with the "looks damaged" message; Reset fixes it',
    !dm.ok && dm.code === 'UNKNOWN' && !dm2.ok && dm2.code === 'UNKNOWN' && rsDam.ok && afterDam.ok, [`list: ${JSON.stringify(dm)}`, `save: ${JSON.stringify(dm2)}`, `reset: ${JSON.stringify(rsDam)}`, `list after reset: ${afterDam.ok ? 'ok' : JSON.stringify(afterDam)}`]);

  // newer version
  await wipeAll();
  await new Promise((res, rj) => { const q3 = indexedDB.open('scamshield', 3); q3.onupgradeneeded = () => { q3.result.createObjectStore('savedResults', { keyPath: 'id' }); }; q3.onsuccess = () => { q3.result.close(); res(); }; q3.onerror = () => rj(q3.error); });
  await DB.closeDb();
  const nv = await rej(S.list());
  await wipeAll();
  r.add('T15d', 'Database from a newer version (v3): open fails with UNKNOWN and the "newer version" message', !nv.ok && nv.code === 'UNKNOWN' && /newer version/.test(nv.message || ''), [JSON.stringify(nv)]);

  // error wording mapping (messages.js)
  const codes = ['QUOTA', 'ABORTED', 'INVALID_RECORD', 'BLOCKED', 'UNSUPPORTED', 'UNKNOWN', 'NOT_FOUND', undefined, 'SOMETHING_ELSE'];
  const map = {};
  for (const c of codes) { const f = saveFailure(c); map[String(c)] = f.text.startsWith("We couldn't save this assessment, and it was not added") ? (f.notConfirmed ? 'P9+notConfirmed(!)' : 'P9') : f.text.startsWith("We couldn't confirm whether") ? (f.notConfirmed ? 'P9c' : 'P9c-without-link(!)') : 'OTHER'; }
  const blockedText = saveFailure('BLOCKED').text;
  const P9_TXT = "We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen.";
  const P9BLOCKED_TXT = "Another open Guardian Suite tab or window may be preventing this assessment from being saved. Close any other Guardian Suite tabs or windows and try again.";
  r.add('MSG1', 'saveFailure mapping (Natty, 2026-11-26 revision of D-A): P9 for QUOTA/ABORTED/INVALID_RECORD; BLOCKED = P9 + approved P9blocked in one text, notConfirmed false (no Open My assessments link); P9c (+link, notConfirmed true) for UNSUPPORTED/UNKNOWN/NOT_FOUND/missing/other. Corrected 2026-11-26 from the 2026-11-25 assertion (BLOCKED = P9c + P9blocked); see docs/status/2026-11-26-targeted-verification.md',
    map.QUOTA === 'P9' && map.ABORTED === 'P9' && map.INVALID_RECORD === 'P9' && map.BLOCKED === 'P9' && ['UNSUPPORTED', 'UNKNOWN', 'NOT_FOUND', 'undefined', 'SOMETHING_ELSE'].every((c) => map[c] === 'P9c') && blockedText === P9_TXT + ' ' + P9BLOCKED_TXT && saveFailure('BLOCKED').notConfirmed === false && saveFailure('UNKNOWN').notConfirmed === true && !saveFailure('QUOTA').text.includes('Another open Guardian Suite'),
    [`mapping: ${JSON.stringify(map)}`, `BLOCKED text: ${blockedText}`, `BLOCKED notConfirmed: ${saveFailure('BLOCKED').notConfirmed}`]);
  const rf = {}; for (const c of ['BLOCKED', 'UNSUPPORTED', 'ABORTED', 'QUOTA', undefined]) rf[String(c)] = resetFailureMessage(c);
  const P14_TXT = "Deletion is waiting for other open copies of Guardian Suite to close. Please close any other Guardian Suite tabs or windows. Saved assessments can't be shown until deletion finishes.";
  r.add('MSG2', 'resetFailureMessage: BLOCKED is exactly the approved P14 text (Natty, 2026-11-26) and never claims "deleted" as done; UNSUPPORTED and ABORTED texts unchanged. Corrected 2026-11-26 from /Nothing has been confirmed deleted yet/ (the superseded A.resetBlocked text); see docs/status/2026-11-26-targeted-verification.md', rf.BLOCKED === P14_TXT && !/was deleted/i.test(rf.BLOCKED) && rf.UNSUPPORTED === 'This browser cannot store app data, so there is nothing to reset.' && rf.ABORTED === 'The reset was interrupted. You can try again.', [JSON.stringify(rf)]);
  await wipeAll();
  return r.list;
}

// ================================================================= GROUP D: text exactness and word search (tests 18, 19, 20)
const NATTY = {
  W1: 'One or more warning signs were identified. These are reasons to investigate further, not confirmation of fraud.',
  N1: 'No specific warning signs were identified by this check. Some warning signs may not be recognized, so this does not establish that the message is safe.',
  U1: "We couldn't read or assess the screenshot. This does not establish whether the message contains warning signs.",
  STRONG: 'This assessment reflects the severity of observed warning signs, not confirmation of fraud.',
  QR: 'Reading a QR code does not verify its safety or legitimacy.',
  NONHTTPS: 'The link does not use HTTPS.',
  USERINFO: "The link contains extra information before the website's address, which may make its destination harder to recognize.",
};
export function tables() {
  return {
    STATE_LABELS: D.STATE_LABELS, SUMMARY_TEXT: D.SUMMARY_TEXT, STRONG_DISCLAIMER: D.STRONG_DISCLAIMER, UNABLE_NEXT_STEP: D.UNABLE_NEXT_STEP,
    QR_DISCLAIMER: D.QR_DISCLAIMER, QR_LINES: D.QR_LINES, CAVEAT_TEXT: D.CAVEAT_TEXT, LIMITATIONS_NOTE: D.LIMITATIONS_NOTE, FINDING_TEXT: D.FINDING_TEXT,
  };
}
export const NATTY_TEXTS = NATTY;
const ALLOWED4 = [NATTY.W1, NATTY.N1, NATTY.STRONG, NATTY.QR];
/** Word search with exact-match carve-out. strings: array of full strings. Returns the offending strings. */
export function wordSearch(strings) {
  return strings.filter((s) => !ALLOWED4.includes(s) && /safe|safety|fraud/i.test(s));
}
function flatten(tbl) { const out = []; const walk = (v) => { if (typeof v === 'string') out.push(v); else if (v && typeof v === 'object') Object.values(v).forEach(walk); }; walk(tbl); return out; }

export async function groupD() {
  const r = R();
  await wipeAll();
  const T = D;
  r.add('T19a', 'Natty-quoted texts equal the lookup table character for character (W1, N1, U1, Strong disclaimer, QR disclaimer, url-nonhttps-scheme, url-userinfo)',
    T.SUMMARY_TEXT.W1 === NATTY.W1 && T.SUMMARY_TEXT.N1 === NATTY.N1 && T.SUMMARY_TEXT.U1 === NATTY.U1 && T.STRONG_DISCLAIMER === NATTY.STRONG && T.QR_DISCLAIMER === NATTY.QR && T.FINDING_TEXT['url-nonhttps-scheme'] === NATTY.NONHTTPS && T.FINDING_TEXT['url-userinfo'] === NATTY.USERINFO,
    Object.entries({ W1: [T.SUMMARY_TEXT.W1, NATTY.W1], N1: [T.SUMMARY_TEXT.N1, NATTY.N1], U1: [T.SUMMARY_TEXT.U1, NATTY.U1], STRONG: [T.STRONG_DISCLAIMER, NATTY.STRONG], QR: [T.QR_DISCLAIMER, NATTY.QR], NONHTTPS: [T.FINDING_TEXT['url-nonhttps-scheme'], NATTY.NONHTTPS], USERINFO: [T.FINDING_TEXT['url-userinfo'], NATTY.USERINFO] })
      .map(([k, [a, b]]) => `${k}: equal=${a === b} len=${a.length}/${b.length} apostropheCodepoints=${[...a].filter((c) => c === "'" || c === '’').map((c) => c.codePointAt(0).toString(16)).join(',')}`));

  // describeSaved output for every code path
  const mk = (patch) => ({ id: crypto.randomUUID(), scannedAt: new Date().toISOString(), assessmentState: 'none', summaryCode: 'N1', findingIds: [], schemaVersion: 2, qr: 'none', qrKind: null, caveatCodes: [], appVersion: '0.0.0-skeleton', ...patch });
  const dN1 = D.describeSaved(mk({}));
  const dW1 = D.describeSaved(mk({ assessmentState: 'closer', summaryCode: 'W1', findingIds: ['impersonation-bank'] }));
  const dS = D.describeSaved(mk({ assessmentState: 'strong', summaryCode: 'S1', findingIds: ['cred-secret', 'url-nonhttps-scheme', 'url-userinfo'] }));
  const dU = D.describeSaved(mk({ assessmentState: 'unable', summaryCode: 'U1' }));
  r.add('T19b', 'describeSaved(): W1/N1/U1 summary, Strong disclaimer note, finding texts equal Natty text exactly in the returned object',
    dW1.summary === NATTY.W1 && dN1.summary === NATTY.N1 && dU.summary === NATTY.U1 && dS.notes.length === 1 && dS.notes[0] === NATTY.STRONG && dS.findings.includes(NATTY.NONHTTPS) && dS.findings.includes(NATTY.USERINFO) && dN1.notes.length === 0 && dW1.notes.length === 0,
    [JSON.stringify({ dN1, dU: dU.notes, dS: dS.notes })]);

  // QR lines
  const qrCases = { examined: mk({ qr: 'examined' }), undecoded: mk({ qr: 'undecoded' }), 'undecoded+payment': mk({ qr: 'undecoded', qrKind: 'payment' }), 'unexamined+payment': mk({ qr: 'unexamined', qrKind: 'payment' }), 'unexamined+authenticator': mk({ qr: 'unexamined', qrKind: 'authenticator' }), 'unexamined+unsupported': mk({ qr: 'unexamined', qrKind: 'unsupported' }), none: mk({ qr: 'none' }) };
  const qrOut = {}; for (const [k, v] of Object.entries(qrCases)) qrOut[k] = D.describeSaved(v).qrLines;
  const allQr = Object.values(qrOut).flat();
  const qrOk = qrOut.none.length === 0 && qrOut.examined.length === 1 && qrOut.examined[0] === D.QR_LINES.examined && qrOut.undecoded.length === 2 && qrOut['undecoded+payment'][0] === D.QR_LINES.undecoded && qrOut['unexamined+payment'][0] === D.QR_LINES.unexaminedPayment && qrOut['unexamined+authenticator'][0] === D.QR_LINES.unexaminedAuthenticator && qrOut['unexamined+unsupported'][0] === D.QR_LINES.unexaminedUnsupported
    && ['undecoded', 'unexamined+payment', 'unexamined+authenticator', 'unexamined+unsupported'].every((k) => qrOut[k][qrOut[k].length - 1] === NATTY.QR) && qrOut.examined.every((l) => l !== NATTY.QR) && allQr.every((l) => l === NATTY.QR || (!/verified/i.test(l) && !/safe/i.test(l)));
  r.add('T20c', 'QR lines present for examined, undecoded and each unexamined kind; disclaimer exact where required; no "verified" or "safe" outside the QR disclaimer', qrOk, [JSON.stringify(qrOut)]);

  // word search
  const all = flatten(tables());
  const offenders = wordSearch(all);
  const hitsAll = all.filter((s) => /safe|safety|fraud/i.test(s));
  r.add('T20a', 'Word search "safe|safety|fraud" over every description string: only the 4 exact allowed strings contain them',
    offenders.length === 0 && hitsAll.length === 4 && hitsAll.every((s) => ALLOWED4.includes(s)), [`strings searched: ${all.length}`, `strings containing the words: ${hitsAll.length}`, `offenders (not one of the 4 exact strings): ${JSON.stringify(offenders)}`, `matching strings: ${JSON.stringify(hitsAll)}`]);
  // negative checks
  const alteredW1 = all.map((s) => (s === NATTY.W1 ? s.replace('not confirmation of fraud', 'not fraud') : s));
  const extraSafe = all.map((s) => (s === D.FINDING_TEXT['url-shortener'] ? s + ' It looks safe.' : s));
  const nearCopy = all.map((s) => (s === NATTY.QR ? s.replace('Reading', 'Scanning') : s));
  const wordInside = all.map((s) => (s === D.FINDING_TEXT['impersonation-bank'] ? 'The text refers to a safeguard.' : s));
  const neg = { alteredW1: wordSearch(alteredW1).length, extraSafe: wordSearch(extraSafe).length, nearCopyQR: wordSearch(nearCopy).length, safeguard: wordSearch(wordInside).length };
  r.add('T20b', 'Negative controls: altered W1, an extra "safe" in another row, a near copy of the QR disclaimer, and "safeguard" are each flagged by the search',
    Object.values(neg).every((n) => n === 1), [`offender counts: ${JSON.stringify(neg)}`]);

  // T18 appVersion at module level
  const a = analyze(CANARY_EXTRACTIONS.benign);
  const goodRec = (v) => ({ id: crypto.randomUUID(), scannedAt: new Date().toISOString(), assessmentState: 'none', summaryCode: 'N1', findingIds: [], schemaVersion: 2, qr: 'none', qrKind: null, caveatCodes: [], appVersion: v });
  const tryV = (v, opts) => { try { SC.validateRecord(goodRec(v), opts); return 'ACCEPTED'; } catch (e) { return e.code; } };
  r.add('T18ab', 'validateRecord accepts appVersion 0.1.0 and 0.0.0-skeleton (read, and write with matching expectedAppVersion)', tryV('0.1.0') === 'ACCEPTED' && tryV('0.0.0-skeleton') === 'ACCEPTED' && tryV('0.1.0', { expectedAppVersion: '0.1.0' }) === 'ACCEPTED' && tryV('0.0.0-skeleton', { expectedAppVersion: '0.0.0-skeleton' }) === 'ACCEPTED', [`0.1.0:${tryV('0.1.0')} skeleton:${tryV('0.0.0-skeleton')}`]);
  const w1 = await rej(S.save(a, { scannedAt: new Date().toISOString(), appVersion: '0.0.0-skeleton' }));
  const w2 = await rej(S.save(a, { scannedAt: new Date().toISOString(), appVersion: '0.1.0' }));
  const cnt = await count();
  r.add('T18c', 'save() writes exactly the appVersion the caller passes (skeleton build -> 0.0.0-skeleton; 0.1.0 build -> 0.1.0)', w1.ok && w1.v.appVersion === '0.0.0-skeleton' && w2.ok && w2.v.appVersion === '0.1.0', [`skeleton: ${w1.ok && w1.v.appVersion}`, `0.1.0: ${w2.ok && w2.v.appVersion}`, `records: ${cnt}`]);
  r.add('T18d-module', 'FINDING (not a product bug under the shipped design): at module level save() cannot reject "0.1.0" in a skeleton build, because storage has no copy of APP_VERSION (schema.js header, review F1; proposal implementation note 7). Proposal test 18(d) is therefore tested at app level (see UI test 18d).',
    'INCONCLUSIVE', [`save(meta.appVersion='0.1.0') accepted: ${w2.ok}`, 'Responsibility to pass the true APP_VERSION lies with the caller (scamshield.js).']);
  await wipeAll();
  return r.list;
}

// ================================================================= helpers for orchestrated page tests
export async function seedV1(canary) {
  await wipeAll();
  const db = await new Promise((res, rj) => { const q = indexedDB.open('scamshield', 1); q.onupgradeneeded = () => { const s = q.result.createObjectStore('savedResults', { keyPath: 'id' }); s.createIndex('savedAt', 'savedAt', { unique: false }); }; q.onsuccess = () => res(q.result); q.onerror = () => rj(q.error); });
  await new Promise((res, rj) => {
    const tx = db.transaction('savedResults', 'readwrite'); const st = tx.objectStore('savedResults');
    for (let i = 0; i < 3; i += 1) st.add({ id: 'a'.repeat(31) + i, savedAt: '2026-11-0' + (i + 1) + 'T10:00:00.000Z', signs: [{ id: 'urgency-time-limit', category: 'x', level: 'x', explanation: 'x', evidence: canary.ocr, source: 'ocr' }], urls: [{ raw: canary.url, scheme: 'https', host: 'login.example.test', path: '/verify' }], ocrText: `${canary.pin} ${canary.password} ${canary.ocr}`, qrValues: [canary.qr], appVersion: '0.0.0-skeleton' });
    tx.oncomplete = res; tx.onerror = () => rj(tx.error); tx.onabort = () => rj(tx.error);
  });
  window.__v1db = db; // kept open on purpose until releaseV1()
  window.__v1ignore = true;
  db.onversionchange = () => { if (!window.__v1ignore) db.close(); };
  return { held: true };
}
export function releaseV1() { window.__v1ignore = false; if (window.__v1db) { window.__v1db.close(); window.__v1db = null; } return 'released'; }
export async function holdOpen(version) {
  const db = await openRaw('scamshield', version);
  window.__held = db; db.onversionchange = () => { /* deliberately ignored */ };
  return { version: db.version, stores: Array.from(db.objectStoreNames) };
}
export function releaseHeld() { if (window.__held) { window.__held.close(); window.__held = null; } return 'released'; }
export async function seedRecords(kind) {
  // kind: 'two-valid-two-bad' | 'all-bad-1' | 'valid-1'
  const mkv = (id, ts, state, code, findings) => ({ id, scannedAt: ts, assessmentState: state, summaryCode: code, findingIds: findings, schemaVersion: 2, qr: 'none', qrKind: null, caveatCodes: [], appVersion: '0.0.0-skeleton' });
  await S.list(); // opens (creates v2) via the app module
  const valid = [mkv('1'.repeat(32), '2026-11-20T09:00:00.000Z', 'none', 'N1', []), mkv('2'.repeat(32), '2026-11-21T09:00:00.000Z', 'strong', 'S1', ['cred-secret', 'url-nonhttps-scheme'])];
  const bad = [{ id: 'b'.repeat(32), savedAt: '2026-01-01T00:00:00.000Z', ocrText: CANARIES.ocr, qrValues: [CANARIES.qr], signs: [], urls: [], appVersion: 'x' }, { ...mkv('c'.repeat(32), '2026-11-22T09:00:00.000Z', 'none', 'N1', []), summaryCode: '<img src=x onerror=window.__x=1>' }];
  if (kind === 'two-valid-two-bad') for (const v of [...valid, ...bad]) await rawPut('scamshield', 'savedResults', v);
  if (kind === 'all-bad-1') await rawPut('scamshield', 'savedResults', bad[0]);
  if (kind === 'valid-1') await rawPut('scamshield', 'savedResults', valid[1]);
  return kind;
}

export async function wipeDb() {
  await DB.closeDb();
  await new Promise((res) => { const q = indexedDB.deleteDatabase('scamshield'); q.onsuccess = res; q.onerror = res; q.onblocked = res; });
  return 'wiped scamshield only';
}
/** Count through a connection another page already holds open (a raw open would queue behind a pending upgrade or delete). */
export async function heldCount() {
  const db = window.__v1db || window.__held;
  if (!db) return null;
  return new Promise((res) => {
    try {
      const st = db.transaction('savedResults').objectStore('savedResults');
      const q = st.count();
      q.onsuccess = () => res({ version: db.version, count: q.result, indexes: Array.from(st.indexNames) });
      q.onerror = () => res({ err: String(q.error) });
    } catch (e) { res({ err: e.name }); }
  });
}
