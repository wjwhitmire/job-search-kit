#!/usr/bin/env python3
"""Scan company job boards for new roles that fit the profile in profile.json.

Writes:
  queue/pending.json     new matches waiting for a tailored resume
  queue/jobs/<id>.md     full posting text for each match
  data/seen.json         every posting id ever seen (so edits never requeue)
  data/scan_status.json  per-company result of the last scan (bad tokens show here)
  data/scan_report.json  why each posting was kept or dropped in the last scan (plain-English reasons)

Usage:
  python3 scan/scan.py            normal hourly scan (postings from the last 3 hours)
  python3 scan/scan.py 168        test scan: look back 7 days
  python3 scan/scan.py --check    only check that every company board in scan/companies.json answers
"""
import datetime as dt, html, json, re, sys, time, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
CHECK_ONLY = "--check" in sys.argv
WINDOW_HOURS = float(ARGS[0]) if ARGS else 3
PAY_FLOOR = 0
NOW = dt.datetime.now(dt.timezone.utc)

INCLUDE = []  # set title_include in profile.json during setup
EXCLUDE = [r"intern", r"internship", r"new grad", r"early career", r"graduate program"]
AI_SIDE = re.compile(r"\b(ai|a\.i\.|machine learning|ml|automation|autonomous|digital|data|analytics|software|platform|intelligence)\b", re.I)
US = re.compile(r"(united states|\bUSA?\b|remote|anywhere|"
                r"\b(AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY|DC)\b|"
                r"new york|san francisco|seattle|austin|houston|boston|chicago|denver|los angeles|"
                r"washington|atlanta|dallas|mountain view|palo alto|menlo park|san jose|bay area|"
                r"california|texas|colorado|virginia|pittsburgh|arlington|costa mesa|sunnyvale|santa clara)", re.I)
NON_US = re.compile(r"\b(canada|toronto|vancouver|montreal|uk|united kingdom|london|europe|emea|apac|india|bangalore|"
                    r"germany|berlin|munich|france|paris|poland|ireland|dublin|australia|sydney|japan|tokyo|singapore|"
                    r"brazil|mexico|latam|spain|madrid|netherlands|amsterdam|italy|milan|israel|tel aviv|korea|seoul|"
                    r"switzerland|zurich|sweden|norway|oslo|denmark|uae|dubai|saudi|qatar)\b", re.I)
US_STRICT = re.compile(US.pattern.replace("remote|anywhere|", ""), re.I)


def _open(req, tries=4):
    """Open a URL politely. Rate limits (429) and server hiccups (5xx) wait and retry,
    honoring Retry-After, instead of failing the whole company."""
    for i in range(tries):
        try:
            return urllib.request.urlopen(req, timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or i == tries - 1:
                raise
            wait = e.headers.get("Retry-After") if e.headers else None
            time.sleep(min(float(wait), 60) if wait and wait.isdigit() else 5 * (i + 1))
        except (urllib.error.URLError, TimeoutError):
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def get(url, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"User-Agent": "Mozilla/5.0 job-pipeline",
                                          "Content-Type": "application/json", "Accept": "application/json"})
    return json.loads(_open(req))


def strip_html(s):
    s = html.unescape(s or "")
    s = re.sub(r"<(br|/p|/li|/h\d)[^>]*>", "\n", s)
    s = re.sub(r"<li[^>]*>", "\n- ", s)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\n{3,}", "\n\n", html.unescape(s)).strip()


def parse_iso(s):
    if not s:
        return None
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def max_pay(text):
    """Largest annual USD figure in a pay range, or None."""
    vals = []
    for m in re.finditer(r"\$\s?(\d{2,3}(?:,\d{3})+|\d{2,3}(?:\.\d)?\s?[kK])", text or ""):
        v = m.group(1).replace(",", "").replace(" ", "")
        n = float(v[:-1]) * 1000 if v[-1] in "kK" else float(v)
        if 40_000 <= n <= 2_000_000:
            vals.append(n)
    return max(vals) if vals else None


def fetch_greenhouse(c):
    host = "boards-api.eu.greenhouse.io" if c.get("region") == "eu" else "boards-api.greenhouse.io"
    d = get(f"https://{host}/v1/boards/{c['token']}/jobs?content=true")
    for j in d["jobs"]:
        yield {"id": f"gh-{c['token']}-{j['id']}", "title": j["title"], "url": j["absolute_url"],
               "location": (j.get("location") or {}).get("name", ""),
               "posted": parse_iso(j.get("first_published") or j.get("updated_at")),
               "text": strip_html(j.get("content", ""))}


