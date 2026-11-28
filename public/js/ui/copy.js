// Interface wording in one place (owner: Sage). Sources: docs/design/ux/06-proposed-wording.md and 03/04/02.
// Classes (from 06): E = frozen engine text, shown verbatim and never stored here. A = already approved by Natty.
// T = ordinary interface copy. P = privacy or storage wording: approved or conditionally approved by Natty (D4, 2026-11-25).
//
// The P-class strings below carry Natty's consolidated D4 owner wording (docs/privacy/d4-owner-decision-2026-11-25.md).
// Every element that shows one carries data-wording="approved-d4", or "conditional-d4" for the conditionally approved items
// (P3-where2, P14, P11-3, P9blocked, P4c, P9b, Res-intro). Conditionally approved; verification pending (Forge).
// Excluded on purpose: P1b, P12 (HELD) and any statement about where processing happens or about networks or servers. No lock icon.
// No "safe", "fraud" or "scam confirmed" appears in this file except inside engine text (not stored here).

export const STAGE_NAMES = Object.freeze([
  'Preparing the image',
  'Improving the image for reading',
  'Looking for a QR code',
  'Reading the text',
  'Checking for warning signs',
]);

/** Who does each stage, in the same order as STAGE_NAMES (plain labels for Layer 3; no statement about where anything runs). */
export const STAGE_DOERS = Object.freeze([
  'the browser',
  'OpenCV.js',
  'OpenCV.js',
  'Tesseract.js',
  'rule-based assessment logic',
]);

/** Layer 3 "Who does what": four parts, each named by what actually does the work. */
export const L3_WHO = Object.freeze([
  ['The browser', 'opens the image you chose, fills any see-through areas with white, and makes the picture smaller if its longest side is over 3000 pixels.'],
  ['OpenCV.js', 'is the image-processing tool. It turns the picture grey, finds and outlines a QR code, makes small images larger, raises the contrast, and makes the picture black and white. It only does the steps that are needed.'],
  ['Tesseract.js', 'is the text reader. It turns the words in the picture into text. It reads English.'],
  ['The rule-based assessment logic', 'is a set of fixed rules that look at the text for common warning signs. It is not AI, and it does not give a verdict.'],
]);

/** Layer 3 "Steps applied": which tool does each step. Unknown ids get no label. */
export const STEP_DOERS = Object.freeze({
  grayscale: 'OpenCV.js',
  upscale: 'OpenCV.js',
  contrast: 'OpenCV.js, CLAHE',
  threshold: 'OpenCV.js',
});

/** Stage state words (never colour or icon alone). */
export const STATE_WORDS = Object.freeze({ waiting: 'Waiting', progress: 'In progress', done: 'Done', failed: "Couldn't finish" });

