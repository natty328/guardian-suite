// Small DOM helpers (owner: Sage). All text goes in through textContent; nothing here parses markup.

/** Create an element with optional text and class. Text is inserted with textContent. */
export function h(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = String(text);
  if (className) node.className = className;
  return node;
}

/**
 * Own-property lookup for tables keyed by data. Returns undefined for non-string keys and for names such as
 * "constructor", "toString" or "__proto__" that only exist on Object.prototype.
 */
export function own(table, key) {
  return typeof key === 'string' && Object.hasOwn(table, key) ? table[key] : undefined;
}

/** Remove every child of `el`. */
export function clear(el) {
  el.replaceChildren();
}

/** Visually hidden text for screen readers. */
export function srOnly(text) {
  return h('span', text, 'visually-hidden');
}

/** Mark an element that shows privacy or storage wording approved by Natty (D4, 2026-11-25). */
export function approved(el) {
  el.dataset.wording = 'approved-d4';
  return el;
}

/** Mark an element that shows conditionally approved D4 wording. Conditionally approved; verification pending (Forge). */
export function conditional(el) {
  el.dataset.wording = 'conditional-d4';
  return el;
}
