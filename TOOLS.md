# Tools this kit uses

Everything required is free. The optional power tools help on job boards that block simple scripts.

## Required (free)
| Tool | What it does here | Cost |
| --- | --- | --- |
| [GitHub](https://github.com) | Holds your private copy of the kit | Free |
| [GitHub Actions](https://docs.github.com/actions) | Runs the job scanner every hour and writes `JOBS.md` | Free (private repos get 2,000 minutes a month; the scan uses well under that) |
| Company job-board APIs (Greenhouse, Ashby, Lever, Workday) | Where the scanner reads new postings. These are the companies' own public job feeds, so no scraping or login is needed | Free |
| An AI assistant | Interviews you, writes and checks your resume, tailors each application | Free chat apps work for the copy-paste prompts. Full automation needs a tool that works with files (Claude Code, ChatGPT/Codex, Gemini CLI, Cursor, GitHub Copilot) |

## Used by the resume builder (installed automatically in Path B)
| Tool | What it does |
| --- | --- |
| [docx](https://www.npmjs.com/package/docx) (Node) | Builds the Word version of your resume |
| [LibreOffice](https://www.libreoffice.org) | Turns it into a PDF |
| [pikepdf](https://pypi.org/project/pikepdf/) and Poppler (`pdftotext`, `pdfinfo`) | Clean the PDF's hidden metadata and run the quality checks |
| [Playwright](https://playwright.dev) | Renders the cover letter to PDF |

## Optional power tools
| Tool | When it helps | Cost |
| --- | --- | --- |
| [Firecrawl](https://www.firecrawl.dev) | Lets your AI search the web and read job pages that load with JavaScript (company careers pages, LinkedIn copies). Connects to Claude, ChatGPT and others as an MCP tool | Free monthly credits, paid above that |
| [Scrapling](https://github.com/D4Vinci/Scrapling) | Open-source Python scraper for public pages that block simple requests. Use it only on public pages, respect robots.txt and each site's terms | Free |
| [Agent-Reach](https://github.com/Panniantong/Agent-Reach) | Lets an AI read posts across several platforms (for example hiring posts) | Free, open source |
| Browser control (Claude in Chrome, ChatGPT agent, or Playwright) | Lets the AI fill application forms while you watch. You still sign in and press Submit | Included with those tools |
| Email connector (Gmail or Outlook) | Lets the AI spot interview invites and draft replies. It never sends without you | Included with most AI apps |

Rules for any scraping tool: public pages only, no logins or paywalls, no bypassing bot checks or CAPTCHAs, and slow, polite request rates.
