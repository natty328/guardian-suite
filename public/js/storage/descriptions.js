// Fixed descriptions for saved assessments (owner: Nexus).
// Approved by Natty 2026-11-24 (docs/storage/schema-v2-proposal.md section 7), with his seven revisions
// copied character for character: W1, N1, U1, STRONG_DISCLAIMER, QR_DISCLAIMER, url-nonhttps-scheme, url-userinfo.
// Do not reword. The Q9 QR lines and the other non-revised texts are approved as drafted; the Q9 QR lines are
// still to be confirmed in the UX pass.
//
// Text is looked up by code only. Stored records hold codes, never text, so a record cannot inject text into
// the page. Every value here is plain text: render it with textContent, never innerHTML.
//
// Word policy (Natty, decision 13): the three policy words listed in the proposal (section 7) may appear ONLY
// inside the four exact strings W1, N1, STRONG_DISCLAIMER and QR_DISCLAIMER. Any other occurrence in a string
// of this file is a defect.

import { readRecord } from './schema.js';
import { StorageError } from './errors.js';

export const STATE_LABELS = Object.freeze({
  strong: 'Strong warning signs',
  closer: 'Worth a closer look',
  none: 'No specific warning signs identified',
  unable: 'Unable to assess',
});

export const SUMMARY_TEXT = Object.freeze({
  S1: 'A request for sensitive information or payment appeared together with a link that has unusual features.',
  S2: 'A request for payment by a hard-to-reverse method appeared together with pressure or a link that has unusual features.',
  S3: 'A link with a very unusual form appeared together with other warning signs.',
  S4: 'A request for a password, code or similar secret appeared together with pressure and a claim to be from an organization.',
  S5: 'A request for a password, code or similar secret appeared together with a threat or a demand to act right away.',
  S6: 'A request to pay a fee appeared together with a link that has unusual features and either a time limit or a claim to be from an organization.',
  S7: 'The text appeared to ask for a password, PIN or verification code to be handed to another person.',
  W1: 'One or more warning signs were identified. These are reasons to investigate further, not confirmation of fraud.',
  N1: 'No specific warning signs were identified by this check. Some warning signs may not be recognized, so this does not establish that the message is safe.',
  U1: "We couldn't read or assess the screenshot. This does not establish whether the message contains warning signs.",
  U2: 'English could not be confirmed for the text, so nothing was assessed. This is not a finding that the message has no warning signs.',
  U3: 'The input was not fully read or checked, so nothing was assessed. This is not a finding that the message has no warning signs.',
});

/** Shown with every Strong result (S1 to S7). */
export const STRONG_DISCLAIMER = 'This assessment reflects the severity of observed warning signs, not confirmation of fraud.';
/** Shown with every Unable result (U1 to U3). */
export const UNABLE_NEXT_STEP = 'Check independently through an official channel you already know before sharing sensitive information.';
/** Shown with QR status `undecoded` and `unexamined`. */
export const QR_DISCLAIMER = 'Reading a QR code does not verify its safety or legitimacy.';

export const QR_LINES = Object.freeze({
  examined: 'Web addresses read from a QR code were checked as text for the same warning signs as links in the text. This does not verify where they lead.',
  undecoded: 'A QR code could not be read.',
  unexaminedPayment: 'A payment QR code was detected and not assessed.',
  unexaminedAuthenticator: 'An authenticator QR code was detected and not assessed.',
  unexaminedUnsupported: 'A QR code was read, but its format is not supported, so it was not assessed.',
});

export const CAVEAT_TEXT = Object.freeze({
  LANG_UNCONFIRMED: 'English could not be confirmed, and the rules read English only.',
  PARTIAL_READ: 'The screenshot was only partly read.',
  LOW_CONFIDENCE: 'Text recognition was uncertain, so words may have been misread.',
  TRUNCATED: 'Only the first part of a long input was checked.',
  ADDRESS_UNREADABLE: 'Some web addresses could not be inspected.',
});

