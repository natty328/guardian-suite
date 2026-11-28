// Results rendering (owner: Sage). Implements docs/design/ux/02-results-and-disclosure.md and the visual spec 5.11 to 5.16.
//
// RULES
// - The frozen engine output is shown verbatim: state, qrStatus, summary, coverage, caveats, limitations, each sign's
//   explanation, evidence and recommendation. Nothing is reworded, shortened or merged. The only list change allowed is
//   dropping an exact duplicate recommendation string (the engine reuses five constants).
// - All OCR, QR, URL, evidence and file-name text is inserted with textContent (via h() or setPlainText()). Never innerHTML,
//   insertAdjacentHTML, outerHTML or document.write. Extracted text is never a link: no <a>, no href, no handler.
// - No percentages or numbers are invented. The only derived number is the reading score (confidence x 100, rounded).
// - Partial results are shown only with a clear notice of what worked, what did not, and that the check is incomplete.

import { h, own, srOnly, approved, conditional } from './dom.js';
import { glyph } from './icons.js';
import { setPlainText } from './plaintext.js';
import {
  T, P, LABEL, QR_EXAMINED_LINE, SEVERITY_WORDS, SEVERITY_PIPS, STEP_NAMES, STAGE_DOERS, STEP_DOERS, L3_WHO, PREVIEW_CAPTIONS, PREVIEW_ORDER, QR_VIEW,
  L3_DEFINITIONS, LAYER2_BY_CATEGORY, LAYER2_SEVERITY, LAYER2_CHECK_YOURSELF,
} from './copy.js';

const MAX_PREVIEW_SIDE = 8192;
const MAX_SIGNS_SHOWN = 6;
const SEVERITY_RANK = { significant: 0, notable: 1, minor: 2 };
const CATEGORY_GLYPH = {
  'Suspicious link': 'link-chain',
  'Urgency or pressure': 'clock',
  'Request for sensitive information or payment': 'key',
  'Possible impersonation': 'person-shape',
};

let idCounter = 0;
const nextId = (p) => `${p}-${(idCounter += 1)}`;

// ---------------------------------------------------------------- canvases

/** Free canvas backing stores before their elements are dropped. */
export function releaseCanvases(container) {
  for (const canvas of container.querySelectorAll('canvas')) {
    canvas.width = 0;
    canvas.height = 0;
  }
}

/** Draw RGBA pixels onto a canvas without copying them. Returns false if the data is not usable. */
function drawPreview(canvas, p) {
  const { width, height, rgba } = p;
  if (!Number.isInteger(width) || !Number.isInteger(height) || width < 1 || height < 1) return false;
  if (width > MAX_PREVIEW_SIDE || height > MAX_PREVIEW_SIDE) return false;
  if (!(rgba instanceof Uint8ClampedArray) || rgba.length !== width * height * 4) return false;
  const ctx = canvas.getContext('2d');
  if (!ctx) return false;
  canvas.width = width;
  canvas.height = height;
  ctx.putImageData(new ImageData(rgba, width, height), 0, 0); // the typed array is passed as is: no extra copy
  return true;
}

// ---------------------------------------------------------------- small builders

function iconRow(glyphName, content, tag = 'li') {
  const li = h(tag);
  li.append(glyph(glyphName), content instanceof Node ? content : h('span', content));
  return li;
}

/** A labelled block of untrusted plain text. The label is visible text; the group is named by it. */
function evidenceBlock(labelText, value, { cap } = {}) {
  const wrap = h('div', null, 'evidence');
  wrap.setAttribute('role', 'group');
  const labelId = nextId('ev-label');
  const label = h('span', labelText, 'label evidence-label');
  label.id = labelId;
  wrap.setAttribute('aria-labelledby', labelId);
  const block = h('p', null, 'evidence-block');
  setPlainText(block, value, cap);
  wrap.append(label, block);
  return wrap;
}

