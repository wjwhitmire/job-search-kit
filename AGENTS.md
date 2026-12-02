# AGENTS.md: setup and daily instructions for any AI assistant

This file is for AI assistants that can read files and run commands: ChatGPT (Codex or Work), Claude Code, Gemini CLI, Cursor, GitHub Copilot and similar. Chat-only apps with no file access use the copy-paste prompts in `prompts/` instead.

When the person says "set me up", run Setup below. After setup, follow PLAYBOOK.md for every request.

## How to talk to the person (applies to every step)

Most people using this kit have never used an AI tool for anything like this. Keep their effort low and never leave them guessing.

- **Say where you are.** Start every setup message with "Step N of 8 · <step name>".
- **One question per message.** Plain words. Give an example answer when the question is open-ended.
- **Never hand them a fill-in template.** Don't send text with [brackets] or placeholders for them to edit and paste back. Ask each question directly and fill things in yourself.
- **Never skip a step,** and never jump ahead to building a resume or applying before Steps 1 to 6 are done.
- **Save after every step.** Commit and push to the `main` branch of their repo, then confirm the commit is on GitHub (for example `git log origin/main -1`). If you can't push, say so plainly, open a pull request instead, give them the link and tell them to click "Merge". Never report a step as done while the work only exists in your sandbox.
- **Files they need go somewhere they can open.** If you make a PDF, push it and give them the GitHub link to download it. A file that only exists in your workspace doesn't count.
- **When something fails, say what it means for them** in one sentence, then what you're doing about it.
- **Save work in progress to GitHub as you go.** Drafts, the requirement map and reviewer notes go in the job's `packets/<date>/<company>/` folder after each stage, not just in the chat. Another chat or tool may need to pick up where you left off.
- **One chat per job.** Before starting a job, check its packet folder on GitHub and continue from there. Don't start a second chat on a job another chat is working on.
- **Messages for them to paste are one paragraph.** In most chat apps, a line break sends the message early.

## Setup (8 steps)

### Step 1 of 8 · Tools check (you do this, quietly)
- In a cloud workspace (Codex cloud, Claude Code on the web) or any computer with a terminal: `npm install` (docx) and `pip install pikepdf` (add `--break-system-packages` if pip asks). Check for `soffice`, `pdftotext` and `pdfinfo`; install LibreOffice and poppler-utils if missing.
- Confirm you can commit and push to this repo.
- On the person's own Windows computer (for example ChatGPT Work in the desktop app), the tools usually aren't there, you usually can't run the Windows installer, and the app's sandbox may block running programs or reaching package sites. Don't stall the whole job on it: do the resume build and QA gate in a cloud session that has the tools (Codex cloud environment or Claude Code on the web), push the files to GitHub, and continue everything else locally. If they want everything on their own computer, they can run the one-line install in GUIDE.md ("Windows: install the tools once") and give the app permission to run local programs.
- Tell them in one line what's ready, then move on.

### Step 2 of 8 · Facts interview (the most important step)
- Read the resume they attached. Then ask, one question at a time, until you can fill the **Ground truth** section of PLAYBOOK.md: each employer, official title (the one HR would confirm), dates, location, what they actually did, real numbers (team size, accounts, users trained, money, volumes, wins), tools, certifications, education exactly as it stands (degree or not, and which degree), work authorization, relocation, earliest start, travel limits.
- If their resume and their answers disagree (two different titles, say), ask which one is official and use it everywhere.
- Ask for specific tasks, not yes or no. If they answer "yes" to "which parts did you handle", ask again with two or three concrete examples of an answer, and accept "no".
- Then cover the duties that job postings in their field usually list (look at a few real postings for their target titles), one question at a time, so later applications rarely need new questions.
- Ask what they did NOT do that a resume might imply (managing people, owning a budget, writing code, a degree level). Record those under NOT DONE.
- Write only what they confirm. Never upgrade a fact. Save to PLAYBOOK.md, commit, push.

### Step 3 of 8 · Master resume
- Ask first: **"Do you want to keep your current resume's look, or use the kit's clean template?"** Default to keeping theirs. People trust a resume that looks like their own.
- **Keeping theirs:** save their original file in `master/` (for example `master/original.docx`). Tailoring means editing the words in a copy of that file while keeping its layout, fonts, section order and length. A Word file (.docx) works best. If they only have a PDF, ask once whether they can send the Word version (in Word: File > Save As > Word Document). If not, rebuild it to match the PDF's sections and look as closely as you can, and show them.
- **Using the template:** build `master/master.json` from Ground truth (replace the example), then run `python3 builder/make_resume.py master/master.json <First>_<Last>_Resume packets/master`.
- Set `name` and `contact_line` in `profile.json`.
- Push the master PDF, send them the GitHub link, and ask them to read every line and tell you anything they wouldn't say out loud. Fix and repeat until they approve. Commit, push.

