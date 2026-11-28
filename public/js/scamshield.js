// ScamShield page (owner: Sage). One page, five stages: upload, preview, processing, error, results.
// Flow: file -> validate -> preview -> (person presses "Check this image") -> extraction -> analysis -> results.
// Interaction rules: docs/design/ux/01, 02, 03, 04, 05. Storage is used only after the person presses "Save locally".
//
// Memory-only state for the current scan lives in this file: the chosen file, the extraction result inside the results
// closures, the analysis and the time it finished. releaseScan() drops all of it (New scan, Remove, Replace, page leave).
// Nothing here stores OCR text, QR contents, links or images. Only analysis + { scannedAt, appVersion } go to storage.save().

import { extractFromImage, disposeExtraction } from './extraction/index.js';
import { analyze } from './analysis/index.js';
import * as storage from './storage/index.js';
import { renderResults, releaseCanvases } from './ui/render.js';
import { validateFiles, setupDropZone, acceptAttribute, typeLabels, limitText, formatBytes, CANNOT_OPEN_MESSAGE } from './ui/upload.js';
import { createPreview } from './ui/preview.js';
import { createProcessing } from './ui/processing.js';
import { setupModal } from './ui/dialogs.js';
import { describeStageError, saveFailure } from './ui/messages.js';
import { announce, announceAlert, clearLive } from './ui/live.js';
import { notice } from './ui/notice.js';
import { setPlainText } from './ui/plaintext.js';
import { h, approved, conditional } from './ui/dom.js';
import { glyph } from './ui/icons.js';
import { T, P } from './ui/copy.js';

const APP_VERSION = '0.0.0-skeleton'; // Natty: do not promote before integration verification.
const SAMPLE_PATH = 'samples/demo-message.png'; // Vera's synthetic practice image (a same-origin static file).

const $ = (id) => document.getElementById(id);
const STAGES = ['upload', 'preview', 'processing', 'error', 'results'];

const preview = createPreview({
  imgs: [$('preview-img'), $('processing-img')],
  onLoad: ({ width, height }) => {
    $('preview-loading').hidden = true;
    if (picked && width > 0 && height > 0) addFact('Size in pixels', `${width} by ${height}`);
  },
  onError: () => {
    // The browser could not draw the image: back to Upload with a plain message.
    picked = null;
    showStage('upload', $('h-upload'));
    showUploadMessage(CANNOT_OPEN_MESSAGE);
  },
});
const processing = createProcessing($('steps'), announce);

/** @type {{file: File, sample: boolean}|null} */
let picked = null;
/** @type {{analysis: object, analyzedAt: string}|null} */
let current = null;
/** @type {ReturnType<typeof renderResults>|null} */
let ui = null;
let run = null; // the active check: { controller, cancelled, timer }
let stage = 'upload';
let savedId = null;
let sampleBusy = false;

// ---------------------------------------------------------------- stages and focus

function showStage(name, focusEl) {
  for (const n of STAGES) $(`stage-${n}`).hidden = n !== name;
  stage = name;
  if (focusEl) focusEl.focus();
}

function showUploadMessage(message) {
  $('upload-message').replaceChildren(notice(message, { kind: 'error' }));
  $('dropzone').classList.add('is-rejected');
  announceAlert(message);
}

function clearMessages() {
  $('upload-message').replaceChildren();
  $('preview-error').replaceChildren();
  $('dropzone').classList.remove('is-rejected');
}

/** Drop everything held for the current scan (object URL, file reference, extraction, results, canvases). */
function releaseScan() {
  if (run) { clearTimeout(run.timer); run.controller.abort(); run = null; }
  disposeExtraction();
  preview.clear();
  const root = $('results-root');
  releaseCanvases(root);
  root.replaceChildren();
  $('file-facts').replaceChildren();
  picked = null;
  current = null;
  ui = null;
  savedId = null;
  processing.reset();
  $('still-working').hidden = true;
  clearMessages();
  clearLive();
}

// ---------------------------------------------------------------- choosing a file

function addFact(label, value) {
  const dl = $('file-facts');
  const dd = h('dd');
  setPlainText(dd, value, 200); // file names are untrusted text
  dl.append(h('dt', label), dd);
}

function usePicked(file, sample) {
  clearMessages();
  preview.show(file, sample ? T.sampleAlt : T.previewAlt);
  picked = { file, sample };
  const dl = $('file-facts');
  dl.replaceChildren();
  addFact('File name', sample ? T.sampleName : file.name);
  addFact('Type', file.type);
  addFact('Size', formatBytes(file.size));
  $('preview-loading').hidden = false;
  showStage('preview', $('h-preview'));
}

/** @param {ArrayLike<File>} files @param {'upload'|'preview'} where */
function chooseFiles(files, where) {
  const check = validateFiles(files);
  if (!check.ok) {
    if (check.code === 'NONE') return;
    if (where === 'preview') {
      $('preview-error').replaceChildren(notice(check.message, { kind: 'error' }));
      announceAlert(check.message);
    } else {
      showUploadMessage(check.message);
    }
    return; // focus stays where it is
  }
  usePicked(check.file, false);
}

