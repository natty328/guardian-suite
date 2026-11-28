// URL detection and local inspection (owner: Cipher).
// Links are parsed as text with new URL(), which does no network or DNS work. Nothing is opened,
// fetched, resolved or previewed. Results are plain strings.
import { LIMITS, clip } from './text.js';
import { CATEGORY, SEVERITY as S, REC, makeSign } from './signs.js';

const SHORTENERS = new Set(['bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'is.gd', 'ow.ly', 'buff.ly', 'cutt.ly', 'rb.gy', 'shorturl.at', 'tiny.cc', 'rebrand.ly']);
const KEYWORDS = ['login', 'signin', 'secure', 'verify', 'account', 'support', 'bank', 'payment', 'delivery', 'parcel', 'update', 'wallet', 'refund'];
const TLDS = new Set(['com', 'net', 'org', 'info', 'biz', 'io', 'co', 'us', 'uk', 'de', 'fr', 'ca', 'au', 'in', 'nz', 'edu', 'gov', 'mobi',
  'test', 'example', 'invalid', 'localhost', 'ru', 'cn', 'xyz', 'top', 'click', 'link', 'live', 'online', 'site', 'shop', 'support', 'help',
  'app', 'dev', 'me', 'ly', 'gl', 'to', 'cc', 'tk', 'ml', 'ga', 'cf', 'gq', 'icu', 'cyou', 'vip', 'club', 'work', 'page', 'cam', 'monster',
  'sbs', 'rest', 'buzz', 'fun', 'store', 'tech', 'website', 'pw', 'ws']);
const SECOND_LEVEL = new Set(['co', 'com', 'org', 'net', 'gov', 'ac', 'edu']);
// Schemes that are not web links and are not listed as addresses.
// Includes 2FA setup (otpauth), payment-app values (upi, payto), contact/calendar cards and coin addresses.
const NON_LINK_SCHEMES = new Set(['mailto', 'tel', 'sms', 'smsto', 'mms', 'mmsto', 'geo', 'wifi', 'begin', 'mecard', 'matmsg', 'bitcoin', 'bitcoincash',
  'ethereum', 'litecoin', 'monero', 'otpauth', 'otpauth-migration', 'upi', 'payto', 'pay', 'facetime', 'vcard', 'vevent', 'smtp']);
// A value that starts with `word:` is treated as an address only for these schemes, or when written as `scheme://`.
// Anything else ("Note: x", "ID:123") is ordinary text.
const KNOWN_LINK_SCHEMES = new Set(['http', 'https', 'ftp', 'ftps', 'sftp', 'ws', 'wss']);
const ACTIVE_SCHEMES = new Set(['javascript', 'data', 'vbscript', 'file']);

// Bounded, anchored patterns: no nested unbounded quantifiers.
const SCHEME_AT_START = /^[a-z][a-z0-9+.-]{1,15}:/i;
const HOSTLIKE = /^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.){1,6}([a-z]{2,24}|xn--[a-z0-9-]{2,59})(?::\d{1,5})?(?:[/?#].{0,300})?$/i;
const IPV4_PATH = /^\d{1,3}(?:\.\d{1,3}){3}(?::\d{1,5})?[/?#].{0,300}$/;
const IPV4 = /^\d{1,3}(?:\.\d{1,3}){3}$/;
const MD_LINK = /\[([^\]\n]{1,100})\]\(([^)\s]{1,300})\)/g;

const LEAD = '("\'<[{';
const TRAIL = ')"\'>]},.;:!?';
function trimToken(t) {
  let a = 0, b = t.length;
  while (a < b && LEAD.includes(t[a])) a++;
  while (b > a && TRAIL.includes(t[b - 1])) b--;
  return t.slice(a, b);
}

/** @typedef {{raw:string, hasScheme:boolean, source:'ocr'|'qr', displayText?:string}} UrlCandidate */

function candidateFromToken(token, source) {
  const t = trimToken(token.slice(0, LIMITS.URL_CHARS));
  if (t.length < 4) return null;
  const i = t.indexOf('://');
  if (i > 0 && i <= 16) {
    let s = i;
    while (s > 0 && /[a-z0-9+.-]/i.test(t[s - 1])) s--;
    const raw = t.slice(s);
    if (SCHEME_AT_START.test(raw)) return { raw, hasScheme: true, source };
  }
  if (t.includes('@')) return userinfoCandidate(t, source); // an email address, unless it is built like a link
  const m = HOSTLIKE.exec(t.slice(0, 400));
  if (m) {
    const tld = m[1].toLowerCase();
    if (tld.startsWith('xn--') || TLDS.has(tld) || /^www\./i.test(t)) return { raw: t, hasScheme: false, source };
    return null;
  }
  if (IPV4_PATH.test(t.slice(0, 400))) return { raw: t, hasScheme: false, source };
  return null;
}

// "name.example@203.0.113.7/login" written without a scheme. A plain email address (nothing after the host, host not
// a number) stays ignored; a link-shaped one (path after the host, or a numeric host) is kept so the "@" trick is seen.
function userinfoCandidate(t, source) {
  const at = t.lastIndexOf('@');
  const before = t.slice(0, at);
  const after = t.slice(at + 1, at + 401);
  if (before === '' || before.length > 200 || /[/?#]/.test(before)) return null;
  const numericHost = IPV4_PATH.test(after) || IPV4.test(after);
  const hostWithPath = /[/?#]/.test(after) && HOSTLIKE.test(after);
  return numericHost || hostWithPath ? { raw: t, hasScheme: false, source } : null;
}

/** Find link-like text inside free text (OCR). Includes addresses written without a scheme. */
export function findInText(text, source, max = LIMITS.URLS) {
  /** @type {UrlCandidate[]} */
  const out = [];
  for (const m of text.matchAll(MD_LINK)) {
    if (out.length >= max) break;
    const c = candidateFromToken(m[2], source);
    if (c) { c.displayText = m[1]; out.push(c); }
  }
  let count = 0;
  for (const token of text.split(/\s+/)) {
    if (out.length >= max || ++count > 5000) break;
    if (token.length < 4) continue;
    const c = candidateFromToken(token, source);
    if (c) out.push(c);
  }
  return out;
}

/** A QR value is treated as one address when it starts with a known scheme (or `scheme://`) or looks like a host. */
export function findInQr(value, source) {
  const v = value.trim().slice(0, LIMITS.URL_CHARS);
  if (v === '') return [];
  const sm = SCHEME_AT_START.exec(v);
  if (sm) {
    const scheme = sm[0].slice(0, -1).toLowerCase();
    if (NON_LINK_SCHEMES.has(scheme)) return [];
    const slashes = v.startsWith('//', sm[0].length);
    if (KNOWN_LINK_SCHEMES.has(scheme) || ACTIVE_SCHEMES.has(scheme) || slashes) return [{ raw: v, hasScheme: true, source }];
  }
  const c = candidateFromToken(v, source);
  return c ? [c] : findInText(v, source, 5);
}

function parse(c) {
  try { return new URL(c.hasScheme ? c.raw : 'http://' + c.raw); } catch { return null; }
}

function registrableLabels(labels) {
  const n = labels.length;
  if (n <= 2) return n;
  if (labels[n - 1].length === 2 && SECOND_LEVEL.has(labels[n - 2])) return 3;
  return 2;
}

const SPEC = {
  ip: { id: 'url-ip-host', category: CATEGORY.URL, severity: S.NOTABLE,
    explanation: 'The address uses a string of numbers (an IP address) instead of a name. Messages from organizations normally use their name.', recommendation: REC.LINK },
  punycode: { id: 'url-punycode', category: CATEGORY.URL, severity: S.NOTABLE,
    explanation: 'The address contains an encoded international-character name (it starts with "xn--"). These can be used to imitate a familiar name with look-alike letters, though many are genuine.', recommendation: REC.LINK },
  userinfo: { id: 'url-userinfo', category: CATEGORY.URL, severity: S.NOTABLE,
    explanation: 'The address contains an "@" before the real site name. Everything before the "@" is ignored by the browser, so a familiar-looking name can be placed in front of a different destination.', recommendation: REC.LINK },
  userinfoDeceptive: { id: 'url-userinfo-lookalike', category: CATEGORY.URL, severity: S.SIGNIFICANT,
    explanation: 'The part before the "@" looks like a web address of its own, while the browser would go to the part after it. This pattern can make a link appear to lead somewhere it does not.', recommendation: REC.LINK },
  keywordStack: { id: 'url-keyword-subdomain', category: CATEGORY.URL, severity: S.NOTABLE,
    explanation: 'The site name stacks several account-related words (such as "secure", "login" or "verify"). Addresses built this way can be used to look official, though some genuine sites also use such words.', recommendation: REC.LINK },
  lookalike: { id: 'url-lookalike-chars', category: CATEGORY.URL, severity: S.NOTABLE,
    explanation: 'A part of the site name mixes digits into a common word (for example a zero in place of the letter "o"). This can imitate a familiar word.', recommendation: REC.LINK },
  subdomains: { id: 'url-many-subdomains', category: CATEGORY.URL, severity: S.MINOR,
    explanation: 'The address has an unusually long chain of name parts before the main site name, which can push the real site name out of view.', recommendation: REC.LINK },
  shortener: { id: 'url-shortener', category: CATEGORY.URL, severity: S.MINOR,
    explanation: 'The address uses a link-shortening service, so the final destination cannot be seen from the text.', recommendation: REC.LINK },
  port: { id: 'url-unusual-port', category: CATEGORY.URL, severity: S.MINOR,
    explanation: 'The address names a specific network port, which ordinary web links rarely do.', recommendation: REC.LINK },
  http: { id: 'url-nonhttps-scheme', category: CATEGORY.URL, severity: S.MINOR,
    explanation: 'The address does not use the encrypted "https" form. This alone does not say who runs the site.', recommendation: REC.LINK },
  otherScheme: { id: 'url-nonhttps-scheme', category: CATEGORY.URL, severity: S.NOTABLE,
    explanation: 'The address uses a type other than an ordinary web link (for example "ftp"). Such addresses are unusual in everyday messages.', recommendation: REC.LINK },
  activeScheme: { id: 'url-active-scheme', category: CATEGORY.URL, severity: S.SIGNIFICANT,
    explanation: 'The address is a type that can run code or open local content rather than lead to a normal web page. This is very unusual for a QR code or message.', recommendation: REC.LINK },
  mismatch: { id: 'url-text-mismatch', category: CATEGORY.URL, severity: S.NOTABLE,
    explanation: 'The link text shows one site name while the link itself points to a different site.', recommendation: REC.LINK },
  qrMismatch: { id: 'url-qr-text-mismatch', category: CATEGORY.URL, severity: S.MINOR,
    explanation: 'The web address inside the QR code is for a different site than the web address written in the text.', recommendation: REC.LINK },
};

const KEYWORD_SET = new Set(KEYWORDS);
// A keyword counts only as a whole label or a whole hyphen-delimited part ("secure-login"), never inside a longer word.
const parts = (label) => label.split('-');

function normalizeLeet(label) {
  return label.replace(/0/g, 'o').replace(/3/g, 'e').replace(/4/g, 'a').replace(/5/g, 's');
}

/**
 * Inspect one candidate. Returns the parsed parts (plain strings) and any signs.
 * @param {UrlCandidate} c
 */
export function inspect(c) {
  const url = parse(c);
  const signs = [];
  const ev = c.raw;
  if (!url) return { parsed: { raw: clip(c.raw, LIMITS.PARSED_FIELD_CHARS), scheme: '', host: '', path: '' }, unreadable: true, signs, host: '' };

  const scheme = url.protocol.replace(/:$/, '').toLowerCase();
  const host = url.hostname.toLowerCase();
  const path = (url.pathname || '') + (url.search || '');
  const parsed = {
    raw: clip(c.raw, LIMITS.PARSED_FIELD_CHARS),
    scheme: c.hasScheme ? scheme : '',
    host: clip(host, LIMITS.PARSED_FIELD_CHARS),
    path: clip(path === '/' ? '' : path, LIMITS.PARSED_FIELD_CHARS),
  };
  const add = (spec) => signs.push(makeSign(spec, ev, c.source));

  if (c.hasScheme) {
    if (ACTIVE_SCHEMES.has(scheme)) add(SPEC.activeScheme);
    else if (scheme === 'http') add(SPEC.http);
    else if (scheme !== 'https') add(SPEC.otherScheme);
  }
  if (host === '') return { parsed, unreadable: false, signs, host };

  if (url.username || url.password) {
    const ui = url.username + (url.password ? ':' + url.password : '');
    if (/[a-z0-9-]\.[a-z]{2,}/i.test(ui.slice(0, 200))) add(SPEC.userinfoDeceptive); else add(SPEC.userinfo);
  }

  const isIp = IPV4.test(host) || host.startsWith('[');
  if (isIp) {
    add(SPEC.ip);
  } else {
    const labels = host.split('.');
    if (labels.some((l) => l.startsWith('xn--'))) add(SPEC.punycode);
    if (SHORTENERS.has(host.replace(/^www\./, ''))) add(SPEC.shortener);
    const regCount = registrableLabels(labels);
    const sub = labels.slice(0, labels.length - regCount);
    if (sub.length >= 3) add(SPEC.subdomains);

    const hyphenated = labels.filter((l) => l.includes('-'));
    const found = new Set();
    let inSubOrHyphen = false;
    labels.forEach((l, idx) => {
      for (const k of parts(l)) {
        if (KEYWORD_SET.has(k)) {
          found.add(k);
          if (idx < labels.length - regCount || hyphenated.includes(l)) inSubOrHyphen = true;
        }
      }
    });
    if (found.size >= 2 && inSubOrHyphen) add(SPEC.keywordStack);

    const mixed = labels.some((l) => /\d/.test(l) && /[a-z]/.test(l) && !l.startsWith('xn--')
      && parts(l).some((p) => /\d/.test(p) && [normalizeLeet(p), normalizeLeet(p).replace(/1/g, 'l'), normalizeLeet(p).replace(/1/g, 'i')].some((v) => KEYWORD_SET.has(v)))
      && !parts(l).some((p) => KEYWORD_SET.has(p)));
    if (mixed) add(SPEC.lookalike);
  }
  if (url.port !== '') add(SPEC.port);
  return { parsed, unreadable: false, signs, host };
}

function regKey(host) {
  const labels = host.split('.');
  return labels.slice(-registrableLabels(labels)).join('.');
}

/** Cross-link signs: displayed text versus destination, and QR address versus written address. */
export function findMismatches(candidates, inspected) {
  const signs = [];
  candidates.forEach((c, i) => {
    if (!c.displayText) return;
    const dc = candidateFromToken(c.displayText.trim(), c.source);
    if (!dc) return;
    const du = parse(dc);
    const host = inspected[i] && inspected[i].host;
    if (du && host && du.hostname && regKey(du.hostname.toLowerCase()) !== regKey(host)) {
      signs.push(makeSign(SPEC.mismatch, [{ label: 'Link text', text: c.displayText.trim() }, { label: 'Destination', text: c.raw }], c.source));
    }
  });
  const ocrHosts = new Set();
  const qrHosts = [];
  candidates.forEach((c, i) => {
    const h = inspected[i] && inspected[i].host;
    if (!h) return;
    if (c.source === 'ocr') ocrHosts.add(regKey(h)); else qrHosts.push({ c, key: regKey(h) });
  });
  if (ocrHosts.size > 0) {
    for (const q of qrHosts) {
      if (!ocrHosts.has(q.key)) { signs.push(makeSign(SPEC.qrMismatch, q.c.raw, 'qr')); break; }
    }
  }
  return signs;
}