def fetch_ashby(c):
    d = get(f"https://api.ashbyhq.com/posting-api/job-board/{c['token']}?includeCompensation=true")
    for j in d["jobs"]:
        if not j.get("isListed", True):
            continue
        comp = (j.get("compensation") or {}).get("compensationTierSummary") or ""
        loc = j.get("location", "")
        if j.get("isRemote"):
            loc += " (Remote)"
        yield {"id": f"ab-{c['token']}-{j['id']}", "title": j["title"], "url": j["jobUrl"],
               "location": loc, "posted": parse_iso(j.get("publishedAt")),
               "text": (f"Compensation: {comp}\n\n" if comp else "") + (j.get("descriptionPlain") or strip_html(j.get("descriptionHtml")))}


def fetch_lever(c):
    d = get(f"https://api.lever.co/v0/postings/{c['token']}?mode=json")
    for j in d:
        sr = j.get("salaryRange") or {}
        pay = f"Compensation: ${sr.get('min'):,} - ${sr.get('max'):,}\n\n" if sr.get("max") else ""
        lists = "\n".join(f"{l['text']}\n{strip_html(l['content'])}" for l in j.get("lists", []))
        yield {"id": f"lv-{c['token']}-{j['id']}", "title": j["text"], "url": j["hostedUrl"],
               "location": (j.get("categories") or {}).get("location", ""),
               "posted": dt.datetime.fromtimestamp(j["createdAt"] / 1000, dt.timezone.utc),
               "text": pay + (j.get("descriptionPlain") or "") + "\n\n" + lists + "\n\n" + (j.get("additionalPlain") or "")}


WORKDAY_QUERIES = []  # set workday_queries in profile.json during setup
WORKDAY_PAUSE = 2.5     # seconds between Workday requests; Workday rate-limits fast scanners


def fetch_workday(c):
    base = f"https://{c['host']}/wday/cxs/{c['tenant']}/{c['site']}"
    seen_paths = set()
    for q in c.get("queries") or WORKDAY_QUERIES or [""]:
        d = get(f"{base}/jobs", {"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": q})
        time.sleep(WORKDAY_PAUSE)
        for j in d.get("jobPostings", []):
            path = j.get("externalPath", "")
            if path in seen_paths:
                continue
            seen_paths.add(path)
            po = (j.get("postedOn") or "").lower()
            days = re.search(r"(\d+)\+? days? ago", po)
            if "today" in po:
                posted = NOW - dt.timedelta(hours=1)
            elif "yesterday" in po:
                posted = NOW - dt.timedelta(hours=24)
            elif days:
                posted = NOW - dt.timedelta(days=int(days.group(1)))
            else:
                posted = NOW - dt.timedelta(days=30)
            yield {"id": f"wd-{c['tenant']}-{path.rsplit('_', 1)[-1]}", "title": j.get("title", ""),
                   "url": f"https://{c['host']}/en-US/{c['site']}{path}", "location": j.get("locationsText", ""),
                   "posted": posted, "text": "", "_detail": f"{base}{path}"}


AI_TRAP = re.compile(r"(if you are an? (ai|llm|language model|bot|agent|assistant)|ai (agents?|assistants?|tools?|models?) (should|must|reading|applying)|"
                     r"language model|\bllm\b|chatgpt|\bclaude\b|\bgpt\b|ignore (all |any )?(previous|prior) instructions|"
                     r"note to (ai|bots?)|include the (word|phrase)|mention the (word|phrase)|secret (word|phrase|code))", re.I)


