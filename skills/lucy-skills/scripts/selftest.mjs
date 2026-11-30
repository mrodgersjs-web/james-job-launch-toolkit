#!/usr/bin/env node
// lucy-skills selftest: known-good controls must CLEAR, each planted defect must fire its named rule.
// Usage: node selftest.mjs   (exit 0 all expectations met, 1 otherwise)
import { lintOutreach } from './outreach_lint.mjs';
import { lintPacket } from './packet_lint.mjs';

const good = {
  channel: 'linkedin_dm', touch: 1, template: 'T1', attachResume: false,
  recipient: { name: 'Pat Example', title: 'VP AI Enablement', company: 'ExampleCo', verified: true, connected: true, profileUrl: 'https://www.linkedin.com/in/pat-example' },
  role: { title: 'VP AI Enablement', reqUrl: 'https://example.com/jobs/123' },
  body: "Hi Pat,\nI saw you're hiring a VP AI Enablement. I scaled a teletriage program across 5 hospital systems for $10M+ in annual opex impact, and I now run governed AI agent systems in production. Would a 20-minute conversation next week be useful?\nMike",
};
const packetGood = {
  today: '2026-09-22',
  posting: { title: 'Head of AI Deployment', mustHave: ['AI strategy', 'deployment', 'healthcare', 'governance', 'stakeholder'], postedDate: '2026-09-18', basePayMin: 220000, basePayMax: 280000, payKind: 'base' },
  resume: { lane: 'deployment_strategy', sha256: 'a'.repeat(64), text: 'Mike Rodgers\nHead of AI | AI Deployment Leader\nAI strategy and deployment for healthcare with governance and stakeholder alignment.\n• Scaled teletriage to 5 hospital systems, $10M+ opex impact\n• Expanded to 14 emergency departments\n• Built a team of 30+\n' },
  coverLetter: "Dear Pat,\nI'm writing about your Head of AI Deployment role. My summary maps to your four core requirements, including scaling teletriage across 5 health systems. Would it help to compare notes on your first 90 days?\nBest,\nMike",
  outreach: { hmName: 'Pat Example' },
};
const clone = (o) => JSON.parse(JSON.stringify(o));
const cases = [];
const O = (name, mut, expectVerdict, expectId) => { const d = clone(good); mut(d); cases.push({ kind: 'outreach', name, r: lintOutreach(d), expectVerdict, expectId }); };
const P = (name, mut, expectVerdict, expectId) => { const d = clone(packetGood); mut(d); cases.push({ kind: 'packet', name, r: lintPacket(d), expectVerdict, expectId }); };

