#!/usr/bin/env python3
"""Scan company job boards for new roles that fit the profile in profile.json.

Writes:
  queue/pending.json     new matches waiting for a tailored resume
  queue/jobs/<id>.md     full posting text for each match
  data/seen.json         every posting id ever seen (so edits never requeue)
  data/scan_status.json  per-company result of the last scan (bad tokens show here)
"""
import datetime as dt, html, json, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WINDOW_HOURS = float(sys.argv[1]) if len(sys.argv) > 1 else 3
PAY_FLOOR = 150_000
NOW = dt.datetime.now(dt.timezone.utc)

INCLUDE = [r"forward[- ]deployed", r"deployment", r"customer success", r"success (manager|lead)",
           r"implementation", r"solutions? (architect|consultant|engineer|strategist|lead)",
           r"program manager", r"product manager", r"technical account", r"enablement",
           r"adoption", r"\bai (operations|governance|strategist|lead)", r"strategist",
           r"field (engineer|operations|deployment)", r"operations (lead|manager)", r"governance",
           r"product owner", r"engagement manager", r"technical program",
           r"drilling", r"\bdigital\b", r"automation (lead|manager|engineer|specialist)", r"real[- ]time", r"\brtoc\b",
           r"operations technology", r"remote operations", r"operations cent(er|re)", r"data cent(er|re) (operations|program|project|deployment)", r"\broc\b", r"industrial ai", r"ai product", r"ai (deployment|implementation|adoption)", r"customer (engineer|outcomes)"]
EXCLUDE = [r"\bintern\b", r"internship", r"new grad", r"recruit", r"sales development", r"\bsdr\b",
           r"\bbdr\b", r"account executive", r"counsel", r"legal", r"paralegal", r"accountant",
           r"payroll", r"tax\b", r"designer", r"research scientist", r"phd", r"software engineer",
           r"site reliability", r"security engineer", r"data scientist", r"marketing manager",
           r"people partner", r"people program", r"hr business", r"marketing", r"pricing", r"anaplan", r"sales enablement", r"payments?\b", r"workday", r"salesforce admin", r"it strategy", r"\(?(dutch|german|french|italian|spanish|japanese|korean|mandarin|portuguese|arabic|polish|nordic|hebrew)[- ]speaking", r"executive assistant", r"\bvp\b", r"vice president",
           r"chief", r"\bhead of\b", r"associate product manager", r"\bapm\b", r"benefits", r"early career", r"new grad", r"graduate program", r"\b20\d\dUS[HG]\b"]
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


def get(url, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"User-Agent": "Mozilla/5.0 job-pipeline",
                                          "Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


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


WORKDAY_QUERIES = ["AI", "automation", "digital", "deployment", "program manager", "product manager",
                   "customer success", "drilling", "implementation"]


def fetch_workday(c):
    base = f"https://{c['host']}/wday/cxs/{c['tenant']}/{c['site']}"
    seen_paths = set()
    for q in c.get("queries", WORKDAY_QUERIES):
        d = get(f"{base}/jobs", {"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": q})
        for j in d.get("jobPostings", []):
            path = j.get("externalPath", "")
            if path in seen_paths:
                continue
            seen_paths.add(path)
            po = (j.get("postedOn") or "").lower()
            if "today" in po:
                posted = NOW - dt.timedelta(hours=1)
            elif "yesterday" in po:
                posted = NOW - dt.timedelta(hours=24)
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
    for q in c.get("queries", WORKDAY_QUERIES):
        url = f"https://{c['host']}/search/?q={urllib.parse.quote(q)}&sortColumn=referencedate&sortDirection=desc"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 job-pipeline"})
        page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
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
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")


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


TARGET = re.compile(r"(drilling|oilfield|oil (and|&) gas|\brig\b|wells?\b|upstream|midstream|pipeline|refin|petro|energy|utilit|power|grid|"
                    r"industrial|manufactur|mining|\bOT\b|operations technology|scada|predictive maintenance|field (operations|deployment)|"
                    r"helmerich|nabors|patterson|\bnov\b|weatherford|pason|corva|enverus|halliburton|baker hughes|cognite|seeq|gecko)", re.I)
LINKEDIN_QUERIES = ["drilling software", "oilfield digital", "rig automation", "drilling product manager",
                    "industrial AI", "industrial automation product manager", "energy software customer success",
                    "oil and gas AI", "predictive maintenance deployment", "operations technology deployment",
                    "AI program manager", "technical program manager AI", "forward deployed", "AI deployment",
                    "AI customer success manager", "AI governance", "AI strategy", "AI implementation manager",
                    "drilling automation", "remote operations center", "data center operations program manager",
                    "solutions architect AI", "product operations AI", "AI adoption",
                    "forward deployed engineer", "forward deployed robotics", "forward deployed energy",
                    "forward deployed industrial", "deployment strategist", "forward deployed program manager"]
LINKEDIN_SKIP = re.compile(r"\b(lensa|jobot|dice|talentify|actalent|insight global|teksystems|robert half|randstad|kforce|"
                           r"cybercoders|motion recruitment|jobs via|hirestar|haystack|crossing hurdles|outlier|dataannotation|"
                           r"mercor|alignerr|braintrust|remotehunter|jobright|turing)\b", re.I)


def fetch_linkedin(c):
    """LinkedIn public (logged-out) job search: no account, so no risk to your profile.
    One page per query, last N hours, US. Company comes from each card."""
    import time, urllib.parse
    hours = c.get("hours", 3)
    found = {}
    for q in c.get("queries", LINKEDIN_QUERIES):
        url = ("https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords="
               + urllib.parse.quote(q) + "&location=" + urllib.parse.quote(c.get("location", "United States"))
               + f"&f_TPR=r{int(hours * 3600)}&start=0")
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
                                   "posted": NOW - dt.timedelta(hours=1), "text": "", "_linkedin_detail": jid.group(1)}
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
PAY_FLOOR = _S.get("pay_floor", 0)
INCLUDE = _S.get("title_include") or INCLUDE
EXCLUDE = _S.get("title_exclude") or EXCLUDE
WORKDAY_QUERIES = _S.get("workday_queries") or WORKDAY_QUERIES
LINKEDIN_QUERIES = _S.get("linkedin_queries") or LINKEDIN_QUERIES
TARGET = re.compile("|".join(_S.get("target_keywords") or ["a^"]), re.I)


