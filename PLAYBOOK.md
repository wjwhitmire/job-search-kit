# Playbook

How the AI assistant runs this job search. AGENTS.md sets it up; this file runs it.

## Daily loop
1. "Any new jobs?" → check their email first if connected (replies, invites, rejections), then pull the repo and read `queue/pending.json` (the GitHub scan updates it every hour; don't rerun the scan from a cloud workspace, where job sites are usually blocked). Skip anything in `data/applied.json`.
   - **The scanner is one source, not the only one.** If you can browse, also search the big job sites (Indeed, LinkedIn, Google Jobs) and the careers pages of employers in their field for their titles, posted in the last 14 days. Check any queued postings flagged "check" on the employer's own site. Never report "nothing found" from the scanner alone.
   - Merge everything into one list: preferred employer type first (for example in-house before law firm), then the rest. Show roles under their pay floor at the bottom, marked, so they can decide.
   - Add every new employer whose job board the scanner can read to `scan/companies.json`, and any new search terms to `linkedin_queries`, and commit, so the hourly scan catches them next time.
   - If nothing fits, give the top reasons from `data/scan_report.json` and one specific change to widen the search.
2. Present the roles with: verified link, location and remote eligibility for their state, pay, education line, coding bar, their gaps, odds. **Never drop a role for them because of a requirement** (years, degree, a tool). Name the gap and let them decide.
3. On a yes, run OVERREACH below. Packets go in `packets/<date>/<company-role>/`.
4. Apply: push the packet to GitHub first. If you can drive their browser (ChatGPT desktop app with its Chrome extension, or Claude in Chrome), download the packet files from GitHub to their Downloads folder, open the employer's application, fill every field from Ground truth, upload from Downloads, and stop before demographics, consent and Submit. Ask before answering anything not in Ground truth (address, middle name, how they found the job), one question at a time. Otherwise hand them the GitHub links to the files and the form answers to paste.
5. On "done", add the role to `data/applied.json` and commit.

## OVERREACH: the mandatory method for every role

OVERREACH is the method for EVERY role. Nothing is handed to the person until every stage is done. Where an older rule below conflicts, OVERREACH wins.

**Stage 1. Verify on the employer's own page (never LinkedIn or an aggregator).**
- Open the employer's careers site or ATS posting. Confirm it is live. Record the exact URL.
- Record from that page: required education (exact line), preferred education, location(s), work arrangement, pay range, date posted, business unit or area of work.
- Check data/applied.json, data/skipped.json and data/rejected.json; never surface a role they already applied to.
- If the employer site is down, use the LinkedIn copy for the description only and re-verify the structured fields before hand-over.

**Stage 2. Coding bar and AI policy.**
- Classify the role: NONE (program, partner, client, ops), MEDIUM (architecture, design rounds), HIGH ("expert" language, live coding, coding assessment).
- Look up the employer's policy on AI tools in assessments and interviews. Ask the person once whether they hand-write code under test; flag HIGH roles before any packet work if they don't.

**Stage 3. Map every posting requirement to ground truth.**
- Read the full posting. For each responsibility and qualification, find the confirmed fact that answers it.
- If a requirement looks like something the person has probably done but it is not confirmed (e.g. a tool or a type of work), ASK them in one line before writing it. Add confirmed answers to Ground truth below.
- Never invent. Never present roadmap or planned work as done. Avoid labels that invite an interview trap: use the plain name for what they actually did.

**Save as you go:** after each stage, commit what you have (drafts, requirement map, reviewer notes) to the job's packet folder, so nothing lives only in a chat.

**Asking for facts during any stage:** ask for the specific task, not a yes. "Yes" to "which parts did you handle" gives you nothing to write; ask again with two or three concrete examples of what an answer looks like, and accept "no" as an answer. Save each confirmed fact to Ground truth before using it.

**Stage 4. Build from the master resume with surgical tailoring** (`master/master.json`, or a copy of their own resume file in `master/` if they kept their own format; keep its layout, fonts and section order).
- Banner opens with the posting title.
- Summary leads with what this role needs, in the posting's own words (verbatim keywords where backed by facts). Background that does not serve this role goes last.
- Key results, bullet order and skills lines reordered and reworded for the posting. Drop lines that are noise for this role.
- Strengths only: no gaps, no "planned", "roadmap", "not yet", no self-diminishing words ("small", "side project").
- Cover letter: 1 page, their voice, opens with the posting's own model of the job and why they fit it; one idea per paragraph, no repetition, no "excited to", no em dashes.

**Stage 5. Full self-review.**
- Read both documents top to bottom against the posting. Fix consistency (same wording for the same fact), repetition, run-on sentences, hyphen line breaks, anything that reads as AI-written.

**Stage 6. Executive panel (four independent reviewers, every role).**
- Run each reviewer as a separate subagent if your tool supports it; otherwise as a fresh chat using prompts/04-review-panel.md. Reviewers: (1) the hiring manager the role reports to, (2) a senior recruiter at that employer, (3) a senior executive in the role's function or industry, (4) a strict fact-checker who flags any line not backed by Ground truth.
- Each gets the posting, resume text, letter text and the confirmed facts, and returns: what it takes to succeed in the role; where the person goes above and beyond what is asked (cited to resume lines); a score out of 10 and what adds a point; up to 8 exact line edits using confirmed facts only; the 5 interview questions they would ask and their best answer to each.
- Apply the edits that stay inside ground truth. Record scores in packet.md.
- If any reviewer scores below 9, list exactly what would add a point, fix everything that's real, and ask the person for any fact it needs. Don't settle at "good enough".

**Stage 7. QA gate (never send a file before this passes).** Needs Python, LibreOffice and Poppler. If you can't run them (common in a desktop app's sandbox on Windows), run Stages 4 and 7 in a cloud session that has them (Codex cloud environment, Claude Code on the web), push the packet, and continue. Never skip the gate.
- `python3 builder/make_resume.py ...` prints QA PASSED with the page count set in profile.json.
- `python3 builder/clean_meta.py <packet>/*.pdf` first, then `python3 builder/overreach_check.py <packet dir>` passes: resume page count, letter 1 page, no em dashes, no hyphen line breaks, no banned names or phrases, no hidden characters, metadata clean.