/** Evidence with several labelled parts (for example "Link text" and "Destination"), in the engine's order. */
function evidenceParts(labelText, parts) {
  const wrap = h('div', null, 'evidence');
  wrap.setAttribute('role', 'group');
  const labelId = nextId('ev-label');
  const label = h('span', labelText, 'label evidence-label');
  label.id = labelId;
  wrap.setAttribute('aria-labelledby', labelId);
  wrap.append(label);
  for (const part of parts) {
    const pl = h('span', null, 'evidence-part-label');
    setPlainText(pl, part && part.label, 120);
    const block = h('p', null, 'evidence-block');
    setPlainText(block, part && part.text, 600);
    wrap.append(pl, block);
  }
  return wrap;
}

/** Disclosure: a real button with aria-expanded and aria-controls, panel directly after it, closed by default. */
function disclosure({ title, description, glyphName, panelId, build }) {
  const box = h('div', null, 'disclosure');
  const btn = h('button', null, 'disclosure-toggle');
  btn.type = 'button';
  btn.setAttribute('aria-expanded', 'false');
  btn.setAttribute('aria-controls', panelId);
  const text = h('span', null, 'title');
  text.append(document.createTextNode(title));
  if (description) text.append(h('span', description, 'desc'));
  btn.append(glyph(glyphName), text, glyph('chevron-down', { className: 'glyph chevron' }));
  const panel = h('div', null, 'disclosure-panel');
  panel.id = panelId;
  panel.hidden = true;
  let built = false;
  btn.addEventListener('click', () => {
    const open = btn.getAttribute('aria-expanded') !== 'true';
    if (open && !built) { build(panel); built = true; }
    btn.setAttribute('aria-expanded', String(open));
    panel.hidden = !open;
  });
  // The toggle sits inside the heading (WAI-ARIA accordion pattern), so the title is the only heading and the button is its content.
  const heading = h('h3', null, 'disclosure-heading');
  heading.append(btn);
  box.append(heading, panel);
  return box;
}

// ---------------------------------------------------------------- headline

const STATE_KEY = {
  'Strong warning signs': 'strong',
  'Worth a closer look': 'worth',
  'Unable to assess': 'unable',
  'No specific warning signs identified': 'none',
};
const STATE_GLYPH = { strong: 'shield-exclamation', worth: 'circle-exclamation', unable: 'circle-question', none: 'circle-info', 'none-qr': 'qr-frame' };

/**
 * Headline per the engine table (docs/architecture/analysis-engine.md): the state, except N1 with an unexamined (or, if it
 * ever occurs, undecoded) QR code, where the qrStatus line is the headline and a fixed second line follows.
 */
function buildHeadline(a) {
  let key = own(STATE_KEY, a.state) || 'unable'; // an unknown state is shown verbatim with the neutral treatment
  let text = a.state;
  let second = null;
  const qrHeadline = key === 'none' && (a.qr === 'unexamined' || a.qr === 'undecoded') && typeof a.qrStatus === 'string' && a.qrStatus !== '';
  if (qrHeadline) { key = 'none-qr'; text = a.qrStatus; second = T.n1Second; }

  const box = h('section', null, 'result-head');
  box.dataset.state = key;
  const heading = h('h2', text);
  heading.id = 'result-headline';
  heading.tabIndex = -1;
  const body = h('div');
  body.append(heading);
  if (second) body.append(h('p', second));
  box.append(glyph(STATE_GLYPH[key]), body);
  return { box, heading, qrHeadline };
}

function buildQrRow(a) {
  const row = h('div', null, 'qr-row');
  const body = h('div');
  body.append(h('span', 'QR code', 'label'), h('p', a.qrStatus));
  row.append(glyph('qr-frame'), body);
  return row;
}

// ---------------------------------------------------------------- incomplete notice

