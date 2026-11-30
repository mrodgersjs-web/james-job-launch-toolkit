// lucy-skills / job-lane / warm-network: read-only scanner for the "people I know at hiring companies" lane.
// Load in the Aside REPL:
//   (0, eval)(await fs.readFile('/Users/rig128gb/.aside/u/0/skills/user/lucy-skills/scripts/warm_network_scan.js','utf8'));
// Then:
//   const cid = await warmCompanyId('Salesforce');                 // numeric LinkedIn company id (or null)
//   const people = await warmFirstDegree(tab, cid, {pages: 2});    // 1st-degree connections currently at that company
//   const rec = await warmRecency(tab, 'Catherine Slater');         // last message date with that person, or none
//   warmEligible(rec, 60)                                           // true when no message in the last 60 days
// No writes: no messages, no invites, no clicks on Connect/Message. Every function only navigates and reads.
//
// Verified 2026-09-23 on Mike's account:
// - linkedin.searchPeople() cannot filter to 1st-degree, so the search page URL is used instead:
//   /search/results/people/?network=["F"]&currentCompany=["<id>"]  (one page load per company, not a profile view).
// - linkedin.getInbox({createdBefore}) IGNORES its cursor (same 20 threads every page) and the /messaging list
//   "Load more conversations" button does not load more under automation. So bulk 60-day history is NOT available.
//   The reliable check is per person: the "Search messages" box on /messaging/, which returns the thread row and
//   its date label ("1:16 AM", "Tue", "Sep 22", "Apr 12", "Dec 3, 2024" style).
// - Company ids: take the id from linkedin.getCompany(slug) -> entityUrn "urn:li:fs_normalized_company:<id>".
//   getCompany('salesforce') ALSO contains a subsidiary id (Work.com 1022787) in its payload; use the entityUrn only.

globalThis.warmSleep = (ms) => new Promise((r) => setTimeout(r, ms));

// 2026-09-23: getCompany('oracle-health') returned "Future Cardia" (id 40661086). A slug can belong to an unrelated
// company, so every hit must pass a name-token match against the requested name; a miss returns null (never guess).
globalThis.warmNameMatch = function warmNameMatch(want, got) {
  const tok = (s) => String(s || '').toLowerCase().replace(/[^a-z0-9 ]+/g, ' ').split(/\s+/).filter((t) => t.length > 2 && !['the', 'inc', 'group', 'health', 'services', 'company', 'corp'].includes(t));
  const w = tok(want), g = new Set(tok(got));
  return w.length ? w.some((t) => g.has(t)) : false;
};

globalThis.warmCompanyId = async function warmCompanyId(nameOrSlug, displayName) {
  const want = displayName || String(nameOrSlug).replace(/-/g, ' ');
  const tryGet = async (slug) => {
    try {
      const c = await linkedin.getCompany(slug);
      const m = String(c?.entityUrn || '').match(/company:(\d+)/);
      if (!m) return null;
      const name = c?.name || slug;
      if (!warmNameMatch(want, name)) return { id: null, rejected: { id: m[1], name, slug } };
      return { id: m[1], name, slug };
    } catch { return null; }
  };
  const slugGuess = String(nameOrSlug).toLowerCase().replace(/&/g, 'and').replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
  let hit = await tryGet(slugGuess);
  if (hit && hit.id) return hit;
  try {
    const r = await linkedin.searchCompanies(nameOrSlug, { limit: 3 });
    for (const row of r.results || []) {
      const m = String(row.entityUrn || '').match(/(\d{3,})/);
      if (m && warmNameMatch(want, row.title)) return { id: m[1], name: row.title, slug: (row.navigationUrl || '').split('/company/')[1]?.replace(/\/.*/, '') || null, via: 'searchCompanies' };
    }
  } catch {}
  return null;
};

