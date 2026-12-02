# Job Search Kit: Getting Started

A free kit that turns an AI assistant into your job search helper. It finds new jobs, writes a resume and cover letter made for each one, checks that every line is true, and helps you apply. You stay in charge and press Submit yourself. No coding or AI experience needed.

## What it does

Think of it as a helper who never gets tired of job hunting.

1. **Learns your real work history.** It asks you questions, one at a time, and writes down only what you confirm.
2. **Builds your master resume** from those answers.
3. **Finds new jobs** that match what you want, usually within hours of posting.
4. **Makes a custom resume and cover letter** for each job you pick.
5. **Checks the work** like four tough reviewers would, including a fact-checker who flags anything you didn't really do.
6. **Helps you apply and prepare** for interviews.

You always make the decisions, press Submit, and answer interviews yourself.

## Words you'll see

| Word | What it means |
| --- | --- |
| AI assistant | A chat app you type to, like ChatGPT, Claude, Gemini or Copilot. You ask in plain English and it answers or does the task. |
| Prompt | The message you type or paste into the AI. This kit gives you ready-made ones. |
| Chat | One conversation with the AI. Start a new chat for each step so it stays focused. |
| GitHub | A free website that stores files online. The kit lives there. |
| Repository (repo) | A folder of files on GitHub. |
| Template | A repo you can copy with one click to get your own private version. |
| Facts List | Your true work history, written down once and reused for every application. |

## Pick your path

Start with Path A if you've never used AI. You can move to Path B later.

| | Path A: Chat only | Path B: Full automation |
| --- | --- | --- |
| Works with | Any AI chat app, including free versions | AI tools that can work with files: Claude Code, ChatGPT/Codex, Gemini CLI, Cursor, GitHub Copilot |
| Cost | Free | Free kit and scanner; most of these AI tools need a paid plan |
| Setup time | 5 minutes | About 30 minutes, once |
| Finds jobs for you | You find jobs; the AI tailors your resume | Scans job boards every hour and lists new matches |
| Builds the resume file | You paste the text into Google Docs or Word | Builds a finished PDF and checks its format |
| Helps fill applications | Gives you answers to paste | Can fill the form in your browser while you watch |

## Path A: chat only (free, 5 minutes)

