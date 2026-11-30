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

1. **Make a free GitHub account** at [github.com](https://github.com).
2. **Copy the kit.** At the top of [this page](https://github.com/wjwhitmire/job-search-kit), click the green **Use this template** button, then **Create a new repository**. Name it `job-search-kit` and choose **Private**, because your copy will hold your personal details.
3. **Turn on the hourly job scan.** In your new copy, click the **Actions** tab, then **Enable**. It checks job boards every hour for free and lists new matches in a file called `JOBS.md`.
4. **Open your AI tool with your copy.** For example:
    - Claude: start a new task in Claude Code and attach your repo
    - ChatGPT: open Codex and connect your GitHub repo
    - Gemini CLI, Cursor or GitHub Copilot: open your repo in the tool
5. **Attach your resume and type:**

```
Read AGENTS.md and set me up.
```

The AI takes it from there, one question at a time. It interviews you, builds your resume, sets your search (job titles, pay, locations, companies to skip) and runs your first application with you.

## Every day after setup

- **Path A:** find a job you like, paste it into Prompt 3, run Prompt 4 to check it, then apply.
- **Path B:** open your AI tool and type **"Any new jobs?"** It shows you the best new match with the pay, location, odds and whether it needs coding. Say yes and it builds and checks your resume and cover letter, then helps you apply.

When you apply, tell the AI "done" so it never shows you that job again.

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
| Browser control (Claude in Chrome, ChatGPT agent) | Fills application forms while you watch | Included with those apps | Optional |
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
