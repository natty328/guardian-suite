'use strict';
// renderSigns(container, analysisResult)
// Builds the signs list with createElement + textContent only.
// No innerHTML, no insertAdjacentHTML, no <a>, no href, no network.
// Input shape: AnalysisResult from ADR-0001 (illustrative, not final).
// The "level" field is not shown: its scale is still open (Cipher).
(function (global) {
  var SOURCE_TEXT = {
    ocr: '(from text read in the image)',
    qr: '(from a QR code)'
  };
  var SOURCE_UNKNOWN = '(source not known)';

  var NEXT_STEP = 'A sign is a reason to look more closely, not a conclusion. ' +
    'If you are unsure, consider checking with the sender in a way you already trust.';
  var NONE_FOUND = 'ScamShield did not notice any of the signs it looks for. ' +
    'That is not a judgment about the screenshot.';
  var CANNOT_SHOW = 'The results could not be shown.';

  // el(tag, text, attrs): attrs are set in insertion order with setAttribute.
  function el(tag, text, attrs) {
    var node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (name) { node.setAttribute(name, attrs[name]); });
    }
    if (text !== undefined && text !== null) { node.textContent = String(text); }
    return node;
  }

  function heading(id, text, focusable) {
    var attrs = { id: id };
    if (focusable) { attrs.tabindex = '-1'; }
    return el('h2', text, attrs);
  }

  function renderSign(sign) {
    var li = el('li', null, { 'data-sign-id': sign.id });

    var head = el('p', null, { 'class': 'sign-head' });
    head.appendChild(el('strong', sign.category));
    head.appendChild(document.createTextNode(' '));
    head.appendChild(el('span', Object.prototype.hasOwnProperty.call(SOURCE_TEXT, sign.source)
      ? SOURCE_TEXT[sign.source] : SOURCE_UNKNOWN, { 'class': 'sign-source' }));
    li.appendChild(head);

    li.appendChild(el('p', sign.explanation, { 'class': 'sign-why' }));

    var ev = el('p', null, { 'class': 'sign-evidence' });
    ev.appendChild(el('span', 'Evidence shown as text: ', { 'class': 'label' }));
    ev.appendChild(el('span', '“' + sign.evidence + '”', { 'class': 'evidence' }));
    li.appendChild(ev);
    return li;
  }

  function renderSigns(container, result) {
    container.replaceChildren();
    container.appendChild(heading('signs-heading', 'Signs noticed', true));

    if (!result || !Array.isArray(result.signs)) {
      container.appendChild(el('p', CANNOT_SHOW, { 'class': 'notice' }));
      return;
    }

    if (result.signs.length === 0) {
      container.appendChild(el('p', NONE_FOUND, { 'class': 'notice' }));
    } else {
      var list = el('ul', null, { 'class': 'signs' });
      result.signs.forEach(function (sign) { list.appendChild(renderSign(sign)); });
      container.appendChild(list);
      container.appendChild(el('p', NEXT_STEP, { 'class': 'next-step' }));
    }

    if (Array.isArray(result.urls) && result.urls.length > 0) {
      container.appendChild(heading('urls-heading', 'Web addresses found'));
      var urls = el('ul', null, { 'class': 'urls' });
      result.urls.forEach(function (u) {
        var li = el('li');
        li.appendChild(el('code', u.raw)); // text only: never a link
        li.appendChild(document.createTextNode(' '));
        li.appendChild(el('span', '(shown as text only; not a link)', { 'class': 'note' }));
        urls.appendChild(li);
      });
      container.appendChild(urls);
    }

    if (Array.isArray(result.limitations) && result.limitations.length > 0) {
      container.appendChild(heading('limits-heading', 'What this check cannot tell you'));
      var limits = el('ul', null, { 'class': 'limits' });
      result.limitations.forEach(function (text) { limits.appendChild(el('li', text)); });
      container.appendChild(limits);
    }
  }

  global.renderSigns = renderSigns;
})(window);
