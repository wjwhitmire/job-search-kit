"""Shared loader for profile.json."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
PROFILE = json.load(open(ROOT / "profile.json"))
NAME = PROFILE.get("name", "").strip()
RULES = PROFILE.get("resume_rules", {})
