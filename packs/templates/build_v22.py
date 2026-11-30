#!/usr/bin/env python3
"""Build James Loehr's resume v22 from the v21 master.

Why v22: Mike Rodgers asked (2026-11-30) to fold the differences between James's
LinkedIn profile (captured 2026-11-30, see packs/facts/linkedin-*.txt) into the
resume. Every added line is tagged with its LinkedIn source in
packs/facts/linkedin-vs-v21-diff.md. Nothing is invented: a line is either on the
v21 resume or on James's own LinkedIn profile.

Rules honored here (doctrine/james-lane.md): never edit the master in place; no
"20+/25+ years" claims; no "pushed out"/"aligned"; no criticism of Avis; no claim
of current Avis employment; no compensation figures, street address or birthday;
no em dashes. Document metadata is set to James (the v21 file carried another
author in its properties).
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

from docx import Document

HERE = Path(__file__).resolve().parent
SRC = HERE / "James-Loehr-Resume-v21-MASTER.docx"
DST = HERE / "James-Loehr-Resume-v22.docx"


def set_text(par, text: str) -> None:
    """Replace a paragraph's text while keeping its first run's formatting."""
    runs = par.runs
    if not runs:
        par.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r._element.getparent().remove(r._element)


def find(d: Document, startswith: str):
    for p in d.paragraphs:
        if p.text.startswith(startswith):
            return p
    raise KeyError(startswith)


def insert_copy_after(anchor_par, template_par, text: str, bold_prefix: str | None = None):
    """Insert a copy of `template_par` (style and run formatting) right after `anchor_par`."""
    new_el = copy.deepcopy(template_par._element)
    anchor_par._element.addnext(new_el)
    from docx.text.paragraph import Paragraph

    new_par = Paragraph(new_el, anchor_par._parent)
    set_labelled(new_par, text, bold_prefix)
    return new_par


def set_labelled(new_par, text: str, bold_prefix: str | None) -> None:
    if bold_prefix:
        runs = new_par.runs
        if len(runs) >= 2:
            runs[0].text = bold_prefix
            runs[1].text = text
            for r in runs[2:]:
                r._element.getparent().remove(r._element)
        else:
            set_text(new_par, bold_prefix + text)
    else:
        set_text(new_par, text)


def insert_after(par, text: str, bold_prefix: str | None = None):
    """Insert a copy of `par` (same style and run formatting) after it."""
    new_el = copy.deepcopy(par._element)
    par._element.addnext(new_el)
    from docx.text.paragraph import Paragraph

    new_par = Paragraph(new_el, par._parent)
    set_labelled(new_par, text, bold_prefix)
    return new_par


def remove(par) -> None:
    par._element.getparent().remove(par._element)


def main() -> int:
    d = Document(str(SRC))
    s = d.sections[0]
    assert round(s.page_width.inches, 2) == 8.5, "template geometry changed"

    # Headline and tagline (LinkedIn headline, captured 2026-11-30)
    set_text(find(d, "MANAGING DIRECTOR |"),
             "MANAGING DIRECTOR | MULTI-UNIT & AIRPORT OPERATIONS | P&L, FLEET & REVENUE MANAGEMENT")
    set_text(find(d, "P&L Leadership ·"),
             "Travel, Mobility & Hospitality · Growing EBITDA, Market Share & Teams · AI Implementation · "
             "Union & Non-Union Labor Relations · Talent Development")

    # Executive summary
    set_text(find(d, "Managing Director – Multi-Site"),
             "Managing Director | Multi-Unit & Airport Operations | P&L, Fleet & Revenue Management | "
             "Founder, Loehr Impact Ventures")
    set_text(find(d, "Managing Director with 18+ years"),
             "Operating leader who builds teams that grow leaders and operating systems that turn strategy into "
             "results. 18+ years at Avis Budget Group, promoted from Operations Manager to Managing Director across "
             "Colorado, Texas, Florida and the Midwest; most recently led Denver's 37 operations and up to $95M in "
             "annual revenue. Founder of Loehr Impact Ventures (Oct 2026), a leadership accelerator and professional "
             "community for emerging and advancing leaders.")
    set_text(find(d, "Market growth:"),
             "Market growth: Grew Avis Budget Group's Denver market to #2 company-wide in a worldwide ranking for "
             "volume and revenue, and held it; grew Avis Budget Group to #1 market share at Denver International "
             "Airport (about 40% in peak summer months).")
    p_talent = find(d, "Talent pipeline:")
    set_text(p_talent,
             "Talent pipeline: Promoted 18 managers in three years – 2 to director, 3 to senior manager, 13 to "
             "airport leadership; Denver became a go-to source of next-level leadership talent.")
    insert_after(p_talent,
                 ": Built an AI-assisted fleet forecasting agent (Daphne) that reduced daily manual forecast "
                 "preparation, and an interactive AI vehicle look-book that helped frontline associates explain "
                 "upgrade options; co-created Express Assign with IT, vendors and frontline teams, raising NPS and "
                 "ancillary sales, later adopted company-wide.",
                 bold_prefix="Process and AI")

    # Skills (LinkedIn endorsed skills folded in, captured 2026-11-30)
    set_text(find(d, "Operations & Finance:"),
             "Operations & Finance: Multi-Site P&L Management · Budgeting & Monthly P&L Reviews · Cost Control · "
             "Strategic Planning · Change Management · Airport Operations · Crisis Management")
    set_text(find(d, "Fleet & Revenue:"),
             "Fleet & Revenue: Fleet Management & Utilization · Fleet Forecasting · Pricing & Demand Modeling · "
             "Revenue Management & Analysis · Length-of-Rental Discipline")
    set_text(find(d, "People & Labor:"),
             "People & Labor: Union & Non-Union Labor Relations · Grievances & CBA Negotiation · Labor Standards · "
             "Talent Development & Coaching · Team Building")
    set_text(find(d, "Systems & Tools:"),
             "Systems & Tools: Microsoft Suite (Excel) · UKG · Blue Yonder · Medallia (NPS) · AI-assisted "
             "forecasting and customer tools")
    set_text(find(d, "Tooling:"),
             "Tooling: Co-created a fleet management forecasting tool, improving utilization planning accuracy by "
             "up to 5–10%.")

    # Experience: new current role (LinkedIn Experience, captured 2026-11-30)
    first_title = find(d, "Managing Director \t Sep 2023")
    hdr_template = find(d, "Managing Director \t Sep 2023")
    founder = insert_copy_after(find(d, "EXPERIENCE"), hdr_template, "Founder \t Oct 2026 – Present")
    company_template = d.paragraphs[d.paragraphs.index(hdr_template) + 1]
    founder_company = insert_copy_after(founder, company_template, "Loehr Impact Ventures · Denver, Colorado")
    bullet_template = find(d, "Scope: 37 operations")  # a labelled ul_li bullet
    insert_copy_after(founder_company, bullet_template,
                      ": Building a leadership accelerator and professional community for emerging and advancing "
                      "leaders in Denver: member research survey, guest-speaker conversations, and the Colorado 2027 "
                      "Employer Readiness Kit for employers and HR leaders.",
                      bold_prefix="Scope")

    # Denver MD (LinkedIn Experience bullets, captured 2026-11-30)
    set_text(find(d, "Revamped Express Assign"),
             "Revamped Express Assign with IT, vendors and frontline teams: faster customer processing, more vehicle "
             "choice, higher NPS and increased ancillary sales; implemented at other airports company-wide.")
    p_labor = find(d, "Set labor standards")
    insert_after(p_labor,
                 ": Beat fleet-utilization plans monthly and yearly through strategic fleet planning, pricing and "
                 "length-of-rental discipline.",
                 bold_prefix="Fleet")

    # Austin-San Antonio
    set_text(find(d, "Stepped in after a two-month"),
             "Stepped into a two-month leadership vacancy ahead of a heavy fall event season, including Formula One "
             "race week; returned to help run Formula One operations after the Denver promotion.")
    set_text(find(d, "Held the market as a dual-city"),
             "Led both markets until a successor was in place; first Managing Director promotions came in 18 months "
             "(Austin-San Antonio, then Denver).")

    # Fort Myers
    set_text(find(d, "Won better pay at Sarasota"),
             "Won better pay and more manager coverage at Sarasota airport with a growth-based business case; "
             "brought Express Assign to Fort Myers to move counter lines faster.")
    set_text(find(d, "Led the market through Hurricane Ian"),
             "Led the market through Hurricane Ian (2022): support for employees whose homes were unlivable, open "
             "for business the next day, damaged fleet processed and facility restored.")

    # District Manager DEN
    set_text(find(d, "Rebuilt an understaffed manager bench"),
             "Took over after roughly six months without a district manager, arriving into summer peak; rebuilt an "
             "understaffed manager bench across a 500+-employee district through promotions, external hires and "
             "retention until its leaders were sought after for promotion into other markets.")

    # Chicago DM
    set_text(find(d, "Ran three sites"),
             "Ran three sites (Midway Airport, the downtown North Clark Street store, South Bend regional airport), "
             "all corporate employees in a fully unionized district, with labor relations central to the "
             "assignment; mentored and developed the leaders across the three sites.")

    # Midway
    set_text(find(d, "Led 7 managers"),
             "Directed all operations and strategy: revenue management, daily strategic planning, fleet logistics, "
             "employee development and voice-of-the-customer performance; led 7 managers responsible for 150 "
             "employees.")

    # Education (LinkedIn Education, captured 2026-11-30: 2001-2005)
    edu = [p for p in d.paragraphs if p.text.startswith("B.B.A.")]
    if edu:
        insert_after(edu[0], "Graduated 2005")

    # Metadata: the file goes out under James's name
    cp = d.core_properties
    cp.author = "James Loehr"
    cp.last_modified_by = "James Loehr"
    cp.title = "James Loehr Resume"
    cp.subject = "Managing Director | Multi-Unit & Airport Operations"
    cp.comments = ""
    cp.keywords = "Managing Director; Multi-Unit Operations; Airport Operations; Fleet; Revenue Management; P&L"
    cp.category = "Resume"

    d.save(str(DST))
    print("wrote", DST)
    return 0


if __name__ == "__main__":
    sys.exit(main())
