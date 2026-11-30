#!/usr/bin/env node
// lucy-skills outreach linter. Deterministic. Exit 0 CLEAR, 1 WARN, 2 BLOCK, 3 bad input.
// Usage: node outreach_lint.mjs <draft.json> [--json]
// CLEAR means structure passes. It is NOT approval to send (first-five pilot: Mike clicks Send).
import fs from 'node:fs';

// Owner facts sheet bans these specific claims. Keep patterns narrow: a broad "$500K" ban false-blocked the true
// "$500K in verified cost savings in 2005" (BD) line on 2026-09-22; the banned claim is "$500K avoided headcount".
export const BANNED_CLAIMS = [/100\+\s*(ai\s*)?agents/i, /\bintops\b/i, /\$\s?35\s?m\b/i, /\$\s?500\s?k[^.\n]{0,30}avoided\s+head\s?count/i, /5-layer framework/i, /\$10 ?M\+|opex impact|operating expense impact/i];
export const BANNED_PHRASES = [
  [/\bi (have )?(already )?applied\b/i, 'O-applied', 'Do not say you applied online; it routes you back to talent acquisition (L09LdYSEU6M).'],
  [/hope (this|you).{0,20}(finds|well)/i, 'O-filler', 'Filler opener.'],
  [/just (checking|following) (in|up)/i, 'O-checkin', 'No "just checking in" (wwtx_Vp-uuU).'],
  [/i know you'?re busy/i, 'O-checkin', 'Apologetic opener.'],
  [/pick your brain/i, 'O-favor', 'Favor-seeker framing.'],
  [/(any|are there) (openings|roles|opportunities) for me/i, 'O-anything', '"Anything for me?" is banned (Lucy).'],
  [/do you think i('| a)m a (good )?fit/i, 'O-fit', 'Never ask them to judge your fit.'],
  [/(please )?(review|look at|go through) my (resume|cv|profile)/i, 'O-review', 'Do not ask them to review your resume.'],
  [/i'?m (very|really|extremely) interested/i, 'O-interested', 'Generic enthusiasm.'],
];
export const AI_TELLS = /\b(delve|leverag(e|ing)|synergy|unlock|empower|utiliz(e|ing)|game[- ]changer|thought leader|rockstar|in today's fast-paced|i hope this message)\b/i;

const LIMITS = { linkedin_note: { chars: 300, sentences: 4 }, linkedin_dm: { chars: 700, sentences: 5 }, email: { chars: 900, sentences: 5 } };

function sentences(body) {
  const core = body
    .replace(/^(hi|hello|hey|dear)\b[^\n]*\n+/i, '')        // greeting line
    .replace(/\n+(best|thanks|thank you|regards|cheers)[\s\S]*$/i, '') // sign-off block
    .replace(/\b(e\.g|i\.e|vs|inc|st|mr|ms|dr)\./gi, '$1');
  return core.split(/(?<=[.!?])\s+(?=[A-Z0-9"'])/).map((s) => s.trim()).filter((s) => s.length > 2);
}

export function lintOutreach(d) {
  const f = [];
  const add = (level, id, msg) => f.push({ level, id, msg });
  if (!d || typeof d.body !== 'string' || !d.channel || !d.recipient || !d.role) return { verdict: 'BAD_INPUT', findings: [{ level: 'BLOCK', id: 'O-input', msg: 'needs channel, recipient, role, body' }] };
  const body = d.body.trim();
  const lim = LIMITS[d.channel];
  if (!lim) add('BLOCK', 'O-channel', `unknown channel ${d.channel}`);
  // recipient verification (hard): Lucy says find the real would-be boss; hiring-manager-contacts.json rule says verify first
  if (d.recipient.verified !== true || !/linkedin\.com\/in\//.test(d.recipient.profileUrl || '')) add('BLOCK', 'O-verified', 'recipient not verified on LinkedIn (need verified:true + profileUrl)');
  if (!d.recipient.name) add('BLOCK', 'O-name', 'recipient name missing');
  // touch cadence: one ask, one nudge, then go around (owner rule)
  const touch = d.touch ?? 1;
  if (touch > 2) add('BLOCK', 'O-cadence', 'third touch to the same person: go around them instead');
  if (touch === 2 && !(d.daysSincePrevious >= 5)) add('BLOCK', 'O-cadence', 'nudge sooner than 5 days after first touch');
  if (touch === 1 && d.attachResume) add('BLOCK', 'O-resume', 'no resume on first touch (owner warm-intro rule)');
  // truth
  for (const rx of BANNED_CLAIMS) if (rx.test(body)) add('BLOCK', 'O-claim', `banned claim: ${rx}`);
  // structure
  if (lim) {
    if (body.length > lim.chars) add(d.channel === 'linkedin_note' ? 'BLOCK' : 'WARN', 'O-length', `${body.length} chars > ${lim.chars} for ${d.channel}`);
    const n = sentences(body).length;
    if (n > lim.sentences) add('WARN', 'O-sentences', `${n} sentences > ${lim.sentences}; Lucy's 3-sentence rule`);
  }
  // Warm-network lane (T5 live role at the contact's company, T6 no posting: "here is what I'm looking for").
  // Added 2026-09-23 from Mike's instruction: only people he knows, only if not talked to in the last two months.
  const warm = d.template === 'T5' || d.template === 'T6';
  if (warm) {
    const lc = d.lastContact || {};
    const li = lc.linkedin || {};
    const gm = lc.gmail || {};
    const liOk = li.status === 'NO_THREAD' || (li.status === 'THREAD' && Number(li.daysAgo) >= 60);
    const gmOk = gm.status === 'CLEAR';
    if (!liOk) add('BLOCK', 'W-recency', `LinkedIn last contact not clear of 60 days (${li.status || 'missing'}${li.daysAgo != null ? ', ' + li.daysAgo + 'd' : ''})`);
    if (!gmOk) add('BLOCK', 'W-recency', `Gmail 60-day check not CLEAR (${gm.status || 'missing'})`);
    if (d.recipient.connected !== true) add('BLOCK', 'W-connected', 'warm lane is 1st-degree connections only; a stranger is T1/T2, and a DM may spend InMail');
    if (d.recipient.company && !body.toLowerCase().includes(String(d.recipient.company).toLowerCase().split(/\s+/)[0])) add('WARN', 'W-company', 'name the company you want to join');
    if (d.template === 'T6' && !/(head of ai|ai strategy|ai transformation|ai deployment|deployment strateg|ai enablement|ai adoption|vp[, ]+ai|director[, ]+ai)/i.test(body)) add('WARN', 'W-roletypes', 'T6 must say which role types you want (Head of AI, AI strategy/transformation, AI deployment)');
    if (/\b(desperate|anything at all|any job)\b/i.test(body)) add('BLOCK', 'W-desperate', 'desperation framing');
    if (Number(d.sameCompanyToday) > 2) add('WARN', 'W-samecompany', `${d.sameCompanyToday} people at one company today reads as broadcast; max 2`);
  }
  const title = (d.role.title || '').toLowerCase();
  const titleWords = title.split(/[^a-z0-9]+/).filter((w) => w.length > 3);
  const hit = titleWords.filter((w) => body.toLowerCase().includes(w)).length;
  if (touch === 1 && d.template !== 'T2' && d.template !== 'T6' && titleWords.length && hit / titleWords.length < 0.5) add('WARN', 'O-role', 'role title not clearly named (T1/T3/T5 must name the role)');
  if (touch === 1 && !/\d/.test(body)) add('WARN', 'O-proof', 'no number: Lucy wants JD-matched proof with numbers');
  const q = (body.match(/\?/g) || []).length;
  const softAsk = warm && /(keep me in mind|let me know if|point me|pass my name|put in a word|mind sharing my profile|forward my profile)/i.test(body);
  if (q === 0 && !softAsk) add('WARN', 'O-ask', 'no question: end with one light ask');
  if (q > 1) add('WARN', 'O-ask', `${q} questions: exactly one ask`);
  for (const [rx, id, msg] of BANNED_PHRASES) if (rx.test(body)) add(id === 'O-applied' ? 'BLOCK' : 'WARN', id, msg);
  if (AI_TELLS.test(body)) add('WARN', 'O-aitell', `AI tell: ${body.match(AI_TELLS)[0]}`);
  if (/\u2014/.test(body)) add('WARN', 'O-emdash', 'em dash reads as AI in Mike\'s voice');
  if (d.channel === 'linkedin_dm' && d.recipient.connected === false) add('WARN', 'O-inmail', 'not connected: DM may spend an InMail credit (paid, needs Mike yes)');
  const verdict = f.some((x) => x.level === 'BLOCK') ? 'BLOCK' : f.some((x) => x.level === 'WARN') ? 'WARN' : 'CLEAR';
  return { verdict, findings: f, chars: body.length, sentences: sentences(body).length };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const p = process.argv[2];
  if (!p) { console.error('usage: outreach_lint.mjs <draft.json>'); process.exit(3); }
  let d; try { d = JSON.parse(fs.readFileSync(p, 'utf8')); } catch (e) { console.error('BAD_INPUT', e.message); process.exit(3); }
  const r = lintOutreach(d);
  console.log(JSON.stringify(r, null, 2));
  process.exit({ CLEAR: 0, WARN: 1, BLOCK: 2, BAD_INPUT: 3 }[r.verdict]);
}