1. **Open an AI chat app.** Go to [chatgpt.com](https://chatgpt.com), [claude.ai](https://claude.ai) or [gemini.google.com](https://gemini.google.com) and make a free account.
2. **Make a document called "My Job Search"** in Google Docs or Word. You'll save the AI's answers there.
3. **Run the facts interview.** Start a new chat, attach your current resume (the paperclip or + button), and paste the prompt below. On GitHub, hover over the box and click the copy icon in its top right corner.

```
You are helping me build an honest record of my work history for a job search. Interview me ONE question at a time. Start with my most recent job and work backwards. For each job, ask: employer, title, dates, location, what I actually did, real numbers (team size, customers, money, people trained, results), tools I used, and what I did NOT do that someone might assume. Then ask about certifications, education exactly as it stands, work authorization, willingness to relocate or travel, and when I can start. Write down only what I confirm. Never round up or add anything. When we're done, give me a clean Facts List with a NOT done section at the end. Use plain words. Ask your first question now.
```

4. **Answer honestly**, one question at a time. When it gives you your Facts List, copy it into your "My Job Search" document.
5. **Use the four prompts below**, each in a new chat. Copy the box, paste it into the chat, then paste your own details where it says [paste here].
6. **Find jobs** on company career pages, LinkedIn or Indeed. For each one you like, paste the full job posting into Prompt 3.

### Prompt 2: Build your master resume

Do this once, right after the interview.

```
Using ONLY the Facts List below, write my master resume: 2 pages, plain words, no buzzwords. Order: name and contact line, a one-line banner of my strengths, a 3-sentence summary, a Key Results line with my best real numbers, experience (most recent first, 3 to 6 bullets per job, each bullet = what I did + the result, with a real number where I have one), skills, and certifications and education exactly as they stand. Every line must come from the Facts List. If something would make the resume stronger but isn't in the Facts List, ask me instead of writing it.

FACTS LIST:
[paste here]
```

Copy the finished resume into Google Docs or Word and save it as your master resume.

### Prompt 3: Tailor your resume to one job

Do this for every job you want.

```
Here is a job posting, my master resume, and my Facts List.
1. Check the posting first: required education, location and work setup, pay range, and whether it needs hand-written code or coding tests. Tell me plainly if anything rules me out.
2. Match each requirement to a fact I have, or mark it as a gap.
3. Tailor my resume to this job: start the banner with the job title, lead the summary with what this job needs in the posting's own words (only where my facts back it up), put the most relevant bullets first, and cut lines that don't matter for this job. Never add anything that isn't in my Facts List.
4. Write a one-page cover letter in my plain voice: what the job needs and why I fit, one idea per paragraph, a direct close.
5. Give me short answers to any application questions in the posting.

JOB POSTING:
[paste here]

MASTER RESUME:
[paste here]

FACTS LIST:
[paste here]
```

### Prompt 4: Have it checked before you apply

Start a NEW chat for this one. A fresh chat reviews more honestly.

```
Act as four separate reviewers and give me each review on its own:
1. The hiring manager for this job
2. A senior recruiter at this company doing a quick scan
3. A senior executive in this industry
4. A strict fact-checker
Reviewers 1 to 3: what it takes to succeed in this job, where I stand out (quote my resume lines), a score out of 10, what would add a point, up to 8 exact line changes (old text, new text) that use ONLY my Facts List, and the 5 interview questions you would ask me with my best honest answer to each.
Reviewer 4: check every line of my resume and cover letter against my Facts List. List any line that is untrue, overstated or could be misread, with an honest replacement. End with PASS or FAIL.
Then give me the final resume and cover letter with all the safe changes made.

JOB POSTING, RESUME, COVER LETTER AND FACTS LIST:
[paste here]
```

### Prompt 5: Prepare for an interview

Use this when you get an interview. Use it to practice beforehand, not during the interview.

```
I have an interview for the job below. Using only my Facts List:
1. Tell me what each interviewer likely cares about, based on their job title.
2. Give me the 10 questions I'm most likely to get, and for each one, the true story from my Facts List that answers it best: the situation, what I did, and the result, in 60 to 90 seconds.
3. Point out any line on my resume that overstates what I did, and give me the honest way to explain it.
4. Help me set my pay ask: a range and one sentence to say it.
5. Give me 5 good questions to ask them.
No made-up numbers. Plain words.

JOB POSTING, MY RESUME, MY FACTS LIST, AND WHO I'M MEETING:
[paste here]
```

## Path B: full automation (about 30 minutes, once)

You need a paid plan on one AI app (ChatGPT Plus or Claude Pro, for example) and a free GitHub account. Pick your app below and follow only that list.

### Part 1: your copy of the kit (everyone, 5 minutes)

1. **Make a free GitHub account** at [github.com/signup](https://github.com/signup). You'll get a code by email to confirm it.
2. **Copy the kit.** Open [this page](https://github.com/wjwhitmire/job-search-kit), click the green **Use this template** button, then **Create a new repository**. Name it `job-search-kit`, choose **Private** (your copy will hold your personal details), and click **Create repository**.
3. **Check the job scan is on.** In your new copy, click the **Actions** tab. If you see a green **I understand my workflows, go ahead and enable them** button, click it. If you see a list with "scan" in it, it's already on.

### Part 2: connect your AI app

**If you use ChatGPT (Plus or higher):**
1. In Chrome, go to [chatgpt.com/codex](https://chatgpt.com/codex) and sign in.
2. Click **Default environment** under the message box, hover **Cloud**, and click **Connect GitHub**. On GitHub's page, click **Authorize**. If it asks which repositories, choose **Only select repositories**, pick `job-search-kit`, and save.
3. Back in Codex, open the same menu and click **Create environment**. Tick `job-search-kit` and click **Get started**. Codex sets up its workspace and tests the resume builder (about 2 minutes). When it says it saved a draft, click **Edit environment**, then **Save for future chats**.
4. Click **New chat**, pick the `job-search-kit` environment under the message box, attach your resume with the **+** button, and type the setup line below.

**If you use Claude (Pro or higher):**
1. Go to [claude.ai/code](https://claude.ai/code), sign in, and connect GitHub when it asks.
2. Start a new task, choose your `job-search-kit` repo, attach your resume, and type the setup line below.

**Gemini CLI, Cursor or GitHub Copilot:** open your `job-search-kit` copy in the tool, attach your resume, and type the setup line below.

### Part 3: start setup

Type exactly this:

```
Read AGENTS.md and set me up.
```

The AI walks you through 8 steps, one question at a time, and tells you which step it's on ("Step 3 of 8"). It interviews you about your work, builds your resume (keeping your own resume's look if you want), asks what jobs you want and in which industries, tests the job search, and does your first application with you. Every step is saved to your GitHub copy, so nothing gets lost.

**If the AI skips a step or stops saving to GitHub,** say: "Follow AGENTS.md exactly. Which step are we on? Save and push what we have."

### Part 4: let it fill in applications for you (optional, recommended)

The AI can open each application in your own Chrome, where you're already signed in, fill in every field and upload your resume and cover letter. It stops before **Submit** so you can check everything and click it yourself.

**ChatGPT:**
1. Install the ChatGPT desktop app from [chatgpt.com/download](https://chatgpt.com/download) (**Download for Windows** or Mac) and sign in.
2. In the app, click your profile picture → **Settings → Computer use**. Choose **Chrome** and click **Install extension**, then **Add to Chrome**.
3. In Chrome, click the puzzle-piece icon, then the three dots next to **ChatGPT** → **Manage extension**, and turn on **Allow access to file URLs**. Without this it can't upload your resume.
4. In the app, switch to **Work** (top of the window). To apply, type something like: `@Chrome apply to the job we just picked: download my packet from my GitHub repo, fill in every field, upload my resume and cover letter, and stop before Submit.`

**Claude:** install [Claude in Chrome](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn), sign in, and ask Claude to fill in the application.

Skip third-party browser plugins for this. They run in a separate browser in the cloud, so they're slow and make you sign in to every site again.

### Part 5: ChatGPT users, your daily routine

ChatGPT splits the work between two places. This is the setup that works end to end:

- **Codex** (chatgpt.com/codex, in Chrome) finds your jobs and builds each application packet. It has the tools to run the resume builder, the four separate reviewers and the final checks, and it saves everything to your GitHub copy.
- **Work** (in the ChatGPT desktop app) fills in the application in your Chrome from that packet and stops before Submit.

Work can't run the resume builder's checks (its sandbox is locked down) and can't hand a job to Codex by itself, so use each one for its own part.

**Once:** in Codex, open **Plugins** and turn off third-party browser plugins such as TinyFish. Codex picks them on its own otherwise, and they're slow.

**Every day, in Codex** (New chat, with your `job-search-kit` environment selected under the message box). Paste this as one message:
```
Any new jobs? Follow the PLAYBOOK daily loop: read my scanner's results, also search Indeed, LinkedIn, Google Jobs and employer career pages for my titles from the last 14 days, check flagged leads on each employer's site, and show me every role in one table with pay, remote eligibility for my state, my gaps and live links. Never drop a role for me over a requirement. When I pick one, run every OVERREACH stage, with the four reviewers as separate subagents, save each stage to the job's packet folder on GitHub, show me a pass or fail checklist, and give me the exact message to paste into ChatGPT Work to apply.
```

**To apply, in Work** (desktop app): paste the message Codex gave you at the end. Work downloads your files, fills in the form, asks you anything it doesn't know one question at a time, and stops before Submit. You check it and click Submit.

**Tips:**
- Paste messages as one paragraph. Pressing Enter (or a line break) sends the message early.
- One chat per job. If a chat gets stuck, start a new one and say "continue the <company> packet from my GitHub".
- Answer questions with the specific thing you did ("I filed annual reports with the Texas Secretary of State"), not "yes". Each answer is saved, so later jobs ask fewer questions.

### Windows: install the tools once (optional)

Only needed if you want the resume builder to run on your own computer. Click **Start**, type **PowerShell**, open it, paste this and press Enter. Type **Y** if asked, click **Yes** on the Windows prompts, and restart your AI app afterwards:

```
winget install -e --id Python.Python.3.12; winget install -e --id OpenJS.NodeJS.LTS; winget install -e --id TheDocumentFoundation.LibreOffice; winget install -e --id oschwartz10612.Poppler; winget install -e --id Git.Git
```

## Every day after setup

- **Path A:** find a job you like, paste it into Prompt 3, run Prompt 4 to check it, then apply.
- **Path B:** open your AI and type **"Any new jobs?"** It shows you the best new match with the pay, location, odds and whether it needs coding. Say yes and it builds and checks your resume and cover letter, then fills in the application (Part 4) or gives you the files and answers.
- Your matches are always listed in `JOBS.md` in your GitHub copy, with a note at the top saying what the last scan read and why it dropped jobs.

When you apply, tell the AI "done" so it never shows you that job again.

## If something goes wrong

| What you see | What to do |
| --- | --- |
| The scan found 0 jobs | Ask your AI: "Why isn't it finding anything? Read data/scan_report.json." It will show which setting is dropping jobs and offer a fix. |
| Only tech jobs show up | Ask: "Search all industries: medical, energy, finance, legal and the rest. Add LinkedIn searches for my titles in each one." |
| The AI made a file but you can't download it | Ask: "Push it to my GitHub repo and give me the link." |
| The AI asks you to fill in a template with brackets | Answer its questions one at a time instead, or say: "Ask me each question separately." |
| A screening question would screen you out | Answer it truthfully. Your AI will tell you the odds; you decide whether to apply. |
| Some company boards show as failed | Normal now and then (busy job sites). They retry every hour. If one fails every time, ask your AI to remove it. |
| It only found one or two jobs | Say: "My scanner is one source. Also search Indeed, LinkedIn, Google Jobs and employer career pages for my titles from the last 14 days, and check the leads in my scan report on each employer's site." |
| It skipped a job because you're missing a requirement | Say: "Never drop a role for me over a requirement. Tell me the gap and let me decide." |
| It keeps asking the same kind of question | Answer with the specific task you did ("I filed annual reports with the Texas Secretary of State"), not "yes". It saves each answer, so later jobs ask far fewer questions. |
| Work says it can't run Python or the QA checks | Expected: Work's sandbox is locked down. Build the packet in Codex (Part 5), then give Work the apply message Codex hands you. |
| Your drafts are missing when you switch chats or tools | Say: "Save everything for this job to its packets folder on GitHub and give me the commit." Then continue from GitHub in the other chat. |
| Codex opens TinyFish or another browser plugin | Turn it off under Plugins, and say "Don't use TinyFish." |
| Your message got cut off | You probably had a line break in it. Paste it again as one paragraph. |
| The AI says it can't reach job sites | Expected from cloud workspaces. The real scan runs on GitHub every hour. To test, ask it to run the GitHub workflow, or click **Actions → scan → Run workflow** yourself. |

## Tools it uses

Everything you need is free. The optional tools help on job sites that block simple scripts.

| Tool | What it does for you | Cost | Needed? |
| --- | --- | --- | --- |
| An AI chat app (ChatGPT, Claude, Gemini, Copilot) | Interviews you, writes and checks your resume | Free versions work for Path A | Yes |
| [GitHub](https://github.com) | Stores your private copy of the kit | Free | Path B |
| [GitHub Actions](https://docs.github.com/actions) | Runs the job scan every hour | Free (2,000 minutes a month on private copies; the scan uses far less) | Path B |
| Company job feeds (Greenhouse, Ashby, Lever, Workday) | Where the scan reads new jobs. These are the companies' own public listings, so no login or scraping | Free | Path B |
| Resume builder (docx, LibreOffice, pikepdf, Poppler, Playwright) | Builds and checks your resume and cover letter PDFs. The AI installs these for you | Free | Path B |
| [Firecrawl](https://www.firecrawl.dev) | Lets the AI search the web and read job pages that load slowly or with JavaScript | Free monthly credits, paid above that | Optional |
| [Scrapling](https://github.com/D4Vinci/Scrapling) | Open-source tool that reads public web pages that block simple requests | Free | Optional |
| [Agent-Reach](https://github.com/Panniantong/Agent-Reach) | Lets the AI read posts across social platforms, like hiring posts | Free | Optional |
| Browser control (ChatGPT desktop app with its Chrome extension, or Claude in Chrome) | Fills in applications in your own Chrome while you watch | Included with those apps | Optional, recommended |
| Email connector (Gmail, Outlook) | Spots interview invites and drafts replies; never sends on its own | Included with most AI apps | Optional |

The full list with setup notes is in [TOOLS.md](TOOLS.md).

## Safety and honesty rules

**Always do these yourself, never the AI:**

- create accounts and passwords
- ID checks, Social Security number, tax and bank details
- demographic questions and consent boxes
- press Submit and send every email

**Keep it honest:**

- Every resume line must be something you really did. If a reviewer flags a line, fix it.
- Before you submit, check anything the job site filled in from an old profile, especially education. Sites like Workday and Amazon carry it over, and it can be wrong.
- Use AI to prepare for interviews, never during them, including AI-scored video interviews. Getting caught ends the application and can get you banned from the site.
- Optional scraping tools: public pages only, no logins, no getting around bot checks, and go slow.
