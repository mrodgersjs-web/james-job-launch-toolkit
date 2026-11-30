#!/usr/bin/env python3
"""Offline input and layout checks used by the blueprint's verify commands.

Each subcommand prints one line and exits 0 on success, 1 on failure. Nothing here
touches the network, the ledger, or any gate. Used instead of inline `python3 -c`
so the build's permission allowlist can name this script instead of a general
interpreter rule.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINKEDIN_TXT = [
    "packs/facts/linkedin-profile-2026-11-30.txt",
    "packs/facts/linkedin-profile-sections-2026-11-30.txt",
    "packs/facts/linkedin-profile-sections-expanded-2026-11-30.txt",
    "packs/facts/linkedin-experience-expanded-2026-11-30.txt",
    "packs/facts/linkedin-skills-2026-11-30.txt",
    "packs/facts/linkedin-recommendations-2026-11-30.txt",
]
TEMPLATES = {
    "packs/templates/James-Loehr-Resume-v21-MASTER.docx": "d145f4770ead6866afb204bd7e23789c933a8cbb880657889a024db56110e756",
    "packs/templates/James-Loehr-Resume-v21-MASTER.pdf": "99d16809885526cd59c3e7228dc3c2a61a1a5cedc93959cd21fc637f7acb0816",
    "packs/templates/James-Loehr-Resume-v22.docx": "611b5b8e479826542d8c209cc183ae1b7b8f29f73b604d3a038e72fbb7b599ea",
    "packs/templates/James-Loehr-Resume-v22.pdf": "95605ad56f54b2039afdd3cd9227ce567ffdab71a22a468ba5d1bd4c35c35952",
}
LICENSE_SHA = "c0f18cfb62c0745fc89316fd691678f594dcf06b9a018ee2c78a5f202e214ab0"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(name: str, cond: bool, detail: str = "") -> None:
    if not cond:
        print(f"FAIL {name} {detail}")
        sys.exit(1)


def inputs() -> None:
    need = ["packs/facts/james-facts.json", "packs/facts/james-preferences.json", "packs/facts/open-questions.md",
            "packs/facts/README.md", "packs/facts/resume-v22-text.txt", "packs/facts/resume-v21-text.txt",
            "packs/facts/linkedin-vs-v21-diff.md", "packs/rubric/criteria-40.json", "packs/rubric/README.md",
            "packs/templates/build_v22.py", "packs/templates/build_role_resume.py", "README.md", "AGENTS.md",
            "EVIDENCE.md", ".gitignore", ".env.example"]
    missing = [p for p in need if not (ROOT / p).is_file()]
    check("inputs", not missing, f"missing={missing}")
    for p in LINKEDIN_TXT:
        check("linkedin", (ROOT / p).is_file(), p)
    rows = sum(1 for f in sorted((ROOT / "packs/jobs/research").glob("slice-*.jsonl")) for l in f.open() if l.strip())
    check("research", rows >= 40, f"rows={rows}")
    for k in ("JL_LLM_BASE_URL", "JL_LLM_API_KEY", "JL_LLM_MODEL", "JL_GATE_HOST", "MIROFISH_URL", "ASIDE_SKILLS_DIR", "JL_GATE_MODE", "JL_ROOT"):
        check("env.example", k in (ROOT / ".env.example").read_text(), k)
    print("inputs ok")


def hashes() -> None:
    for p, h in TEMPLATES.items():
        check("template", (ROOT / p).is_file() and sha(ROOT / p) == h, p)
    check("facts readme", "611b5b8e479826542d8c209cc183ae1b7b8f29f73b604d3a038e72fbb7b599ea" in (ROOT / "packs/facts/README.md").read_text(), "v22 sha not in README")
    print("hashes ok")


def license() -> None:
    check("license", sha(ROOT / "skills/slopmonster/LICENSE") == LICENSE_SHA, "LICENSE sha mismatch")
    print("license ok")


def four_folders() -> None:
    dirs = {n for n in os.listdir(ROOT) if (ROOT / n).is_dir()} - {".git", ".venv", ".pytest_cache"}  # .pytest_cache is a generated cache (gitignored), never a project folder
    check("folders", dirs == {"bin", "packs", "skills", "workflows"}, f"dirs={sorted(dirs)}")
    check("no license", not [n for n in os.listdir(ROOT) if n.upper().startswith("LICENSE")], "top-level LICENSE present")
    print("four folders ok")


def research(path: str) -> None:
    """Validate role rows: id, url, posted_date (YYYY-MM-DD), verified_at (ISO 8601 datetime, Z accepted), lane."""
    n = 0
    bad = []
    for f in sorted(Path(path).glob("slice-*.jsonl")):
        for i, line in enumerate(f.open(encoding="utf-8"), 1):
            if not line.strip():
                continue
            n += 1
            try:
                r = json.loads(line)
            except Exception as e:
                bad.append((f.name, i, "json", str(e)[:40])); continue
            for k in ("id", "company", "title", "url", "posted_date", "verified_at", "lane", "must_haves", "risks"):
                if k not in r:
                    bad.append((f.name, i, "missing", k))
            try:
                date.fromisoformat(str(r.get("posted_date"))[:10])
            except Exception:
                bad.append((f.name, i, "posted_date", str(r.get("posted_date"))))
            vt = str(r.get("verified_at", ""))
            ok = False
            for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%MZ", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%fZ"):
                try:
                    datetime.strptime(vt, fmt); ok = True; break
                except Exception:
                    pass
            if not ok:
                bad.append((f.name, i, "verified_at", vt))
            if not str(r.get("url", "")).startswith("http"):
                bad.append((f.name, i, "url", str(r.get("url"))[:40]))
    check("research", not bad, f"rows={n} bad={bad[:5]}")
    print(f"research ok rows={n}")


def windmill_scripts() -> None:
    base = ROOT / "workflows/windmill/f/james_launch/scripts"
    for name in ("daily.sh", "weekly.sh", "artifact_gate.sh"):
        p = base / name
        check("script exists", p.is_file() and os.access(p, os.R_OK), name)
        stem = name[:-3]
        for side in (".script.yaml", ".script.lock"):
            check("script sidecar", (base / (stem + side)).is_file(), stem + side)
        body = p.read_text(encoding="utf-8")
        check("script invokes cli", "bin/james-launch" in body or "uv run python -m james_launch" in body, name)
        check("script draft-safe", not re.search(r"\b(send|submit|publish|post)\b", body, re.I), name)
    print("windmill scripts ok")


def facts() -> None:
    d = json.loads((ROOT / "packs/facts/james-facts.json").read_text(encoding="utf-8"))
    f = d["facts"]
    check("facts", len(f) >= 20 and all({"id", "value", "source", "confirmed"} <= set(x) for x in f), f"n={len(f)}")
    check("facts confirmed bool", all(isinstance(x["confirmed"], bool) for x in f), "confirmed must be bool")
    print("facts ok")


def preferences() -> None:
    d = json.loads((ROOT / "packs/facts/james-preferences.json").read_text(encoding="utf-8"))
    check("preferences", {"sales_navigator", "linkedin_tier", "accepted_lanes"} <= set(d) | {"relocation", "remote_ok", "target_titles"}, str(sorted(d.keys()))[:80])
    print("preferences ok")


def rubric() -> None:
    d = json.loads((ROOT / "packs/rubric/criteria-40.json").read_text(encoding="utf-8"))
    c = d["criteria"]
    check("rubric", len(c) == 40 and len({x["id"] for x in c}) == 40, f"n={len(c)}")
    check("rubric groups", {x["id"][0] for x in c} == set("ABCDEFGH"), "groups")
    print("rubric ok")


LUCY = [
    "NOTICE.md",
    "SKILL.md",
    "playbooks/interview-practice.md",
    "playbooks/optimize-linkedin.md",
    "scripts/linkedin_profile_audit.js",
    "scripts/outreach_lint.mjs",
    "scripts/packet_lint.mjs",
    "scripts/profile_keyword_gap.py",
    "scripts/selftest.mjs",
    "scripts/tailor_resume.py",
    "scripts/warm_network_scan.js",
    "sub-skills/career-growth.md",
    "sub-skills/interview.md",
    "sub-skills/job-lane/apply-run.md",
    "sub-skills/job-lane/apply-standard.md",
    "sub-skills/job-lane/daily-rhythm.md",
    "sub-skills/job-lane/interview-traject.md",
    "sub-skills/job-lane/outreach.md",
    "sub-skills/job-lane/warm-network.md",
    "sub-skills/job-search.md",
    "sub-skills/linkedin-activity.md",
    "sub-skills/linkedin-profile/_principles-mistakes-contradictions.md",
    "sub-skills/linkedin-profile/about.md",
    "sub-skills/linkedin-profile/banner.md",
    "sub-skills/linkedin-profile/contact-privacy.md",
    "sub-skills/linkedin-profile/creator-other.md",
    "sub-skills/linkedin-profile/custom-url.md",
    "sub-skills/linkedin-profile/discoverability.md",
    "sub-skills/linkedin-profile/education.md",
    "sub-skills/linkedin-profile/experience.md",
    "sub-skills/linkedin-profile/featured.md",
    "sub-skills/linkedin-profile/headline.md",
    "sub-skills/linkedin-profile/licenses-certs.md",
    "sub-skills/linkedin-profile/location-preferences.md",
    "sub-skills/linkedin-profile/open-to-work.md",
    "sub-skills/linkedin-profile/photo.md",
    "sub-skills/linkedin-profile/recommendations.md",
    "sub-skills/linkedin-profile/recruiter-settings.md",
    "sub-skills/linkedin-profile/skills.md",
    "sub-skills/linkedin-profile/verification.md",
    "sub-skills/positioning.md",
    "sub-skills/resume.md",
    "sub-skills/salary-negotiation.md",
]
assert len(LUCY) == 43
SLOP = ["LICENSE", "NOTICE.md", "README.md", "SKILL.md", "references/principles.md", "references/signs-of-ai-writing.md",
        "references/sources.md", "tools/cleanse.sh", "tools/deslop.py"]


def allowlist(folder: str, names: list[str], root: Path | None = None) -> None:
    """Exact set comparison: discovered files must equal the expected list."""
    base = (root or ROOT) / folder
    found = {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()} if base.is_dir() else set()
    expected = set(names)
    missing = sorted(expected - found)
    unexpected = sorted(found - expected)
    for m in missing:
        print(f"missing {folder}/{m}")
    for u in unexpected:
        print(f"unexpected {folder}/{u}")
    check("allowlist", not missing and not unexpected, f"{folder} missing={len(missing)} unexpected={len(unexpected)}")
    print(f"allowlist ok {folder} files={len(found)}")


def pyproject() -> None:
    import tomllib
    check("pyproject exists", (ROOT / "pyproject.toml").is_file(), "pyproject.toml missing")
    d = tomllib.load(open(ROOT / "pyproject.toml", "rb"))
    p = d["tool"]["pytest"]["ini_options"]
    check("pyproject testpaths", p["testpaths"] == ["workflows/langgraph/tests"], str(p.get("testpaths")))
    check("pyproject norecursedirs", {"packs", "skills", "bin"} <= set(p["norecursedirs"]), str(p.get("norecursedirs")))
    check("pyproject find", d["tool"]["setuptools"]["packages"]["find"]["where"] == ["workflows/langgraph"], "packages.find.where")
    print("pyproject ok")


def evidence(ev: str, tasks: str) -> None:
    e = Path(ev).read_text().splitlines()
    t = json.loads(Path(tasks).read_text())
    check("evidence", isinstance(t, list), "tasks.json must be a bare array")
    rows = {}
    for x in t:
        n = sum(1 for l in e if l.startswith("| " + x["id"] + " |"))
        rows[x["id"]] = n
    missing = [k for k, v in rows.items() if v != 1]
    check("evidence", not missing, f"ids without exactly one row={missing[:6]}")
    print(f"evidence ok rows={len(rows)}")


def envelope(path: str, expected_exit: str, expected_error: str | None = None) -> None:
    """expected_exit is the process status the caller captured (for example 0 or 2); the envelope must match it."""
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    check("envelope exit", str(d.get("exit")) == str(expected_exit).strip(), f"exit={d.get('exit')} expected={expected_exit}")
    if expected_error:
        check("envelope error", expected_error in json.dumps(d), expected_error)
    print(f"envelope ok exit={d.get('exit')}")


def env_keys() -> None:
    keys = {l.split("=")[0] for l in (ROOT / ".env.example").read_text().splitlines() if "=" in l and not l.startswith("#")}
    check("env", {"JL_LLM_BASE_URL", "JL_LLM_API_KEY", "JL_LLM_MODEL", "JL_GATE_HOST", "MIROFISH_URL", "ASIDE_SKILLS_DIR", "JL_GATE_MODE", "JL_ROOT"} <= keys, str(sorted(keys)))
    print("env keys ok")


def people(path: str) -> None:
    rows = [json.loads(l) for f in sorted(Path(path).glob("people-*.jsonl")) for l in f.open(encoding="utf-8") if l.strip()]
    check("people", bool(rows), "no people rows")
    check("people unverified", all(x.get("linkedin_verified") is False for x in rows), "linkedin_verified must be false in this build")
    check("people fields", all({"company", "name", "title", "source_url", "relationship"} <= set(x) for x in rows), "fields")
    print(f"people ok rows={len(rows)}")


def run_id(path: str) -> None:
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    rid = (d.get("data") or {}).get("run_id")
    check("run_id", bool(rid), "envelope has no data.run_id")
    sys.stdout.write(str(rid) + "\n")


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: verify_inputs.py inputs|hashes|license|four_folders|research <dir>|windmill_scripts|facts|preferences|rubric|lucy_allowlist|slop_allowlist|pyproject|evidence|envelope|env_keys|people|run_id"); return 3
    cmd = sys.argv[1]
    {"inputs": inputs, "hashes": hashes, "license": license, "four_folders": four_folders,
     "research": lambda: research(sys.argv[2]), "windmill_scripts": windmill_scripts, "facts": facts, "preferences": preferences,
     "rubric": rubric, "lucy_allowlist": lambda: allowlist("skills/lucy-skills", LUCY), "slop_allowlist": lambda: allowlist("skills/slopmonster", SLOP),
     "evidence": lambda: evidence(sys.argv[2], sys.argv[3]), "envelope": lambda: envelope(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None),
     "env_keys": env_keys, "people": lambda: people(sys.argv[2]), "run_id": lambda: run_id(sys.argv[2]), "pyproject": pyproject}[cmd]()
    return 0


if __name__ == "__main__":
    sys.exit(main())
