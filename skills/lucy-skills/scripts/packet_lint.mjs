#!/usr/bin/env node
// lucy-skills application packet linter (Lucy apply standard A1-A10). Exit 0 CLEAR, 1 WARN, 2 BLOCK, 3 bad input.
// Usage: node packet_lint.mjs <packet.json>
// Packet: { posting:{title, mustHave:[..], postedDate, basePayMin, basePayMax, payKind}, resume:{lane, sha256, text},
//           coverLetter, outreach:{hmName|null, reasonNone}, today }
// Advisory on style; BLOCK only on truth/pay/lane items the operating plan already treats as hard stops.
// Does NOT replace aside-job-operator/scripts/gate.mjs preflight.
import fs from 'node:fs';
import { BANNED_CLAIMS } from './outreach_lint.mjs';

const FLOOR = 200000;
const sentenceCount = (t) => t.replace(/^(dear|hi|hello)\b[^\n]*\n+/i, '').replace(/\n+(best|sincerely|regards|thanks)[\s\S]*$/i, '').split(/(?<=[.!?])\s+(?=[A-Z0-9])/).map((s) => s.trim()).filter((s) => s.length > 2).length;

export function lintPacket(p) {
  const f = []; const add = (level, id, msg) => f.push({ level, id, msg });
  if (!p?.posting?.title || typeof p?.resume?.text !== 'string') return { verdict: 'BAD_INPUT', findings: [{ level: 'BLOCK', id: 'A-input', msg: 'needs posting.title and resume.text' }] };
  const text = p.resume.text; const low = text.toLowerCase();
  // A10 lane
  if (!p.resume.lane || !/^[a-f0-9]{64}$/.test(p.resume.sha256 || '')) add('BLOCK', 'A10', 'resume must come from one registered lane with a sha256');
  // A6 truth
  for (const rx of BANNED_CLAIMS) if (rx.test(text) || rx.test(p.coverLetter || '')) add('BLOCK', 'A6', `banned claim ${rx}`);
  // A12 location FIRST (2026-09-22 run: location failed 6 of 12 checked roles, more than pay did).
  // posting.location free text + optional posting.remoteOk. US-remote or Colorado passes; onsite/hybrid elsewhere blocks.
  if (p.posting.location != null || p.posting.remoteOk != null) {
    const loc = String(p.posting.location || '').toLowerCase();
    const remote = p.posting.remoteOk === true || /\bremote\b|work at home|work from home|anywhere in the u\.?s/.test(loc);
    const colorado = /\bcolorado\b|\bdenver\b|\b(co)\b|boulder|aurora, co/.test(loc);
    const mustLive = /must (be located|live|reside)|on-?site|onsite|\bhybrid\b|\d\s*days?\s*(a|per)\s*week in/.test(loc) && !colorado;
    if (mustLive && !(p.posting.remoteOk === true && !/must (be located|live|reside)/.test(loc))) add('BLOCK', 'A12', `location requires presence outside Colorado: ${p.posting.location}`);
    else if (!remote && !colorado) add('WARN', 'A12', `location unclear for a Denver candidate: ${p.posting.location || '(none)'}`);
  }
  // A7 pay
  const kind = (p.posting.payKind || '').toLowerCase();
  if (p.posting.basePayMax == null) add('WARN', 'A7', 'base pay unknown: REVIEW, never a pass');
  else if (kind && kind !== 'base') add('BLOCK', 'A7', `pay kind ${kind} is not BASE`);
  else if (p.posting.basePayMax < FLOOR) add('BLOCK', 'A7', `base max ${p.posting.basePayMax} below $200K floor`);
  // A1 target title in top third
  const top = low.slice(0, Math.max(400, Math.floor(low.length / 3)));
  const tWords = p.posting.title.toLowerCase().split(/[^a-z0-9]+/).filter((w) => w.length > 2 && !['and', 'the', 'for', 'senior', 'sr'].includes(w));
  const tHit = tWords.filter((w) => top.includes(w)).length;
  if (tWords.length && tHit / tWords.length < 0.6) add('WARN', 'A1', `top third carries ${tHit}/${tWords.length} target-title words`);
  // A2 keyword coverage (Ctrl+F)
  const must = p.posting.mustHave || [];
  if (must.length) {
    const miss = must.filter((k) => !low.includes(k.toLowerCase()));
    const cov = (must.length - miss.length) / must.length;
    if (cov < 0.5) add('BLOCK', 'A2', `keyword coverage ${(cov * 100).toFixed(0)}% < 50%: missing ${miss.join(', ')}`);
    else if (cov < 0.8) add('WARN', 'A2', `keyword coverage ${(cov * 100).toFixed(0)}% < 80%: missing ${miss.join(', ')}`);
  } else add('WARN', 'A2', 'no mustHave terms supplied; Ctrl+F test not run');
  // A4 bullets with numbers
  const bullets = text.split('\n').filter((l) => /^\s*([•\-*▪]|\d+\.)\s+/.test(l));
  if (bullets.length) { const withNum = bullets.filter((b) => /\d/.test(b)).length; if (withNum / bullets.length < 0.6) add('WARN', 'A4', `${withNum}/${bullets.length} bullets carry a number`); }
  // A5 cover letter 3 sentences ending in a question
  if (p.coverLetter) { const n = sentenceCount(p.coverLetter); if (n > 4) add('WARN', 'A5', `cover letter ${n} sentences; Lucy uses 3`); if (!/\?\s*$/.test(p.coverLetter.replace(/\n+(best|sincerely|regards|thanks)[\s\S]*$/i, '').trim())) add('WARN', 'A5', 'cover letter should close on one light question'); }
  // A11 cover-letter numbers must appear in the resume it ships with (a letter can't carry a claim the resume doesn't)
  if (p.coverLetter) {
    const norm = (s) => s.toLowerCase().replace(/,/g, '');
    // time phrases ("first 90 days", "20-minute") are asks, not claims: strip them before extracting numbers
    const letter = p.coverLetter.replace(/\b\d+\s*-?\s*(minutes?|min|days?|weeks?)\b/gi, '');
    const nums = (letter.match(/\$?\d[\d,.]*\+?\s?(%|m\b|k\b|million|billion)?/gi) || []).map((x) => x.trim().replace(/[.,]$/, '')).filter((x) => x.replace(/\D/g, '').length > 0);
    const missing = nums.filter((n) => !norm(text).includes(norm(n).replace(/\s/g, '')) && !norm(text).includes(norm(n)));
    if (missing.length) add('BLOCK', 'A11', `cover letter numbers not on the resume: ${missing.join(', ')}`);
  }
  // A8 freshness
  if (p.posting.postedDate && p.today) { const days = (Date.parse(p.today) - Date.parse(p.posting.postedDate)) / 864e5; if (days > 14) add('WARN', 'A8', `posting ${Math.round(days)} days old: lower priority`); }
  // A9 outreach paired
  if (!p.outreach || (!p.outreach.hmName && !p.outreach.reasonNone)) add('WARN', 'A9', 'no hiring-manager target and no stated reason');
  const verdict = f.some((x) => x.level === 'BLOCK') ? 'BLOCK' : f.some((x) => x.level === 'WARN') ? 'WARN' : 'CLEAR';
  return { verdict, findings: f };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const p = process.argv[2];
  if (!p) { console.error('usage: packet_lint.mjs <packet.json>'); process.exit(3); }
  let d; try { d = JSON.parse(fs.readFileSync(p, 'utf8')); } catch (e) { console.error('BAD_INPUT', e.message); process.exit(3); }
  const r = lintPacket(d); console.log(JSON.stringify(r, null, 2));
  process.exit({ CLEAR: 0, WARN: 1, BLOCK: 2, BAD_INPUT: 3 }[r.verdict]);
}