globalThis.warmFirstDegree = async function warmFirstDegree(tab, companyId, opts = {}) {
  const pages = opts.pages || 1;
  const out = [];
  for (let p = 1; p <= pages; p++) {
    const url = `https://www.linkedin.com/search/results/people/?network=%5B%22F%22%5D&currentCompany=%5B%22${companyId}%22%5D${p > 1 ? `&page=${p}` : ''}`;
    await tab.goto(url);
    await warmSleep(3000 + Math.floor(Math.random() * 1500));
    const guard = await tab.evaluate(() => /Sign in|Join now|authwall/i.test(document.title + ' ' + (document.querySelector('main')?.innerText || '').slice(0, 400)));
    if (guard) { out.push({ guard: 'logged-out-or-authwall', url }); break; }
    const rows = await tab.evaluate(() => {
      const main = document.querySelector('main');
      if (!main) return [];
      // 2026-09-23 layout: each result is ONE card <a> whose text is "Name \n • 1st \n headline+location \n Message ... mutual".
      // The <li> wrappers report empty innerText (display: contents), so parse the card anchors, not the <li>.
      const cards = [...main.querySelectorAll('a[href*="/in/"]')].filter((a) => /•\s*1st/.test(a.innerText || ''));
      return cards.map((a) => {
        const txt = (a.innerText || '').replace(/\u00a0/g, ' ');
        const lines = txt.split('\n').map((s) => s.trim()).filter(Boolean);
        const i1 = lines.findIndex((l) => /•\s*1st/.test(l));
        const name = (lines[0] || '').replace(/(Verified|Premium)$/, '').trim();
        const headline = (lines[i1 + 1] || '').replace(/^Message$/, '');
        const mutual = (txt.match(/(\d+)\s+other mutual connection/) || [])[1];
        return { name, profileUrl: a.href.split('?')[0], headline, mutualOthers: mutual ? Number(mutual) : 0 };
      });
    });
    const seen = new Set(out.map((x) => x.profileUrl));
    for (const r of rows) if (!seen.has(r.profileUrl)) out.push(r);
    const hasNext = await tab.evaluate(() => !!document.querySelector('button[aria-label="Next"]:not([disabled])'));
    if (!hasNext) break;
  }
  return out;
};

globalThis.warmParseMsgDate = function warmParseMsgDate(label, now = new Date()) {
  if (!label) return null;
  const s = label.trim();
  if (/^\d{1,2}:\d{2}\s?(AM|PM)$/i.test(s)) return now;
  const wd = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat'];
  const w = wd.indexOf(s.slice(0, 3).toLowerCase());
  if (w >= 0 && s.length <= 9) { const d = new Date(now); const back = (now.getDay() - w + 7) % 7 || 7; d.setDate(d.getDate() - back); return d; }
  const withYear = Date.parse(s);
  if (/\d{4}/.test(s) && !isNaN(withYear)) return new Date(withYear);
  const m = s.match(/^([A-Za-z]{3})\s+(\d{1,2})$/);
  if (m) {
    let d = new Date(`${m[1]} ${m[2]}, ${now.getFullYear()}`);
    if (d > now) d = new Date(`${m[1]} ${m[2]}, ${now.getFullYear() - 1}`);
    return d;
  }
  const mdY = s.match(/^(\d{1,2})\/(\d{1,2})\/(\d{2,4})$/);
  if (mdY) { const y = Number(mdY[3]) < 100 ? 2000 + Number(mdY[3]) : Number(mdY[3]); return new Date(y, Number(mdY[1]) - 1, Number(mdY[2])); }
  return null;
};

globalThis.warmRecency = async function warmRecency(tab, name) {
  await tab.goto('https://www.linkedin.com/messaging/');
  await warmSleep(2500 + Math.floor(Math.random() * 1000));
  // getByRole() threw "Cannot find context with specified id" on every call after ~20 navigations (2026-09-23);
  // a CSS locator on the placeholder keeps working, so use that.
  const box = tab.locator('input[placeholder="Search messages"]').first();
  let n = 0; try { n = await box.count(); } catch { n = 0; }
  if (!n) return { name, status: 'UNKNOWN', reason: 'search box not found' };
  await box.fill(name);
  await box.press('Enter');
  await warmSleep(3000);
  // The search submit re-creates the page context; an evaluate that lands mid-swap throws
  // "Cannot find context with specified id" (seen 2026-09-23). Retry the READ, never the search.
  let res = null;
  for (let a = 0; a < 4 && res === null; a++) {
    try { res = await warmReadSearch(tab, name); } catch { await warmSleep(1500); }
  }
  if (res === null) return { name, status: 'UNKNOWN', reason: 'page context kept changing' };
  if (!res.length) {
    // NO_THREAD needs positive evidence: LinkedIn's own empty state. An empty read without it is UNKNOWN.
    // (The search auto-opens the newest unrelated thread, so the page never looks "empty" otherwise.)
    let emptyState = false;
    try { emptyState = await tab.evaluate(() => /We didn.t find anything with/i.test(document.querySelector('main')?.innerText || '')); } catch {}
    return emptyState ? { name, status: 'NO_THREAD', last: null, evidence: 'LinkedIn empty-state text' } : { name, status: 'UNKNOWN', reason: 'no matching row and no empty-state text' };
  }
  const dates = res.map((r) => warmParseMsgDate(r.t)).filter(Boolean).sort((a, b) => b - a);
  if (!dates.length) return { name, status: 'UNKNOWN', reason: 'unparsed date', raw: res };
  return { name, status: 'THREAD', last: dates[0].toISOString(), raw: res.slice(0, 3) };
};

