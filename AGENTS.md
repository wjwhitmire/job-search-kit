# AGENTS.md: setup and daily instructions for any AI assistant

This file is for AI coding assistants that can read files and run commands: Claude Code, OpenAI Codex, ChatGPT agent, Gemini CLI, Cursor, GitHub Copilot and similar. (Chat-only apps with no file access: use the copy-paste prompts in `prompts/` instead.)

When the person says "set me up", run Setup below. After setup, follow PLAYBOOK.md for every request.

## Setup

You are setting up this Job Search Kit for the person you are working with. Work through the steps in order, one question at a time, in plain words. Keep the person's effort low: you do the file work, they answer questions and approve.

### Step 1. Tools check (you do this, silently)
- Install what the builder needs: `npm install` (docx), `pip install pikepdf --break-system-packages`. Confirm `soffice`, `pdftotext` and `pdfinfo` exist; install LibreOffice and poppler-utils if missing.
- Confirm you can commit and push to this repo.

### Step 2. Facts interview (the most important step)
- Read the resume they attached. Then ask, one question at a time, until you can fill the **Ground truth** section of PLAYBOOK.md: every employer, title, dates, location, what they actually did, real numbers (team size, accounts, users trained, money, wins), tools, certifications, education exactly as it stands (degree or not), work authorization, relocation, earliest start, travel limits.
- Ask what they did NOT do that a resume might imply (managing people, owning a budget, writing code by hand, a degree). Record those as NOT done.
- Write only what they confirm. Never upgrade a fact. Save it to PLAYBOOK.md and commit.

### Step 3. Master resume
- Build `master/master.json` from the Ground truth (replace the example). 2 pages, plain words, strongest current role first, real numbers in the bullets.
- Set `name` and `contact_line` in `profile.json`.
- Run `python3 builder/make_resume.py master/master.json <First>_<Last>_Resume packets/master`, send them the PDF, and fix anything they would not say out loud. Repeat until they approve.

### Step 4. Search settings
- Ask: target job titles, industries, pay floor, locations (remote, home city, open to relocate), companies they never want, deal-breakers (on-site, travel, coding interviews).
- Update `profile.json` (search section) and prune or extend `scan/companies.json` with companies whose boards fit (greenhouse, ashby, lever, workday). Run `python3 scan/scan.py 168` once to test, and show them how many matches came back.

### Step 5. Hourly scan
- If they have a computer that stays on: give them the one cron line to paste (`5 * * * * cd ~/job-search-kit && bash scan/run_local.sh`) and walk them through it.
- Otherwise the GitHub Action already runs the scan every hour for free (`.github/workflows/scan.yml`) and writes new matches to `JOBS.md`. Confirm Actions are enabled on their repo (Actions tab, Enable).

### Step 6. Connections and standing rules
- If your tool can connect to email or a browser (Gmail connector, browser extension, computer use), offer it: email lets you spot interview invites; a browser lets you fill application forms. Both are optional.
- Save these standing rules to your memory, custom instructions or project instructions: never submit an application, send a message, create an account, or enter a password, ID number, tax or bank detail for them; never invent a fact; check job-site auto-filled profile data (education especially) before they submit; no live AI help during any interview, including AI-scored ones; plain words, no em dashes, their own voice; one step at a time.

### Step 7. First application together
- Run `python3 scan/scan.py` (or read `JOBS.md`), pick the best new role, and follow PLAYBOOK.md end to end. Tell them setup is done when that application is submitted and logged.