/** Shown with every saved assessment. Not stored per record. */
export const LIMITATIONS_NOTE = 'This check looks only for certain common warning signs, in English text. It cannot confirm who sent a message or whether a link or QR code is genuine, and it can miss signs or point out genuine messages.';

export const FINDING_TEXT = Object.freeze({
  'url-ip-host': 'A link uses a numeric address instead of a name.',
  'url-punycode': 'A link uses an encoded form of an international name.',
  'url-userinfo': "The link contains extra information before the website's address, which may make its destination harder to recognize.",
  'url-userinfo-lookalike': 'A link has extra text before the site name that itself looks like a site name.',
  'url-keyword-subdomain': "A link's name contains several account-type words.",
  'url-lookalike-chars': "A link's name uses digits in place of letters.",
  'url-many-subdomains': 'A link has many name parts before its main site.',
  'url-shortener': 'A link uses a link-shortening service.',
  'url-unusual-port': 'A link names an unusual connection port.',
  'url-nonhttps-scheme': 'The link does not use HTTPS.',
  'url-active-scheme': 'A link uses a form that can run code or open local content.',
  'url-text-mismatch': 'The text shown for a link names a different site than its destination.',
  'url-qr-text-mismatch': 'A QR code address differs from the addresses written in the text.',
  'urgency-time-limit': 'The text pushes for immediate action.',
  'urgency-expiry': 'The text mentions a time limit or expiry.',
  'urgency-threat': 'The text warns of a lock, suspension or penalty.',
  'cred-secret': 'The text appears to ask for a password, PIN, code or similar secret.',
  'cred-password-prompt': 'The text asks to confirm, enter or update a password or PIN.',
  'cred-account-details': 'The text asks for bank, account or login details.',
  'pay-untraceable': 'The text asks for payment by gift card, cryptocurrency or transfer.',
  'pay-fee-request': 'The text mentions a fee, fine or unpaid balance.',
  'impersonation-bank': 'The text refers to a bank.',
  'impersonation-delivery': 'The text refers to a delivery service.',
  'impersonation-government': 'The text refers to a government body.',
  'impersonation-tech-support': 'The text refers to technical support.',
});

/**
 * Fixed approved text for one saved record. Plain strings only (render with textContent).
 * `notes` holds the Strong disclaimer (S1 to S7) or the official-channel sentence (U1 to U3), else is empty.
 * `qrLines` holds the QR status line plus the QR disclaimer where it applies; empty when qr is `none`.
 * Throws INVALID_RECORD if the record is not a valid v2 record (so a tampered record is never described).
 * @param {import('../contracts/storage.js').SavedAssessment} record
 * @returns {import('../contracts/storage.js').SavedDescription}
 */
export function describeSaved(record) {
  const r = readRecord(record);
  if (!r) throw new StorageError('INVALID_RECORD', 'The saved result has an invalid shape and cannot be shown.');
  const notes = [];
  if (r.assessmentState === 'strong') notes.push(STRONG_DISCLAIMER);
  if (r.assessmentState === 'unable') notes.push(UNABLE_NEXT_STEP);
  const qrLines = [];
  if (r.qr === 'examined') {
    qrLines.push(QR_LINES.examined);
  } else if (r.qr === 'undecoded') {
    qrLines.push(QR_LINES.undecoded, QR_DISCLAIMER);
  } else if (r.qr === 'unexamined') {
    qrLines.push(r.qrKind === 'payment' ? QR_LINES.unexaminedPayment
      : r.qrKind === 'authenticator' ? QR_LINES.unexaminedAuthenticator
        : QR_LINES.unexaminedUnsupported, QR_DISCLAIMER);
  }
  return {
    stateLabel: STATE_LABELS[r.assessmentState],
    summary: SUMMARY_TEXT[r.summaryCode],
    notes,
    qrLines,
    caveats: r.caveatCodes.map((c) => CAVEAT_TEXT[c]),
    findings: r.findingIds.map((id) => FINDING_TEXT[id]),
    limitationsNote: LIMITATIONS_NOTE,
  };
}