/** What worked and what could not be done, from real result fields only (UX 02 section 6). Never invented. */
function buildIncomplete(ex) {
  const worked = [];
  const couldNot = [];
  const codes = new Set([...(ex.warnings || []), ...(ex.errors || [])].map((i) => i && i.code));
  if (ex.ocr && typeof ex.ocr.text === 'string' && ex.ocr.text.trim() !== '') worked.push('The text in the image was read.');
  if (ex.qr && ex.qr.status === 'found') worked.push('A QR code was read.');
  if (codes.has('NO_TEXT')) couldNot.push('No readable text was found.');
  if (codes.has('LOW_CONFIDENCE')) couldNot.push('The text reader was unsure of some words.');
  if (codes.has('OCR_TEXT_TRUNCATED')) couldNot.push('Only the first part of a long text was checked.');
  if (!ex.ocr && ['ASSET_LOAD_FAILED', 'TIMEOUT', 'PROCESSING_FAILED'].some((c) => codes.has(c))) couldNot.push('The text in the image could not be read.');
  if (codes.has('QR_FAILED') || codes.has('QR_UNSUPPORTED') || (ex.qr && ex.qr.status === 'failed')) couldNot.push('A QR code could not be read.');

  const box = h('section', null, 'incomplete');
  box.setAttribute('aria-labelledby', 'incomplete-h');
  const heading = h('h3', T.incompleteHeading);
  heading.id = 'incomplete-h';
  box.append(heading);
  const lists = [['What worked', 'check-circle', worked], ['What could not be done', 'x-circle', couldNot]];
  for (const [title, g, items] of lists) {
    if (items.length === 0) continue;
    box.append(h('h4', title));
    const ul = h('ul', null, 'icon-list');
    for (const t of items) ul.append(iconRow(g, t));
    box.append(ul);
  }
  return box;
}

// ---------------------------------------------------------------- signs, next steps, limits

function sortSigns(signs) {
  return signs
    .map((s, i) => ({ s, i }))
    .sort((x, y) => {
      const rx = Object.hasOwn(SEVERITY_RANK, x.s.severity) ? SEVERITY_RANK[x.s.severity] : 3;
      const ry = Object.hasOwn(SEVERITY_RANK, y.s.severity) ? SEVERITY_RANK[y.s.severity] : 3;
      return rx - ry || x.i - y.i;
    })
    .map((o) => o.s);
}

function evidenceLabelFor(sign) {
  if (sign.source === 'qr') return LABEL.qr;
  if (sign.category === 'Suspicious link') return LABEL.link;
  return LABEL.ocr;
}

function buildSignCard(sign) {
  const li = h('li', null, 'sign-card');
  const head = h('div', null, 'sign-head');
  const tile = h('span', null, 'icon-tile');
  tile.append(glyph(own(CATEGORY_GLYPH, sign.category) || 'circle-info'));
  head.append(tile, h('h4', sign.category));
  li.append(head, h('p', sign.explanation));

  const word = own(SEVERITY_WORDS, sign.severity);
  if (word) {
    const sev = h('p', null, 'severity');
    sev.append(document.createTextNode(`How much it stands out: ${word}`));
    const pips = h('span', null, 'pips');
    pips.setAttribute('aria-hidden', 'true'); // the words carry the meaning; the squares are a redundant cue
    for (let i = 0; i < 3; i += 1) pips.append(h('span', null, i < SEVERITY_PIPS[sign.severity] ? 'pip on' : 'pip'));
    sev.append(pips);
    li.append(sev);
  }

  const label = evidenceLabelFor(sign);
  if (Array.isArray(sign.evidenceParts) && sign.evidenceParts.length > 0) li.append(evidenceParts(label, sign.evidenceParts));
  else if (typeof sign.evidence === 'string' && sign.evidence !== '') li.append(evidenceBlock(label, sign.evidence, { cap: 600 }));
  return li;
}

function buildSigns(signs, announce) {
  const frag = document.createDocumentFragment();
  frag.append(h('h3', 'What we noticed'));
  const sorted = sortSigns(signs);
  const significant = sorted.filter((s) => s.severity === 'significant').length;
  const visibleCount = Math.max(MAX_SIGNS_SHOWN, significant); // every significant sign is always visible
  const ul = h('ul', null, 'sign-list');
  const extra = [];
  sorted.forEach((s, i) => {
    const card = buildSignCard(s);
    if (i >= visibleCount) { card.hidden = true; extra.push(card); }
    ul.append(card);
  });
  frag.append(ul);

  if (extra.length > 0) {
    const more = h('button', `Show ${extra.length} more signs`, 'btn btn-secondary btn-block-narrow');
    more.type = 'button';
    more.setAttribute('aria-expanded', 'false');
    more.addEventListener('click', () => {
      const open = more.getAttribute('aria-expanded') !== 'true';
      for (const c of extra) c.hidden = !open;
      more.setAttribute('aria-expanded', String(open));
      more.textContent = open ? 'Show fewer signs' : `Show ${extra.length} more signs`;
      if (open && announce) announce(`${extra.length} more signs shown.`);
    });
    const p = h('p');
    p.append(more);
    frag.append(p);
  }
  return frag;
}

