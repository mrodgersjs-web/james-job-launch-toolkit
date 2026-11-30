"""Lane lint: banned phrases, em dashes, dollar figures in outward text, unlabeled 95%, Flash ids, james-os."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

BANNED = ["pushed out", "aligned", "20+ years", "25+ years", "currently at avis", "currently employed by avis"]
EM_DASH = "\u2014"
DISCLAIMER = "Simulated hiring-panel composite; not a real-world hiring probability."
OUTWARD_NAMES = {"CLEAN.txt", "messages.md", "packet.md", "PACK.md", "notes.md"}
DOLLAR = re.compile(r"\$\s?\d[\d,\.]*(?:\s?[-\u2013]\s?\$?\d[\d,\.]*)?\s?[KkMmBb]?")
NINETY_FIVE = re.compile(r"95\s?%")
FLASH = re.compile(r"flash", re.I)
COMP_WORDS = re.compile(r"\b(salary|base|bonus|ote|comp|compensation|pay|income|wage|earned)\b", re.I)
COMP_WINDOW = 40


@lru_cache(maxsize=1)
def _confirmed_dollars() -> frozenset:
    """Dollar tokens that appear in confirmed fact values (employer figures, never James's pay)."""
    try:
        from . import packs_in
        d = json.loads((packs_in() / "facts/james-facts.json").read_text(encoding="utf-8"))
    except Exception:
        return frozenset()
    vals = " ".join(str(f.get("value", "")) for f in d.get("facts", []) if f.get("confirmed"))
    return frozenset(m.group(0).strip() for m in DOLLAR.finditer(vals))


def _dollar_allowed(text: str, m: re.Match) -> bool:
    near = text[max(0, m.start() - COMP_WINDOW): m.end() + COMP_WINDOW]
    if COMP_WORDS.search(near):
        return False
    return m.group(0).strip() in _confirmed_dollars()


def check_text(text: str, outward: bool = True) -> list[dict]:
    issues: list[dict] = []
    low = text.lower()
    # Banned exit phrases and the unlabeled 95% rule apply to OUTWARD text only (2026-11-30 scope ruling):
    # captured job descriptions legitimately say "aligned", simulation profiles and ideal-candidate notes
    # mention the 95% target. Internal files (kind "other") keep only the em-dash and james-os rules.
    if outward:
        for b in BANNED:
            for m in re.finditer(re.escape(b), low):
                issues.append({"rule": "banned", "span": text[m.start():m.end()], "at": m.start()})
    for m in re.finditer(EM_DASH, text):
        issues.append({"rule": "em_dash", "span": EM_DASH, "at": m.start()})
    for m in re.finditer("james-os", low):
        issues.append({"rule": "james_os", "span": "james-os", "at": m.start()})
    if outward:
        for m in DOLLAR.finditer(text):
            if _dollar_allowed(text, m):
                continue
            issues.append({"rule": "dollar", "span": m.group(0), "at": m.start()})
    if outward and NINETY_FIVE.search(text) and DISCLAIMER not in text:
        m = NINETY_FIVE.search(text)
        issues.append({"rule": "unlabeled_95", "span": m.group(0), "at": m.start()})
    return issues


VENDORED = ("skills/lucy-skills", "skills/slopmonster")


def lint_text(text: str, kind: str = "outward") -> list[dict]:
    """kind 'outward' enforces everything; 'doc' tolerates banned phrases and dollar figures (rule documents)."""
    iss = check_text(text, outward=(kind == "outward"))
    if kind == "doc":
        iss = [i for i in iss if i["rule"] not in ("banned", "dollar", "james_os")]
    return iss


def kind_of(path: Path) -> str:
    p = path.as_posix()
    if path.name in OUTWARD_NAMES:
        return "outward"
    if path.name in ("AGENTS.md", "SKILL.md", "ROUTINE.md") or "packs/blueprints/" in p or path.suffix == ".py":
        return "doc"
    return "other"


def check_model(model_id: str | None) -> list[dict]:
    if model_id and FLASH.search(model_id):
        return [{"rule": "flash_model", "span": model_id, "at": 0}]
    return []


def is_fixture(path: Path) -> bool:
    parts = path.as_posix().split("/")
    return any(parts[i] == "tests" and i + 1 < len(parts) and parts[i + 1] == "fixtures" for i in range(len(parts)))


def check_path(path: Path) -> dict:
    """Lint a file or directory. Fixtures under tests/fixtures are skipped as allowed exceptions."""
    path = Path(path)
    files = [path] if path.is_file() else sorted(p for p in path.rglob("*") if p.is_file())
    results, skipped = [], []
    for f in files:
        if is_fixture(f) or any(v in f.resolve().as_posix() for v in VENDORED):
            skipped.append(str(f)); continue
        if f.suffix.lower() not in {".md", ".txt", ".json", ".jsonl", ".py", ".yaml", ".yml", ".env", ""}:
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        k = kind_of(f)
        iss = lint_text(text, "doc" if k == "doc" else "outward") if k != "other" else check_text(text, outward=False)
        for line in text.splitlines():
            if line.startswith("JL_LLM_MODEL="):
                iss += check_model(line.split("=", 1)[1])
        if iss:
            results.append({"path": str(f), "issues": iss})
    return {"status": "FAIL" if results else "PASS", "findings": results, "skipped": skipped}