/** Open the picker without needing the (hidden) Upload stage. Cancelling the picker changes nothing. */
function pickFile(where) {
  const input = document.createElement('input');
  input.type = 'file';
  input.accept = acceptAttribute();
  input.addEventListener('change', () => { if (input.files && input.files.length > 0) chooseFiles(Array.from(input.files), where); });
  input.click();
}

$('file-input').setAttribute('accept', acceptAttribute());
$('upload-limits').textContent = T.uploadSupported(typeLabels(), limitText());
$('p1a').textContent = P.P1a; // approved (D4)

$('file-input').addEventListener('change', (e) => {
  const input = /** @type {HTMLInputElement} */ (e.target);
  if (input.files && input.files.length > 0) chooseFiles(Array.from(input.files), 'upload');
  input.value = ''; // lets the same file be chosen again
});

const zoneText = $('zone-text');
const zoneDefault = zoneText.textContent;
setupDropZone($('dropzone'), (files) => chooseFiles(Array.from(files), 'upload'), (over) => { zoneText.textContent = over ? T.dragOver : zoneDefault; });

$('sample-btn').addEventListener('click', async () => {
  if (sampleBusy) return;
  sampleBusy = true;
  try {
    const res = await fetch(SAMPLE_PATH, { cache: 'no-store' });
    if (!res.ok) throw new Error('missing');
    const blob = await res.blob();
    const file = new File([blob], 'practice-example.png', { type: blob.type || 'image/png' });
    const check = validateFiles([file]);
    if (!check.ok) throw new Error('unusable');
    usePicked(check.file, true);
  } catch {
    showUploadMessage(T.sampleMissing);
  } finally {
    sampleBusy = false;
  }
});

// ---------------------------------------------------------------- preview actions

$('replace-btn').addEventListener('click', () => pickFile('preview'));
$('remove-btn').addEventListener('click', () => {
  releaseScan();
  showStage('upload', $('h-upload'));
});
$('check-btn').addEventListener('click', () => { startCheck(); });

// ---------------------------------------------------------------- checking

function showError(code) {
  const d = describeStageError(code);
  $('error-what').textContent = d.what;
  $('error-next').textContent = d.retry ? `${d.next} Your image is still chosen.` : d.next;
  $('retry-btn').hidden = !d.retry;
  $('error-code').textContent = `Error code: ${d.code}`;
  showStage('error', $('h-error')); // focus moves to the heading; no separate alert
}

async function startCheck() {
  if (run || !picked) return; // a second activation in the same instant starts nothing
  const mine = { controller: new AbortController(), cancelled: false, timer: 0 };
  run = mine;
  const { file, sample } = picked;
  processing.reset();
  $('still-working').hidden = true;
  showStage('processing', $('h-processing'));
  mine.timer = setTimeout(() => {
    if (run !== mine) return;
    $('still-working').hidden = false;
    announce(T.stillWorking); // once
  }, 10000);

  let extraction = null;
  try {
    extraction = await extractFromImage(file, {
      signal: mine.controller.signal,
      onProgress: (info) => { if (run === mine) processing.onProgress(info); },
    });
  } catch {
    extraction = null;
  }
  clearTimeout(mine.timer);
  if (run !== mine) return; // replaced, cleared or left while waiting
  run = null;

  const failed = !extraction || extraction.status === 'failed';
  if (mine.cancelled && failed) {
    // Stopped by the person: not an error. Back to the preview with the image still chosen.
    disposeExtraction();
    processing.reset();
    showStage('preview', $('h-preview'));
    announce(T.stopped);
    return;
  }
  if (failed) {
    const first = extraction && Array.isArray(extraction.errors) ? extraction.errors[0] : null;
    disposeExtraction();
    showError(first && typeof first.code === 'string' ? first.code : 'PROCESSING_FAILED');
    return;
  }
  if (mine.cancelled) announce(T.alreadyFinished); // Cancel arrived too late: nothing is thrown away

  // Stage 5 has no pipeline events. It runs on this thread and may never be painted (Wren 03, R2).
  processing.settleBefore(4);
  if (!extraction.ocr) processing.finish(3, 'failed');
  if (extraction.qr && extraction.qr.status === 'failed') processing.finish(2, 'failed');
  processing.start(4);
  let analysis;
  let analyzedAt;
  try {
    analysis = analyze(extraction);
    analyzedAt = new Date().toISOString(); // captured right after analyze(); this is the saved "Checked" time
    processing.finish(4, 'done');
  } catch {
    processing.finish(4, 'failed');
    disposeExtraction();
    showError('PROCESSING_FAILED');
    return;
  }

  current = { analysis, analyzedAt };
  const stages = processing.record();
  preview.clear(); // the image is no longer needed on screen: revoke the object URL
  picked = null;   // and drop the file reference
  savedId = null;
  try {
    ui = renderResults($('results-root'), {
      analysis, extraction, stages, sample, announce,
      onSave: (btn) => { if (current) saveDialog.open(btn); },
      onNewScan: () => { releaseScan(); showStage('upload', $('h-upload')); },
      onUndo: undoSave,
    });
  } catch {
    current = null;
    ui = null;
    disposeExtraction();
    showError('PROCESSING_FAILED');
    return;
  }
  showStage('results', ui.headline); // focus on the headline; no extra live message
}