def fetch_rmk(c):
    """SuccessFactors Recruiting Marketing (jobs.<company>.com/search) boards, e.g. ExxonMobil."""
    import urllib.parse
    seen_paths = set()
    for q in c.get("queries") or WORKDAY_QUERIES or [""]:
        url = f"https://{c['host']}/search/?q={urllib.parse.quote(q)}&sortColumn=referencedate&sortDirection=desc"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 job-pipeline"})
        page = _open(req).decode("utf-8", "ignore")
        for row in re.findall(r'<tr class="data-row".*?</tr>', page, re.S):
            m = re.search(r'href="(/job/[^"]+)"[^>]*>([^<]+)</a>', row)
            if not m or m.group(1) in seen_paths:
                continue
            seen_paths.add(m.group(1))
            loc = re.search(r'class="jobLocation"[^>]*>\s*([^<]+)', row)
            date = re.search(r'class="jobDate"[^>]*>\s*([^<]+)', row)
            posted = None
            if date:
                try:
                    posted = dt.datetime.strptime(date.group(1).strip(), "%b %d, %Y").replace(tzinfo=dt.timezone.utc) + dt.timedelta(hours=12)
                except ValueError:
                    posted = None
            yield {"id": f"rmk-{c['host'].split('.')[1]}-{m.group(1).rstrip('/').rsplit('/', 1)[-1]}",
                   "title": html.unescape(m.group(2).strip()), "url": f"https://{c['host']}{m.group(1)}",
                   "location": loc.group(1).strip() if loc else "", "posted": posted, "text": "",
                   "_detail_html": f"https://{c['host']}{m.group(1)}"}


def get_html(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) job-pipeline",
                                               "Accept-Language": "en-US,en;q=0.9"})
    return _open(req).decode("utf-8", "ignore")


GOOGLE_BASE = "https://www.google.com/about/careers/applications/jobs/results"


def fetch_google(c):
    """Google careers has no public API. Crawl the date-sorted listing (20 per page) until a page
    holds nothing new, and use the URL slug as the title for the INCLUDE/EXCLUDE prefilter.
    Matches get their real title, location and text from the detail page (_google_detail)."""
    seen = c.get("_seen", {})
    found = {}
    for page in range(1, c.get("max_pages", 8) + 1):
        pg = get_html(f"{GOOGLE_BASE}/?sort_by=date" + (f"&page={page}" if page > 1 else ""))
        ids = re.findall(r"jobs/results/(\d{8,})-([a-z0-9-]+)", pg)
        new_here = 0
        for jid, slug in ids:
            if jid in found:
                continue
            found[jid] = slug
            if f"gg-{jid}" not in seen:
                new_here += 1
        if not ids or new_here == 0:
            break
    for jid, slug in found.items():
        yield {"id": f"gg-{jid}", "title": slug.replace("-", " "), "url": f"{GOOGLE_BASE}/{jid}-{slug}",
               "location": "", "posted": NOW - dt.timedelta(hours=1), "text": "", "_google_detail": True}


def google_detail(j):
    pg = get_html(j["url"])
    t = re.search(r"<h2[^>]*>([^<]{5,200})</h2>", pg) or re.search(r"<title>([^<]+)</title>", pg)
    if t:
        j["title"] = re.split(r"\s+[—|-]\s+Google", html.unescape(t.group(1)).strip())[0].strip()
    text = strip_html(re.sub(r"<(script|style)[^>]*>.*?</\1>", "", pg, flags=re.S | re.I))
    start = text.find("Minimum qualifications")
    start = max(0, text.rfind(j["title"], 0, start) if start > 0 else 0)
    end = text.find("Information collected and processed")
    j["text"] = text[start:end if end > start else start + 20000].strip()
    head = j["text"][len(j["title"]):1500]
    locs = re.findall(r"[A-Z][A-Za-z .'-]+, [A-Z]{2}, USA", head)
    if locs:
        j["location"] = "; ".join(dict.fromkeys(l.strip() for l in locs))[:300]
    else:  # non-US: keep the short header block after the title
        j["location"] = re.sub(r"\s+", " ", head.split("Minimum qualifications")[0])[:200].replace("place", "").strip()


APPLE_SEARCH = "https://jobs.apple.com/en-us/search?location=united-states-USA&sort=newest"
APPLE_HYDRATION = re.compile(r'__staticRouterHydrationData = JSON\.parse\(("(?:[^"\\]|\\.)*")\)')


