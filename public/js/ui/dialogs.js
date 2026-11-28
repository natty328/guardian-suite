// Modal dialogs on native <dialog> (owner: Sage). showModal() gives a focus trap, an inert background and Escape-to-close.
// This module adds: the initial focus the caller chooses, focus returned to the opener on close, a busy state that blocks
// closing mid-action, and an inline message that stays in the dialog. A click on the backdrop does nothing (Wren): native
// dialogs do not close on a backdrop click, and no handler is added that would.

/**
 * @param {Object} o
 * @param {HTMLDialogElement} o.dialog
 * @param {HTMLButtonElement} o.confirmBtn
 * @param {HTMLButtonElement} o.cancelBtn
 * @param {() => HTMLElement|null} o.initialFocus  where focus goes on open
 * @param {() => Promise<void>} o.run             the action; reject to keep the dialog open
 * @param {(err: unknown) => void} o.onError      show the failure inside the dialog (and switch button labels if wanted)
 * @param {() => void} [o.onSuccess]              called after run() resolved, before the dialog closes
 * @param {() => void} [o.onOpen]                 reset messages and labels
 * @param {() => HTMLElement|null} [o.fallbackFocus]  used if the opener is gone
 * @param {string} [o.busyLabel]
 */
export function setupModal({ dialog, confirmBtn, cancelBtn, initialFocus, run, onError, onSuccess, onOpen, fallbackFocus, busyLabel }) {
  let opener = null;
  let busy = false;
  let savedLabel = confirmBtn.textContent;

  const setBusy = (on) => {
    busy = on;
    dialog.setAttribute('aria-busy', String(on));
    confirmBtn.setAttribute('aria-disabled', String(on)); // aria-disabled keeps focus in place
    cancelBtn.setAttribute('aria-disabled', String(on));
    if (busyLabel) {
      if (on) { savedLabel = confirmBtn.textContent; confirmBtn.textContent = busyLabel; } else confirmBtn.textContent = savedLabel;
    }
  };

  cancelBtn.addEventListener('click', () => { if (!busy) dialog.close(); });
  dialog.addEventListener('cancel', (e) => { if (busy) e.preventDefault(); }); // Escape does what Cancel does

  // Tab / Shift+Tab loop: focus wraps inside the open dialog and never leaves it. Escape is left to the native handler.
  const FOCUSABLE = 'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])';
  dialog.addEventListener('keydown', (e) => {
    if (e.key !== 'Tab' || e.altKey || e.ctrlKey || e.metaKey) return;
    const items = Array.from(dialog.querySelectorAll(FOCUSABLE)).filter(
      (el) => !el.disabled && !el.hidden && !el.closest('[hidden]') && el.getClientRects().length > 0
    );
    if (items.length === 0) { e.preventDefault(); dialog.focus(); return; }
    const first = items[0];
    const last = items[items.length - 1];
    const active = document.activeElement;
    const inside = items.includes(active);
    if (e.shiftKey && (active === first || !inside)) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && (active === last || !inside)) { e.preventDefault(); first.focus(); }
  });

  dialog.addEventListener('close', () => {
    setBusy(false);
    const usable = opener && opener.isConnected && !opener.hidden && !opener.disabled;
    const target = usable ? opener : (fallbackFocus && fallbackFocus());
    if (target) target.focus();
    opener = null;
  });

  confirmBtn.addEventListener('click', async () => {
    if (busy) return; // a second activation during the write does nothing
    setBusy(true);
    try {
      await run();
    } catch (err) {
      setBusy(false);
      onError(err);
      return;
    }
    setBusy(false);
    if (onSuccess) onSuccess();
    if (dialog.open) dialog.close();
  });

  return {
    /** @param {HTMLElement} trigger */
    open(trigger) {
      if (typeof dialog.showModal !== 'function') return false;
      opener = trigger;
      if (onOpen) onOpen();
      dialog.showModal();
      const target = initialFocus();
      if (target) target.focus();
      return true;
    },
    isBusy() { return busy; },
  };
}
