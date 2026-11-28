// My assessments page (owner: Sage). Lists what the person chose to save, shows one record's detail, deletes one record
// (inline confirmation) and offers "Reset app data" (confirmation dialog). Spec: docs/design/ux/04 sections 2.1 to 2.6.
//
// Only fixed, approved text is shown: it comes from storage's describeSaved() (a lookup by code). No image, OCR text, QR
// contents, link or file name exists in a saved record, so none can appear here.
// list() returns { items, skipped }. Unreadable records are left out of the list (Natty's Q4 Option A): the count is shown and
// only "Reset app data" removes them. There is no separate deletion path and nothing is deleted automatically.

import * as storage from './storage/index.js';
import { describeSaved } from './storage/index.js';
import { setupModal } from './ui/dialogs.js';
import { resetFailureMessage } from './ui/messages.js';
import { announce } from './ui/live.js';
import { notice } from './ui/notice.js';
import { h, approved, conditional } from './ui/dom.js';
import { glyph } from './ui/icons.js';
import { A, P, T } from './ui/copy.js';

const $ = (id) => document.getElementById(id);
const root = $('history-root');
const STATE_GLYPH = { strong: 'shield-exclamation', closer: 'circle-exclamation', none: 'circle-info', unable: 'circle-question' };

let rowSeq = 0;
let openConfirm = null; // { li, confirm }

function formatWhen(iso) {
  const d = new Date(iso);
  return Number.isNaN(d.getTime()) ? String(iso) : d.toLocaleString(undefined, { dateStyle: 'long', timeStyle: 'short' });
}

// ---------------------------------------------------------------- states

function renderLoadError(err) {
  const blocked = err && err.code === 'BLOCKED';
  // P14 only when a Reset from this tab is pending; other BLOCKED causes get P14b. P14, P14b, P9b: conditionally approved; verification pending (Forge)
  const text = blocked ? (storage.isResetPending() ? P.P14 : P.P14b) : P.P9b;
  const box = notice(text, { kind: 'error' });
  conditional(box);
  const retry = h('button', 'Try again', 'btn');
  retry.type = 'button';
  retry.addEventListener('click', async () => { await load(); focusHeading(); });
  const row = h('div', null, 'btn-row');
  row.append(retry);
  root.replaceChildren(box, row); // an error, never the empty state
  if (blocked) announce(text);
}

function focusHeading() {
  const t = $('empty-h') || document.querySelector('h1');
  if (t) { t.tabIndex = -1; t.focus(); }
}

/** @param {string} [doneText] shown after a Reset */
function renderEmpty(doneText) {
  const box = h('div', null, 'empty-state');
  const a = h('img', null, 'empty-art art-light');
  a.src = 'assets/illustration-empty-light.svg';
  const b = h('img', null, 'empty-art art-dark');
  b.src = 'assets/illustration-empty-dark.svg';
  for (const img of [a, b]) { img.alt = ''; img.width = 240; img.height = 180; }
  const head = h('h2', T.historyEmptyHeading);
  head.id = 'empty-h';
  head.tabIndex = -1;
  box.append(a, b, head);
  if (doneText) box.append(h('p', doneText, 'status-line'));
  box.append(h('p', T.historyEmpty));
  const link = h('a', 'Check something suspicious', 'btn');
  link.href = 'scamshield.html';
  const p = h('p');
  p.append(link);
  box.append(p);
  root.replaceChildren(box); // "Reset app data" is not shown here: it would do nothing
}

function resetArea() {
  const area = h('div', null, 'reset-area');
  const help = approved(h('p', P.T16, 'meta'));
  help.id = 'reset-help';
  const limit = approved(h('p', P.O5, 'meta')); // O5 limit note beneath T16
  limit.id = 'reset-limit';
  const btn = h('button', 'Reset app data', 'btn btn-destructive');
  btn.type = 'button';
  btn.id = 'reset-btn';
  btn.setAttribute('aria-describedby', 'reset-help reset-limit');
  btn.addEventListener('click', () => resetDialog.open(btn));
  area.append(help, limit, btn);
  return area;
}