$('cancel-btn').addEventListener('click', () => {
  if (run) {
    run.cancelled = true;
    run.controller.abort();
  } else if (stage === 'results' && ui) {
    announce(T.alreadyFinished); // a press that was handled after the check finished
    ui.headline.focus();
  }
});

$('retry-btn').addEventListener('click', () => { startCheck(); });
$('error-choose-btn').addEventListener('click', () => pickFile('preview'));

// ---------------------------------------------------------------- save (explicit, behind a dialog)

function buildSaveBody() {
  const p3 = P.P3;
  const box = h('div');
  const list = (items) => { const ul = h('ul'); for (const i of items) ul.append(approved(h('li', i))); return ul; };
  const strong = (text) => { const p = h('p'); p.append(h('strong', text)); return p; };
  // One paragraph, two sentences: where1 is approved; where2 is conditionally approved (verification pending, Forge).
  const where = h('p');
  where.append(approved(h('span', p3.where1)), document.createTextNode(' '), conditional(h('span', p3.where2)));
  box.append(approved(h('p', p3.intro)), strong(p3.keepsHeading), list(p3.keeps), strong(p3.notKeepsHeading), list(p3.notKeeps), where, approved(h('p', p3.deleteHow)));
  $('save-body').replaceChildren(box);
}

function showSaveError(err) {
  const f = saveFailure(err && typeof err.code === 'string' ? err.code : undefined);
  const box = $('save-error');
  box.replaceChildren();
  box.hidden = false;
  const body = h('div');
  // One paragraph: P9 or P9c (approved), then P9blocked (conditionally approved; verification pending, Forge) for BLOCKED only.
  // Natty's 2026-11-26 revision (F8): BLOCKED is P9 + P9blocked with no "Open My assessments" link (it supersedes the earlier D-A
  // mapping of P9c + link for BLOCKED). The link stays only for uncertain outcomes (f.notConfirmed), see messages.js.
  const para = h('p');
  para.append(approved(h('span', f.base)));
  if (f.blocked) para.append(document.createTextNode(' '), conditional(h('span', f.blocked)));
  body.append(para);
  if (f.notConfirmed) {
    // The outcome is unknown, so offer a way to check without losing the result on screen.
    const link = h('a', 'Open My assessments', 'btn btn-secondary');
    link.href = 'assessments.html';
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.append(h('span', ' (opens in a new tab)', 'visually-hidden'));
    body.append(link);
  }
  box.append(glyph('x-circle'), body);
  $('save-confirm').textContent = 'Try again';
}

const saveDialog = setupModal({
  dialog: $('save-dialog'),
  confirmBtn: $('save-confirm'),
  cancelBtn: $('save-cancel'),
  initialFocus: () => $('save-title'),
  onOpen: () => {
    $('save-error').hidden = true;
    $('save-error').replaceChildren();
    $('save-confirm').textContent = 'Save locally';
    buildSaveBody();
  },
  run: async () => {
    if (!current) throw new Error('no current result');
    // Only the analysis result and the two metadata values go to storage; storage derives its own closed-set record from it.
    const record = await storage.save(current.analysis, { scannedAt: current.analyzedAt, appVersion: APP_VERSION });
    savedId = record.id;
  },
  onError: showSaveError,
  onSuccess: () => { if (ui) ui.showSaved(); }, // focus is moved to the confirmation when the dialog closes
  fallbackFocus: () => (ui ? ui.confirmEl || ui.headline : null),
});

async function undoSave() {
  if (!ui || !savedId) return;
  try {
    await storage.deleteOne(savedId);
  } catch (err) {
    if (!(err && err.code === 'NOT_FOUND')) { // "Removed" is shown only when the record is really gone
      ui.setNote(P.P4c, 'conditional');
      announce(P.P4c);
      return;
    }
  }
  savedId = null;
  const btn = ui.showUnsaved();
  ui.setNote(P.P4b);
  if (btn) btn.focus();
  announce(P.P4b);
}

// ---------------------------------------------------------------- start

window.addEventListener('pagehide', releaseScan); // leaving the page cancels the run and frees everything
// Back/forward cache: pagehide already released the scan, so a restored page must return to the upload stage
// instead of showing an empty Results stage. Nothing is stored or reloaded.
window.addEventListener('pageshow', (event) => {
  if (!event.persisted) return;
  // A dialog that was open when the person left must not come back; close() also runs the dialog's normal close handling.
  const sd = $('save-dialog');
  if (sd && sd.open) sd.close();
  releaseScan();
  showStage('upload', $('h-upload'));
});

const supported = typeof Worker === 'function' && typeof WebAssembly === 'object' && typeof URL.createObjectURL === 'function'
  && typeof HTMLDialogElement === 'function';
if (!supported) {
  $('unsupported').hidden = false;
  $('stages').hidden = true;
} else {
  showStage('upload');
}