O('good control', () => {}, 'CLEAR');
O('unverified recipient', (d) => { d.recipient.verified = false; }, 'BLOCK', 'O-verified');
O('banned 100+ agents claim', (d) => { d.body = d.body.replace('I now run', 'I run 100+ AI agents and'); }, 'BLOCK', 'O-claim');
O('says I applied', (d) => { d.body = d.body.replace('I saw', 'I applied online and saw'); }, 'BLOCK', 'O-applied');
O('resume on first touch', (d) => { d.attachResume = true; }, 'BLOCK', 'O-resume');
O('third touch', (d) => { d.touch = 3; }, 'BLOCK', 'O-cadence');
O('nudge too soon', (d) => { d.touch = 2; d.daysSincePrevious = 2; }, 'BLOCK', 'O-cadence');
O('note too long', (d) => { d.channel = 'linkedin_note'; d.body = d.body.replace('Would a', 'I also led enterprise strategy at Oracle Health after the Cerner acquisition and built a 30+ person innovation subsidiary. Would a'); if (d.body.length <= 300) throw new Error('planted defect not planted: body ' + d.body.length + ' chars'); }, 'BLOCK', 'O-length');
O('two asks', (d) => { d.body = d.body.replace('useful?', 'useful? Or should I talk to HR?'); }, 'WARN', 'O-ask');
O('AI tell', (d) => { d.body = d.body.replace('I now run', 'I leverage'); }, 'WARN', 'O-aitell');
O('checking in', (d) => { d.body = d.body.replace('Hi Pat,\n', 'Hi Pat,\nJust checking in. '); }, 'WARN', 'O-checkin');
// Warm-network lane T5/T6 (2026-09-23)
const warmGood = {
  channel: 'linkedin_dm', touch: 1, template: 'T5', attachResume: false,
  recipient: { name: 'Sam Example', title: 'Healthcare Partner', company: 'ExampleCo', verified: true, connected: true, profileUrl: 'https://www.linkedin.com/in/sam-example' },
  role: { title: 'AI Strategy Director', reqUrl: 'https://example.com/jobs/9' },
  lastContact: { linkedin: { status: 'THREAD', daysAgo: 400 }, gmail: { status: 'CLEAR' } },
  body: "Hi Sam,\nIt's been a while. I'm looking to join ExampleCo, and your AI Strategy Director opening fits what I've done: I scaled a teletriage program to 5 health systems for $10M+ in annual opex impact. Would you be open to passing my name to the hiring manager?\nMike",
};
const W = (name, mut, expectVerdict, expectId) => { const d = clone(warmGood); mut(d); cases.push({ kind: 'warm', name, r: lintOutreach(d), expectVerdict, expectId }); };
W('warm T5 good control', () => {}, 'CLEAR');
W('warm T6 good control', (d) => { d.template = 'T6'; d.role = { title: '' }; d.body = "Hi Sam,\nIt's been a while. I'd like to join ExampleCo in a Head of AI or AI strategy role, where I scaled a teletriage program to 5 health systems for $10M+ in opex impact. If something like that opens up, keep me in mind.\nMike"; }, 'CLEAR');
W('warm talked 20 days ago', (d) => { d.lastContact.linkedin = { status: 'THREAD', daysAgo: 20 }; }, 'BLOCK', 'W-recency');
W('warm LinkedIn recency unknown', (d) => { d.lastContact.linkedin = { status: 'UNKNOWN' }; }, 'BLOCK', 'W-recency');
W('warm Gmail recent', (d) => { d.lastContact.gmail = { status: 'RECENT' }; }, 'BLOCK', 'W-recency');
W('warm no recency evidence', (d) => { delete d.lastContact; }, 'BLOCK', 'W-recency');
W('warm not connected', (d) => { d.recipient.connected = false; }, 'BLOCK', 'W-connected');
W('warm T6 no role types', (d) => { d.template = 'T6'; d.role = { title: '' }; d.body = d.body.replace('your AI Strategy Director opening fits', 'I think I fit'); }, 'WARN', 'W-roletypes');
W('warm 3 at one company today', (d) => { d.sameCompanyToday = 3; }, 'WARN', 'W-samecompany');
W('warm anything for me', (d) => { d.body = d.body.replace('Would you be open to passing my name to the hiring manager?', 'Are there openings for me?'); }, 'WARN', 'O-anything');
P('good control', () => {}, 'CLEAR');
// regression 2026-09-22: true BD line must not trip the narrowed $500K ban; the real banned claim still must
P('true $500K savings line allowed', (d) => { d.resume.text += '• Delivered $500K in verified cost savings in 2005\n'; }, 'CLEAR');
P('banned $500K avoided headcount', (d) => { d.resume.text += '• Saved $500K avoided headcount with agents\n'; }, 'BLOCK', 'A6');
P('no lane / sha', (d) => { d.resume.lane = ''; }, 'BLOCK', 'A10');
P('location: remote US passes', (d) => { d.posting.location = 'Remote - US'; d.posting.remoteOk = true; }, 'CLEAR');
P('location: Denver hybrid passes', (d) => { d.posting.location = 'Denver, CO (Hybrid)'; }, 'CLEAR');
P('location: must live in Missouri blocks', (d) => { d.posting.location = 'Hybrid; must be located in the Kansas City or Columbia, MO area'; }, 'BLOCK', 'A12');
P('location: NYC 3 days/week blocks', (d) => { d.posting.location = 'New York, NY; Hybrid 3 days per week in NYC office'; }, 'BLOCK', 'A12');
P('location: SF office unclear warns', (d) => { d.posting.location = 'San Francisco office'; }, 'WARN', 'A12');
P('cover letter number not on resume', (d) => { d.coverLetter = d.coverLetter.replace('5 health systems', '9 health systems'); }, 'BLOCK', 'A11');
P('banned $35M claim', (d) => { d.resume.text += '• Reduced costs $35M\n'; }, 'BLOCK', 'A6');
P('below floor', (d) => { d.posting.basePayMax = 180000; }, 'BLOCK', 'A7');
P('OTE not base', (d) => { d.posting.payKind = 'ote'; }, 'BLOCK', 'A7');
P('unknown pay is review', (d) => { d.posting.basePayMax = null; }, 'WARN', 'A7');
P('keyword coverage collapse', (d) => { d.posting.mustHave = ['Kubernetes', 'Rust', 'SOC2', 'Terraform', 'healthcare']; }, 'BLOCK', 'A2');
P('title missing from top third', (d) => { d.posting.title = 'Chief Revenue Officer Commercial'; }, 'WARN', 'A1');
P('long cover letter', (d) => { d.coverLetter = 'Dear Pat,\nOne. Two here. Three here. Four here. Five here. Six here?\nBest,\nMike'; }, 'WARN', 'A5');
P('stale posting', (d) => { d.posting.postedDate = '2026-08-01'; }, 'WARN', 'A8');
P('no outreach plan', (d) => { d.outreach = {}; }, 'WARN', 'A9');

let fail = 0;
for (const c of cases) {
  const verdictOk = c.r.verdict === c.expectVerdict;
  const idOk = !c.expectId || c.r.findings.some((f) => f.id === c.expectId);
  const ok = verdictOk && idOk;
  if (!ok) fail++;
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${c.kind.padEnd(8)} ${c.name.padEnd(30)} got ${c.r.verdict}${c.expectId ? ' ids=' + c.r.findings.map((f) => f.id).join(',') : ''} want ${c.expectVerdict}${c.expectId ? ' ' + c.expectId : ''}`);
}
console.log(`\n${cases.length - fail}/${cases.length} expectations met`);
process.exit(fail ? 1 : 0);
