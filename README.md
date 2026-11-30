# Job Search Kit

**New here? Read the [Getting Started guide](GUIDE.md).**

A free kit that lets an AI assistant run your job search: it finds new jobs within hours of posting, writes a tailored resume and cover letter for each one, checks every line against your real work history, and helps you apply. You stay in control and press Submit yourself.

Works with ChatGPT, Claude, Gemini, Copilot, or any AI chat app. No coding needed.

## Pick your path

**Path A: Chat only (easiest, free AI apps work).** Use the copy-paste prompts in [`prompts/`](prompts/README.md). The AI interviews you, writes your resume, tailors it to each job, and reviews it before you apply.

**Path B: Full automation (needs an AI tool that can work with files, like Claude Code, ChatGPT/Codex, Gemini CLI or Cursor).**
1. Click **Use this template → Create a new repository** and choose **Private** (your copy will hold your personal details).
2. Open your AI tool with your new copy and attach your resume.
3. Say: **"Read AGENTS.md and set me up."**

The AI interviews you, builds your resume, sets your search, and the scanner checks job boards every hour for free (GitHub Actions). New matches appear in `JOBS.md`.

## What you always do yourself
Create accounts and passwords. ID checks, SSN, tax and bank details. Demographic questions and consent boxes. Pressing Submit. Sending any email. Answering interviews yourself, with no live AI help.

## What's inside
| Folder or file | What it does |
| --- | --- |
| `prompts/` | Copy-paste prompts for any chat AI |
| `AGENTS.md` | Setup instructions the AI follows (Path B) |
| `PLAYBOOK.md` | How the AI builds and checks each application |
| `profile.json` | Your search settings |
| `scan/` | The hourly job-board scanner |
| `builder/` | Resume builder and quality checks |
| `JOBS.md` | New jobs found by the scanner |
| `TOOLS.md` | Every tool the kit uses, free and optional |

## License
MIT. Free to use, copy and change.