// ---- P-class: approved D4 wording; items marked "conditional" below are conditionally approved (verification pending, Forge). ----
export const P = Object.freeze({
  P1a: 'Assessments are not saved automatically.',
  // P1b (processing location) and P12: HELD, intentionally absent.
  P3: Object.freeze({
    title: 'Save this assessment?',
    intro: 'Assessments are not saved automatically. You choose whether to save this one.',
    keepsHeading: 'If you save, this browser will keep:',
    keeps: Object.freeze([
      'When you checked (date and time)',
      'The overall result',
      'A short summary and the kinds of warning signs noted',
      'Notes about anything that could not be read or checked',
      'Technical information used to manage your saved assessment (a random ID, app version and data-format version).',
    ]),
    notKeepsHeading: 'The saved assessment will not include:',
    notKeeps: Object.freeze(['Your image or its file name', 'The text read from your image', 'Any links or QR code contents']),
    where1: 'Your saved assessment will be stored locally in this browser.',
    where2: 'If you share this browser profile with someone else, they may be able to view your saved assessments.', // conditional-d4: conditionally approved; verification pending (Forge)
    deleteHow: 'You can delete it at any time from My assessments.',
  }),
  P4: 'Saved in this browser. You can find it in My assessments.',
  P4b: 'Removed. This saved assessment is no longer in My assessments.',
  P4c: "We couldn't remove this saved assessment. You can check My assessments and try deleting it there.", // conditional-d4: conditionally approved; verification pending (Forge)
  P5: 'This result is not saved automatically. If you want to keep a summary for later, choose Save assessment.', // only where Save assessment is available
  P6: 'Saved assessments are stored in this browser. You can delete individual assessments from your history, or use Reset app data to delete all saved assessments.',
  P8: 'A saved assessment keeps a short summary only: the date and time, the overall result, the kinds of warning signs noted and any limits. It does not include your image, the text read from it, or any links or QR code contents.',
  P9: "We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen.", // only where failure is established (QUOTA, ABORTED, INVALID_RECORD)
  P9c: "We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again.", // used for UNSUPPORTED, UNKNOWN and other/missing codes
  // conditional-d4: conditionally approved; verification pending (Forge). BLOCKED now shows P9 followed by P9blocked (Natty 2026-11-26 revision; see messages.js).
  P9blocked: 'Another open Guardian Suite tab or window may be preventing this assessment from being saved. Close any other Guardian Suite tabs or windows and try again.',
  P9b: "We couldn't open your saved assessments. Your browser may be preventing access to saved data. You can still check images without saving an assessment.", // conditional-d4: conditionally approved; verification pending (Forge)
  P11Appearance: 'Your browser remembers your appearance choice when browser storage is available. This preference is separate from your saved assessments. Reset app data keeps it.',
  // P13, revised with Natty's Q4 Option A direction: the count is exact, and Reset removes both readable and unreadable assessments.
  P13: (n) => `${n === 1 ? '1 saved item couldn\'t be read, so it isn\'t shown.' : `${n} saved items couldn't be read, so they aren't shown.`} Reset app data removes both your readable and unreadable saved assessments. Your appearance setting is kept.`,
  P14: "Deletion is waiting for other open copies of Guardian Suite to close. Please close any other Guardian Suite tabs or windows. Saved assessments can't be shown until deletion finishes.", // conditional-d4: conditionally approved; verification pending (Forge)
  P14b: "Another open Guardian Suite tab or window may be preventing your saved assessments from opening. Close any other Guardian Suite tabs or windows and try again.", // conditional-d4: conditionally approved (Natty, 2026-11-26); verification pending (Forge). BLOCKED when no Reset from this tab is pending.
  O5: "Your browser may keep traces outside the app's control; browser site settings can clear more.", // shown beneath T16 and in the Reset dialog and About
  T16: 'Deletes all saved assessments in this browser, including any that could not be read. Your appearance setting is kept.',
  T17: 'Delete this saved assessment? It will be removed from My assessments.',
});

// ---- T-class ordinary copy ----
export const T = Object.freeze({
  uploadSupported: (types, limit) => `Supported: ${types}. Up to ${limit}.`,
  dragOver: 'Drop to choose this image',
  sampleName: 'Practice example (a made-up image)',
  previewAlt: 'The image you chose, shown so you can check it is the right one.',
  sampleAlt: 'Practice example, a made-up image.',
  stillWorking: 'Still working. You can stop at any time.',
  stopped: 'Checking was stopped.',
  alreadyFinished: 'The check had already finished, so here is the result.',
  sampleNoSave: 'This is a practice assessment. Only assessments of your own images can be saved.', // Natty, 2026-11-24
  sampleMissing: "The practice example couldn't be loaded. You can still choose your own image.",
  n1Next: 'If something still feels wrong, contact the organization using a phone number or website you already know.', // Wren T14, approved
  savedNext: 'Check anything like this through an official channel you already know, not through the message.', // Wren T15, approved
  incompleteHeading: 'This check is incomplete',
  noOtherChanges: 'No other changes to your image were needed.',
  noChanges: 'No changes to your image were needed.',
  noTextRead: 'No text was read.',
  readingExplain: 'This is a rough score from the text reader about how clearly it could read the words. It is not a chance of being right, and it does not say how reliable the assessment is.',
  n1Second: 'No specific warning signs were identified in the text.',
  historyIntro: "Revisit the assessments you've chosen to keep.",
  historyEmptyHeading: 'No saved assessments yet',
  historyEmpty: 'Assessments you choose to save will appear here.',
  deleteFailed: "We couldn't delete that. Try again.",
  deleted: 'Assessment deleted.',
  unsupportedBrowser: 'This browser may not support the tools ScamShield needs. Try a current version of your browser.',
});

