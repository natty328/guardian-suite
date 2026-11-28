// Shared helpers for untrusted text (owner: Cipher). Pure functions, no network, no DOM.
// Everything here treats input as plain data: capped, cleaned of hidden characters, never parsed as markup.

export const LIMITS = Object.freeze({
  OCR_CHARS: 20000,
  QR_ITEMS: 20,
  QR_ITEM_CHARS: 2000,
  URL_CHARS: 2048,
  URLS: 20,
  EVIDENCE_CHARS: 120,
  PARSED_FIELD_CHARS: 300,
  SIGNS: 40,
});

// Invisible or direction-changing characters, written as escapes so they stay visible in review:
// soft hyphen, combining grapheme joiner, Arabic letter mark, Hangul fillers, Khmer/Mongolian invisibles,
// zero-width and bidi controls (200B-200F, 202A-202E, 2060-206F), braille blank (2800), Hangul filler (3164),
// variation selectors (FE00-FE0F), BOM (FEFF), halfwidth Hangul filler (FFA0), tag characters (E0000-E007F)
// and variation selectors supplement (E0100-E01EF). The `u` flag is needed for the astral ranges.
const HIDDEN = /[­͏؜ᅟᅠ឴឵᠋-᠎​-‏‪-‮⁠-⁯⠀ㅤ︀-️﻿ﾠ\u{E0000}-\u{E007F}\u{E0100}-\u{E01EF}]/gu;
// C0/C1 control characters except tab and newline.
const CONTROL = /[\u0000-\u0008\u000B-\u001F\u007F-\u009F]/g;

function capText(s, max) {
  if (s.length <= max) return { text: s, cut: false };
  let t = s.slice(0, max);
  const last = t.charCodeAt(t.length - 1);
  if (last >= 0xd800 && last <= 0xdbff) t = t.slice(0, -1); // never leave half a surrogate pair
  return { text: t, cut: true };
}

/**
 * Cap, clean and normalise one untrusted string. The cap is applied before cleaning and again after NFKC
 * (normalisation can make text longer), so the limit always holds for the text that is matched.
 * @param {unknown} value
 * @param {number} max
 * @returns {{text:string, truncated:boolean, hidden:boolean, normalized:boolean}}
 */
export function prepare(value, max) {
  if (typeof value !== 'string') return { text: '', truncated: false, hidden: false, normalized: false };
  const first = capText(value, max);
  let truncated = first.cut;
  const stripped = first.text.replace(HIDDEN, '');
  const hidden = stripped.length !== first.text.length;
  let text = stripped.replace(CONTROL, ' ');
  let normalized = false;
  try {
    const n = text.normalize('NFKC');
    normalized = n !== text;
    text = n;
  } catch { /* keep as is */ }
  const second = capText(text, max);
  if (second.cut) { truncated = true; text = second.text; }
  return { text, truncated, hidden, normalized };
}

/** Clip to n characters without leaving half a surrogate pair. Result is plain text. */
export function clip(value, n) {
  const s = typeof value === 'string' ? value : '';
  if (s.length <= n) return s;
  let cut = s.slice(0, n - 1);
  const last = cut.charCodeAt(cut.length - 1);
  if (last >= 0xd800 && last <= 0xdbff) cut = cut.slice(0, -1);
  return cut + '…';
}

// Short words that are also common in other Latin-script languages (a, an, in, is, as, on, so, or, at, be, was, can)
// are left out on purpose: Spanish, Portuguese, Italian and German text almost always contains some of them.
const STOPWORDS = new Set(['the', 'and', 'to', 'of', 'are', 'been', 'you', 'your', 'for', 'it', 'with',
  'this', 'that', 'by', 'we', 'our', 'from', 'have', 'has', 'not', 'if', 'will', 'please', 'here', 'now', 'but']);

/**
 * Rough, local uncertainty check: could the English-only rules have applied to this text? It is NOT language
 * identification and never names a language. 'ok' = English looks established; 'unsupported' = English could not be
 * established (many non-Latin letters; or 4-7 words with no English stopword; or 8+ words with fewer than 2 distinct
 * English stopwords); 'unknown' = fewer than 4 words, too short to tell.
 * @param {string} text already passed through prepare()
 * @returns {'ok'|'unsupported'|'unknown'}
 */
export function languageHint(text) {
  const plain = text.split(/\s+/).filter((t) => !/[/@]/.test(t)).join(' ');
  const letters = plain.match(/\p{L}/gu) || [];
  if (letters.length >= 6) {
    let non = 0;
    for (const ch of letters) if (!/\p{Script=Latin}/u.test(ch)) non++;
    if (non / letters.length >= 0.3) return 'unsupported';
  }
  const words = plain.match(/\p{L}[\p{L}'’-]{0,29}/gu) || [];
  if (words.length < 4) return 'unknown';
  const found = new Set();
  for (const w of words) {
    const lw = w.toLowerCase();
    if (STOPWORDS.has(lw)) found.add(lw);
  }
  const needed = words.length >= 8 ? 2 : 1;
  return found.size >= needed ? 'ok' : 'unsupported';
}
