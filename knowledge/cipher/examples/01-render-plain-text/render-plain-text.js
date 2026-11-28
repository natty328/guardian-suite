// Example 01: show untrusted OCR/QR text as plain text only.
// Status: Unverified. Pure functions were run once by Cipher in Node (see README); the DOM part was not run.
// No network, no innerHTML. Revision 2026-11-24 (review finding F1/F2): wider hidden-character class, line cap.
// All hidden characters are written as escapes on purpose, so this file contains no invisible characters itself.
'use strict';

var MAX_CHARS = 5000; // cap in code points; placeholder, not a tested number
var MAX_LINES = 50;   // cap in lines for multi-line text; placeholder, display only

// Hidden or confusable characters, shown as <U+XXXX> markers. U+000A (newline) and U+0009 (tab) are NOT in this class:
// they stay real characters so multi-line text keeps its breaks. U+00A0 and the U+2000-200A spaces are also NOT
// marked (ordinary visible-width spaces that OCR output contains often). The u flag is REQUIRED (astral ranges).
var HIDDEN_CHARS = new RegExp(
  '[' +
  '\\u0000-\\u0008\\u000B-\\u001F\\u007F-\\u009F' + // C0 (except tab, newline), DEL, C1
  '\\u00AD\\u034F\\u061C' +                          // soft hyphen, combining grapheme joiner, Arabic letter mark
  '\\u115F\\u1160\\u17B4\\u17B5' +                   // Hangul and Khmer invisible fillers/vowels
  '\\u180B-\\u180F' +                                // Mongolian variation selectors, vowel separator (U+180E)
  '\\u200B-\\u200F' +                                // zero-width space/joiners, LRM, RLM
  '\\u2028-\\u202E' +                                // line/paragraph separators, bidi embeddings and overrides
  '\\u2060-\\u206F' +                                // word joiner, invisible operators, bidi isolates, deprecated
  '\\u3164\\uFFA0' +                                 // Hangul filler, halfwidth Hangul filler
  '\\uFE00-\\uFE0F' +                                // variation selectors
  '\\uFEFF' +                                        // zero-width no-break space / BOM
  '\\uFFF9-\\uFFFB\\uFFFE\\uFFFF' +                  // interlinear annotation, noncharacters
  '\\uD800-\\uDFFF' +                                // LONE surrogates only (valid pairs are one code point under u)
  '\\u{1BCA0}-\\u{1BCA3}' +                          // shorthand format controls
  '\\u{1D173}-\\u{1D17A}' +                          // musical formatting controls
  '\\u{E0000}-\\u{E007F}' +                          // tag characters
  '\\u{E0100}-\\u{E01EF}' +                          // variation selectors supplement
  ']', 'gu');

function showHiddenChars(text) {
  return text.replace(HIDDEN_CHARS, function (ch) {
    var hex = ch.codePointAt(0).toString(16).toUpperCase(); // codePointAt, not charCodeAt: astral characters
    while (hex.length < 4) hex = '0' + hex;
    return '<U+' + hex + '>';
  });
}

// Replaces the container's content with ONE text node (or nothing if empty).
// Order: cap characters, cap lines, then mark hidden characters. The caller keeps the original value; this only
// changes what is shown. Returns {truncated: boolean, linesCut: number}.
function renderPlainText(container, value, maxChars, maxLines) {
  var limit = maxChars === undefined ? MAX_CHARS : maxChars;
  var lineLimit = maxLines === undefined ? MAX_LINES : maxLines;
  var text = (value === null || value === undefined) ? '' : String(value);
  var points = Array.from(text); // code points, so no split surrogate pairs
  var truncated = points.length > limit;
  if (truncated) {
    text = points.slice(0, limit).join('');
  }
  var lines = text.split('\n'); // the only real line break left after marking (CR, U+2028, U+2029 are marked)
  var linesCut = lines.length > lineLimit ? lines.length - lineLimit : 0;
  if (linesCut > 0) {
    text = lines.slice(0, lineLimit).join('\n');
  }
  text = showHiddenChars(text);
  if (truncated) {
    text += ' [truncated, ' + (points.length - limit) + ' more characters]';
  }
  if (linesCut > 0) {
    text += ' [' + linesCut + ' more lines not shown]';
  }
  container.textContent = text; // never parsed as HTML
  return { truncated: truncated, linesCut: linesCut };
}

// Self-check for Forge's page. Pass the page's `document`. Returns one record per case.
function renderPlainTextChecks(doc) {
  var cases = [
    { id: 'A', input: '<img src=x onerror=alert(1)>',
      text: '<img src=x onerror=alert(1)>', kids: 1 },
    { id: 'B', input: 'javascript:alert(1)',
      text: 'javascript:alert(1)', kids: 1 },
    { id: 'C', input: 'pay‮exe.txt',
      text: 'pay<U+202E>exe.txt', kids: 1 },
    { id: 'D', input: new Array(5002).join('a'), // 5001 'a'
      text: new Array(5001).join('a') + ' [truncated, 1 more characters]', kids: 1 },
    { id: 'E', input: '', text: '', kids: 0 },
    { id: 'F', input: 'a b c­d⁠e᠎f͏gᅟhㅤi',
      text: 'a<U+2028>b<U+2029>c<U+00AD>d<U+2060>e<U+180E>f<U+034F>g<U+115F>h<U+3164>i', kids: 1 },
    { id: 'G', input: 'x😀y\u{E0041}z',
      text: 'x😀y<U+E0041>z', kids: 1 },
    { id: 'H', input: 'one\ntwo\tthree\nfour',
      text: 'one\ntwo\tthree\nfour', kids: 1 }
  ];
  return cases.map(function (c) {
    var box = doc.createElement('div');
    doc.body.appendChild(box);
    renderPlainText(box, c.input);
    var r = {
      id: c.id,
      childCount: box.childNodes.length,
      firstNodeType: box.firstChild ? box.firstChild.nodeType : null, // 3 = text node
      elementCount: box.querySelectorAll('*').length,
      textContent: box.textContent
    };
    r.pass = r.childCount === c.kids && r.elementCount === 0 &&
      r.textContent === c.text && (c.kids === 0 || r.firstNodeType === 3);
    doc.body.removeChild(box);
    return r;
  });
}

if (typeof globalThis !== 'undefined') {
  globalThis.showHiddenChars = showHiddenChars;
  globalThis.renderPlainText = renderPlainText;
  globalThis.renderPlainTextChecks = renderPlainTextChecks;
}
