'use strict';
// Synthetic AnalysisResult (ADR-0001 shape, illustrative). Fictional domains only.
// The second evidence string looks hostile on purpose: it must appear as plain text.
window.SAMPLE_RESULT = {
  signs: [
    {
      id: 's1',
      category: 'Urgent wording',
      level: 'not shown',
      explanation: 'Messages that press you to act right away leave little time to think. Pausing to check is a reasonable step.',
      evidence: 'Act now or your account will be closed',
      source: 'ocr'
    },
    {
      id: 's2',
      category: 'Shortened web address',
      level: 'not shown',
      explanation: 'A shortened address hides where it leads until it is opened. Looking at the full address first can help.',
      evidence: '<img src=x onerror=alert(1)> Act now & verify',
      source: 'qr'
    }
  ],
  urls: [
    { raw: 'https://short.example.test/a1b2', scheme: 'https', host: 'short.example.test', path: '/a1b2' }
  ],
  limitations: [
    'Text reading can misread characters, which can add or hide signs.',
    'ScamShield cannot confirm who sent a message.'
  ]
};