/** Each distinct recommendation string once, in the order of the most severe sign that uses it. Text is the engine's, unchanged. */
function buildNext(signs) {
  const seen = new Set();
  const recs = [];
  for (const s of sortSigns(signs)) {
    if (typeof s.recommendation === 'string' && s.recommendation !== '' && !seen.has(s.recommendation)) {
      seen.add(s.recommendation);
      recs.push(s.recommendation);
    }
  }
  if (recs.length === 0) return null;
  const box = h('section', null, 'next-card');
  const heading = h('h3');
  heading.append(glyph('arrow-right-circle'), document.createTextNode('What you can do next'));
  const ul = h('ul');
  for (const r of recs) ul.append(h('li', r));
  box.append(heading, ul);
  return box;
}

function buildLimits(a, analysis) {
  const box = h('section', null, 'limits');
  const heading = h('h3');
  heading.append(glyph('book-open'), document.createTextNode('What this check cannot tell you'));
  box.append(heading);
  if (typeof a.coverage === 'string' && a.coverage !== '') box.append(h('p', a.coverage));
  const ul = h('ul');
  // PRESENTATION-LAYER DEDUPE (Natty, 2026-11-24; Forge to verify). A limitation line is left out of this list ONLY when it is an
  // exact, whole-string duplicate of a line that stays clearly visible elsewhere in Layer 1: a caveat (shown beside the headline) or
  // the QR status line (shown as the headline or the QR row). Nothing else is removed or reworded, so every unique limitation stays.
  // Engine strings are never edited. Each distinct line is shown once in this list.
  const shownElsewhere = new Set([
    ...(Array.isArray(a.caveats) ? a.caveats : []),
    ...(typeof a.qrStatus === 'string' && a.qrStatus !== '' ? [a.qrStatus] : []),
  ]);
  const seen = new Set();
  for (const l of analysis.limitations || []) {
    if (shownElsewhere.has(l) || seen.has(l)) continue;
    seen.add(l);
    ul.append(h('li', l));
  }
  if (a.qr === 'examined' && !seen.has(QR_EXAMINED_LINE)) ul.append(h('li', QR_EXAMINED_LINE));
  if (ul.childNodes.length > 0) box.append(ul);
  return box;
}

// ---------------------------------------------------------------- Layer 2

function buildLayer2(panel, analysis) {
  const signs = analysis.signs || [];
  const cats = [];
  for (const s of signs) if (own(LAYER2_BY_CATEGORY, s.category) && !cats.includes(s.category)) cats.push(s.category);
  for (const c of cats) panel.append(h('h4', c), h('p', LAYER2_BY_CATEGORY[c]));
  if (signs.length > 0) panel.append(h('h4', 'What do Minor, Notable and Significant mean?'), h('p', LAYER2_SEVERITY));
  else panel.append(h('h4', 'How to check a message yourself'), h('p', LAYER2_CHECK_YOURSELF));
}

// ---------------------------------------------------------------- Layer 3

function reasonList(ex) {
  const plan = ex.preprocess && ex.preprocess.plan;
  const applied = (ex.preprocess && ex.preprocess.applied) || [];
  if (plan && Array.isArray(plan.steps)) return plan.steps.map((s) => ({ id: s.id, ran: s.run === true, reason: s.reason }));
  return applied.map((a) => ({ id: a.id, ran: true, reason: a.reason }));
}

