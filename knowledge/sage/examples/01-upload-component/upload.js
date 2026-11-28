'use strict';
// Upload component example. No network, no innerHTML. Dynamic text uses textContent only.
// Processing is a stand-in (a short timer). The real pipeline is Vera's.
(function () {
  var ALLOWED_TYPES = ['image/png', 'image/jpeg', 'image/webp'];
  var MAX_BYTES = 5000000; // placeholder limit; ADR-0001 leaves the real limit open

  var MESSAGES = {
    type: 'This file type is not supported. Please choose a PNG, JPEG or WebP image.',
    size: 'This file is too large. The limit is 5 MB. Please choose a smaller image.',
    count: 'Please choose one image at a time.',
    failed: 'Processing did not finish. Please try again or choose a different image.'
  };

  var input = document.getElementById('file-input');
  var dropzone = document.getElementById('dropzone');
  var statusEl = document.getElementById('status');
  var errorEl = document.getElementById('upload-error');
  var resultEl = document.getElementById('result');
  var headingEl = document.getElementById('result-heading');
  var detailEl = document.getElementById('result-detail');

  var runId = 0; // newest selection wins; older results are ignored
  var processor = function () {
    return new Promise(function (resolve) { setTimeout(resolve, 400); });
  };

  function formatKB(bytes) { return (bytes / 1000).toFixed(1) + ' KB'; }

  function setError(text) {
    errorEl.textContent = text;
    if (text) { input.setAttribute('aria-invalid', 'true'); }
    else { input.removeAttribute('aria-invalid'); }
  }

  function reset() {
    setError('');
    statusEl.textContent = '';
    resultEl.hidden = true;
    detailEl.textContent = '';
  }

  function validate(file) {
    if (ALLOWED_TYPES.indexOf(file.type) === -1) { return MESSAGES.type; }
    if (file.size > MAX_BYTES) { return MESSAGES.size; }
    return '';
  }

  // The one entry point. The file picker and the drop zone both call this.
  function handleFiles(files) {
    runId += 1;
    var myRun = runId;
    reset();
    if (files.length === 0) { return; } // picker cancelled: nothing to report

    var message = files.length > 1 ? MESSAGES.count : validate(files[0]);
    if (message) {
      input.value = '';          // do not leave a rejected file in the input
      setError(message);         // role="alert": announced right away
      input.focus();             // focus returns to the control to fix
      return;
    }

    var file = files[0];
    statusEl.textContent = 'Processing…'; // role="status": polite
    processor(file).then(function () {
      if (myRun !== runId) { return; }
      detailEl.textContent = 'Selected file: ' + file.name + ' (' + formatKB(file.size) + ')';
      resultEl.hidden = false;
      statusEl.textContent = 'Processing complete.';
      headingEl.focus();         // focus moves once, to the result heading
    }, function () {
      if (myRun !== runId) { return; }
      statusEl.textContent = '';
      setError(MESSAGES.failed);
      input.focus();
    });
  }

  input.addEventListener('change', function () { handleFiles(input.files); });

  // Drop zone: same rules as the input (mirror), never the only way in.
  dropzone.addEventListener('dragenter', function (e) {
    e.preventDefault();
    dropzone.classList.add('is-dragover');
  });
  dropzone.addEventListener('dragover', function (e) {
    e.preventDefault();
  });
  dropzone.addEventListener('dragleave', function (e) {
    if (!dropzone.contains(e.relatedTarget)) { dropzone.classList.remove('is-dragover'); }
  });
  dropzone.addEventListener('drop', function (e) {
    e.preventDefault();
    dropzone.classList.remove('is-dragover');
    var files = e.dataTransfer.files;
    if (files.length === 1) {
      try { input.files = files; } catch (err) { /* handleFiles still runs below */ }
    }
    handleFiles(files);
  });

  // Hook so a test page can swap the stand-in processor (for example, to reject).
  window.uploadDemo = {
    setProcessor: function (fn) { processor = fn; },
    MAX_BYTES: MAX_BYTES
  };
})();
