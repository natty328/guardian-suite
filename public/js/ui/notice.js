// Small message blocks (owner: Sage). Text goes in through textContent only.
import { h } from './dom.js';
import { glyph } from './icons.js';

/**
 * A calm notice: an icon (decorative) and one or more paragraphs. Meaning is always in the text.
 * @param {string|string[]} lines
 * @param {{kind?: 'info'|'error', glyphName?: string}} [opts]
 * @returns {HTMLElement}
 */
export function notice(lines, { kind = 'info', glyphName } = {}) {
  const box = h('div', null, kind === 'error' ? 'error-box' : 'notice');
  const body = h('div');
  for (const line of Array.isArray(lines) ? lines : [lines]) body.append(h('p', line));
  box.append(glyph(glyphName || (kind === 'error' ? 'x-circle' : 'circle-info')), body);
  return box;
}