/** QR view: the existing qrOverlay preview only (nothing new is drawn, nothing is stored). Caption and alt text carry the meaning, not the outline colour. */
function buildQrView(p) {
  const fig = h('figure', null, 'qr-view');
  const canvas = document.createElement('canvas');
  if (drawPreview(canvas, p)) {
    canvas.setAttribute('role', 'img');
    canvas.setAttribute('aria-label', QR_VIEW.alt);
    fig.append(canvas);
  } else {
    fig.append(h('p', 'This preview could not be shown.', 'meta'));
  }
  p.rgba = null;
  fig.append(h('figcaption', QR_VIEW.caption));
  const wrap = h('div');
  wrap.append(fig, h('p', QR_VIEW.note, 'meta'));
  return wrap;
}

function buildLayer3(panel, ex, stages) {
  const previews = Array.isArray(ex.previews) ? ex.previews : [];
  const rows = reasonList(ex);
  const ocrText = ex.ocr && typeof ex.ocr.text === 'string' ? ex.ocr.text : '';
  let anything = false;

  // The existing qrOverlay preview is shown as the QR view (section 6) only when a QR code was decoded. Otherwise it stays in the grid.
  const qr = ex.qr || { status: 'none', items: [] };
  const qrOverlay = qr.status === 'found' && Array.isArray(qr.items) && qr.items.length > 0 ? previews.find((p) => p && p.kind === 'qrOverlay') : undefined;

  // 1. Previews: only the kinds the pipeline returned. No placeholder is drawn for a missing kind.
  const ordered = [
    ...PREVIEW_ORDER.flatMap((k) => previews.filter((p) => p.kind === k)),
    ...previews.filter((p) => !PREVIEW_ORDER.includes(p.kind)),
  ].filter((p) => p !== qrOverlay);
  if (ordered.length > 0) {
    anything = true;
    panel.append(h('h4', 'Your image, before and after'));
    const grid = h('div', null, 'compare-grid');
    for (const p of ordered) {
      const fig = h('figure');
      const caption = own(PREVIEW_CAPTIONS, p.kind) || String(p.kind);
      const canvas = document.createElement('canvas');
      const alt = (typeof p.altText === 'string' && p.altText.trim() !== '' ? p.altText.trim().slice(0, 300) : caption);
      if (drawPreview(canvas, p)) {
        canvas.setAttribute('role', 'img');
        canvas.setAttribute('aria-label', alt);
        fig.append(canvas);
      } else {
        fig.append(h('p', 'This preview could not be shown.', 'meta'));
      }
      fig.append(h('figcaption', caption));
      grid.append(fig);
    }
    panel.append(grid);
    // The pixels are on the canvases now; drop the arrays so they can be freed (they are not kept for anything else).
    for (const p of ordered) p.rgba = null;
  }

  // 2. What the app did, in order (final states of this live run).
  if (Array.isArray(stages) && stages.length > 0) {
    anything = true;
    panel.append(h('h4', 'What we did, in order'));
    const who = h('dl', null, 'who-does-what');
    for (const [term, text] of L3_WHO) who.append(h('dt', term), h('dd', text));
    panel.append(h('p', 'Each step names the part that does the work.'), who);
    const ol = h('ol', null, 'step-lines');
    for (const [i, s] of stages.entries()) {
      const li = h('li');
      const doer = STAGE_DOERS[i];
      li.append(document.createTextNode(`${s.name}${doer ? ` (${doer})` : ''}: `), h('span', s.state === 'done' ? 'Done' : s.state === 'failed' ? "Couldn't finish" : 'Not reached', 'state'));
      ol.append(li);
    }
    panel.append(ol);
  }

  // 3. Steps applied to the picture, with the stored reason for any step that was skipped.
  if (rows.length > 0) {
    anything = true;
    panel.append(h('h4', 'Steps applied'));
    const ul = h('ul', null, 'step-lines');
    for (const r of rows) {
      const li = h('li');
      const name = own(STEP_NAMES, r.id) || String(r.id);
      const doer = own(STEP_DOERS, r.id);
      li.append(document.createTextNode(`${name}${doer ? ` (${doer})` : ''}: `), h('span', r.ran ? 'Done' : 'Not needed', 'state'));
      if (typeof r.reason === 'string' && r.reason !== '') li.append(h('br'), document.createTextNode(r.reason));
      ul.append(li);
    }
    panel.append(ul);
    const ranIds = rows.filter((r) => r.ran).map((r) => r.id);
    const skipped = rows.some((r) => !r.ran);
    if (!skipped) {
      if (ranIds.length === 0) panel.append(h('p', T.noChanges));
      else if (ranIds.every((id) => id === 'grayscale')) panel.append(h('p', T.noOtherChanges));
    }
  }

  // 4. Text we read (untrusted).
  if (ex.ocr) {
    anything = true;
    panel.append(h('h4', 'Text we read'));
    if (ocrText.trim() === '') panel.append(h('p', T.noTextRead));
    else panel.append(evidenceBlock(LABEL.ocr, ocrText));
  }

  // 5. How clearly the text was read: only when the value is above 0 and text was read (0 also means "missing").
  const conf = ex.ocr && typeof ex.ocr.confidence === 'number' && Number.isFinite(ex.ocr.confidence) ? ex.ocr.confidence : 0;
  if (conf > 0 && ocrText.trim() !== '') {
    anything = true;
    panel.append(h('h4', 'How clearly the text was read'));
    panel.append(h('p', `Reading score: ${Math.round(conf * 100)} out of 100`, 'summary'));
    panel.append(h('p', T.readingExplain));
  }

  // 6. QR code.
  const a = ex.__assessment || {};
  anything = true;
  panel.append(h('h4', 'QR code'));
  if (qr.status === 'none') panel.append(h('p', 'No QR code was found.'));
  else if (qr.status === 'failed' && (!qr.items || qr.items.length === 0)) panel.append(h('p', typeof a.qrStatus === 'string' && a.qrStatus !== '' ? a.qrStatus : 'A QR code could not be read.'));
  else {
    if (typeof a.qrStatus === 'string' && a.qrStatus !== '') panel.append(h('p', a.qrStatus));
    if (qrOverlay) panel.append(buildQrView(qrOverlay));
    const values = (qr.items || []).map((i) => i && i.value).filter((v) => typeof v === 'string');
    if (values.length > 0) {
      if (a.qr === 'examined') {
        panel.append(h('p', 'A QR code was read. Its web address is shown below as text.'));
        for (const v of values) panel.append(evidenceBlock(LABEL.link, v, { cap: 1000 }));
      } else {
        // Payment, authenticator and other non-address contents can hold secrets: hidden until asked for, not remembered.
        const slot = h('div');
        const btn = h('button', 'Show the text inside the QR code', 'btn btn-tertiary');
        btn.type = 'button';
        btn.addEventListener('click', () => {
          slot.replaceChildren(...values.map((v) => evidenceBlock(LABEL.qr, v, { cap: 1000 })));
        });
        slot.append(btn);
        panel.append(slot);
      }
    }
  }

  // 7. Reading, checking and verifying.
  panel.append(h('h4', 'Reading, checking and verifying'));
  const dl = h('dl', null, 'rows');
  for (const [term, def] of L3_DEFINITIONS) dl.append(h('dt', term), h('dd', def));
  panel.append(dl);

  // 8. Time taken (real values only).
  const tm = ex.timings || {};
  const timeRows = [['Preparing the image', tm.preprocessMs], ['Looking for a QR code', tm.qrMs], ['Reading the text', tm.ocrMs]]
    .filter(([, v]) => typeof v === 'number' && Number.isFinite(v) && v > 0);
  if (timeRows.length > 0) {
    panel.append(h('h4', 'Time taken'));
    panel.append(h('p', 'Measured on this device.', 'meta'));
    const tdl = h('dl', null, 'rows');
    for (const [name, v] of timeRows) tdl.append(h('dt', name), h('dd', `${Math.round(v)} ms`));
    panel.append(tdl);
  }

  // 9. Notes: pipeline notices that Layer 1 does not show, in the pipeline's own plain wording, or by code if unknown.
  const LAYER1_CODES = new Set(['NO_TEXT', 'LOW_CONFIDENCE', 'OCR_TEXT_TRUNCATED', 'QR_FAILED', 'QR_UNSUPPORTED']);
  const notes = [];
  for (const w of ex.warnings || []) {
    if (!w || LAYER1_CODES.has(w.code)) continue;
    if (w.code === 'IMAGE_DOWNSCALED' || w.code === 'STEP_UNAVAILABLE') notes.push(typeof w.message === 'string' ? w.message : String(w.code));
    else notes.push(`Note code: ${String(w.code)}`);
  }
  if (notes.length > 0) {
    panel.append(h('h4', 'Notes'));
    const ul = h('ul');
    for (const n of notes) { const li = h('li'); setPlainText(li, n, 300); ul.append(li); }
    panel.append(ul);
  }

  if (!anything) panel.prepend(h('p', 'No technical output was available for this check.'));
}

