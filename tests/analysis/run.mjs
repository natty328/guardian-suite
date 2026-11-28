// Fixture runner for the analysis engine (owner: Cipher). Written, NOT run.
// Compares assessment state and the SET of sign ids per case. Also checks that no output text
// contains the banned verdict words. Same-origin fetch of fixtures.json only.
import { analyze } from '../../public/js/analysis/index.js';

const BANNED = /\b(scam|scams|fraud|fraudulent|safe|safely)\b/i;

function toExtraction(c) {
  const text = c.ocrRepeat ? c.ocrRepeat.unit.repeat(c.ocrRepeat.count) : c.ocrText;
  return {
    status: c.status || 'complete',
    ocr: { text, confidence: 0.9, language: 'eng' },
    qr: { status: c.qr.length ? 'found' : 'none', items: c.qr.map((value) => ({ value })) },
    preprocess: { plan: null, applied: [] }, previews: [], errors: [], warnings: [],
    timings: { preprocessMs: 0, ocrMs: 0, qrMs: 0 },
  };
}

function check(c) {
  const problems = [];
  const r = analyze(toExtraction(c));
  const got = [...new Set(r.signs.map((s) => s.id))].sort();
  if (r.assessment.state !== c.expectedState) problems.push(`state: expected "${c.expectedState}", got "${r.assessment.state}"`);
  if (JSON.stringify(got) !== JSON.stringify(c.expectedSigns)) problems.push(`signs: expected [${c.expectedSigns}], got [${got}]`);
  if (c.expectedUrlCount !== undefined && r.urls.length !== c.expectedUrlCount) problems.push(`urls: expected ${c.expectedUrlCount}, got ${r.urls.length}`);
  if (c.expectedLimitationContains && !r.limitations.some((l) => l.includes(c.expectedLimitationContains))) problems.push(`limitation containing "${c.expectedLimitationContains}" missing`);
  for (const s of r.signs) {
    for (const k of ['id', 'category', 'severity', 'level', 'evidence', 'explanation', 'recommendation', 'source']) {
      if (typeof s[k] !== 'string' || s[k] === '') problems.push(`sign ${s.id}: field ${k} missing or not a string`);
    }
    if (BANNED.test(`${s.explanation} ${s.recommendation}`)) problems.push(`sign ${s.id}: banned verdict word in wording`);
  }
  if (BANNED.test(r.assessment.summary) || BANNED.test(r.limitations.join(' '))) problems.push('banned verdict word in summary or limitations');
  return { problems, got, state: r.assessment.state };
}

const rows = document.getElementById('rows');
const summary = document.getElementById('summary');
function cell(tr, text) { const td = document.createElement('td'); td.textContent = text; tr.append(td); }

try {
  const res = await fetch('./fixtures.json');
  const { cases } = await res.json();
  let pass = 0;
  for (const c of cases) {
    let out;
    try { out = check(c); } catch (err) { out = { problems: [`threw: ${err && err.message}`], got: [], state: '' }; }
    const tr = document.createElement('tr');
    cell(tr, `${c.id}: ${c.title}`);
    cell(tr, out.problems.length ? 'FAIL' : 'PASS');
    cell(tr, out.problems.length ? out.problems.join('; ') : `${out.state} [${out.got.join(', ')}]`);
    rows.append(tr);
    if (!out.problems.length) pass++;
  }
  summary.textContent = `${pass} of ${cases.length} cases passed`;
} catch (err) {
  summary.textContent = `Runner error: ${err && err.message}`;
}
