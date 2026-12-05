"""Redraw every panel and button from scripts/stats.json, then rewrite README.md."""
import datetime as dt
import html as _html
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import config as K
from design import C, MONO, SANS, W, T, esc, svg, window, wrap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
os.makedirs(os.path.join(OUT, "btn"), exist_ok=True)
S = json.load(open(os.path.join(os.path.dirname(__file__), "stats.json")))
U = S.get("user", {})
DAYS = S.get("days", [])


def save(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


def clean(s):
    s = _html.unescape(s or "")
    s = re.sub(r"[^\x20-\x7E\u00A0-\u024F\u2010-\u2027]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def hexagon(cx, cy, r, rot=30):
    return " ".join(f"{cx + r*math.cos(math.radians(rot + 60*k)):.1f},{cy + r*math.sin(math.radians(rot + 60*k)):.1f}" for k in range(6))


# ───────────────────────── section headings ─────────────────────────
def section(key, title, sub):
    b = T(6, 34, title, 26, C["text"], "s", weight="800", extra=' letter-spacing="-0.5"')
    b += T(894, 33, sub, 12, C["mute"], anchor="end")
    b += f'<rect class="gr" x="6" y="48" width="888" height="2" rx="1" fill="url(#g1)"/>'
    save(f"sec-{key}.svg", svg(W, 60, b))


# ───────────────────────── banner (neofetch) ─────────────────────────
def banner():
    h = 392
    b = window(0, 0, W, h, f"aniket@{K.HOST}  ~  neofetch")
    cx, cy = 150, 200
    b += f'<g class="sp"><polygon points="{hexagon(cx, cy, 92)}" fill="none" stroke="url(#g1)" stroke-width="2" stroke-dasharray="7 9"/></g>'
    b += f'<polygon points="{hexagon(cx, cy, 70)}" fill="{C["panel2"]}" stroke="{C["border"]}" stroke-width="1.5"/>'
    b += f'<polygon points="{hexagon(cx, cy, 70, 0)}" fill="none" stroke="url(#g2)" stroke-width="1" opacity=".5"/>'
    nodes = [(cx - 44, cy - 20), (cx - 44, cy + 22), (cx, cy - 36), (cx, cy + 38), (cx + 44, cy - 14), (cx + 44, cy + 26)]
    for i, (x1, y1) in enumerate(nodes[:4]):
        for (x2, y2) in nodes[4:]:
            b += f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{C["violet"]}" stroke-opacity=".28"/>'
    for i, (x, y) in enumerate(nodes):
        b += f'<circle cx="{x}" cy="{y}" r="3.5" fill="{[C["cyan"], C["violet"], C["pink"]][i % 3]}" class="pu" style="animation-delay:{i*.3}s"/>'
    b += T(cx, cy + 12, "AM", 38, "url(#g1)", "s", "middle", "800", extra=' letter-spacing="1"')
    b += T(cx, 318, K.NAME, 20, C["text"], "s", "middle", "800", extra=' letter-spacing="-0.3"')
    b += T(cx, 340, "ml · data · interfaces", 12, C["mute"], anchor="middle")

    x0, y0, step = 320, 84, 24
    kx, vx = x0, x0 + 86
    b += T(x0, y0, "aniket", 17, C["cyan"], weight="700", delay=0.1)
    b += T(x0 + 62, y0, "@", 17, C["mute"], delay=0.1)
    b += T(x0 + 74, y0, K.HOST, 17, C["violet"], weight="700", delay=0.1)
    b += f'<path d="M{x0} {y0+10}H{x0+250}" stroke="{C["border"]}" stroke-dasharray="3 4"/>'
    rows = [
        ("Role", K.ROLE),
        ("Degree", K.DEGREES[0]),
        ("Also", K.DEGREES[1]),
        ("Stack", K.STACK_LINE),
        ("GitHub", f'{U.get("repos", 0)} repos · {S.get("stars", 0)} stars · {U.get("followers", 0)} followers'),
        ("Streak", f'{S.get("streak", 0)} days now · {S.get("best_streak", 0)} best'),
        ("Year", f'{S.get("year_total", 0):,} contributions'),
        ("Training", K.NOW_LINE),
    ]
    if U.get("created"):
        rows.insert(7, ("Since", f'on GitHub from {U["created"][:4]}'))
    for i, (k, v) in enumerate(rows):
        y = y0 + 34 + i * step
        b += T(kx, y, k, 14, C["amber"], weight="700", delay=0.25 + i * 0.12)
        b += T(vx, y, v, 14, C["text"], delay=0.25 + i * 0.12)
    sy = y0 + 34 + len(rows) * step - 6
    for i, col in enumerate([C["red"], C["amber"], C["green"], C["cyan"], C["blue"], C["violet"], C["pink"], C["text"]]):
        b += f'<rect x="{x0 + i*30}" y="{sy}" width="26" height="14" rx="3" fill="{col}" opacity=".9"/>'
    b += T(x0, h - 22, "$", 14, C["green"], weight="700")
    b += T(x0 + 16, h - 22, K.TAGLINE, 14, C["text"])
    b += f'<rect class="bl" x="{x0 + 24 + len(K.TAGLINE) * 8.4}" y="{h-35}" width="8" height="15" fill="{C["cyan"]}"/>'
    save("banner.svg", svg(W, h, b))


# ───────────────────────── marquee ─────────────────────────
def marquee(name, items, h=40):
    txt = "   ✦   ".join(items) + "   ✦   "
    tw = len(txt) * 7.9
    reps = max(2, int(W / tw) + 2)
    body = "".join(T(i * tw, 25, txt, 13, C["mute"], extra=' xml:space="preserve"') for i in range(reps))
    css = f"@keyframes mq{{to{{transform:translateX(-{tw:.0f}px)}}}} .mq{{animation:mq {max(20, tw/40):.0f}s linear infinite}}"
    clip = f'<clipPath id="c"><rect width="{W}" height="{h}"/></clipPath>'
    b = f'<g clip-path="url(#c)"><g class="mq">{body}</g></g>'
    b += f'<path d="M0 .5H{W}M0 {h-.5}H{W}" stroke="{C["border"]}"/>'
    save(name, svg(W, h, b, defs=clip, css=css))


# ───────────────────────── HUD ─────────────────────────
def hud():
    h = 124
    yt = S.get("year_total", 0)
    lvl = max(1, int(math.sqrt(yt)))
    xp, need = yt - lvl * lvl, (lvl + 1) ** 2 - lvl * lvl
    tiles = [
        ("level", f"{lvl}", C["cyan"], "from this year's commits"),
        ("streak", f'{S.get("streak", 0)}d', C["amber"], f'best run {S.get("best_streak", 0)} days'),
        ("xp to next", f"{xp}/{need}", C["violet"], None),
        ("repositories", f'{U.get("repos", 0)}', C["pink"], f'{S.get("stars", 0)} stars earned'),
        ("followers", f'{U.get("followers", 0)}', C["green"], "people watching"),
    ]
    b = ""
    for i, (lab, val, col, sub) in enumerate(tiles):
        x = 6 + i * 180
        b += f'<rect x="{x+.5}" y=".5" width="168" height="{h-1}" rx="12" fill="{C["panel"]}" stroke="{C["border"]}"/>'
        b += f'<rect x="{x+16}" y="0" width="36" height="3" rx="1.5" fill="{col}"/>'
        b += T(x + 16, 30, lab, 12, C["mute"])
        b += T(x + 16, 72, val, 34, col, "s", weight="800", delay=0.1 * i, extra=' letter-spacing="-1"')
        if sub:
            b += T(x + 16, 100, sub, 11, C["dim"])
        else:
            b += f'<rect x="{x+16}" y="92" width="136" height="8" rx="4" fill="{C["panel2"]}"/>'
            b += f'<rect class="gr" x="{x+16}" y="92" width="{136*xp/need:.0f}" height="8" rx="4" fill="url(#g2)"/>'
    save("hud.svg", svg(W, h, b))


# ───────────────────────── about (code) ─────────────────────────
def about():
    kw, st, fn, pu, nm, dm = C["pink"], C["green"], C["amber"], C["mute"], C["text"], C["dim"]
    lines = [
        [("from ", kw), ("dataclasses ", nm), ("import ", kw), ("dataclass", nm)],
        [],
        [("@dataclass", fn)],
        [("class ", kw), ("Aniket", C["cyan"]), (":", pu)],
        [("    role", nm), (": ", pu), ("str ", C["violet"]), ("= ", pu), (f'"{K.ROLE.replace(" · ", " & ")}"', st)],
        [("    degrees", nm), (": ", pu), ("tuple ", C["violet"]), ("= ", pu), (f'("{K.DEGREES[0].replace(" · ", " @ ")}",', st)],
        [("               ", nm), (f'"{K.DEGREES[1].replace(" · ", " @ ")}")', st)],
        [("    training", nm), (": ", pu), ("tuple ", C["violet"]), ("= ", pu), ('("DSA", "Python", "Java")', st)],
        [("    wants", nm), (": ", pu), ("tuple ", C["violet"]), ("= ", pu), ('("collaborators", "open source", "hard problems")', st)],
        [("    fun_fact", nm), (": ", pu), ("str ", C["violet"]), ("= ", pu), ('"plays guitar between training runs"', st)],
    ]
    cw, ls, top = 8.4, 24, 74
    h = top + len(lines) * ls + 22
    b = window(0, 0, W, h, "about.py")
    for i, segs in enumerate(lines):
        y = top + i * ls
        b += T(34, y, str(i + 1), 12, dm, anchor="end", delay=0.08 * i)
        x = 52
        for txt, col in segs:
            b += T(x, y, txt, 14, col, delay=0.08 * i, extra=' xml:space="preserve"')
            x += len(txt) * cw
    save("about.svg", svg(W, h, b))


# ───────────────────────── training cards ─────────────────────────
def training():
    h = 128
    b = ""
    for i, (name, desc, col) in enumerate(K.TRAINING):
        x = 6 + i * 303
        b += f'<rect x="{x+.5}" y=".5" width="288" height="{h-1}" rx="12" fill="{C["panel"]}" stroke="{C["border"]}"/>'
        b += f'<g clip-path="url(#t{i})"><rect class="sw" x="{x}" y="0" width="120" height="3" fill="{col}" style="animation-delay:{i*.5}s"/></g>'
        b += f'<defs><clipPath id="t{i}"><rect x="{x+10}" y="0" width="268" height="3"/></clipPath></defs>'
        b += T(x + 20, 44, name, 24, col, "s", weight="800", extra=' letter-spacing="-0.4"')
        b += f'<circle class="pu" cx="{x+20}" cy="{h-22}" r="4" fill="{C["green"]}"/>'
        b += T(x + 32, h - 18, "in training", 11, C["green"])
        for j, ln in enumerate(wrap(desc, 36)):
            b += T(x + 20, 70 + j * 18, ln, 12, C["mute"])
    save("training.svg", svg(W, h, b))


# ───────────────────────── skill graph ─────────────────────────
def skills():
    h = 478
    b = window(0, 0, W, h, "skills.graph  ·  data flows left to right")
    cxs = [115, 335, 555, 775]
    pw, ph, gap, cy0 = 150, 34, 58, 262
    pos = []
    for li, (_, col, items) in enumerate(K.LAYERS):
        n = len(items)
        pos.append([(cxs[li], cy0 + (j - (n - 1) / 2) * gap) for j in range(n)])
    for li in range(len(K.LAYERS) - 1):
        col = K.LAYERS[li][1]
        for (x1, y1) in pos[li]:
            for (x2, y2) in pos[li + 1]:
                xa, xb = x1 + pw / 2, x2 - pw / 2
                xm = (xa + xb) / 2
                b += f'<path d="M{xa} {y1}C{xm} {y1} {xm} {y2} {xb} {y2}" fill="none" stroke="{col}" stroke-opacity=".13"/>'
        n1, n2 = len(pos[li]), len(pos[li + 1])
        for k in range(3):
            i, j = (k * 2) % n1, (k * 3 + li) % n2
            (x1, y1), (x2, y2) = pos[li][i], pos[li + 1][j]
            xa, xb = x1 + pw / 2, x2 - pw / 2
            xm = (xa + xb) / 2
            b += (f'<path class="fl" d="M{xa} {y1}C{xm} {y1} {xm} {y2} {xb} {y2}" fill="none" stroke="{col}" '
                  f'stroke-width="1.8" stroke-linecap="round" style="animation-delay:{(k*.45+li*.2):.2f}s"/>')
    for li, (title, col, items) in enumerate(K.LAYERS):
        b += T(cxs[li], 72, title, 15, col, "s", "middle", "800")
        for j, (name, learning) in enumerate(items):
            x, y = pos[li][j]
            dash = ' stroke-dasharray="4 4"' if learning else ""
            b += f'<rect x="{x-pw/2}" y="{y-ph/2}" width="{pw}" height="{ph}" rx="10" fill="{C["panel2"]}" stroke="{col}" stroke-opacity="{.55 if learning else .9}"{dash}/>'
            b += f'<circle cx="{x-pw/2+16}" cy="{y}" r="4" fill="{col}" class="{"pu" if learning else ""}" opacity="{.5 if learning else 1}"/>'
            b += T(x + 6, y + 5, name, 13, C["mute"] if learning else C["text"], anchor="middle")
    ly = h - 26
    b += f'<rect x="40" y="{ly-11}" width="30" height="16" rx="5" fill="{C["panel2"]}" stroke="{C["mute"]}"/>' + T(80, ly + 2, "used in projects", 12, C["mute"])
    b += f'<rect x="220" y="{ly-11}" width="30" height="16" rx="5" fill="{C["panel2"]}" stroke="{C["mute"]}" stroke-dasharray="4 4"/>' + T(260, ly + 2, "in training", 12, C["mute"])
    save("skills.svg", svg(W, h, b))


# ───────────────────────── projects ─────────────────────────
def pick_repos(n=6):
    me = K.USER.lower()
    repos = [r for r in S.get("repos", []) if not r["fork"] and r["name"].lower() != me and r["name"] not in K.EXCLUDE]
    pinned = [r for name in K.PINNED for r in repos if r["name"] == name]
    rest = [r for r in repos if r not in pinned]
    rest.sort(key=lambda r: (-(r["stars"] * 5 + r["forks"] * 3 + (4 if r["desc"] else 0) + (2 if r["lang"] else 0)),))
    return (pinned + rest)[:n]


LANG_COL = {"Python": "#60a5fa", "Jupyter Notebook": "#fb923c", "JavaScript": "#fbbf24", "TypeScript": "#38bdf8",
            "HTML": "#f472b6", "CSS": "#a78bfa", "Java": "#f87171", "C++": "#34d399", "C": "#94a3b8", "PHP": "#818cf8"}


def projects():
    repos = pick_repos(6)
    rows = math.ceil(len(repos) / 2)
    ch, h = 118, math.ceil(len(repos) / 2) * 130
    b = ""
    for i, r in enumerate(repos):
        x, y = 6 + (i % 2) * 450, (i // 2) * 130
        col = LANG_COL.get(r["lang"], C["mute"])
        b += f'<a href="{esc(r["url"])}"><rect x="{x+.5}" y="{y+.5}" width="437" height="{ch}" rx="12" fill="{C["panel"]}" stroke="{C["border"]}"/></a>'
        b += f'<rect x="{x+.5}" y="{y+16}" width="3" height="28" rx="1.5" fill="{col}"/>'
        name = clean(r["name"].replace("-", " ").replace("_", " "))
        b += T(x + 20, y + 36, name[:34] + ("…" if len(name) > 34 else ""), 17, C["text"], "s", weight="700", delay=0.08 * i)
        desc = clean(r["desc"]) or "Notebook-first experiments and learning notes."
        for j, ln in enumerate(wrap(desc, 58)):
            b += T(x + 20, y + 62 + j * 18, ln, 12, C["mute"], delay=0.08 * i)
        fy = y + ch - 16
        if r["lang"]:
            b += f'<circle cx="{x+24}" cy="{fy-4}" r="5" fill="{col}"/>' + T(x + 36, fy, r["lang"], 12, C["text"])
        b += T(x + 417, fy, f'★ {r["stars"]}   ⑂ {r["forks"]}', 12, C["mute"], anchor="end")
    save("projects.svg", svg(W, h - 12, b))


# ───────────────────────── activity: curve + heatmap ─────────────────────────
LV = ["#141b36", "#164e63", "#0e7490", "#22d3ee", "#a5f3fc"]


def activity():
    if not DAYS:
        return
    h = 372
    b = window(0, 0, W, h, "git log --since='1 year ago'")
    dates = [dt.date.fromisoformat(d["date"]) for d in DAYS]
    first = dates[0] - dt.timedelta(days=(dates[0].weekday() + 1) % 7)
    mx = max(d["count"] for d in DAYS) or 1
    weeks = {}
    for d, dd in zip(DAYS, dates):
        wi = (dd - first).days // 7
        weeks.setdefault(wi, []).append((dd, d["count"]))
    nw = max(weeks) + 1
    px, pitch = 62, (W - 62 - 30) / nw
    total = sum(d["count"] for d in DAYS[-365:])
    best = max(DAYS, key=lambda d: d["count"])
    active = sum(1 for d in DAYS[-365:] if d["count"] > 0)
    for i, (lab, val, col) in enumerate([("contributions", f"{total:,}", C["cyan"]), ("active days", f"{active}", C["violet"]),
                                          ("best day", f'{best["count"]}', C["pink"]), ("longest streak", f'{S.get("best_streak", 0)}d', C["amber"])]):
        b += T(34 + i * 210, 76, val, 28, col, "s", weight="800", extra=' letter-spacing="-0.8"')
        b += T(34 + i * 210, 94, lab, 11, C["mute"])
    wt = [sum(c for _, c in weeks.get(i, [])) for i in range(nw)]
    wm = max(wt) or 1
    cy_base, ch = 190, 62
    pts = [(px + i * pitch + 6, cy_base - ch * wt[i] / wm) for i in range(nw)]
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(1, len(pts)):
        mx_, my_ = (pts[i - 1][0] + pts[i][0]) / 2, (pts[i - 1][1] + pts[i][1]) / 2
        d += f" Q{pts[i-1][0]:.1f} {pts[i-1][1]:.1f} {mx_:.1f} {my_:.1f}"
    d += f" T{pts[-1][0]:.1f} {pts[-1][1]:.1f}"
    b += f'<path d="{d} L{pts[-1][0]:.1f} {cy_base} L{pts[0][0]:.1f} {cy_base}Z" fill="url(#g3)" class="fi" style="animation-delay:1s"/>'
    b += f'<path d="{d}" pathLength="1" class="dr" fill="none" stroke="url(#g1)" stroke-width="2.2" stroke-linecap="round"/>'
    b += f'<path d="M{px} {cy_base}H{W-30}" stroke="{C["border"]}"/>'
    gy = 238
    for wi in range(nw):
        for dd, c in weeks.get(wi, []):
            row = (dd.weekday() + 1) % 7
            lvl = 0 if c == 0 else min(4, 1 + int(3.999 * c / mx))
            b += (f'<rect x="{px + wi*pitch:.1f}" y="{gy + row*15}" width="{pitch-3:.1f}" height="12" rx="3" fill="{LV[lvl]}" '
                  f'class="fi" style="animation-delay:{wi*0.025:.2f}s"/>')
        if wi in weeks and any(dd.day <= 7 and dd.weekday() == 6 for dd, _ in weeks[wi]):
            m = [dd for dd, _ in weeks[wi] if dd.day <= 7][0]
            b += T(px + wi * pitch, gy - 8, m.strftime("%b"), 11, C["mute"])
    for r, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        b += T(34, gy + r * 15 + 10, lab, 10, C["dim"])
    lx = W - 30 - 5 * 17 - 70
    b += T(lx, h - 18, "less", 11, C["mute"], anchor="end")
    for i, col in enumerate(LV):
        b += f'<rect x="{lx + 8 + i*17}" y="{h-29}" width="13" height="13" rx="3" fill="{col}"/>'
    b += T(lx + 8 + 5 * 17 + 4, h - 18, "more", 11, C["mute"])
    save("activity.svg", svg(W, h, b))


# ───────────────────────── languages ─────────────────────────
def languages():
    langs = sorted(S.get("langs", {}).items(), key=lambda kv: -kv[1])
    if not langs:
        return
    tot = sum(v for _, v in langs)
    top, other = langs[:7], sum(v for _, v in langs[7:])
    if other:
        top.append(("Other", other))
    pal = [C["blue"], C["violet"], C["pink"], C["cyan"], C["amber"], C["green"], C["red"], C["mute"]]
    rows = math.ceil(len(top) / 4)
    h = 128 + rows * 30
    b = window(0, 0, W, h, "languages.top  ·  share of code across public repos")
    x, bw = 30, W - 60
    b += f'<clipPath id="lb"><rect x="{x}" y="64" width="{bw}" height="16" rx="8"/></clipPath><g clip-path="url(#lb)">'
    for i, (n, v) in enumerate(top):
        w = bw * v / tot
        col = LANG_COL.get(n, pal[i % len(pal)]) if n != "Other" else C["dim"]
        b += f'<rect class="gr" x="{x:.1f}" y="64" width="{w+1:.1f}" height="16" fill="{col}" style="animation-delay:{i*.12}s"/>'
        x += w
    b += "</g>"
    for i, (n, v) in enumerate(top):
        col = LANG_COL.get(n, pal[i % len(pal)]) if n != "Other" else C["dim"]
        lx, ly = 34 + (i % 4) * 214, 118 + (i // 4) * 30
        b += f'<circle cx="{lx}" cy="{ly-4}" r="5" fill="{col}"/>' + T(lx + 14, ly, n, 13, C["text"]) + T(lx + 192, ly, f"{100*v/tot:.1f}%", 13, C["mute"], anchor="end")
    save("languages.svg", svg(W, h, b))


# ───────────────────────── buttons ─────────────────────────
def button(key, label, col):
    w = int(48 + len(label) * 8.4)
    b = f'<rect x=".5" y=".5" width="{w-1}" height="39" rx="10" fill="{C["panel"]}" stroke="{C["border"]}"/>'
    b += f'<rect x="14" y="14" width="12" height="12" rx="3" fill="{col}"/>'
    b += T(36, 25, label, 13.5, C["text"], "s", weight="600")
    save(f"btn/{key}.svg", svg(w, 40, b))
    return w


# ───────────────────────── footer ─────────────────────────
def footer():
    h = 190
    b = window(0, 0, W, h, "contact.sh")
    b += T(34, 98, "Let's build something useful.", 40, "url(#g1)", "s", weight="800", extra=' letter-spacing="-1.2"')
    b += T(34, 128, "Open to collaborating on ML, data and open-source work.", 14, C["mute"])
    b += T(34, 158, K.EMAIL, 14, C["cyan"])
    for i in range(22):
        hh = 16 + (i * 37 % 40)
        b += (f'<rect class="eq" x="{W-34-22*10+i*10}" y="{h-30-hh}" width="5" height="{hh}" rx="2.5" fill="{[C["cyan"], C["violet"], C["pink"]][i % 3]}" '
              f'style="animation-delay:{(i*.11)%1.3:.2f}s;animation-duration:{1+(i%5)*.18:.2f}s"/>')
    save("footer.svg", svg(W, h, b))


# ───────────────────────── README ─────────────────────────
def readme():
    v = dt.date.today().strftime("%Y%m%d")
    rows = ["| Project | What it is | Language |", "|---|---|---|"]
    for r in pick_repos(12):
        d = clean(r["desc"]) or "-"
        rows.append(f'| [**{clean(r["name"])}**]({r["url"]}) | {d[:140]} | {r["lang"] or "-"} |')
    top = pick_repos(2) + [{"name": "my repos", "url": f"https://github.com/{K.USER}?tab=repositories"}] * 2
    vote = "&nbsp;".join(
        f'<a href="https://github.com/{K.USER}/{K.USER}/issues/new?title=vote%3A+{k}&amp;body=Just+press+Submit.+A+bot+counts+your+vote+and+closes+this+issue."><img src="./assets/btn/vote-{k}.svg?v={v}" alt="Vote: {esc(l)}" /></a>'
        for k, l in K.VOTES)
    coding_img = f'<img src="./assets/coding.svg?v={v}" width="100%" alt="LeetCode and Codeforces stats" />' if os.path.exists(os.path.join(OUT, "coding.svg")) else ""
    tpl = open(os.path.join(os.path.dirname(__file__), "README.template.md"), encoding="utf-8").read()
    for k, val in {"{{V}}": v, "{{CODEX}}": "\n".join(rows), "{{LINKS}}": btn_html(K.LINKS), "{{CODING}}": btn_html(K.CODING),
                   "{{VOTES}}": vote, "{{CODING_PANEL}}": coding_img, "{{COMPANION}}": K.COMPANION,
                   "{{TOP1}}": f'[{clean(top[0]["name"])}]({top[0]["url"]})', "{{TOP2}}": f'[{clean(top[1]["name"])}]({top[1]["url"]})',
                   "{{EMAIL}}": K.EMAIL, "{{SITE}}": K.SITE}.items():
        tpl = tpl.replace(k, val)
    open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8").write(tpl)


def btn_html(items):
    v = dt.date.today().strftime("%Y%m%d")
    return "&nbsp;".join(f'<a href="{esc(u)}"><img src="./assets/btn/{k}.svg?v={v}" alt="{esc(l)}" /></a>' for k, l, u, _ in items)


# ═════════════════════════ story layer: chapters, city, orbit, companion, trophies, quests ═════════════════════════
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII"]


def star(cx, cy, ro, ri):
    pts = []
    for k in range(10):
        r = ro if k % 2 == 0 else ri
        a = math.radians(-90 + 36 * k)
        pts.append(f"{cx + r*math.cos(a):.1f},{cy + r*math.sin(a):.1f}")
    return " ".join(pts)


def art(i):
    if i == 1:
        return (f'<polygon points="{hexagon(32, 32, 24)}" fill="none" stroke="url(#g1)" stroke-width="2.4"/>'
                f'<polygon points="{hexagon(32, 32, 13, 0)}" fill="none" stroke="url(#g2)" stroke-width="1.6"/>'
                f'<circle cx="32" cy="32" r="4.5" fill="{C["cyan"]}" class="pu"/>')
    if i == 2:
        g = ""
        for k, (y, w) in enumerate([(10, 44), (26, 32), (42, 20)]):
            g += f'<rect x="{32-w/2}" y="{y}" width="{w}" height="10" rx="4" fill="none" stroke="{[C["cyan"], C["violet"], C["pink"]][k]}" stroke-width="2"/>'
        return g
    if i == 3:
        return T(32, 41, "</>", 26, "url(#g1)", anchor="middle", weight="700")
    if i == 4:
        return "".join(f'<rect class="ri" x="{12+k*13}" y="{50-h}" width="9" height="{h}" rx="2" fill="{[C["cyan"], C["violet"], C["pink"], C["amber"]][k]}" style="animation-delay:{k*.15}s"/>'
                       for k, h in enumerate([20, 34, 26, 42]))
    if i == 5:
        return f'<polygon points="{star(32, 33, 25, 11)}" fill="none" stroke="{C["amber"]}" stroke-width="2.4" stroke-linejoin="round"/><circle cx="32" cy="33" r="4" fill="{C["amber"]}" class="pu"/>'
    if i == 6:
        return "".join(f'<circle cx="32" cy="32" r="{r}" fill="none" stroke="{c}" stroke-width="2"/>' for r, c in [(24, C["violet"]), (15, C["pink"])]) + \
               f'<circle cx="32" cy="32" r="5" fill="{C["red"]}" class="pu"/><path d="M32 2V14M32 50V62M2 32H14M50 32H62" stroke="{C["mute"]}" stroke-width="2"/>'
    return "".join(f'<rect class="eq" x="{14+k*13}" y="{16}" width="8" height="34" rx="4" fill="{[C["cyan"], C["violet"], C["pink"]][k]}" style="animation-delay:{k*.25}s"/>' for k in range(3))


def chapter(n, title, sub):
    h = 92
    b = f'<rect x="6.5" y="8.5" width="63" height="63" rx="14" fill="{C["panel2"]}" stroke="{C["border"]}"/>'
    b += f'<g transform="translate(7 8)">{art(n)}</g>'
    b += T(88, 30, f"Chapter {ROMAN[n-1]}", 12, C["mute"])
    b += T(88, 62, title, 30, C["text"], "s", weight="800", extra=' letter-spacing="-0.8"')
    b += T(894, 62, sub, 12, C["mute"], anchor="end")
    b += f'<rect class="gr" x="6" y="82" width="888" height="2" rx="1" fill="url(#g1)"/>'
    save(f"chapter{n}.svg", svg(W, h, b))


def calendar():
    if not DAYS:
        return None
    dates = [dt.date.fromisoformat(d["date"]) for d in DAYS]
    first = dates[0] - dt.timedelta(days=(dates[0].weekday() + 1) % 7)
    weeks = {}
    for d, dd in zip(DAYS, dates):
        weeks.setdefault((dd - first).days // 7, []).append((dd, d["count"], (dd.weekday() + 1) % 7))
    return weeks, max(d["count"] for d in DAYS) or 1


CITY = [("#1a2342", "#111833", "#0e1429"), ("#1c6a86", "#12485c", "#0e3a4c"), ("#1593b3", "#0e6a82", "#0b566a"),
        ("#22d3ee", "#1699b0", "#12808f"), ("#a5f3fc", "#5cc3d0", "#49a8b4")]


def city():
    cal = calendar()
    if not cal:
        return
    weeks, mx = cal
    nw = max(weeks) + 1
    a, bb, hmax, s = 13.0, 6.1, 74, 0.84
    ox = W / 2 - (nw - 7) / 2 * a
    oy = hmax + 70
    h = int(oy + (nw + 6) * bb + 44)
    b = window(0, 0, W, h, "city.render  ·  one tower per day, the last 52 weeks")
    best = None
    for wi in range(nw):
        g = ""
        for dd, c, row in sorted(weeks.get(wi, []), key=lambda t: t[2]):
            x, y = ox + (wi - row) * a, oy + (wi + row) * bb
            hh = 1.6 if c == 0 else 5 + (hmax - 5) * (c / mx) ** 0.75
            lvl = 0 if c == 0 else min(4, 1 + int(3.999 * c / mx))
            top, left, right = CITY[lvl]
            ax, ay = a * s, bb * s
            g += f'<polygon points="{x-ax:.1f},{y-hh:.1f} {x:.1f},{y-hh+ay:.1f} {x:.1f},{y+ay:.1f} {x-ax:.1f},{y:.1f}" fill="{left}"/>'
            g += f'<polygon points="{x+ax:.1f},{y-hh:.1f} {x:.1f},{y-hh+ay:.1f} {x:.1f},{y+ay:.1f} {x+ax:.1f},{y:.1f}" fill="{right}"/>'
            g += f'<polygon points="{x:.1f},{y-hh-ay:.1f} {x+ax:.1f},{y-hh:.1f} {x:.1f},{y-hh+ay:.1f} {x-ax:.1f},{y-hh:.1f}" fill="{top}"/>'
            if best is None or c > best[0]:
                best = (c, x, y - hh - ay)
        b += f'<g class="ri" style="animation-delay:{wi*0.035:.2f}s">{g}</g>'
    if best and best[0] > 0:
        c, x, y = best
        b += f'<path d="M{x:.1f} {y:.1f}V{y-26:.1f}" stroke="{C["pink"]}" stroke-width="1.5"/><circle cx="{x:.1f}" cy="{y-28:.1f}" r="3.5" fill="{C["pink"]}" class="pu"/>'
        b += T(min(max(x, 90), W - 90), y - 40, f"best day · {c} contributions", 12, C["pink"], anchor="middle")
    b += T(30, h - 18, f'{S.get("year_total", 0):,} contributions this year · taller means a bigger day', 12, C["mute"])
    save("city.svg", svg(W, h, b))


def orbit():
    langs = sorted(S.get("langs", {}).items(), key=lambda kv: -kv[1])[:6]
    if not langs:
        return
    tot = sum(S["langs"].values())
    cx, cy, h = 300, 232, 440
    b = window(0, 0, W, h, "orbit.sim  ·  languages as planets, sized by share of code")
    b += f'<circle cx="{cx}" cy="{cy}" r="30" fill="url(#g2)"/>' + T(cx, cy + 5, "code", 13, "#0b1020", "s", "middle", "800")
    pal = [C["blue"], C["violet"], C["pink"], C["cyan"], C["amber"], C["green"]]
    for i, (n, v) in enumerate(langs):
        r = 62 + i * 29
        col = LANG_COL.get(n, pal[i % 6])
        pr = 5 + 20 * math.sqrt(v / tot)
        ang = math.radians(i * 67 + 20)
        px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
        b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{C["border"]}" stroke-dasharray="2 5"/>'
        b += (f'<g class="orb" style="transform-origin:{cx}px {cy}px;animation-duration:{26 + i*11}s"><circle cx="{px:.1f}" cy="{py:.1f}" r="{pr:.1f}" fill="{col}"/></g>')
    ly = 108
    for i, (n, v) in enumerate(langs):
        col = LANG_COL.get(n, pal[i % 6])
        y = ly + i * 48
        b += f'<circle cx="590" cy="{y-4}" r="6" fill="{col}"/>' + T(606, y, n, 15, C["text"], "s", weight="700")
        b += T(870, y, f"{100*v/tot:.1f}%", 14, C["mute"], anchor="end")
        b += f'<rect x="606" y="{y+10}" width="264" height="6" rx="3" fill="{C["panel2"]}"/><rect class="gr" x="606" y="{y+10}" width="{264*v/tot:.0f}" height="6" rx="3" fill="{col}" style="animation-delay:{i*.12}s"/>'
    save("orbit.svg", svg(W, h, b))


SPRITE = ["....X....X....", "....XX..XX....", "..XXXXXXXXXX..", ".XBBBBBBBBBBX.", "XBBEEBBBBEEBBX", "XBBEEBBBBEEBBX", "XBBBBBBBBBBBBX",
          "XBBBMMMMMMBBBX", ".XBBBBBBBBBBX.", "..XXXXXXXXXX..", "...XBBBBBBX...", "..XBBBBBBBBX..", "..XBBBBBBBBX..", "..XXX....XXX.."]


def companion():
    st = S.get("streak", 0)
    if st >= 7:
        mood, msg = "hyped", f"{st}-day streak. I feel unstoppable."
    elif st >= 1:
        mood, msg = "focused", f"{st}-day streak. Keep it alive today."
    else:
        mood, msg = "asleep", "Zzz... push a commit to wake me up."
    h = 214
    b = window(0, 0, W, h, f"{K.COMPANION.lower()}.bot  ·  mood follows my commit streak")
    px, ox, oy = 9, 60, 62
    body = {"hyped": C["cyan"], "focused": C["violet"], "asleep": C["dim"]}[mood]
    g = ""
    for r, row in enumerate(SPRITE):
        for c, ch in enumerate(row):
            if ch == ".":
                continue
            if ch == "E" and mood == "asleep":
                if r == 5:
                    g += f'<rect x="{ox+c*px}" y="{oy+r*px}" width="{px}" height="3" fill="{C["mute"]}"/>'
                continue
            col = {"X": "#2f3d6e", "B": body, "E": "#ffffff", "M": "#0b1020"}[ch]
            cls = ' class="blk"' if ch == "E" and mood != "asleep" else ""
            g += f'<rect{cls} x="{ox+c*px}" y="{oy+r*px}" width="{px}" height="{px}" fill="{col}"/>'
    b += f'<g class="bob">{g}</g>'
    if mood == "asleep":
        for k in range(3):
            b += T(ox + 130 + k * 14, oy + 6, "z", 14 + k * 3, C["mute"], "s", cls="zz", extra=f' style="animation-delay:{k*.8}s"')
    bx = 250
    my = 70
    b += f'<path d="M{bx} 92L{bx-14} 104L{bx} 112Z" fill="{C["panel2"]}" stroke="{C["border"]}"/>'
    b += f'<rect x="{bx}" y="64" width="620" height="76" rx="12" fill="{C["panel2"]}" stroke="{C["border"]}"/>'
    b += f'<rect x="{bx+1}" y="72" width="3" height="60" fill="{C["panel2"]}"/>'
    b += T(bx + 22, 94, f"{K.COMPANION} · {mood}", 12, body, weight="700")
    b += T(bx + 22, 122, msg, 17, C["text"], "s", weight="600")
    e = min(1, st / 7)
    b += T(bx, h - 22, "energy", 11, C["mute"])
    b += f'<rect x="{bx+52}" y="{h-31}" width="200" height="8" rx="4" fill="{C["panel2"]}"/><rect class="gr" x="{bx+52}" y="{h-31}" width="{200*e:.0f}" height="8" rx="4" fill="{body}"/>'
    save("companion.svg", svg(W, h, b))


def trophies():
    langs = len(S.get("langs", {}))
    yt = S.get("year_total", 0)
    active = sum(1 for d in DAYS[-365:] if d["count"] > 0)
    items = [
        ("Marathoner", "a 100-day streak", S.get("best_streak", 0), 100, C["amber"]),
        ("Thousand club", "1,000 in a single year", yt, 1000, C["cyan"]),
        ("Builder", "50 public repositories", U.get("repos", 0), 50, C["violet"]),
        ("Polyglot", "code in 5 languages", langs, 5, C["pink"]),
        ("Daily driver", "active on 300 days a year", active, 300, C["green"]),
        ("Spotlight", "50 followers", U.get("followers", 0), 50, C["blue"]),
        ("First star", "earn a star on a repo", S.get("stars", 0), 1, C["amber"]),
        ("Star collector", "25 stars across repos", S.get("stars", 0), 25, C["pink"]),
    ]
    h = 2 * 118 - 8
    b = ""
    for i, (name, req, val, goal, col) in enumerate(items):
        x, y = 6 + (i % 4) * 223, (i // 4) * 118
        ok = val >= goal
        stroke = col if ok else C["border"]
        b += f'<rect x="{x+.5}" y="{y+.5}" width="214" height="110" rx="12" fill="{C["panel"]}" stroke="{stroke}" stroke-opacity="{.9 if ok else 1}"' + ('' if ok else ' stroke-dasharray="5 5"') + '/>'
        hx, hy = x + 36, y + 40
        b += f'<polygon points="{hexagon(hx, hy, 20)}" fill="{col if ok else C["panel2"]}" fill-opacity="{.18 if ok else 1}" stroke="{col if ok else C["dim"]}" stroke-width="2"/>'
        b += (f'<path d="M{hx-8} {hy}l5 6 11-12" fill="none" stroke="{col}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>' if ok else
              f'<rect x="{hx-6}" y="{hy-3}" width="12" height="10" rx="2" fill="{C["dim"]}"/><path d="M{hx-4} {hy-3}v-4a4 4 0 0 1 8 0v4" fill="none" stroke="{C["dim"]}" stroke-width="2"/>')
        b += T(x + 66, y + 38, name, 15, C["text"] if ok else C["mute"], "s", weight="800")
        b += T(x + 66, y + 56, req, 11, C["mute"])
        pct = min(1, val / goal)
        b += f'<rect x="{x+18}" y="{y+82}" width="178" height="6" rx="3" fill="{C["panel2"]}"/><rect class="gr" x="{x+18}" y="{y+82}" width="{178*pct:.0f}" height="6" rx="3" fill="{col}"/>'
        b += T(x + 196, y + 102, "unlocked" if ok else f"{val:,}/{goal:,}", 11, col if ok else C["mute"], anchor="end")
    save("trophies.svg", svg(W, h, b))


def ago(iso):
    try:
        d = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
        return "today" if d < 1 else f"{d}d ago" if d < 60 else f"{d//30}mo ago"
    except Exception:
        return ""


def questlog():
    repos = [r for r in S.get("repos", []) if not r["fork"] and r["name"].lower() != K.USER.lower()][:3]
    if not repos:
        return
    h = len(repos) * 76 + 4
    b = ""
    for i, r in enumerate(repos):
        y = i * 76
        b += f'<a href="{esc(r["url"])}"><rect x="6.5" y="{y+.5}" width="887" height="68" rx="12" fill="{C["panel"]}" stroke="{C["border"]}"/></a>'
        b += f'<circle class="pu" cx="34" cy="{y+34}" r="6" fill="{C["green"]}" style="animation-delay:{i*.4}s"/>'
        b += T(56, y + 30, clean(r["name"]).replace("-", " ").replace("_", " ")[:44], 16, C["text"], "s", weight="700")
        d = clean(r["desc"]) or "In progress."
        b += T(56, y + 52, wrap(d, 92, 1)[0], 12, C["mute"])
        meta = " · ".join(x for x in [r["lang"], ago(r.get("pushed", ""))] if x)
        b += T(878, y + 38, meta or "active", 12, C["green"], anchor="end")
    save("questlog.svg", svg(W, h, b))


def votes_panel():
    path = os.path.join(os.path.dirname(__file__), "votes.json")
    v = json.load(open(path)) if os.path.exists(path) else {}
    counts = {k: sum(1 for x in v.values() if x == k) for k, _ in K.VOTES}
    tot = sum(counts.values())
    h = 70 + len(K.VOTES) * 44 + 20
    b = window(0, 0, W, h, "game-mode  ·  vote for my next quest")
    b += T(34, 66, f"{tot} vote{'s' if tot != 1 else ''} so far. One vote per player, counted by a GitHub Action." if tot else "No votes yet. Be the first player: pick a quest below.", 13, C["mute"])
    for i, (k, label) in enumerate(K.VOTES):
        y = 100 + i * 44
        col = [C["cyan"], C["violet"], C["pink"], C["amber"]][i % 4]
        b += T(34, y + 5, label, 14, C["text"])
        w = 300 * counts[k] / tot if tot else 0
        b += f'<rect x="440" y="{y-8}" width="360" height="16" rx="8" fill="{C["panel2"]}"/><rect class="gr" x="440" y="{y-8}" width="{max(w, 0):.0f}" height="16" rx="8" fill="{col}"/>'
        b += T(870, y + 5, str(counts[k]), 14, col, anchor="end", weight="700")
    save("votes.svg", svg(W, h, b))


def credits():
    repos = [r for r in S.get("repos", []) if not r["fork"] and r["name"].lower() != K.USER.lower()][:9]
    lines = [("Starring", C["mute"], 13, "m"), (K.NAME, "url(#g1)", 34, "s"), ("", None, 10, "m"), ("Featuring", C["mute"], 13, "m")]
    for r in repos:
        lines.append((clean(r["name"]).replace("-", " ").replace("_", " ")[:48], C["text"], 18, "s"))
        lines.append((r["lang"] or "experiments", C["dim"], 12, "m"))
    lines += [("", None, 10, "m"), ("Music by", C["mute"], 13, "m"), ("a guitar, between training runs", C["text"], 16, "s"), ("", None, 10, "m"),
              ("No models were overfit in the making of this profile", C["mute"], 12, "m")]
    h, y, body = 250, 0, ""
    for txt, col, size, f in lines:
        y += size + 14
        if txt:
            body += T(W / 2, y, txt, size, col, f, "middle", "800" if size > 30 else "600" if f == "s" else "400")
    dur = max(18, y / 28)
    css = f"@keyframes cr{{from{{transform:translateY({h}px)}}to{{transform:translateY(-{y}px)}}}} .cr{{animation:cr {dur:.0f}s linear infinite}}"
    clip = f'<clipPath id="cc"><rect x="1" y="39" width="{W-2}" height="{h-40}"/></clipPath>'
    b = window(0, 0, W, h, "credits.txt")
    b += f'<g clip-path="url(#cc)"><g class="cr" style="transform:translateY(0)">{body}</g></g>'
    save("credits.svg", svg(W, h, b, defs=clip, css=css))


def timeline():
    yt = S.get("year_total", 0)
    active = sum(1 for d in DAYS[-365:] if d["count"] > 0)
    nodes = []
    if U.get("created"):
        nodes.append((f'Joined in {U["created"][:4]}', "First commit on GitHub", C["cyan"]))
    nodes += [("Two degrees", "B.Tech CSE (AI/ML) at LPU alongside B.S. Data Science at IIT Madras", C["cyan"]),
              ("Learning in public", f'{U.get("repos", 0)} repositories of notebooks, apps and DSA solutions', C["violet"]),
              ("This year", f"{yt:,} contributions across {active} active days", C["pink"]),
              ("Right now", "Training on " + K.NOW_LINE.replace(" · ", ", "), C["amber"])]
    h = 184
    n = len(nodes)
    x0, span = 60, 780
    b = f'<path d="M{x0} 46H{x0+span}" stroke="{C["border"]}" stroke-width="2"/>'
    b += f'<g clip-path="url(#tl)"><rect class="tv" x="{x0}" y="44" width="70" height="4" rx="2" fill="url(#g1)"/></g><defs><clipPath id="tl"><rect x="{x0}" y="40" width="{span}" height="12"/></clipPath></defs>'
    for i, (t, d, col) in enumerate(nodes):
        x = x0 + span * i / (n - 1)
        b += f'<circle cx="{x:.0f}" cy="46" r="9" fill="{C["panel"]}" stroke="{col}" stroke-width="3"/><circle cx="{x:.0f}" cy="46" r="3.5" fill="{col}" class="pu" style="animation-delay:{i*.3}s"/>'
        anchor = "start" if i == 0 else "end" if i == n - 1 else "middle"
        tx = x - 14 if i == 0 else x + 14 if i == n - 1 else x
        tx = {"start": x - 6, "end": x + 6, "middle": x}[anchor]
        b += T(tx, 84, t, 16, col, "s", anchor, "800", delay=i * .15)
        for j, ln in enumerate(wrap(d, 24, 4)):
            b += T(tx, 106 + j * 17, ln, 12, C["mute"], anchor=anchor, delay=i * .15)
    save("timeline.svg", svg(W, h, b))


def coding_panel():
    c = S.get("coding", {})
    if not c:
        return False
    h = 150
    b = ""
    lc, cf = c.get("leetcode"), c.get("codeforces")
    cards = []
    if lc:
        cards.append(("LeetCode solved", f'{lc.get("all", 0)}', C["amber"], f'Easy {lc.get("easy", 0)} · Medium {lc.get("medium", 0)} · Hard {lc.get("hard", 0)}',
                      [(lc.get("easy", 0), C["green"]), (lc.get("medium", 0), C["amber"]), (lc.get("hard", 0), C["red"])]))
    if cf and cf.get("rating"):
        cards.append(("Codeforces rating", f'{cf["rating"]}', C["blue"], f'{cf.get("rank", "unrated")} · peak {cf.get("maxRating", "-")} ({cf.get("maxRank", "-")})',
                      [(cf["rating"], C["blue"])]))
    if not cards:
        return False
    cw = (888 - 12 * (len(cards) - 1)) / len(cards)
    for i, (lab, big, col, sub, bars) in enumerate(cards):
        x = 6 + i * (cw + 12)
        b += f'<rect x="{x+.5}" y=".5" width="{cw-1}" height="{h-1}" rx="12" fill="{C["panel"]}" stroke="{C["border"]}"/>'
        b += T(x + 22, 34, lab, 13, C["mute"]) + T(x + 22, 84, big, 46, col, "s", weight="800", extra=' letter-spacing="-1.5"') + T(x + 22, 108, sub, 12, C["mute"])
        tot = sum(v for v, _ in bars) or 1
        bx = x + 22
        for v, bc in bars:
            w = (cw - 44) * v / tot
            b += f'<rect class="gr" x="{bx:.0f}" y="122" width="{max(w-3, 2):.0f}" height="6" rx="3" fill="{bc}"/>'
            bx += w
    save("coding.svg", svg(W, h, b))
    return True


if __name__ == "__main__":
    import glob
    for f in glob.glob(os.path.join(OUT, "*.svg")):
        os.remove(f)
    hud()
    activity()
    city()
    companion()
    languages()
    trophies()
    readme()
    print("built", len(os.listdir(OUT)) - 1, "panels")
