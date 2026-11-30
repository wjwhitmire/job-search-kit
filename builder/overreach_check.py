#!/usr/bin/env python3
"""Final quality gate for a packet. Never hand files over unless this passes.

Usage: python3 builder/overreach_check.py packets/<date>/<role>
Checks: one resume (page count from profile.json) and one 1-page cover letter, no em dashes,
no hyphen line breaks, no banned wording, no hidden characters, clean metadata, and a complete packet.md.
"""
import re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from profile import NAME, RULES

BANNED = [(r"—", "em dash"),
          (r"\broadmap\b|\bnot yet\b|\bplanned\b|\bplan to\b", "roadmap or gap language"),
          (r"\bside project\b", "self-diminishing wording")] + [tuple(x) for x in RULES.get("banned_phrases", [])]
HIDDEN = {0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF}


def text(pdf, layout=True):
    cmd = ["pdftotext"] + (["-layout"] if layout else [])
    return subprocess.run(cmd + [str(pdf), "-"], capture_output=True, text=True).stdout


def pages(pdf):
    m = re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout)
    return int(m.group(1)) if m else 0


def main():
    d = Path(sys.argv[1])
    pdfs = list(d.glob("*.pdf"))
    letters = [p for p in pdfs if "cover" in p.name.lower()]
    resumes = [p for p in pdfs if "cover" not in p.name.lower()]
    probs = []
    if len(resumes) != 1:
        probs.append(f"expected 1 resume PDF, found {len(resumes)}")
    if len(letters) != 1:
        probs.append(f"expected 1 cover letter PDF, found {len(letters)}")
    for r in resumes:
        if pages(r) != RULES.get("pages", 2):
            probs.append(f"resume is {pages(r)} pages, must be {RULES.get('pages', 2)}")
    for l in letters:
        if pages(l) != 1:
            probs.append(f"cover letter is {pages(l)} pages, must be 1")
    for f in resumes + letters:
        flat = text(f, layout=False)
        for pat, why in BANNED:
            if re.search(pat, flat, re.I):
                probs.append(f"{f.name}: {why}")
        for i, line in enumerate(text(f).splitlines(), 1):
            if re.search(r"[A-Za-z]-\s*$", line):
                probs.append(f"{f.name}: hyphen line break at line {i}")
        if any(ord(c) in HIDDEN or 0xE000 <= ord(c) <= 0xF8FF for c in flat):
            probs.append(f"{f.name}: hidden or private-use characters")
        m = subprocess.run(["pdfinfo", str(f)], capture_output=True, text=True).stdout
        if NAME not in m:
            probs.append(f"{f.name}: Author metadata must be {NAME} (run clean_meta.py)")
        if re.search(r"^(Creator|Producer):", m, re.M):
            probs.append(f"{f.name}: tool stamp in metadata (run clean_meta.py)")
    pm = d / "packet.md"
    if not pm.exists():
        probs.append("packet.md missing")
    else:
        t = pm.read_text().lower()
        for k in ["apply", "education", "coding bar", "pay", "panel", "requirement map", "self-review", "referral path"]:
            if k not in t:
                probs.append(f"packet.md missing '{k}'")
    if probs:
        print("CHECK FAILED:\n- " + "\n- ".join(probs))
        sys.exit(1)
    print("CHECK PASSED")


if __name__ == "__main__":
    main()