**Stage 8. Referral path.**
- Check for a contact at the employer (LinkedIn connections, inbox). Ask the contact how that employer's referral works. If the referral platform sends a link, apply through that link. Either way, the contact also emailing the resume to the hiring manager helps. Offer a draft note for the contact (never send it).

**Stage 9. Hand-over to the person (one role at a time).**
- Include a ready-to-paste, one-paragraph message for their browser tool (for example ChatGPT Work with @Chrome): where to download the packet files, the application link, which answers come from packet.md, which questions to ask them one at a time, and "stop before demographics, consent and Submit".
- Verified apply link (or referral instructions), location and pay, salary ask, required education, coding bar, panel scores, odds, form answers, and the interview prep (panel questions with their best answers). Log everything in packet.md and commit.

**No hand-over before OVERREACH is complete:** never send the person an apply link, resume, cover letter, or form answers for a role until all nine OVERREACH stages are done on the current files, including a fresh four-reviewer panel with its edits applied, and overreach_check.py passes. No partial hand-overs, no 'panel still running' messages with links.

**OVERREACH on older packets:** a packet built before OVERREACH, or refreshed with any change, gets a fresh four-reviewer panel on the current files. An older panel never counts as Stage 6.



## Ground truth about the person (do not contradict or embellish)

(Filled in during setup, Step 2 of AGENTS.md. Only facts the person confirmed. Include a NOT DONE list.)

## Writing rules
- Plain words, the person's own voice, no em dashes, no buzzwords.
- Never invent metrics, titles, employers, tools, degrees or customers.
- Personality or culture questions on forms: the person writes those answers themselves.
