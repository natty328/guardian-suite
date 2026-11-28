// Guardian Suite shell (owner: Sage). Loaded on every page.
// Applies the saved appearance (light, dark or "Match my device") and wires the header Appearance select.
// The preference lives in storage (getAppearance / setAppearance, key guardian-suite.appearance); this file stores nothing itself.
// If storage is blocked the choice still applies to this page and no error is shown (approved behavior).
//
// Early application: js/shell/theme-early.js (classic script in <head>, read-only) sets the same attribute before first paint;
// this module still applies it again, owns the select, and is the only writer.

import { getAppearance, setAppearance } from '../storage/index.js';

/** @param {string} value 'light' | 'dark' | 'system' */
export function applyAppearance(value) {
  const root = document.documentElement;
  if (value === 'light' || value === 'dark') root.setAttribute('data-theme', value);
  else root.removeAttribute('data-theme');
}

function initAppearance() {
  applyAppearance(getAppearance());
  const item = document.getElementById('appearance-item');
  const select = /** @type {HTMLSelectElement|null} */ (document.getElementById('appearance'));
  if (!item || !select) return;
  const setIcon = (v) => { if (item) item.dataset.icon = v; }; // sun for Light, moon for Dark, half circle for Match my device (decorative)
  select.value = getAppearance();
  setIcon(select.value);
  item.hidden = false; // the control is shown only when scripting works, so it is never a dead control
  select.addEventListener('change', () => {
    const value = select.value;
    try { setAppearance(/** @type {any} */ (value)); } catch { /* an invalid value cannot come from the fixed options */ }
    applyAppearance(value);
    setIcon(value);
    // Focus stays on the select; nothing is announced (the selected value is the feedback).
  });
}

initAppearance();
