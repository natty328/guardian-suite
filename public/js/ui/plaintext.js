// Plain-text display for untrusted text (owner: Sage). OCR text, QR contents, URLs, evidence and file names are
// attacker-controlled. They are inserted with textContent only, are never links, and invisible or direction-changing
// characters are shown as visible <U+XXXX> markers instead of being passed to the browser.
//
// There is no shared Cipher helper in public/ yet. This is a local port of Cipher's example
// knowledge/cipher/examples/01-render-plain-text/render-plain-text.js with ONE deliberate difference: newline (U+000A)
// and tab (U+0009) are kept as real characters so multi-line text keeps its line breaks (white-space: pre-wrap).
// Cipher/cipher-review should confirm or replace it with the shared helper.

// Written entirely as escapes on purpose: this file contains no literal invisible characters. The u flag is REQUIRED
// (astral ranges, and valid surrogate pairs count as one code point; only LONE surrogates match \uD800-\uDFFF).
const HIDDEN = /[\u0000-\u0008\u000B-\u001F\u007F-\u009F\u00AD\u034F\u061C\u115F\u1160\u17B4\u17B5\u180B-\u180F\u200B-\u200F\u2028-\u202E\u2060-\u206F\u3164\uFE00-\uFE0F\uFEFF\uFFA0\uFFF9-\uFFFB\uFFFE\uFFFF\uD800-\uDFFF\u{1BCA0}-\u{1BCA3}\u{1D173}-\u{1D17A}\u{E0000}-\u{E007F}\u{E0100}-\u{E01EF}]/gu;

/** @param {string} text */
export function showHiddenChars(text) {
  return text.replace(HIDDEN, (ch) => `<U+${ch.codePointAt(0).toString(16).toUpperCase().padStart(4, '0')}>`);
}

/**
 * Set `el` to one text node holding the value as plain text.
 * Order: cut characters, cut lines, mark hidden characters, then append the notes.
 * @param {HTMLElement} el
 * @param {unknown} value
 * @param {number} [maxChars] cap in code points (default 5000); a note says how much was cut
 * @param {number} [maxLines] cap in lines (default 50); a note says how many were cut
 * @returns {{truncated: boolean, linesCut: number}}
 */
export function setPlainText(el, value, maxChars = 5000, maxLines = 50) {
  let text = value === null || value === undefined ? '' : String(value);
  const points = Array.from(text);
  const truncated = points.length > maxChars;
  if (truncated) text = points.slice(0, maxChars).join('');
  const lines = text.split('\n');
  const linesCut = lines.length > maxLines ? lines.length - maxLines : 0;
  if (linesCut > 0) text = lines.slice(0, maxLines).join('\n');
  text = showHiddenChars(text);
  if (truncated) text += ` [cut short, ${points.length - maxChars} more characters not shown]`;
  if (linesCut > 0) text += ` [${linesCut} more lines not shown]`;
  el.textContent = text;
  return { truncated, linesCut };
}
