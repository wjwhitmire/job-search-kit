#!/usr/bin/env python3
"""Write JOBS.md: the newest matches as a table you can read on GitHub, no tools needed."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
pending = json.load(open(ROOT / "queue/pending.json"))
applied = json.load(open(ROOT / "data/applied.json")).get("applied", [])
done = {(a.get("company", "").lower(), a.get("title", "").lower()) for a in applied}
rows = [j for j in pending if (j["company"].lower(), j["title"].lower()) not in done]
rows.sort(key=lambda j: j.get("found") or "", reverse=True)
out = ["# New jobs", "", "Newest first. Updated every hour by the scanner. Copy a link into your AI chat and ask it to tailor your resume (prompts/03).", "",
       "| Found | Company | Role | Location | Pay seen | Link |", "| --- | --- | --- | --- | --- | --- |"]
for j in rows[:200]:
    pay = f"${int(j['pay_max_seen']):,}" if j.get("pay_max_seen") else "not posted"
    out.append(f"| {(j.get('found') or '')[:10]} | {j['company']} | {j['title']} | {j.get('location','')} | {pay} | [open]({j['url']}) |")
(ROOT / "JOBS.md").write_text("\n".join(out) + "\n")
print(f"JOBS.md: {len(rows[:200])} roles")
