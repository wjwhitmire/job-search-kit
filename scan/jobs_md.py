#!/usr/bin/env python3
"""Write JOBS.md: the newest matches as a table you can read on GitHub, plus a plain-English
summary of the last scan (which job boards answered, and why postings were dropped)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(path, default):
    try:
        return json.loads((ROOT / path).read_text())
    except (OSError, ValueError):
        return default


pending = load("queue/pending.json", [])
applied = load("data/applied.json", {}).get("applied", [])
status = load("data/scan_status.json", {})
report = load("data/scan_report.json", {})
done = {(a.get("company", "").lower(), a.get("title", "").lower()) for a in applied}
rows = [j for j in pending if (j["company"].lower(), j["title"].lower()) not in done]
rows.sort(key=lambda j: j.get("found") or "", reverse=True)

out = ["# New jobs", "",
       "Newest first. The scanner updates this page every hour. Ask your AI assistant \"Any new jobs?\" to go through them, "
       "or copy a link into your AI chat and ask it to tailor your resume.", ""]

if status:
    failed = status.get("boards_failed") or [k for k, v in status.get("companies", {}).items() if not v.get("ok")]
    when = (status.get("scanned_at") or "")[:16].replace("T", " ")
    out += [f"**Last scan:** {when} UTC, looking back {status.get('window_hours', 3):g} hours. "
            f"{status.get('boards_ok', len(status.get('companies', {})) - len(failed))} job boards answered"
            + (f"; {len(failed)} didn't ({', '.join(failed[:12])}{'…' if len(failed) > 12 else ''}). Those retry next hour." if failed else "."), ""]
if report.get("counts"):
    parts = [f"{v} {k}" for k, v in sorted(report["counts"].items(), key=lambda x: -x[1])]
    out += ["**What happened to the postings it read:** " + "; ".join(parts) + ".",
            "Details for each dropped posting are in `data/scan_report.json`. If good jobs are being dropped, ask your AI to loosen that setting.", ""]

out += ["| Found | Company | Role | Location | Pay seen | Check | Link |", "| --- | --- | --- | --- | --- | --- | --- |"]
for j in rows[:200]:
    pay = f"${int(j['pay_max_seen']):,}" if j.get("pay_max_seen") else "not posted"
    check = "; ".join(j.get("check") or []) or "ok"
    out.append(f"| {(j.get('found') or '')[:10]} | {j['company']} | {j['title']} | {j.get('location', '')} | {pay} | {check} | [open]({j['url']}) |")
if not rows:
    out.append("| | No matches yet | | | | | |")
(ROOT / "JOBS.md").write_text("\n".join(out) + "\n")
print(f"JOBS.md: {len(rows[:200])} roles")
