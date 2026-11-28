// Processing stage list (owner: Sage). Built only from REAL pipeline progress events (Wren, 03 section 2):
// no percentage, no progress bar, no time estimate, no artificial delay, no animation.
//
// Pipeline stage ids -> the five stages shown:
//   decode, plan, init -> 1 Preparing the image      preprocess -> 2 Improving the image for reading
//   qr, previews       -> 3 Looking for a QR code     ocr        -> 4 Reading the text
//   (5 Checking for warning signs has no pipeline events; the page marks it around the analyze() call.)
// A stage becomes "Done" when the next stage's first event arrives (or the run ends). Unknown stage ids are ignored.

import { STAGE_NAMES, STATE_WORDS } from './copy.js';
import { glyph } from './icons.js';
import { h, own } from './dom.js';

const STAGE_OF = Object.freeze({ decode: 0, plan: 0, init: 0, preprocess: 1, qr: 2, previews: 2, ocr: 3 });
// The only sub-status lines shown (the pipeline's fixed wording, stage 4). Anything else is ignored.
const OCR_SUB_LINES = new Set(['Loading the text reading engine', 'Loading the English language data', 'Reading text']);

/**
 * @param {HTMLElement} listEl  the <ol aria-label="Steps">
 * @param {(message: string) => void} announce  polite live region
 */
export function createProcessing(listEl, announce) {
  /** @type {Array<'waiting'|'progress'|'done'|'failed'>} */
  let states = [];
  let current = -1;
  let rows = [];

  function build() {
    states = STAGE_NAMES.map(() => 'waiting');
    current = -1;
    rows = STAGE_NAMES.map((name) => {
      const li = h('li');
      const marker = h('span', null, 'step-marker');
      marker.setAttribute('aria-hidden', 'true');
      const body = h('div', null, 'step-body');
      const nameEl = h('span', name, 'step-name');
      const statusEl = h('span', STATE_WORDS.waiting, 'step-status');
      body.append(nameEl, statusEl);
      const sub = h('p', '', 'step-sub');
      sub.hidden = true;
      li.append(marker, body, sub);
      li.dataset.state = 'waiting';
      return { li, marker, statusEl, sub };
    });
    listEl.replaceChildren(...rows.map((r) => r.li));
  }

  function paint(i) {
    const r = rows[i];
    const s = states[i];
    r.li.dataset.state = s;
    r.statusEl.textContent = STATE_WORDS[s];
    r.marker.replaceChildren(s === 'done' ? glyph('check') : s === 'failed' ? glyph('x') : '');
  }

  function set(i, s) {
    if (i < 0 || i >= states.length) return;
    states[i] = s;
    paint(i);
  }

  build();

  return {
    /** Back to all "Waiting" (before a run). */
    reset() { build(); },

    /** @param {{stage: string, message?: string}} info  ExtractProgress */
    onProgress(info) {
      if (!info || typeof info !== 'object') return;
      const stage = own(STAGE_OF, info.stage);
      if (stage === undefined) return;
      if (stage > current) {
        for (let k = 0; k < stage; k += 1) if (states[k] === 'progress' || states[k] === 'waiting') set(k, 'done'); // a later stage began, so earlier ones ended
        set(stage, 'progress');
        current = stage;
        announce(`Step ${stage + 1} of 5: ${STAGE_NAMES[stage]}.`);
      }
      if (stage === 3 && typeof info.message === 'string' && OCR_SUB_LINES.has(info.message)) {
        rows[3].sub.textContent = info.message;
        rows[3].sub.hidden = false;
      }
    },

    /** Mark stage `i` (0-based) in progress and announce it (best effort for stage 5). */
    start(i) {
      for (let k = 0; k < i; k += 1) if (states[k] === 'progress') set(k, 'done');
      set(i, 'progress');
      current = Math.max(current, i);
      announce(`Step ${i + 1} of 5: ${STAGE_NAMES[i]}.`);
    },

    /** @param {number} i @param {'done'|'failed'} s */
    finish(i, s) { set(i, s); rows[i].sub.hidden = true; },

    /** Any stage still in progress or waiting before `i` is closed as Done (a later stage started, so it ended). */
    settleBefore(i) { for (let k = 0; k < i; k += 1) if (states[k] === 'progress' || states[k] === 'waiting') set(k, 'done'); },

    /** The record of this run, for Layer 3. Final states only. */
    record() { return STAGE_NAMES.map((name, i) => ({ name, state: states[i] })); },
  };
}