function renderList(items, skipped) {
  openConfirm = null;
  const frag = document.createDocumentFragment();
  const note = skipped > 0 ? approved(notice(P.P13(skipped))) : null; // exact count from storage; approved wording (D4)
  if (items.length === 0) {
    // Every stored record was unreadable: not the empty state, because something is stored.
    const head = h('h2', 'No saved assessments to show');
    head.id = 'empty-h';
    head.tabIndex = -1;
    frag.append(head, note, resetArea());
    root.replaceChildren(frag);
    return;
  }
  const h2 = h('h2', 'Your saved assessments', 'visually-hidden');
  frag.append(h('p', T.historyIntro));
  frag.append(h2);
  frag.append(h('p', `${items.length} saved ${items.length === 1 ? 'assessment' : 'assessments'}`, 'count-line'));
  if (note) frag.append(note);
  const ul = h('ul', null, 'history-list');
  for (const rec of items) ul.append(buildRow(rec));
  frag.append(ul);
  frag.append(approved(h('p', P.P6, 'meta')));
  frag.append(resetArea());
  root.replaceChildren(frag);
}

// ---------------------------------------------------------------- one row

function buildRow(rec) {
  const d = describeSaved(rec);
  const when = formatWhen(rec.scannedAt);
  const n = Array.isArray(rec.findingIds) ? rec.findingIds.length : 0;
  const idn = (rowSeq += 1);
  const li = h('li', null, 'history-row');
  li.dataset.id = rec.id;

  const line = h('div', null, 'history-line');
  const toggle = h('button', null, 'row-toggle');
  toggle.type = 'button';
  toggle.setAttribute('aria-expanded', 'false');
  toggle.setAttribute('aria-controls', `detail-${idn}`);
  const main = h('span', null, 'row-main');
  const state = h('span', null, 'row-state');
  state.append(glyph(STATE_GLYPH[rec.assessmentState] || 'circle-info'), document.createTextNode(d.stateLabel));
  // Reading order (and so the accessible name): "Checked <date and time>", state label, signs noted.
  main.append(h('span', `Checked ${when}`, 'row-meta'), state, h('span', `Signs noted: ${n}`, 'row-signs'));
  toggle.append(main, glyph('chevron-down', { className: 'glyph chevron' }));

  const del = h('button', 'Delete', 'btn btn-destructive');
  del.type = 'button';
  del.setAttribute('aria-label', `Delete assessment from ${when}`);
  line.append(toggle, del);

  const detail = h('div', null, 'row-detail');
  detail.id = `detail-${idn}`;
  detail.hidden = true;
  let loaded = false;

  toggle.addEventListener('click', async () => {
    const open = toggle.getAttribute('aria-expanded') !== 'true';
    toggle.setAttribute('aria-expanded', String(open));
    detail.hidden = !open;
    if (open && !loaded) {
      detail.replaceChildren(h('p', 'Loading', 'meta'));
      loaded = await fillDetail(detail, rec.id);
    }
  });
  del.addEventListener('click', () => askDelete(li, line, rec, when, del));

  li.append(line, detail);
  return li;
}

/** Record detail from the approved lookup tables, read fresh with get(). Returns true when the content is final. */
async function fillDetail(detail, id) {
  let rec;
  try {
    rec = await storage.get(id);
  } catch {
    detail.replaceChildren(h('p', "We couldn't open this assessment. Try again later."));
    return false;
  }
  if (!rec) { detail.replaceChildren(h('p', "This assessment can't be shown.")); return false; }
  const d = describeSaved(rec);
  const frag = document.createDocumentFragment();
  frag.append(h('h3', d.stateLabel), h('p', d.summary));
  for (const t of d.notes) frag.append(h('p', t));
  for (const t of d.qrLines) frag.append(h('p', t));
  if (d.caveats.length > 0) {
    frag.append(h('h4', 'Notes about this check'));
    const ul = h('ul');
    for (const c of d.caveats) ul.append(h('li', c));
    frag.append(ul);
  }
  if (d.findings.length > 0) {
    frag.append(h('h4', 'Warning signs noted'));
    const ul = h('ul');
    for (const f of d.findings) ul.append(h('li', f));
    frag.append(ul);
  }
  frag.append(h('h4', 'What this check cannot tell you'), h('p', d.limitationsNote));
  // Optional next step, approved by Natty (Wren T15). It makes no assurance.
  frag.append(h('p', T.savedNext));
  frag.append(approved(h('p', P.P8, 'meta'))); // approved (D4)
  detail.replaceChildren(frag);
  return true;
}

// ---------------------------------------------------------------- delete one (inline, no modal)