globalThis.warmReadSearch = async function warmReadSearch(tab, name) {
  return tab.evaluate((name) => {
    const parts = name.toLowerCase().replace(/,.*$/, '').split(/\s+/).filter(Boolean);
    const first = parts[0], last = parts[parts.length - 1];
    const rows = [...document.querySelectorAll('li')].map((li) => ({
      n: (li.querySelector('h3')?.innerText || '').trim(),
      t: (li.querySelector('time, [class*="time-stamp"]')?.innerText || '').trim(),
    })).filter((r) => r.n && r.n.toLowerCase().includes(first) && r.n.toLowerCase().includes(last) && !r.n.includes(','));
    return rows;
  }, name);
};

// Gmail side of the 60-day rule. Use from:/to: with the display name; a bare "Full Name" query also matches
// LinkedIn notification emails that merely mention the person ("Tyler Olson" hit 10 notification threads).
// Control verified 2026-09-23: from:"Luca" newer_than:30d -> 4 / 6 / 0 hits on uid 0 / 1 / 2.
// uids 0 mrodgersjs, 1 rodgemd1, 2 mike@rodgersintelligence.com (uid 3 is not Mike: never search it).
globalThis.warmGmail = async function warmGmail(name, days = 60) {
  const q = `(from:"${name}" OR to:"${name}") newer_than:${days}d`;
  const per = await Promise.all([0, 1, 2].map((u) => gmail.search(u, q).then((r) => ({ u, n: r.results.length })).catch((e) => ({ u, err: String(e.message).slice(0, 60) }))));
  const hits = per.reduce((s, x) => s + (x.n || 0), 0);
  const err = per.some((x) => x.err);
  return { name, hits, per, status: err ? 'UNKNOWN' : hits ? 'RECENT' : 'CLEAR' };
};

globalThis.warmEligible = function warmEligible(rec, days = 60, now = new Date()) {
  if (!rec || rec.status === 'UNKNOWN') return false;           // unknown is never eligible: do not guess
  if (rec.status === 'NO_THREAD') return true;
  return (now - new Date(rec.last)) / 86400000 >= days;
};

// Relevance score for ranking a 1st-degree contact at a hiring company. Deterministic, explainable, no model.
// Higher = more likely to route Mike's profile to the hiring manager.
globalThis.warmScore = function warmScore(p, ctx = {}) {
  const h = (p.headline || '').toLowerCase();
  let s = 0; const why = [];
  const add = (n, w) => { s += n; why.push(w); };
  if (/(talent|recruit|people partner|hr business partner|acquisition)/.test(h)) add(4, 'talent/recruiting: can route directly');
  if (/(chief|cxo|ceo|coo|cto|cio|cdo|caio|president|svp|evp|\bvp\b|vice president|head of|managing director|partner)/.test(h)) add(3, 'senior: can refer or hire');
  if (/(director)/.test(h)) add(2, 'director');
  if (/(\bai\b|artificial intelligence|genai|machine learning|data|analytics|transformation|strategy|innovation|digital)/.test(h)) add(3, 'function adjacent to target roles');
  if (/(health|clinical|care|provider|payer|life sciences)/.test(h)) add(1, 'healthcare lane');
  // Shared history comes from the COMPANY being a former employer (ctx.formerEmployer), not from a headline word:
  // "Digital Health Advocate" matched /advocate/ on 2026-09-23 and scored a stranger as an ex-colleague.
  if (ctx.formerEmployer) add(2, 'former employer: likely ex-colleague');
  if (/(assistant|coordinator|specialist|associate\b)/.test(h)) add(-4, 'support role: rarely routes a senior hire');
  if ((p.mutualOthers || 0) >= 20) add(1, '20+ mutuals');
  if (ctx.liveRole) add(1, 'company has a live in-band role');
  if (/(student|intern|retired|looking for|open to work)/.test(h)) add(-3, 'unlikely to route');
  return { score: s, why };
};
