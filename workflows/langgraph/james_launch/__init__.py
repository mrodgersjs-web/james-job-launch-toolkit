"""james-launch: James Loehr job launch package. Drafts only; no send or submit capability."""
from __future__ import annotations

import os
from pathlib import Path

__version__ = "0.1.0"

REPO = Path(__file__).resolve().parents[3]


def load_dotenv() -> None:
    """Read REPO/.env without overriding the process environment."""
    p = REPO / ".env"
    if not p.is_file():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        if k and k not in os.environ and v.strip():
            os.environ[k] = v.strip()


def out_root() -> Path:
    """Root for mutable outputs: JL_ROOT if set, else the repo."""
    r = os.environ.get("JL_ROOT")
    return Path(r).resolve() if r else REPO


def packs_out() -> Path:
    return out_root() / "packs"


def packs_in() -> Path:
    """Provisioned inputs are always read from the repo."""
    return REPO / "packs"
