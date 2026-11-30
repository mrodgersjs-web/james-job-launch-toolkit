#!/usr/bin/env python3
"""lucy-skills: LinkedIn recruiter-SEO keyword gap (Lucy's word-frequency method, discoverability.md).

Mines the requirement language of real target postings from the ApplyPilot DB, then checks where each term appears
on Mike's profile: headline, About, Experience, Skills. Lucy's rule: the target terms must appear as exact matches
in headline + About + Experience titles/descriptions, with Skills on top.

Usage:
  python3 profile_keyword_gap.py --profile-dir <dir with profile-read.json, experience.txt, skills.txt> [--n 40] [--min-pct 20] [--json out.json]
Inputs are produced in the Aside REPL (see sub-skills/job-lane/warm-network.md, "Profile SEO check"):
  profile-read.json  = lucyReadProfile(page) output (headline + sections.About)
  experience.txt     = innerText of /in/me/details/experience/
  skills.txt         = innerText of /in/me/details/skills/
Exit 0 always (it measures; it never blocks). A term listed ABSENT is a candidate edit, not an instruction:
only add terms Mike can defend (SKILL.md hard rule 1), and every profile edit still needs his before/after approval.
Verified 2026-09-23: 40 JDs, 25 terms at 22-68% of postings absent from the whole profile.
"""
import argparse, collections, json, os, re, sqlite3, sys

TERMS = ['ai strategy', 'ai transformation', 'digital transformation', 'generative ai', 'agentic', 'llm', 'machine learning',
         'ai governance', 'responsible ai', 'governance', 'change management', 'stakeholder', 'executive', 'roadmap',
         'operating model', 'adoption', 'ai adoption', 'enablement', 'deployment', 'implementation', 'use case',
         'value realization', 'roi', 'business case', 'kpi', 'cross-functional', 'program management', 'consulting',
         'advisory', 'healthcare', 'regulated', 'compliance', 'analytics', 'cloud', 'automation', 'workflow', 'innovation',
         'partnership', 'vendor', 'risk', 'portfolio', 'training', 'scale', 'enterprise ai', 'ai solutions', 'ai initiatives']
ALT = {'generative ai': ['generative ai', 'genai'], 'llm': ['llm', 'large language model']}
TITLE_SQL = ("lower(title) like '%ai%' and (lower(title) like '%director%' or lower(title) like '%head%' or "
             "lower(title) like '%vice president%' or lower(title) like '%strateg%' or lower(title) like '%deploy%' or "
             "lower(title) like '%transformation%') and lower(title) not like '%architect%' and "
             "lower(title) not like '%engineer%' and lower(title) not like '%scientist%'")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--db', default=os.path.expanduser('~/.applypilot/applypilot.db'))
    ap.add_argument('--profile-dir', required=True)
    ap.add_argument('--n', type=int, default=40)
    ap.add_argument('--min-pct', type=int, default=20)
    ap.add_argument('--json')
    a = ap.parse_args()
    c = sqlite3.connect(a.db)
    rows = c.execute(f"select title, full_description from jobs where {TITLE_SQL} and length(full_description)>800 "
                     f"order by rowid desc limit ?", (a.n,)).fetchall()
    if len(rows) < 10:
        print(f'BLOCKED: only {len(rows)} usable postings (Lucy wants 10-20). Refresh ApplyPilot discovery first.')
        sys.exit(0)
    texts = [re.sub(r'<[^>]+>', ' ', d).lower() for _, d in rows]
    df = collections.Counter(t for tx in texts for t in TERMS if any(x in tx for x in ALT.get(t, [t])))
    p = a.profile_dir
    prof = json.load(open(os.path.join(p, 'profile-read.json')))
    head = (prof.get('headline') or '').lower()
    about = (prof.get('sections', {}).get('About') or '').lower()
    exp = open(os.path.join(p, 'experience.txt')).read().lower()
    skills = open(os.path.join(p, 'skills.txt')).read().lower().split('who your viewers')[0]
    # Control: the extractor must see text it knows is there, or every term would read ABSENT (a check that can only say zero).
    for name, blob in (('headline', head), ('about', about), ('experience', exp), ('skills', skills)):
        if len(blob) < 40:
            print(f'BLOCKED: {name} text is {len(blob)} chars; the read failed, not the profile. Re-read that page.')
            sys.exit(0)
    out = []
    for t in TERMS:
        pct = round(100 * df[t] / len(texts))
        if pct < a.min_pct:
            continue
        f = lambda s: any(x in s for x in ALT.get(t, [t]))
        out.append({'term': t, 'jd_pct': pct, 'headline': f(head), 'about': f(about), 'experience': f(exp), 'skills': f(skills)})
    out.sort(key=lambda r: -r['jd_pct'])
    absent = [r for r in out if not any((r['headline'], r['about'], r['experience'], r['skills']))]
    print(f'{len(texts)} target postings. Terms at >= {a.min_pct}% of postings: {len(out)}. Absent from whole profile: {len(absent)}')
    print('term | JD% | head | about | exp | skills')
    for r in out:
        print(' | '.join([r['term'], str(r['jd_pct'])] + ['Y' if r[k] else '-' for k in ('headline', 'about', 'experience', 'skills')]))
    print('\nABSENT:', ', '.join(f"{r['term']} ({r['jd_pct']}%)" for r in absent))
    if a.json:
        json.dump({'n': len(texts), 'rows': out, 'absent': absent, 'titles': [t for t, _ in rows]}, open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    main()