function closeConfirm(focusDelete) {
  if (!openConfirm) return;
  const { confirm, del } = openConfirm;
  confirm.remove();
  openConfirm = null;
  if (focusDelete && del.isConnected) del.focus();
}

function askDelete(li, line, rec, when, del) {
  closeConfirm(false);
  const confirm = h('div', null, 'confirm-inline');
  const qid = `confirm-q-${rec.id}`;
  const q = approved(h('p', P.T17)); // approved (D4)
  q.id = qid;
  const keep = h('button', 'Keep it', 'btn btn-secondary');
  const go = h('button', 'Delete assessment', 'btn btn-destructive');
  for (const b of [keep, go]) { b.type = 'button'; b.setAttribute('aria-describedby', qid); }
  const row = h('div', null, 'btn-row');
  row.append(keep, go); // "Keep it" first, in the DOM and on screen
  confirm.append(q, row);
  line.after(confirm);
  openConfirm = { li, confirm, del };
  keep.focus(); // the least destructive control

  keep.addEventListener('click', () => closeConfirm(true));
  go.addEventListener('click', async () => {
    if (go.getAttribute('aria-disabled') === 'true') return;
    go.setAttribute('aria-disabled', 'true');
    const rows = Array.from(root.querySelectorAll('.history-row'));
    const index = rows.indexOf(li);
    try {
      await storage.deleteOne(rec.id);
    } catch (err) {
      if (!(err && err.code === 'NOT_FOUND')) { // already gone counts as done; anything else is a failure
        go.removeAttribute('aria-disabled');
        let fail = confirm.querySelector('[data-failed]');
        if (!fail) {
          fail = h('p', T.deleteFailed);
          fail.dataset.failed = 'true';
          fail.setAttribute('role', 'alert');
          q.after(fail);
        }
        return; // the record is still shown
      }
    }
    openConfirm = null;
    await load();
    announce(T.deleted);
    focusAfterDelete(index);
  });
}

function focusAfterDelete(index) {
  const rows = Array.from(root.querySelectorAll('.history-row'));
  const target = rows[index] || rows[index - 1];
  if (target) target.querySelector('.row-toggle').focus();
  else focusHeading();
}

// ---------------------------------------------------------------- Reset app data

const resetDialog = setupModal({
  dialog: $('reset-dialog'),
  confirmBtn: $('reset-confirm'),
  cancelBtn: $('reset-cancel'),
  initialFocus: () => $('reset-cancel'), // the least destructive control
  onOpen: () => {
    const msg = $('reset-msg');
    msg.hidden = true;
    msg.replaceChildren();
    $('reset-confirm').textContent = 'Reset app data';
    $('reset-cancel').textContent = 'Cancel';
  },
  run: () => storage.resetAppData(),
  onError: (err) => {
    const code = err && typeof err.code === 'string' ? err.code : undefined;
    const msg = $('reset-msg');
    const line = h('p', resetFailureMessage(code)); // BLOCKED never says "deleted"
    if (code === 'BLOCKED') conditional(line); // P14 (Natty, 2026-11-26): conditionally approved; verification pending (Forge)
    msg.replaceChildren(line);
    msg.hidden = false;
    if (code === 'BLOCKED') { $('reset-confirm').textContent = 'Try again'; $('reset-cancel').textContent = 'Close'; }
  },
  onSuccess: () => {
    openConfirm = null;
    renderEmpty(A.resetDone);
    announce(A.resetDone);
  },
  fallbackFocus: () => $('empty-h') || document.querySelector('h1'),
});

// ---------------------------------------------------------------- load

async function load() {
  let result;
  try {
    result = await storage.list();
  } catch (err) {
    renderLoadError(err);
    return;
  }
  const { items, skipped } = result;
  if (items.length === 0 && skipped === 0) renderEmpty();
  else renderList(items, skipped);
}

// Back/forward cache: a restored page must not show a stale confirmation. Close the reset dialog and any inline delete
// confirmation, and reload the list so it matches what is stored now.
window.addEventListener('pageshow', (event) => {
  if (!event.persisted) return;
  const rd = $('reset-dialog');
  if (rd && rd.open) rd.close();
  if (openConfirm) { openConfirm.confirm.remove(); openConfirm = null; }
  announce('Loading your saved assessments');
  load();
});

announce('Loading your saved assessments');
load();