def fetch_apple(c):
    """Apple careers has no public API, but each search page embeds its results as JSON
    (__staticRouterHydrationData). Crawl the newest-first U.S. listing, 20 per page, until a page
    holds nothing new. Retail hiring pipelines (ids starting PIPE-) are skipped."""
    seen = c.get("_seen", {})
    for page in range(1, c.get("max_pages", 25) + 1):
        pg = get_html(APPLE_SEARCH + (f"&page={page}" if page > 1 else ""))
        m = APPLE_HYDRATION.search(pg)
        if not m:
            raise RuntimeError("Apple page layout changed: no hydration data")
        rows = json.loads(json.loads(m.group(1)))["loaderData"]["search"].get("searchResults") or []
        new_here = 0
        for r in rows:
            rid = r.get("id", "")
            if rid.startswith("PIPE"):
                continue
            jid = f"ap-{rid}"
            if jid not in seen:
                new_here += 1
            team = (r.get("team") or {}).get("teamCode", "")
            locs = "; ".join(l.get("name", "") for l in r.get("locations") or [])
            yield {"id": jid, "title": (r.get("postingTitle") or "").strip(),
                   "url": f"https://jobs.apple.com/en-us/details/{rid}/{r.get('transformedPostingTitle', '')}" + (f"?team={team}" if team else ""),
                   "location": (locs + ", United States").strip(", "), "posted": parse_iso(r.get("postDateInGMT")) or NOW,
                   "text": r.get("jobSummary") or ""}
        if not rows or new_here == 0:
            break


