"""Pull live numbers from GitHub into scripts/stats.json. Stdlib only."""
import datetime as dt
import json
import math
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from config import USER, LEETCODE, CODEFORCES

TOK = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
OUT = os.path.join(os.path.dirname(__file__), "stats.json")


def req(url, data=None, headers=None, raw=False):
    h = {"User-Agent": "profile-builder"}
    if TOK and "api.github.com" in url:
        h["Authorization"] = f"Bearer {TOK}"
    if headers:
        h.update(headers)
    r = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(r, timeout=30) as f:
        body = f.read().decode("utf-8", "replace")
    return body if raw else json.loads(body)


def days_graphql():
    q = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{"
         "weeks{contributionDays{date contributionCount}}}}}}")
    d = req("https://api.github.com/graphql",
            data=json.dumps({"query": q, "variables": {"u": USER}}).encode(),
            headers={"Content-Type": "application/json"})
    weeks = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [{"date": x["date"], "count": x["contributionCount"]} for w in weeks for x in w["contributionDays"]]


def days_scrape():
    page = req(f"https://github.com/users/{USER}/contributions", raw=True)
    tips = {m.group(1): m.group(2) for m in re.finditer(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>(.*?)</tool-tip>', page, re.S)}
    out = []
    for m in re.finditer(r"<td\b([^>]*)>", page):
        a = m.group(1)
        d = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', a)
        if not d:
            continue
        i = re.search(r'\bid="([^"]+)"', a)
        lvl = re.search(r'data-level="(\d)"', a)
        tip = tips.get(i.group(1), "") if i else ""
        n = re.match(r"\s*(\d+)\s+contribution", tip)
        count = int(n.group(1)) if n else (0 if tip.strip().startswith("No") else [0, 2, 5, 9, 14][int(lvl.group(1)) if lvl else 0])
        out.append({"date": d.group(1), "count": count})
    return sorted(out, key=lambda x: x["date"])



def strip(t):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t)).strip()


def scrape_repos():
    """Fallback when the REST API is rate-limited: read the public repositories tab."""
    out = []
    for page in (1, 2, 3):
        h = req(f"https://github.com/{USER}?tab=repositories&page={page}", raw=True)
        chunks = h.split('itemprop="owns"')[1:]
        if not chunks:
            break
        for c in chunks:
            n = re.search(r'itemprop="name codeRepository"[^>]*>\s*([^<\s]+)', c)
            if not n:
                continue
            d = re.search(r'itemprop="description"[^>]*>(.*?)</p>', c, re.S)
            l = re.search(r'itemprop="programmingLanguage">([^<]+)', c)
            st = re.search(r'/stargazers"[^>]*>(.*?)</a>', c, re.S)
            fk = re.search(r'/forks"[^>]*>(.*?)</a>', c, re.S)
            num = lambda m: int(re.sub(r"\D", "", strip(m.group(1))) or 0) if m else 0
            out.append({"name": n.group(1), "desc": strip(d.group(1)) if d else "", "lang": l.group(1) if l else "",
                        "stars": num(st), "forks": num(fk), "url": f"https://github.com/{USER}/{n.group(1)}",
                        "home": "", "pushed": "", "fork": "Forked from" in c, "size": 100})
    return out


def coding():
    out = {}
    try:
        q = "query($u:String!){matchedUser(username:$u){submitStatsGlobal{acSubmissionNum{difficulty count}}}}"
        d = req("https://leetcode.com/graphql", data=json.dumps({"query": q, "variables": {"u": LEETCODE}}).encode(),
                headers={"Content-Type": "application/json", "Referer": "https://leetcode.com"})
        rows = d["data"]["matchedUser"]["submitStatsGlobal"]["acSubmissionNum"]
        out["leetcode"] = {r["difficulty"].lower(): r["count"] for r in rows}
    except Exception as e:
        print("leetcode failed:", e, file=sys.stderr)
    try:
        d = req(f"https://codeforces.com/api/user.info?handles={CODEFORCES}")["result"][0]
        out["codeforces"] = {k: d.get(k) for k in ("rating", "maxRating", "rank", "maxRank")}
    except Exception as e:
        print("codeforces failed:", e, file=sys.stderr)
    return out


def streaks(days):
    today = dt.date.today()
    counts = {dt.date.fromisoformat(d["date"]): d["count"] for d in days}
    best = run = 0
    for d in sorted(counts):
        run = run + 1 if counts[d] > 0 else 0
        best = max(best, run)
    cur, d = 0, today
    if counts.get(d, 0) == 0:
        d -= dt.timedelta(days=1)
    while counts.get(d, 0) > 0:
        cur += 1
        d -= dt.timedelta(days=1)
    return cur, best


def main():
    stats = {}
    if os.path.exists(OUT):
        stats = json.load(open(OUT))
    try:
        u = req(f"https://api.github.com/users/{USER}")
        repos = []
        page = 1
        while True:
            chunk = req(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner&sort=pushed&page={page}")
            repos += chunk
            if len(chunk) < 100:
                break
            page += 1
        slim = [{"name": r["name"], "desc": r["description"] or "", "lang": r["language"] or "",
                 "stars": r["stargazers_count"], "forks": r["forks_count"], "url": r["html_url"],
                 "home": r.get("homepage") or "", "pushed": r["pushed_at"], "created": r["created_at"], "fork": r["fork"],
                 "size": r["size"]} for r in repos]
        user = {"name": u.get("name") or USER, "followers": u["followers"], "following": u["following"],
                "repos": u["public_repos"], "created": u["created_at"][:10]}
    except Exception as e:
        print("REST API unavailable, scraping instead:", e, file=sys.stderr)
        try:
            slim = scrape_repos()
            home = req(f"https://github.com/{USER}", raw=True)
            fo = re.search(r">\s*([\d.,k]+)\s*</span>\s*followers", home)
            user = {"name": USER, "followers": int(re.sub(r"\D", "", fo.group(1))) if fo else 0, "following": 0,
                    "repos": len(slim), "created": ""}
        except Exception as e2:
            print("scrape failed:", e2, file=sys.stderr)
            slim, user = stats.get("repos", []), stats.get("user", {})
    if slim:
        langs = {}
        own = [r for r in slim if not r["fork"]][:25]
        for r in own:
            try:
                for k, v in req(f"https://api.github.com/repos/{USER}/{r['name']}/languages").items():
                    langs[k] = langs.get(k, 0) + v
            except Exception:
                if r["lang"]:
                    langs[r["lang"]] = langs.get(r["lang"], 0) + max(r["size"], 1) * 100
        stats.update(user=user, repos=slim, langs=langs, stars=sum(r["stars"] for r in slim))
    days = []
    for fn in (days_graphql, days_scrape):
        try:
            days = fn()
            if days:
                break
        except Exception as e:
            print(fn.__name__, "failed:", e, file=sys.stderr)
    if days:
        days = days[-371:]
        cur, best = streaks(days)
        stats.update(days=days, year_total=sum(d["count"] for d in days[-365:]), streak=cur, best_streak=best)
    c = coding()
    if c:
        stats["coding"] = c
    stats["updated"] = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None).isoformat(timespec="minutes") + "Z"
    json.dump(stats, open(OUT, "w"), indent=1)
    print("ok:", {k: (v if not isinstance(v, (list, dict)) else len(v)) for k, v in stats.items()})


if __name__ == "__main__":
    main()