### Step 4 of 8 · What jobs to look for
Ask these one at a time, then write the answers into `profile.json` → `search`:
1. Job titles they want, and titles they'd consider if the work matches. Exact-fit title patterns go in `title_include`. Broad titles (like "paralegal" or "analyst") go in `title_maybe`, with the words that must appear in the job description in `description_include`.
2. Lowest base pay they'd take → `pay_floor` (0 for no floor).
3. Work setup: remote only, hybrid, on-site or any → `work_setup`. A preference like "mainly in-house" or "ideally a big company" is a sort order, not a filter: record it and show those roles first, but keep the others. Their home state → `home_state` (two letters). Open to relocating?
4. **Industries.** Show them this list: tech, medical devices and pharma, energy and oil and gas, industrial and manufacturing, finance, legal, government, education, retail, nonprofit. Ask which ones, or "all of them". Most people should say all of them.
5. Companies they especially want, and companies never to show → `never_companies`.
6. Deal-breakers (travel, coding tests, office days).

Then build the search:
- **`scan/companies.json`:** keep the starter companies in the industries they picked (each entry has an `industry` tag) and add the companies they named. For each company you add, find its real job board (Greenhouse, Ashby, Lever, Workday, or the custom boards the scanner supports) from its careers page. Companies on other systems are still covered by LinkedIn, so don't spend long on them.
- **`linkedin_queries`:** this is the wide net that covers every employer. Write one search per title, plus title + industry combinations (for example "patent paralegal medical device", "IP paralegal pharmaceutical", "patent paralegal in-house"), plus title + "remote" if they want remote. If they only want remote, set `"remote_only": true` on the LinkedIn entry in companies.json.
- **`workday_queries`:** two to five short words from their titles (Workday boards search by keyword).
- Commit and push.

### Step 5 of 8 · Test the search
- **Run the test on GitHub, not in your own workspace.** Job sites block most AI cloud sandboxes, so a local test usually fails and tells you nothing. Start the scan with a 7-day look-back: `gh workflow run scan -f window_hours=168` if you have the GitHub CLI. Otherwise tell them: "On GitHub, open your job-search-kit, click **Actions**, then **scan**, then **Run workflow**, then the green **Run workflow** button." Run it once more with **check only** ticked to confirm every company board answers.
- When it finishes (two to ten minutes), read `JOBS.md`, `data/scan_status.json` and `data/scan_report.json`.
- Tell them in plain words how many jobs it found, which boards didn't answer, and the top reasons postings were dropped.
- **If it found few or none, find out why before calling it done.** Look at the dropped postings in `scan_report.json`. If real matches were dropped (a title pattern that's too narrow, or "on-site only" on a job whose employer page says remote), propose one specific change, get their OK, update `profile.json` and test again. Remove company boards that keep failing the check.
- Tell them once: "From now on it checks every hour by itself and adds new matches to JOBS.md."

### Step 6 of 8 · How applications get filled in
Set up the browser so you can fill in applications in their own browser, where they're already signed in. Use the path for their tool:
- **ChatGPT:** install the ChatGPT desktop app (chatgpt.com/download). In the app, go to Settings → Computer use, choose Chrome, and install the ChatGPT extension. In Chrome, open the extension's details page and turn on **Allow access to file URLs** (without it, uploads fail). The setup that works: **Codex** (chatgpt.com/codex, their `job-search-kit` environment) finds jobs and builds every packet, running all OVERREACH stages including the four reviewers as separate subagents and the QA gate, and pushes it to GitHub. **Work** in the desktop app applies: it downloads the packet from GitHub and fills in the form with `@Chrome`. Work's sandbox can't run the builder or the QA checks, and Work can't hand a job to Codex by itself, so don't ask it to. At Stage 9, give them the exact one-paragraph message to paste into Work.
- In Codex, turn off third-party browser plugins (Plugins, TinyFish for example). Codex picks them on its own otherwise, and they're slow and need their own sign-ins.
- **Claude:** install the Claude in Chrome extension and sign in.
- **Anything else:** you prepare the files and answers; they paste and upload.
- Don't route applications through third-party remote browsers that need their own sign-ins. They're slow and make the person sign in again on every site.
- Uploads come from their computer, so files must be downloaded first. Every packet is pushed to GitHub: open the file on GitHub in their browser, download it to their Downloads folder, then upload it from there. If you can't confirm the download, tell them the exact file name and let them upload it themselves.
- Optional: connect their email (read and draft only) so you can spot interview invites.

### Step 7 of 8 · Standing rules
Save these to your memory, custom instructions or project instructions:
- Never submit an application, send a message, create an account, or enter a password, ID number, tax or bank detail for them. They press Submit.
- Never invent a fact. Screening questions get true answers, even when "No" might filter them out. Say so plainly and let them decide whether to apply.
- Check anything a job site auto-fills (education especially) before they submit.
- No live AI help during any interview, including recorded or AI-scored ones.
- Plain words, no em dashes, their own voice. One step at a time.

### Step 8 of 8 · First application together
Open `JOBS.md`, pick the best new role with them, and follow PLAYBOOK.md end to end. Setup is done when that application is submitted and logged in `data/applied.json`.

## Every day after setup
- **"Any new jobs?"** → follow the PLAYBOOK daily loop.
- **"Why isn't it finding anything?"** → read `data/scan_report.json`, explain the top reasons, offer one fix.
- **"Add companies" or "look in another industry"** → update `scan/companies.json` and `linkedin_queries`, run a 7-day test on GitHub, commit and push.
