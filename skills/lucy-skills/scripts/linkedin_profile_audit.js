// lucy-skills: read-only LinkedIn profile reader + deterministic scorer.
// Load in the Aside REPL:  (0, eval)(await fs.readFile('<this file>','utf8'));
// Then: const r = await lucyReadProfile(page); const s = lucyAuditProfile(r, positioning);
// No writes. Every check maps to a sub-skill file under ../sub-skills/.

globalThis.lucyReadProfile = async function lucyReadProfile(page) {
  // Lower sections (Experience, Education, Skills, Recommendations, Certs) lazy-load on
  // scroll. Without this loop they read as "missing" (false FAIL, seen 2026-09-22).
  // LinkedIn also UNMOUNTS sections that leave the viewport, so capture each h2 section
  // while it is on screen and merge (reading after scrolling back gives false misses).
  const seen = {};
  const grab = () => page.evaluate(() => {
    const o = {};
    document.querySelectorAll('main section').forEach((s) => {
      const n = ((s.querySelector('h2') || {}).innerText || '').split('\n')[0].trim();
      if (n) o[n] = (s.innerText || '').replace(/\u00a0/g, ' ').trim();
    });
    return o;
  });
  for (let i = 0; i < 16; i++) {
    const o = await grab();
    for (const k in o) if (!seen[k] || o[k].length > seen[k].length) seen[k] = o[k];
    await page.mouse.wheel(0, 900); await new Promise((r) => setTimeout(r, 650));
  }
  await page.evaluate(() => window.scrollTo(0, 0));
  await new Promise((r) => setTimeout(r, 800));
  const data = await page.evaluate(() => {
    const txt = (el) => (el?.innerText || '').replace(/\u00a0/g, ' ').trim();
    const main = document.querySelector('main') || document.body;
    const all = txt(main);
    const guardHits = [];
    if (/Sign in to view full profile|View Mike.s full profile|Sign in to follow/i.test(all)) guardHits.push('signin-prompt');
    if (/\*{4,}/.test(all)) guardHits.push('masked-experience');
    const ownerMarkers = /Add profile section|Add section|Open to|Enhance profile|Resources|Private to you/i.test(all);
    const sections = {};
    main.querySelectorAll('section').forEach((s) => {
      const h = s.querySelector('h2');
      const name = txt(h).split('\n')[0].trim();
      if (name && !sections[name]) sections[name] = txt(s);
    });
    // 2026-09-22: LinkedIn ships hashed class names and an h2 (not h1) for the name, so
    // read by structure and by image URL, never by class. Verified live on Mike's profile.
    const h1 = main.querySelector('h1') || main.querySelector('section h2');
    let headline = '';
    const top = main.querySelector('section') || h1?.closest('section');
    if (top) {
      const lines = txt(top).split('\n').map((s) => s.trim()).filter(Boolean);
      const i = lines.indexOf(txt(h1));
      headline = (i >= 0 ? lines[i + 1] : lines[1]) || '';
    }
    const photo = !!main.querySelector('img[src*="profile-displayphoto"]');
    const bannerImg = main.querySelector('img[alt="Cover photo"], img[src*="displaybackgroundimage"]');
    const openToWorkFrame = !!main.querySelector('img[alt*="#OPEN_TO_WORK" i], [class*="open-to-work" i]');
    return {
      url: location.href, name: txt(h1), headline, photo,
      bannerSrc: bannerImg?.getAttribute('src') || null,
      openToWorkFrame, ownerMarkers, guardHits, sections,
      sectionNames: Object.keys(sections), textLength: all.length,
    };
  });
  for (const k in seen) if (!data.sections[k] || seen[k].length > data.sections[k].length) data.sections[k] = seen[k];
  data.sectionNames = Object.keys(data.sections);
  data.signedIn = data.guardHits.length === 0 && data.ownerMarkers;
  data.slug = (data.url.match(/\/in\/([^/?#]+)/) || [])[1] || null;
  data.observedAt = new Date().toISOString();
  return data;
};

globalThis.lucyAuditProfile = function lucyAuditProfile(r, pos = {}) {
  const out = [];
  const add = (id, file, status, detail) => out.push({ id, file, status, detail });
  const P = 'sub-skills/linkedin-profile/';
  if (!r.signedIn) {
    add('guard.signed-in', '../SKILL.md#hard-rules', 'STOP', `logged-out shell: ${r.guardHits.join(',') || 'no owner controls'}`);
    return { stop: true, checks: out };
  }
  const h = r.headline || '';
  const buzz = /\b(rock ?star|unicorn|game[- ]changer|thought leader|visionary|dynamic|guru|ninja|passionate)\b/i;
  add('headline.length', P + 'headline.md', h.length >= 150 && h.length <= 220 ? 'PASS' : 'FAIL', `${h.length}/220 chars`);
  add('headline.buzzwords', P + 'headline.md', buzz.test(h) ? 'FAIL' : 'PASS', (h.match(buzz) || [''])[0]);
  add('headline.years', P + 'headline.md', /\b\d{1,2}\+?\s*(yrs|years)\b/i.test(h) ? 'PASS' : 'FAIL', 'needs "N+ years" in the target sector');
  const t = (pos.targetTitle || '').toLowerCase();
  add('headline.title-first', P + 'headline.md', t ? (h.toLowerCase().startsWith(t) ? 'PASS' : 'FAIL') : 'MANUAL', t ? `must start with "${pos.targetTitle}"` : 'no target title recorded in ledger');
  const kws = pos.keywords || [];
  if (kws.length) {
    const miss = kws.filter((k) => !h.toLowerCase().includes(k.toLowerCase()));
    add('headline.keywords', P + 'headline.md', miss.length <= Math.max(0, kws.length - 2) ? 'PASS' : 'FAIL', `missing: ${miss.join(', ')}`);
  } else add('headline.keywords', P + 'headline.md', 'MANUAL', 'no keyword list in ledger');
  const banned = pos.bannedClaims || [];
  const hitBan = banned.filter((b) => (h + ' ' + (r.sections.About || '')).toLowerCase().includes(b.toLowerCase()));
  add('claims.banned', '../SKILL.md#hard-rules', hitBan.length ? 'DECISION' : 'PASS', hitBan.join(' | '));
  add('url.custom', P + 'custom-url.md', r.slug && !/-\d{4,}$/.test(r.slug) && !/\d{6,}/.test(r.slug) ? 'PASS' : 'FAIL', r.slug);
  add('photo.present', P + 'photo.md', r.photo ? 'MANUAL' : 'FAIL', r.photo ? 'present: judge framing/background by screenshot' : 'no photo found');
  add('banner.custom', P + 'banner.md', r.bannerSrc ? 'MANUAL' : 'FAIL', r.bannerSrc ? 'custom image present: judge message' : 'default banner');
  add('opentowork.no-green-frame', P + 'open-to-work.md', r.openToWorkFrame ? 'FAIL' : 'PASS', r.openToWorkFrame ? 'public green frame on' : '');
  add('opentowork.recruiters-only', P + 'open-to-work.md', 'MANUAL', 'visibility only shown inside the Open to form');
  const about = r.sections.About || '';
  add('about.present', P + 'about.md', about.length > 200 ? 'PASS' : 'FAIL', `${about.length} chars visible`);
  add('about.numbers', P + 'about.md', /\d/.test(about) ? 'PASS' : 'FAIL', 'proof needs numbers');
  add('about.hook', P + 'about.md', 'MANUAL', 'judge first ~2 lines shown before "see more"');
  const exp = r.sections.Experience || '';
  add('experience.present', P + 'experience.md', exp.length > 100 ? 'PASS' : 'FAIL', `${exp.length} chars`);
  add('experience.metrics', P + 'experience.md', (exp.match(/\d+%|\$\d|\d+[kKmM]\b/g) || []).length >= 3 ? 'PASS' : 'FAIL', 'result bullets with numbers per role');
  for (const [name, file] of [['Featured', 'featured.md'], ['Skills', 'skills.md'], ['Recommendations', 'recommendations.md'], ['Education', 'education.md'], ['Licenses & certifications', 'licenses-certs.md']]) {
    add(`${file.replace('.md', '')}.present`, P + file, r.sectionNames.includes(name) ? 'PASS' : 'FAIL', r.sectionNames.includes(name) ? '' : `no "${name}" section`);
  }
  const rec = r.sections.Recommendations || '';
  const recv = (rec.match(/Received \((\d+)\)/) || [])[1];
  add('recommendations.count', P + 'recommendations.md', recv ? (+recv >= 3 ? 'PASS' : 'FAIL') : 'MANUAL', recv ? `${recv} received` : 'count not visible');
  for (const f of ['verification', 'contact-privacy', 'location-preferences', 'recruiter-settings', 'creator-other', 'discoverability']) add(`${f}.review`, P + f + '.md', 'MANUAL', 'settings-page items');
  const n = (s) => out.filter((c) => c.status === s).length;
  return { stop: false, summary: { PASS: n('PASS'), FAIL: n('FAIL'), MANUAL: n('MANUAL'), DECISION: n('DECISION') }, checks: out };
};
