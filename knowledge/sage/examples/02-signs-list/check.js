'use strict';
// Self-check page script. Renders three cases into scratch containers and compares
// container.innerHTML (a read of the serialized DOM) with the exact expected strings.
// Writes PASS/FAIL lines with textContent and sets body[data-check-done="true"].
// Not yet executed. Needs Natty's approval to run.
(function () {
  var EXPECTED_A =
    '<h2 id="signs-heading" tabindex="-1">Signs noticed</h2>' +
    '<ul class="signs">' +
    '<li data-sign-id="s1"><p class="sign-head"><strong>Urgent wording</strong> <span class="sign-source">(from text read in the image)</span></p>' +
    '<p class="sign-why">Messages that press you to act right away leave little time to think. Pausing to check is a reasonable step.</p>' +
    '<p class="sign-evidence"><span class="label">Evidence shown as text: </span><span class="evidence">“Act now or your account will be closed”</span></p></li>' +
    '<li data-sign-id="s2"><p class="sign-head"><strong>Shortened web address</strong> <span class="sign-source">(from a QR code)</span></p>' +
    '<p class="sign-why">A shortened address hides where it leads until it is opened. Looking at the full address first can help.</p>' +
    '<p class="sign-evidence"><span class="label">Evidence shown as text: </span><span class="evidence">“&lt;img src=x onerror=alert(1)&gt; Act now &amp; verify”</span></p></li>' +
    '</ul>' +
    '<p class="next-step">A sign is a reason to look more closely, not a conclusion. If you are unsure, consider checking with the sender in a way you already trust.</p>' +
    '<h2 id="urls-heading">Web addresses found</h2>' +
    '<ul class="urls"><li><code>https://short.example.test/a1b2</code> <span class="note">(shown as text only; not a link)</span></li></ul>' +
    '<h2 id="limits-heading">What this check cannot tell you</h2>' +
    '<ul class="limits"><li>Text reading can misread characters, which can add or hide signs.</li><li>ScamShield cannot confirm who sent a message.</li></ul>';

  var EXPECTED_B =
    '<h2 id="signs-heading" tabindex="-1">Signs noticed</h2>' +
    '<p class="notice">ScamShield did not notice any of the signs it looks for. That is not a judgment about the screenshot.</p>';

  var EXPECTED_C =
    '<h2 id="signs-heading" tabindex="-1">Signs noticed</h2>' +
    '<p class="notice">The results could not be shown.</p>';

  var lines = [];

  function check(name, ok) { lines.push((ok ? 'PASS ' : 'FAIL ') + name); }

  function run(input) {
    var box = document.createElement('div');
    renderSigns(box, input);
    return box;
  }

  var a = run(window.SAMPLE_RESULT);
  check('A innerHTML equals expected', a.innerHTML === EXPECTED_A);
  check('A no img, script, a or [href] elements', a.querySelectorAll('img, script, a, [href]').length === 0);
  check('A evidence text is the literal hostile string',
    a.querySelectorAll('.evidence')[1].textContent === '“' + window.SAMPLE_RESULT.signs[1].evidence + '”');
  check('A urls are <code>, not links', a.querySelectorAll('.urls code').length === 1);

  check('B empty signs innerHTML equals expected',
    run({ signs: [], urls: [], limitations: [] }).innerHTML === EXPECTED_B);
  check('C null input innerHTML equals expected', run(null).innerHTML === EXPECTED_C);
  check('C missing signs array innerHTML equals expected', run({}).innerHTML === EXPECTED_C);

  // The visible demo uses the same renderer on the real page container.
  var demo = document.getElementById('results');
  renderSigns(demo, window.SAMPLE_RESULT);
  demo.querySelector('#signs-heading').focus(); // focus once, after render

  document.getElementById('check-output').textContent = lines.join('\n');
  document.body.setAttribute('data-check-done', 'true');
})();
