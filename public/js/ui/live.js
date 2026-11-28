// Live regions (owner: Sage). Two regions exist in every page from load and start empty:
// a polite one (role="status") and an assertive one (role="alert"). Messages are short, plain text.
// Nothing is announced when focus already moves to the new content (Wren, 05 section 3).

function region(id) { return document.getElementById(id); }

/** Polite status message. */
export function announce(message) {
  const el = region('live-polite');
  if (!el) return;
  el.textContent = '';
  el.textContent = message;
}

/** Assertive message, for errors the person needs to hear at once. */
export function announceAlert(message) {
  const el = region('live-alert');
  if (!el) return;
  el.textContent = '';
  el.textContent = message;
}

export function clearLive() {
  for (const id of ['live-polite', 'live-alert']) {
    const el = region(id);
    if (el) el.textContent = '';
  }
}
