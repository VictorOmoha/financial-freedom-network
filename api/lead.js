// Vercel serverless function: validates a quote request and emails it to the agent.
// The destination address comes only from the LEAD_TO environment variable (set in Vercel),
// so it never appears in the public pages or in the source code.
const LEAD_TO = (process.env.LEAD_TO || '').trim();
const STATES = { 'North Carolina': 'NC', 'Maryland': 'MD', 'Texas': 'TX' };
const SHORT = { 'Indexed Universal Life': 'IUL', 'Final Expense': 'Final Expense', 'Annuities': 'Annuity', 'Not sure yet': 'Undecided' };
const hits = new Map(); // best-effort per-instance rate limit

const clean = (v, max) => String(v == null ? '' : v).replace(/[\u0000-\u001f<>]/g, ' ').trim().slice(0, max);
const bad = (res, msg) => res.status(400).json({ ok: false, error: msg });
function utmText(u) {
  if (!u || typeof u !== 'object') return '';
  return ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'gclid', 'fbclid']
    .filter(k => u[k]).map(k => k.replace('utm_', '') + '=' + clean(u[k], 120)).join(', ');
}

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') return res.status(405).json({ ok: false, error: 'method' });
  if (!LEAD_TO) {
    console.error('lead_config_missing');
    return res.status(500).json({ ok: false, error: 'Something went wrong. Please try again later.' });
  }

  const ip = (req.headers['x-forwarded-for'] || '').split(',')[0].trim() || 'unknown';
  const now = Date.now();
  const list = (hits.get(ip) || []).filter(t => now - t < 10 * 60 * 1000);
  if (list.length >= 5) return res.status(429).json({ ok: false, error: 'Too many requests. Please try again later.' });
  list.push(now); hits.set(ip, list);

  let b = req.body;
  if (typeof b === 'string') { try { b = JSON.parse(b); } catch (e) { b = {}; } }
  b = b || {};
  if (clean(b.company, 200)) return res.status(200).json({ ok: true }); // honeypot: silently drop bots

  const L = {
    name: clean(b.name, 100), phone: clean(b.phone, 20), email: clean(b.email, 120), state: clean(b.state, 40),
    interest: clean(b.interest, 60), bestTime: clean(b.bestTime, 60), notes: clean(b.notes, 600), estimate: clean(b.estimate, 400)
  };
  if (L.name.length < 2) return bad(res, 'Please enter your full name.');
  if (L.phone.replace(/\D/g, '').length < 10) return bad(res, 'Please enter a valid phone number.');
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(L.email)) return bad(res, 'Please enter a valid email.');
  if (!STATES[L.state]) return bad(res, 'We currently serve NC, MD and TX only.');
  if (b.consent !== true) return bad(res, 'Consent is required.');

  const ft = (b.firstTouch && typeof b.firstTouch === 'object') ? b.firstTouch : {};
  const lt = (b.lastTouch && typeof b.lastTouch === 'object') ? b.lastTouch : {};
  const cur = utmText(b.currentUtm), first = utmText(ft.utm), last = utmText(lt.utm);
  const src = (b.currentUtm && b.currentUtm.utm_source) || (lt.utm && lt.utm.utm_source) || (ft.utm && ft.utm.utm_source) ||
    (ft.referrer && ft.referrer !== '(direct)' ? (String(ft.referrer).match(/^https?:\/\/([^/]+)/) || [])[1] : '') || 'direct';
  const source = clean(src, 80);

  // Simple lead-quality tag: product / state / call window, plus signals of intent.
  const signals = [];
  if (L.estimate) signals.push('used calculator');
  if (L.notes) signals.push('left notes');
  if (/^any/i.test(L.bestTime)) signals.push('call any time');
  const priority = signals.length >= 2 ? 'HOT' : signals.length === 1 ? 'WARM' : 'NEW';
  const tag = `${priority} | ${SHORT[L.interest] || L.interest || 'Undecided'} | ${STATES[L.state]} | ${L.bestTime.split(' ')[0] || 'Any'}`;

  const when = new Date().toLocaleString('en-US', { timeZone: 'America/New_York', dateStyle: 'medium', timeStyle: 'short' }) + ' ET';
  const host = req.headers['x-forwarded-host'] || req.headers.host;
  const origin = 'https://' + host;
  const payload = {
    _subject: `New lead [${tag}] ${L.name}, source: ${source}`,
    _template: 'table',
    _captcha: 'false',
    'Lead tag': tag + (signals.length ? ' (' + signals.join(', ') + ')' : ''),
    'Name': L.name,
    'Phone': L.phone,
    email: L.email,
    'State': L.state,
    'Interested in': L.interest || 'Not given',
    'Best time to call': L.bestTime,
    'Notes': L.notes || '(none)',
    'Calculator result': L.estimate || '(did not use calculator)',
    'Source': source,
    'Campaign (this visit)': cur || '(none)',
    'Campaign (last tagged visit)': last || '(none)',
    'Campaign (first visit)': first || '(none)',
    'First landing page': clean(ft.landing, 200) || '(unknown)',
    'Referrer (first visit)': clean(ft.referrer, 300) || '(direct)',
    'First visit': clean(ft.at, 40) || '(unknown)',
    'Submitted from page': clean(b.page, 200),
    'Submitted at': when,
    'Visitor timezone': clean(b.tz, 60),
    'Contact consent': 'YES, checked box: ' + clean(b.consentText, 600),
    'Visitor IP': ip
  };

  try {
    const r = await fetch('https://formsubmit.co/ajax/' + encodeURIComponent(LEAD_TO), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json', Origin: origin, Referer: origin + '/' },
      body: JSON.stringify(payload)
    });
    const text = await r.text();
    let j = {}; try { j = JSON.parse(text); } catch (e) {}
    console.log('lead_forward', JSON.stringify({ status: r.status, success: j.success, message: j.message, tag, source }));
    if (!r.ok || String(j.success) !== 'true') {
      console.error('lead_forward_failed', text.slice(0, 300));
      return res.status(502).json({ ok: false, error: 'delivery' });
    }
    return res.status(200).json({ ok: true, tag });
  } catch (e) {
    console.error('lead_forward_error', e && e.message);
    return res.status(502).json({ ok: false, error: 'delivery' });
  }
};