// ---------------------------------------------------------------- the whole result

/**
 * Build the results into `root` (replacing its content).
 * @param {HTMLElement} root
 * @param {{
 *   analysis: import('../contracts/analysis.js').AnalysisResult,
 *   extraction: import('../contracts/extraction.js').ExtractionResult,
 *   stages: Array<{name: string, state: string}>,
 *   sample: boolean,
 *   announce: (m: string) => void,
 *   onSave: (btn: HTMLButtonElement) => void,
 *   onNewScan: () => void,
 *   onUndo: () => void,
 * }} ctx
 * @returns {{ headline: HTMLElement, saveBtn: HTMLButtonElement|null, showSaved: () => HTMLElement, showUnsaved: () => HTMLButtonElement|null, setNote: (t: string, status?: 'approved'|'conditional') => void, confirmEl: HTMLElement|null }}
 */
export function renderResults(root, ctx) {
  const { analysis, extraction, stages, sample, announce } = ctx;
  const a = analysis.assessment || { state: 'Unable to assess', summary: '' };
  const frag = document.createDocumentFragment();

  const { box: head, heading, qrHeadline } = buildHeadline(a);
  frag.append(head);

  // QR line: same prominence as a caveat, never collapsed. For N1 with an unexamined code it is already the headline.
  if (!qrHeadline && (a.qr === 'undecoded' || a.qr === 'unexamined') && typeof a.qrStatus === 'string' && a.qrStatus !== '') frag.append(buildQrRow(a));

  if (extraction.status === 'partial') frag.append(buildIncomplete(extraction));

  if (Array.isArray(a.caveats) && a.caveats.length > 0) {
    const cav = h('div', null, 'caveats');
    const ul = h('ul', null, 'icon-list');
    ul.setAttribute('aria-label', 'Caveats');
    for (const c of [...new Set(a.caveats)]) ul.append(iconRow('circle-info', c)); // an exact repeat inside this list is shown once
    cav.append(ul);
    frag.append(cav);
  }

  if (typeof a.summary === 'string' && a.summary !== '') frag.append(h('p', a.summary, 'summary'));

  const signs = Array.isArray(analysis.signs) ? analysis.signs : [];
  if (signs.length > 0) {
    const sec = h('section');
    sec.append(buildSigns(signs, announce));
    frag.append(sec);
    const next = buildNext(signs);
    if (next) frag.append(next);
  }

  // Optional next step for "no specific warning signs" (Wren T14, approved by Natty 2026-11-24). No assurance is made.
  if (signs.length === 0 && a.state === 'No specific warning signs identified') {
    const box = h('section', null, 'next-card');
    const nh = h('h3');
    nh.append(glyph('arrow-right-circle'), document.createTextNode('What you can do next'));
    const nl = h('ul');
    nl.append(h('li', T.n1Next));
    box.append(nh, nl);
    frag.append(box);
  }

  frag.append(buildLimits(a, analysis));

  // Privacy note P5 sits directly above the actions. Approved (D4); shown only where Save assessment is available (not on practice results).
  // Natty, 2026-11-26 (P5): hidden after a confirmed successful save (showSaved) and restored after a confirmed successful
  // Undo (showUnsaved). A failed or uncertain Undo never calls showUnsaved, so the note stays hidden. Never created for practice results.
  let p5 = null;
  if (!sample) {
    p5 = approved(h('p', P.P5, 'meta'));
    frag.append(p5);
  }

  // Actions
  const actions = h('div', null, 'actions');
  const slot = h('div', null, 'save-slot');
  let saveBtn = null;
  let confirmEl = null;

  function makeSaveButton() {
    const b = h('button', null, 'btn btn-block-narrow');
    b.type = 'button';
    b.id = 'save-btn';
    b.append(glyph('save-disk'), document.createTextNode('Save assessment'));
    b.addEventListener('click', () => ctx.onSave(b));
    return b;
  }

  if (sample) {
    // A sample can never be saved: the record has no field that could mark it as a sample (UX 09 C12).
    const line = h('p', null, 'status-line');
    line.append(glyph('circle-info'), h('span', T.sampleNoSave));
    slot.append(line);
  } else {
    saveBtn = makeSaveButton();
    slot.append(saveBtn);
  }

  const newScan = h('button', null, 'btn btn-secondary btn-block-narrow');
  newScan.type = 'button';
  newScan.id = 'new-scan-btn';
  newScan.append(glyph('rotate'), document.createTextNode('New scan'));
  newScan.addEventListener('click', () => ctx.onNewScan());
  actions.append(slot, newScan);
  frag.append(actions);

  // Layers 2 and 3: two flat disclosures, closed by default, no nesting.
  frag.append(disclosure({
    title: 'Why these signs matter', glyphName: 'lightbulb', panelId: 'layer2-panel',
    build: (panel) => buildLayer2(panel, analysis),
  }));
  frag.append(disclosure({
    title: 'How we looked at your image', description: 'The pictures, text and steps behind this result.', glyphName: 'corner-brackets', panelId: 'layer3-panel',
    build: (panel) => buildLayer3(panel, { ...extraction, __assessment: a }, stages),
  }));

  root.replaceChildren(frag);

  return {
    headline: heading,
    saveBtn,
    /** Replace the Save button with the confirmation (Undo save, Open My assessments). Returns the element to focus. */
    showSaved() {
      const box = h('div', null, 'saved-confirm');
      box.tabIndex = -1;
      const msg = h('p');
      approved(msg); // P4, approved (D4)
      msg.append(glyph('circle-info'), h('span', P.P4));
      const row = h('div', null, 'btn-row');
      const undo = h('button', 'Undo save', 'btn btn-tertiary');
      undo.type = 'button';
      undo.addEventListener('click', () => ctx.onUndo());
      // A page link from the Results stage opens in a new tab so the unsaved result stays on screen.
      const open = h('a', 'Open My assessments', 'btn btn-secondary');
      open.href = 'assessments.html';
      open.target = '_blank';
      open.rel = 'noopener noreferrer';
      open.append(srOnly(' (opens in a new tab)'));
      row.append(undo, open);
      box.append(msg, row);
      slot.replaceChildren(box);
      slot.classList.add('is-confirm');
      if (p5) p5.hidden = true; // saved: "not saved automatically ... choose Save assessment" would now be misleading
      saveBtn = null;
      confirmEl = box;
      return box;
    },
    /** Put the Save button back (after Undo). Returns it so focus can go there. */
    showUnsaved() {
      if (sample) return null;
      saveBtn = makeSaveButton();
      slot.classList.remove('is-confirm');
      slot.replaceChildren(saveBtn);
      if (p5) p5.hidden = false; // Save assessment is available again
      confirmEl = null;
      return saveBtn;
    },
    get confirmEl() { return confirmEl; },
    /** A short visible line under the Save control (after Undo save). Marked approved (P4b) or conditional (P4c; verification pending, Forge). Replaces the previous note. */
    setNote(text, status = 'approved') {
      const old = slot.querySelector('[data-note]');
      if (old) old.remove();
      const p = (status === 'conditional' ? conditional : approved)(h('p', text, 'meta'));
      p.dataset.note = 'true';
      slot.append(p);
    },
  };
}
