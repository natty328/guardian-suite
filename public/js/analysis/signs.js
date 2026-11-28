// Sign construction and shared vocabulary (owner: Cipher).
import { LIMITS, clip } from './text.js';

export const CATEGORY = Object.freeze({
  URL: 'Suspicious link',
  URGENCY: 'Urgency or pressure',
  SENSITIVE: 'Request for sensitive information or payment',
  IMPERSONATION: 'Possible impersonation',
});

/** Descriptive tiers. They describe how much a single sign stands out, not how likely harm is. */
export const SEVERITY = Object.freeze({ MINOR: 'minor', NOTABLE: 'notable', SIGNIFICANT: 'significant' });
const RANK = new Map([[SEVERITY.SIGNIFICANT, 0], [SEVERITY.NOTABLE, 1], [SEVERITY.MINOR, 2]]);
export function severityRank(s) { return RANK.has(s) ? RANK.get(s) : 3; }

/**
 * @param {{id:string, category:string, severity:string, explanation:string, recommendation:string}} spec
 * @param {string|Array<{label:string,text:string}>} evidence exact matched text (will be clipped), or several
 *   labelled pieces of matched text. Pieces are never joined with invented symbols such as arrows.
 * @param {'ocr'|'qr'} source
 */
export function makeSign(spec, evidence, source) {
  const sign = {
    id: spec.id,
    category: spec.category,
    severity: spec.severity,
    level: spec.severity, // kept equal to severity so existing UI and storage fields keep working
    explanation: spec.explanation,
    evidence: '',
    recommendation: spec.recommendation,
    source,
  };
  if (spec.handover === true) sign.handover = true; // ADDITIVE: a request to hand a password, PIN or code to someone (see rule S7)
  if (Array.isArray(evidence)) {
    const parts = evidence.slice(0, 4).map((p) => ({ label: clip(String(p.label), 30), text: clip(String(p.text), 45) }));
    sign.evidenceParts = parts;
    sign.evidence = clip(parts.map((p) => `${p.label}: ${p.text}`).join('; '), LIMITS.EVIDENCE_CHARS);
  } else {
    sign.evidence = clip(evidence, LIMITS.EVIDENCE_CHARS);
  }
  return sign;
}

export const REC = Object.freeze({
  CONTACT: 'Contact the organization using a phone number or website you already know is theirs, or one printed on your card or bill, not one from this message.',
  LINK: 'Do not open this link from the message. If you need to check something, type the organization\'s address yourself or use its official app.',
  NO_SHARE: 'Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.',
  PAYMENT: 'Do not pay because of a message. Check the request with the organization through its official website or a number you already trust, or ask someone you trust.',
  PAUSE: 'Take a moment before acting. Check the claim through the organization\'s official channels rather than replying to this message.',
});