def main():
    companies = json.load(open(ROOT / "scan/companies.json"))["companies"]
    applied = json.load(open(ROOT / "data/applied.json"))["applied"]
    seen = json.load(open(ROOT / "data/seen.json"))
    pending = json.load(open(ROOT / "queue/pending.json"))
    (ROOT / "queue/jobs").mkdir(parents=True, exist_ok=True)
    status, added = {}, []

    def blocked(company, title):
        for a in applied:
            if norm(a["company"]) == norm(company) and (a["title"] == "*" or norm(a["title"]) in norm(title) or norm(title) in norm(a["title"])):
                return True
        never = [norm(x) for x in PROFILE['search'].get('never_companies', [])]
        return any(n and n in norm(company) for n in never)

    for c in companies:
        try:
            c["_seen"] = seen
            jobs = list(FETCH[c["ats"]](c))
            c.pop("_seen", None)
            prefix = {"google": "gg-", "apple": "ap-", "meta": "mt-"}.get(c["ats"])
            if prefix and not any(k.startswith(prefix) for k in seen):
                # First Google/Apple/Meta scan: record the current board as seen instead of queueing all of it.
                for j in jobs:
                    seen[j["id"]] = NOW.isoformat()
                status[c["name"]] = {"ok": True, "jobs": len(jobs), "seeded": True}
                continue
            status[c["name"]] = {"ok": True, "jobs": len(jobs)}
        except Exception as e:  # bad token or API change
            status[c["name"]] = {"ok": False, "error": str(e)[:200]}
            continue
        for j in jobs:
            if j["id"] in seen:
                continue
            seen[j["id"]] = NOW.isoformat()
            t = j["title"]
            cname = j.get("company") or c["name"]
            if not any(re.search(p, t, re.I) for p in INCLUDE) or any(re.search(p, t, re.I) for p in EXCLUDE):
                continue
            window = max(WINDOW_HOURS, 48) if c.get("priority") else WINDOW_HOURS
            if j["posted"] and (NOW - j["posted"]).total_seconds() > window * 3600:
                continue
            if blocked(cname, t):
                continue
            key = "k:" + norm(cname) + "|" + norm(t)
            if key in seen:
                continue
            seen[key] = NOW.isoformat()
            if j.get("_detail_html"):
                try:
                    req = urllib.request.Request(j["_detail_html"], headers={"User-Agent": "Mozilla/5.0 job-pipeline"})
                    pg = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
                    body = re.search(r'class="jobdescription"[^>]*>(.*?)</span>\s*</div>', pg, re.S)
                    j["text"] = strip_html(body.group(1) if body else pg)[:30000]
                except Exception:
                    pass
            if j.get("_detail"):
                try:
                    dd = get(j["_detail"])["jobPostingInfo"]
                    j["text"] = strip_html(dd.get("jobDescription", ""))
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
                if not any(re.search(p, t, re.I) for p in INCLUDE) or any(re.search(p, t, re.I) for p in EXCLUDE) \
                        or blocked(cname, t):
                    continue
            pay = max_pay(j["text"][:20000])
            if pay is not None and pay < PAY_FLOOR:
                continue
            traps = sorted({m.group(0) for m in AI_TRAP.finditer(j["text"])})
            item = {"priority": bool(c.get("priority")), "odds_target": bool(c.get("target") and c["ats"] != "linkedin") or bool(TARGET.search(cname + " " + t)), "ai_instruction_flags": traps, "id": j["id"], "company": cname, "source": c["name"], "title": t, "url": j["url"],
                    "location": j["location"], "posted": j["posted"].isoformat() if j["posted"] else None,
                    "pay_max_seen": pay, "pay_unknown": pay is None, "found": NOW.isoformat()}
            (ROOT / f"queue/jobs/{j['id']}.md").write_text(
                f"# {t}\n{cname} | {j['location']}\n{j['url']}\nPosted: {item['posted']}\n\n{j['text'][:30000]}\n")
            pending.append(item)
            added.append(item)

    json.dump(seen, open(ROOT / "data/seen.json", "w"), indent=0)
    json.dump(pending, open(ROOT / "queue/pending.json", "w"), indent=1)
    json.dump({"scanned_at": NOW.isoformat(), "window_hours": WINDOW_HOURS, "new_matches": len(added),
               "companies": status}, open(ROOT / "data/scan_status.json", "w"), indent=1)
    bad = [k for k, v in status.items() if not v["ok"]]
    print(f"{len(added)} new matches; {len(bad)} boards failed: {', '.join(bad)}")
    for a in added:
        print(f"+ {a['company']} | {a['title']} | {a['location']} | {a['url']}")


if __name__ == "__main__":
    main()