META_SITEMAP = "https://www.metacareers.com/jobsearch/sitemap.xml"
META_LD = re.compile(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', re.S)


def meta_detail(jid):
    """Meta job pages embed a schema.org JobPosting (title, datePosted, locations, description)."""
    pg = get_html(f"https://www.metacareers.com/profile/job_details/{jid}/")
    m = META_LD.search(pg)
    if not m:
        raise RuntimeError("Meta job page layout changed: no JobPosting data")
    d = json.loads(m.group(1))
    locs = d.get("jobLocation") or []
    locs = locs if isinstance(locs, list) else [locs]
    loc = "; ".join(l.get("name", "") for l in locs if isinstance(l, dict))
    text = "\n\n".join(strip_html(str(d.get(k) or "")) for k in ("description", "responsibilities", "qualifications"))
    return {"title": (d.get("title") or "").strip(), "location": loc, "posted": parse_iso(d.get("datePosted")), "text": text}


def fetch_meta(c):
    """Meta careers (added 2026-11-14 on request). The search API needs a browser session, so read the
    public jobs sitemap for every open job id, and open the job page (schema.org JobPosting) only for ids not
    seen before. First run seeds every id as seen without opening pages."""
    seen = c.get("_seen", {})
    ids = re.findall(r"/profile/job_details/(\d+)/", get_html(META_SITEMAP))
    import time
    seeded = any(k.startswith("mt-") for k in seen)
    opened = 0
    for jid in dict.fromkeys(ids):
        key = f"mt-{jid}"
        url = f"https://www.metacareers.com/profile/job_details/{jid}/"
        if not seeded or key in seen:
            yield {"id": key, "title": "", "url": url, "location": "", "posted": None, "text": ""}
            continue
        if opened >= c.get("max_details", 150):
            break  # leave the rest unseen so the next run picks them up
        opened += 1
        try:
            d = meta_detail(jid)
        except Exception:
            continue
        yield {"id": key, "url": url, **d}
        time.sleep(0.5)


TARGET = re.compile(r"a^")  # set target_keywords in profile.json
LINKEDIN_QUERIES = []  # set linkedin_queries in profile.json during setup
LINKEDIN_SKIP = re.compile(r"\b(lensa|jobot|dice|talentify|actalent|insight global|teksystems|robert half|randstad|kforce|"
                           r"cybercoders|motion recruitment|jobs via|hirestar|haystack|crossing hurdles|outlier|dataannotation|"
                           r"mercor|alignerr|braintrust|remotehunter|jobright|turing)\b", re.I)


def fetch_linkedin(c):
    """LinkedIn public (logged-out) job search: no account, so no risk to your profile.
    One page per query, last N hours, US. Company comes from each card."""
    import urllib.parse
    hours = min(max(c.get("hours", 3), WINDOW_HOURS), 720)  # a 7-day test really searches 7 days
    pages = c.get("pages", 2 if hours > 24 else 1)
    remote = "&f_WT=2" if c.get("remote_only") else ""
    found = {}
    for q, start in [(q, 25 * p) for q in (c.get("queries") or LINKEDIN_QUERIES) for p in range(pages)]:
        url = ("https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords="
               + urllib.parse.quote(q) + "&location=" + urllib.parse.quote(c.get("location", "United States"))
               + f"&f_TPR=r{int(hours * 3600)}{remote}&start={start}")
        try:
            pg = get_html(url)
        except Exception:
            time.sleep(2)
            continue
        for card in re.split(r"<li>", pg)[1:]:
            jid = re.search(r"jobPosting:(\d+)", card) or re.search(r"/jobs/view/[^\"?]*?-(\d{6,})", card)
            title = re.search(r'base-search-card__title[^>]*>\s*(.*?)\s*</h3>', card, re.S)
            comp = re.search(r'base-search-card__subtitle[^>]*>(.*?)</h4>', card, re.S)
            loc = re.search(r'job-search-card__location[^>]*>\s*(.*?)\s*</span>', card, re.S)
            when = re.search(r'datetime="([\d-]+)"', card)
            if not (jid and title):
                continue
            company = html.unescape(re.sub(r"<[^>]+>", "", comp.group(1)).strip()) if comp else ""
            if LINKEDIN_SKIP.search(company):
                continue
            found[jid.group(1)] = {"id": f"li-{jid.group(1)}", "title": html.unescape(title.group(1).strip()),
                                   "company": company, "url": f"https://www.linkedin.com/jobs/view/{jid.group(1)}",
                                   "location": html.unescape(loc.group(1).strip()) if loc else "",
                                   "posted": (parse_iso(when.group(1) + "T12:00:00+00:00") if when else None) or NOW - dt.timedelta(hours=1),
                                   "text": "", "_linkedin_detail": jid.group(1)}
        time.sleep(1.5)
    yield from found.values()


def linkedin_detail(j):
    pg = get_html(f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{j['_linkedin_detail']}")
    body = re.search(r'show-more-less-html__markup[^>]*>(.*?)</div>', pg, re.S)
    crit = re.search(r'description__job-criteria-list[^>]*>(.*?)</ul>', pg, re.S)
    j["text"] = (strip_html(body.group(1)) if body else "") + ("\n\n" + strip_html(crit.group(1)) if crit else "")


FETCH = {"greenhouse": fetch_greenhouse, "ashby": fetch_ashby, "lever": fetch_lever, "workday": fetch_workday,
         "rmk": fetch_rmk, "google": fetch_google, "apple": fetch_apple, "meta": fetch_meta, "linkedin": fetch_linkedin}


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

# ---- Personal settings come from profile.json (filled in during setup) ----
PROFILE = json.load(open(ROOT / "profile.json"))
_S = PROFILE["search"]
PAY_FLOOR = _S.get("pay_floor", 0) or 0
INCLUDE = _S.get("title_include") or INCLUDE
EXCLUDE = _S.get("title_exclude") or EXCLUDE
TITLE_MAYBE = _S.get("title_maybe") or []            # broad titles kept only if the description matches
DESC_INCLUDE = _S.get("description_include") or []    # words that must appear in the posting for a "maybe" title
WORKDAY_QUERIES = _S.get("workday_queries") or WORKDAY_QUERIES
LINKEDIN_QUERIES = _S.get("linkedin_queries") or LINKEDIN_QUERIES
TARGET = re.compile("|".join(_S.get("target_keywords") or ["a^"]), re.I)
WORK_SETUP = (_S.get("work_setup") or "any").lower()  # remote | hybrid | onsite | any
HOME_STATE = (_S.get("home_state") or "").upper()     # e.g. TX; remote jobs limited to other states are flagged
US_ONLY = _S.get("us_only", True)

REMOTE_WORDS = re.compile(r"\b(remote|work from home|wfh|anywhere in the (us|u\.s\.|united states)|distributed|virtual)\b", re.I)
ONSITE_ONLY = re.compile(r"\b(this (role|position|job) is (fully )?(on[- ]?site|in[- ]office|in[- ]person)|"
                         r"(must|required to) (work|be) (on[- ]?site|in[- ]office|in the office)|no remote|not (a )?remote|"
                         r"(\d|three|four|five) days (a|per) week in (the )?office)\b", re.I)
HYBRID = re.compile(r"\bhybrid\b", re.I)
STATES = "AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC".split()


def work_setup_check(j):
    """Decide if a posting fits the person's work setup. Returns (keep, reason, flags).
    Job boards (LinkedIn especially) often show a city on remote jobs, so a city label alone
    never rejects a job: the posting text decides, and anything unclear is kept and flagged."""
    loc, text = j.get("location") or "", j.get("text") or ""
    both = loc + "\n" + text[:20000]
    flags = []
    if US_ONLY and NON_US.search(loc) and not US_STRICT.search(loc) and not re.search(r"\b(us|u\.s\.|united states)\b", loc, re.I):
        return False, "outside the US", flags
    if WORK_SETUP in ("remote",):
        remote_said = REMOTE_WORDS.search(both)
        if ONSITE_ONLY.search(text) and not remote_said:
            return False, "on-site only (from the posting text)", flags
        if HYBRID.search(both) and not remote_said:
            return False, "hybrid, not remote (from the posting text)", flags
        if not remote_said:
            flags.append("remote not stated: check the employer's page")
        if HOME_STATE and remote_said:
            listed = set(re.findall(r"\b(" + "|".join(STATES) + r")\b", text[:20000]))
            if len(listed) >= 3 and HOME_STATE not in listed:
                flags.append(f"remote may exclude {HOME_STATE}: check the listed states")
    return True, "", flags


def main():
    companies = json.load(open(ROOT / "scan/companies.json"))["companies"]
    applied = json.load(open(ROOT / "data/applied.json"))["applied"]
    seen = json.load(open(ROOT / "data/seen.json"))
    pending = json.load(open(ROOT / "queue/pending.json"))
    (ROOT / "queue/jobs").mkdir(parents=True, exist_ok=True)
    status, added, report = {}, [], []
    counts = {}

    def drop(j, cname, reason):
        counts[reason] = counts.get(reason, 0) + 1
        if len(report) < 400:
            report.append({"company": cname, "title": j.get("title", ""), "location": j.get("location", ""),
                           "url": j.get("url", ""), "reason": reason})

    def blocked(company, title):
        for a in applied:
            if norm(a["company"]) == norm(company) and (a["title"] == "*" or norm(a["title"]) in norm(title) or norm(title) in norm(a["title"])):
                return True
        never = [norm(x) for x in PROFILE['search'].get('never_companies', [])]
        return any(n and n in norm(company) for n in never)

    def title_fit(t):
        if any(re.search(p, t, re.I) for p in EXCLUDE):
            return "excluded"
        if any(re.search(p, t, re.I) for p in INCLUDE):
            return "yes"
        if any(re.search(p, t, re.I) for p in TITLE_MAYBE):
            return "maybe"
        return "no"

    if not INCLUDE:
        print("profile.json has no title_include yet: finish setup Step 4 first.")

    for c in companies:
        try:
            c["_seen"] = seen
            jobs = list(FETCH[c["ats"]](c))
            c.pop("_seen", None)
            if CHECK_ONLY:
                status[c["name"]] = {"ok": True, "jobs": len(jobs)}
                continue
            prefix = {"google": "gg-", "apple": "ap-", "meta": "mt-"}.get(c["ats"])
            if prefix and not any(k.startswith(prefix) for k in seen):
                # First Google/Apple/Meta scan: record the current board as seen instead of queueing all of it.
                for j in jobs:
                    seen[j["id"]] = NOW.isoformat()
                status[c["name"]] = {"ok": True, "jobs": len(jobs), "seeded": True}
                continue
            status[c["name"]] = {"ok": True, "jobs": len(jobs)}
        except Exception as e:  # bad token, API change or a board that keeps rate-limiting
            status[c["name"]] = {"ok": False, "error": str(e)[:200]}
            continue
        for j in jobs:
            if j["id"] in seen:
                continue
            t = j["title"]
            cname = j.get("company") or c["name"]
            fit = title_fit(t)
            if fit in ("no", "excluded"):
                # Not remembered as seen, so a job reappears if the title settings change later.
                # (Google, Apple and Meta crawl until they hit known ids, so those are always remembered.)
                if c["ats"] in ("google", "apple", "meta"):
                    seen[j["id"]] = NOW.isoformat()
                counts["title doesn't match the search" if fit == "no" else "title on the exclude list"] = \
                    counts.get("title doesn't match the search" if fit == "no" else "title on the exclude list", 0) + 1
                continue
            window = max(WINDOW_HOURS, 48) if c.get("priority") else WINDOW_HOURS
            if j["posted"] and (NOW - j["posted"]).total_seconds() > window * 3600:
                counts["posted before the scan window"] = counts.get("posted before the scan window", 0) + 1
                continue
            seen[j["id"]] = NOW.isoformat()
            if blocked(cname, t):
                drop(j, cname, "already applied or on the never list")
                continue
            key = "k:" + norm(cname) + "|" + norm(t)
            if key in seen:
                drop(j, cname, "same company and title already found")
                continue
            seen[key] = NOW.isoformat()
            if j.get("_detail_html"):
                try:
                    pg = _open(urllib.request.Request(j["_detail_html"], headers={"User-Agent": "Mozilla/5.0 job-pipeline"})).decode("utf-8", "ignore")
                    body = re.search(r'class="jobdescription"[^>]*>(.*?)</span>\s*</div>', pg, re.S)
                    j["text"] = strip_html(body.group(1) if body else pg)[:30000]
                except Exception:
                    pass
            if j.get("_detail"):
                try:
                    dd = get(j["_detail"])["jobPostingInfo"]
                    j["text"] = strip_html(dd.get("jobDescription", ""))
                    j["location"] = dd.get("location") or j["location"]
                    if c["ats"] == "workday":
                        time.sleep(WORKDAY_PAUSE)
                except Exception:
                    pass
            if j.get("_linkedin_detail"):
                try:
                    linkedin_detail(j)
                except Exception:
                    pass
            if j.get("_google_detail"):
                try:
                    google_detail(j)
                except Exception:
                    pass
                t = j["title"]
                fit = title_fit(t)
                if fit in ("no", "excluded") or blocked(cname, t):
                    drop(j, cname, "title doesn't match the search")
                    continue
            if fit == "maybe" and not any(re.search(p, j["text"], re.I) for p in DESC_INCLUDE):
                drop(j, cname, "broad title and the description doesn't match")
                continue
            keep, why, flags = work_setup_check(j)
            if not keep:
                drop(j, cname, why)
                continue
            pay = max_pay(j["text"][:20000])
            if pay is not None and pay < PAY_FLOOR:
                drop(j, cname, f"pay tops out at ${int(pay):,}, under the ${int(PAY_FLOOR):,} floor")
                continue
            traps = sorted({m.group(0) for m in AI_TRAP.finditer(j["text"])})
            item = {"priority": bool(c.get("priority")), "odds_target": bool(c.get("target") and c["ats"] != "linkedin") or bool(TARGET.search(cname + " " + t)),
                    "ai_instruction_flags": traps, "check": flags, "id": j["id"], "company": cname, "source": c["name"],
                    "industry": c.get("industry", ""), "title": t, "url": j["url"],
                    "location": j["location"], "posted": j["posted"].isoformat() if j["posted"] else None,
                    "pay_max_seen": pay, "pay_unknown": pay is None, "found": NOW.isoformat()}
            (ROOT / f"queue/jobs/{j['id']}.md").write_text(
                f"# {t}\n{cname} | {j['location']}\n{j['url']}\nPosted: {item['posted']}\n\n{j['text'][:30000]}\n")
            pending.append(item)
            added.append(item)
            counts["kept"] = counts.get("kept", 0) + 1

    bad = [k for k, v in status.items() if not v["ok"]]
    (ROOT / "data/scan_status.json").write_text(json.dumps({"scanned_at": NOW.isoformat(), "window_hours": WINDOW_HOURS, "check_only": CHECK_ONLY,
               "new_matches": len(added), "boards_ok": len(status) - len(bad), "boards_failed": bad,
               "companies": status}, indent=1))
    if CHECK_ONLY:
        print(f"{len(status) - len(bad)} boards answered; {len(bad)} failed: {', '.join(bad)}")
        return
    (ROOT / "data/seen.json").write_text(json.dumps(seen, indent=0))
    (ROOT / "queue/pending.json").write_text(json.dumps(pending, indent=1))
    (ROOT / "data/scan_report.json").write_text(json.dumps(
        {"scanned_at": NOW.isoformat(), "window_hours": WINDOW_HOURS, "counts": counts, "dropped": report}, indent=1))
    print(f"{len(added)} new matches; {len(bad)} boards failed: {', '.join(bad)}")
    for k, v in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"  {v:5}  {k}")
    for a in added:
        print(f"+ {a['company']} | {a['title']} | {a['location']} | {a['url']}" + (f"  [{'; '.join(a['check'])}]" if a["check"] else ""))


if __name__ == "__main__":
    main()
