// Example 02: report warning SIGNS for a detected URL string. Never a verdict.
// Status: Unverified, not yet executed. Local parsing only: no fetch, no DNS,
// no navigation, no lookups. Returns plain strings; render them with textContent.
'use strict';

var MAX_URL_CHARS = 2048;                          // placeholder cap
var SHORTENERS = ['short.example.test', 'go.example.test'];       // synthetic
var REFERENCE_DOMAINS = ['example.test', 'bank-example.test'];    // synthetic
var MANY_SUBDOMAINS_AT = 3;                        // placeholder threshold

var EXPLANATIONS = {
  'unparsable': 'This text could not be read as a web address, so no link checks were done.',
  'too-long': 'This text is longer than the length limit, so no link checks were done.',
  'non-https-scheme': 'The address does not start with "https", so it may not be encrypted or may not be a normal web link. This is a sign to look closer.',
  'ip-host': 'The address points to a number instead of a name. Services people know usually use names. This is a sign to look closer.',
  'punycode-host': 'The name contains an "xn--" part, which can stand for characters that look like others. This is a sign to look closer.',
  'userinfo': 'The address has a name and "@" before the site. The browser goes to the part after the "@". This is a sign to look closer.',
  'many-subdomains': 'The name has many parts before the main site name, which can hide where it really goes. This is a sign to look closer.',
  'known-shortener': 'The host is on a short list of link shorteners, so the final destination is hidden. It was not expanded. This is a sign to look closer.',
  'lookalike-domain': 'The main site name is very close to a name on the reference list. This is a sign to look closer.'
};

function sign(id) { return { id: id, explanation: EXPLANATIONS[id] }; }

// 0 if equal, 1 if exactly one insert/delete/substitute apart, else 2.
function editDistanceUpTo1(a, b) {
  if (a === b) return 0;
  if (Math.abs(a.length - b.length) > 1) return 2;
  var i = 0;
  while (i < a.length && i < b.length && a[i] === b[i]) i++;
  if (a.length === b.length) return a.slice(i + 1) === b.slice(i + 1) ? 1 : 2;
  var longer = a.length > b.length ? a : b;
  var shorter = a.length > b.length ? b : a;
  return longer.slice(i + 1) === shorter.slice(i) ? 1 : 2;
}

function foldLookalikes(s) {
  return s.replace(/rn/g, 'm').replace(/0/g, 'o').replace(/1/g, 'l');
}

function isLookalike(registrable) {
  if (REFERENCE_DOMAINS.indexOf(registrable) !== -1) return false;
  return REFERENCE_DOMAINS.some(function (ref) {
    return foldLookalikes(registrable) === ref || editDistanceUpTo1(registrable, ref) === 1;
  });
}

function extractUrlSigns(rawString) {
  var raw = String(rawString);
  if (raw.length > MAX_URL_CHARS) return { url: null, signs: [sign('too-long')] };

  var u;
  try {
    u = new URL(raw);
  } catch (e) {
    return { url: null, signs: [sign('unparsable')] };
  }

  var scheme = u.protocol.replace(/:$/, '');
  var host = u.hostname;
  var signs = [];

  if (scheme !== 'https') signs.push(sign('non-https-scheme'));

  if (host !== '') {
    var isIp = /^\d+\.\d+\.\d+\.\d+$/.test(host) || host.charAt(0) === '[';
    var labels = host.split('.');
    if (isIp) signs.push(sign('ip-host'));
    if (!isIp && labels.some(function (l) { return l.indexOf('xn--') === 0; })) {
      signs.push(sign('punycode-host'));
    }
    if (u.username !== '' || u.password !== '') signs.push(sign('userinfo')); // value never echoed
    if (!isIp && labels.length - 2 >= MANY_SUBDOMAINS_AT) signs.push(sign('many-subdomains'));
    if (SHORTENERS.indexOf(host) !== -1) signs.push(sign('known-shortener'));
    if (!isIp && labels.length >= 2 && isLookalike(labels.slice(-2).join('.'))) {
      signs.push(sign('lookalike-domain'));
    }
  } else if (u.username !== '' || u.password !== '') {
    signs.push(sign('userinfo'));
  }

  return { url: { scheme: scheme, host: host, path: u.pathname }, signs: signs };
}

// Self-check: returns [{input, pass, actualIds}] comparing sign ids and url fields.
function extractUrlSignsChecks() {
  var cases = [
    ['http://203.0.113.7/login', { scheme: 'http', host: '203.0.113.7', path: '/login' }, ['non-https-scheme', 'ip-host']],
    ['https://xn--exmple-cua.test/', { scheme: 'https', host: 'xn--exmple-cua.test', path: '/' }, ['punycode-host']],
    ['https://user@pay.example.test/', { scheme: 'https', host: 'pay.example.test', path: '/' }, ['userinfo']],
    ['https://a.b.c.d.example.test/', { scheme: 'https', host: 'a.b.c.d.example.test', path: '/' }, ['many-subdomains']],
    ['https://short.example.test/abc', { scheme: 'https', host: 'short.example.test', path: '/abc' }, ['known-shortener']],
    ['https://examp1e.test/', { scheme: 'https', host: 'examp1e.test', path: '/' }, ['lookalike-domain']],
    ['https://example.test/', { scheme: 'https', host: 'example.test', path: '/' }, []],
    ['javascript:alert(1)', { scheme: 'javascript', host: '', path: 'alert(1)' }, ['non-https-scheme']],
    ['not-a-url', null, ['unparsable']]
  ];
  return cases.map(function (c) {
    var r = extractUrlSigns(c[0]);
    var ids = r.signs.map(function (s) { return s.id; });
    var urlOk = JSON.stringify(r.url) === JSON.stringify(c[1]);
    return { input: c[0], pass: urlOk && JSON.stringify(ids) === JSON.stringify(c[2]), actualIds: ids };
  });
}

if (typeof globalThis !== 'undefined') {
  globalThis.extractUrlSigns = extractUrlSigns;
  globalThis.extractUrlSignsChecks = extractUrlSignsChecks;
}
