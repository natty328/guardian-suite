// Forge test-only dump of every engine output string per fixture. Uses the same extraction shape as run.mjs.
// Output goes to the page with textContent only. Same-origin fetch of fixtures.json only.
import { analyze } from '../../public/js/analysis/index.js';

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

const status = document.getElementById('status');
const dump = document.getElementById('dump');

try {
  const res = await fetch('./fixtures.json');
  const all = (await res.json()).cases;
  // Forge: optional case filter, e.g. forge_dump.html?cases=R4,E5. No filter means all cases (unchanged behaviour).
  const want = new URLSearchParams(location.search).get('cases');
  const ids = want ? want.split(',') : null;
  const cases = ids ? all.filter((c) => ids.includes(c.id)) : all;
  const lines = [];
  const checks = [];
  for (const c of cases) {
    let r;
    try { r = analyze(toExtraction(c)); } catch (err) { lines.push(`### ${c.id}\nTHREW: ${err && err.message}\n`); continue; }
    const a = r.assessment;
    const chk = (field, ok, exp, act) => checks.push(`${ok ? 'PASS' : 'FAIL'} ${c.id} ${field}: expected ${JSON.stringify(exp)}; actual ${JSON.stringify(act)}`);
    if (c.expectedRule !== undefined) chk('expectedRule', a.rule === c.expectedRule, c.expectedRule, a.rule);
    if (c.expectedSummaryContains !== undefined) chk('expectedSummaryContains', String(a.summary).includes(c.expectedSummaryContains), c.expectedSummaryContains, a.summary);
    if (c.expectedCaveatContains !== undefined) chk('expectedCaveatContains', a.caveats.some((x) => String(x).includes(c.expectedCaveatContains)), c.expectedCaveatContains, a.caveats);
    if (c.expectedCoverageContains !== undefined) chk('expectedCoverageContains', String(a.coverage).includes(c.expectedCoverageContains), c.expectedCoverageContains, a.coverage);
    if (c.expectedQr !== undefined) chk('expectedQr', a.qr === c.expectedQr, c.expectedQr, a.qr);
    if (c.expectedQrKind !== undefined) chk('expectedQrKind', a.qrKind === c.expectedQrKind, c.expectedQrKind, a.qrKind);
    if (c.expectedQrStatus !== undefined) chk('expectedQrStatus', a.qrStatus === c.expectedQrStatus, c.expectedQrStatus, a.qrStatus);
    if (c.expectedSummaryStartsWith !== undefined) chk('expectedSummaryStartsWith', String(a.summary).startsWith(c.expectedSummaryStartsWith), c.expectedSummaryStartsWith, a.summary);
    lines.push(`### ${c.id} (${c.kind}): ${c.title}`);
    lines.push(`input status: ${c.status || 'complete'}`);
    lines.push(`input text: ${c.ocrRepeat ? `[${c.ocrRepeat.unit} x ${c.ocrRepeat.count}]` : JSON.stringify(c.ocrText)}`);
    lines.push(`input qr: ${JSON.stringify(c.qr)}`);
    lines.push(`state: ${a.state}`);
    lines.push(`rule: ${a.rule}`);
    lines.push(`qr: ${a.qr}; qrKind: ${a.qrKind}; qrStatus: ${JSON.stringify(a.qrStatus)}`);
    lines.push(`summary: ${a.summary}`);
    lines.push(`coverage: ${a.coverage}`);
    lines.push(`caveats: ${a.caveats.length ? '' : '(none)'}`);
    a.caveats.forEach((x, i) => lines.push(`  caveat ${i + 1}: ${x}`));
    lines.push(`limitations: ${r.limitations.length ? '' : '(none)'}`);
    r.limitations.forEach((x, i) => lines.push(`  limitation ${i + 1}: ${x}`));
    lines.push(`urls: ${r.urls.length}`);
    lines.push(`signs: ${r.signs.length ? '' : '(none)'}`);
    for (const s of r.signs) {
      lines.push(`  - id: ${s.id}`);
      lines.push(`    severity: ${s.severity} (level ${s.level}); category: ${s.category}; source: ${s.source}`);
      lines.push(`    evidence: ${s.evidence}`);
      if (s.evidenceParts) s.evidenceParts.forEach((p) => lines.push(`    evidencePart: ${p.label} = ${p.text}`));
      lines.push(`    explanation: ${s.explanation}`);
      lines.push(`    recommendation: ${s.recommendation}`);
    }
    lines.push('');
  }
  const nf = checks.filter((x) => x.startsWith('FAIL')).length;
  lines.push('=== FIELD CHECKS ===', ...checks, `FIELD CHECK TOTAL: ${checks.length - nf} pass, ${nf} fail, ${checks.length} checks`);
  dump.textContent = lines.join('\n');
  status.textContent = `DONE ${cases.length}`;
} catch (err) {
  status.textContent = `Dump error: ${err && err.message}`;
}