// ---- A-class: Reset app data results (approved by Natty; storage proposal section 6; Wren 04 section 2.5) ----
export const A = Object.freeze({
  resetDone: 'Saved scan data was deleted. Your appearance setting was kept.',
  // resetBlocked removed 2026-11-26: Natty approved P14 for the blocked-Reset dialog state (see messages.js).
});

// The examined-QR line (storage proposal section 7, Q9 draft). Natty still confirms it (UX 09 Q5).
export const QR_EXAMINED_LINE = 'Web addresses read from a QR code were checked as text for the same warning signs as links in the text. This does not verify where they lead.';

export const SEVERITY_WORDS = Object.freeze({ significant: 'Significant', notable: 'Notable', minor: 'Minor' });
export const SEVERITY_PIPS = Object.freeze({ significant: 3, notable: 2, minor: 1 });

// Untrusted-text labels (T11).
export const LABEL = Object.freeze({
  ocr: 'Text from your image',
  link: 'Link found in your image (not clickable)',
  qr: 'Text inside the QR code (not clickable)',
});

// Layer 3 "Steps applied": plain names for step ids. Unknown ids are shown as plain text.
export const STEP_NAMES = Object.freeze({
  grayscale: 'Turned the image grey',
  upscale: 'Made the image larger',
  denoise: 'Reduced speckle',
  contrast: 'Raised the contrast',
  threshold: 'Made it black and white',
  deskew: 'Straightened the image',
});

export const PREVIEW_CAPTIONS = Object.freeze({
  original: 'Original (as the tools received it)',
  grayscale: 'Grayscale',
  ocrInput: 'What the text reader saw',
  qrOverlay: 'QR code outline',
});
// Layer 3 QR view (annotated view, Option A). The outline only shows where a code was detected and read.
export const QR_VIEW = Object.freeze({
  alt: 'Where a QR code was found (outline drawn by OpenCV.js)',
  caption: 'Where a QR code was found (outline drawn by OpenCV.js)',
  note: 'The outline shows where a QR code was detected and read. It is not a warning by itself. The contents of the QR code are considered separately in your assessment, when they can be checked.',
});
export const PREVIEW_ORDER =Object.freeze(['original', 'grayscale', 'ocrInput', 'qrOverlay']);

export const L3_DEFINITIONS = Object.freeze([
  ['Reading', 'Turning the picture into text. This can make mistakes.'],
  ['Checking', 'Looking for warning signs in that text using fixed rules. It only looks for certain patterns.'],
  ['Verifying', 'Confirming with the real organization through an official channel you already know. Only you can do this. This tool does not.'],
]);

// ---- Layer 2, "Why these signs matter" ----
// PROPOSED by Wren (02 section 7), pending source review by Quill and Cipher (brief section 8: educational claims must be
// sourced and reviewed). Shown only for categories present in the result. Replace or remove after review.
export const LAYER2_BY_CATEGORY = Object.freeze({
  'Urgency or pressure': 'Messages that push you to act right away leave little time to check. Taking a moment first is a reasonable response.',
  'Request for sensitive information or payment': 'A request by message for a password, a code, personal details or a payment is one of the common signs people are advised to check.',
  'Suspicious link': "Shortened links and web addresses with a small difference in spelling can hide where a link goes. Typing the organization's address yourself avoids relying on the link.",
  'Possible impersonation': 'A message can say it is from a bank or a delivery service without being from them. Contacting the organization through a number or website you already know is a way to check.',
});
export const LAYER2_SEVERITY = 'These describe how much a single sign stands out. They do not say how likely it is that something is wrong.';
export const LAYER2_CHECK_YOURSELF = 'If you want to check a message yourself, contact the organization through a number or website you already know, not through the message.';
