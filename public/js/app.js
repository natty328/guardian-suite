// Compatibility entry (owner: Sage). The pages load their own modules directly:
//   scamshield.html -> js/scamshield.js, assessments.html -> js/assessments.js (plus js/shell/shell.js on every page).
// This file only forwards to the right page module, so any older reference to js/app.js keeps working.
// APP_VERSION lives in js/scamshield.js and stays '0.0.0-skeleton' until integration is verified (Natty).
if (document.getElementById('stages')) await import('./scamshield.js');
else if (document.getElementById('history-root')) await import('./assessments.js');
