import json, os, pathlib, unicodedata, urllib.request, datetime as dt
from html import escape as e

root = pathlib.Path(__file__).parent
out = root / "profile"; out.mkdir(exist_ok=True)
cfg = json.loads((root / "config.json").read_text(encoding="utf-8"))
icons = json.loads((root / "icons.json").read_text())
user = os.getenv("GITHUB_REPOSITORY_OWNER", "")
RED, BG, INK, MUTE, LINE = "#d7141c", "#fdf1ea", "#2b1512", "#98706a", "#f0cfc4"
SHADES = ["#f8e0d8", "#f2aaa0", "#e4595a", "#d7141c", "#7d0a10"]

def fetch():
    token = os.getenv("GITHUB_TOKEN")
    if not (token and user): return None
    q = """query($u:String!){user(login:$u){
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{stargazerCount languages(first:10){edges{size node{name}}}}}
      contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
        contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": user}}).encode(), {"Authorization": "bearer " + token})
    return json.load(urllib.request.urlopen(req))["data"]["user"]

def t(x, y, s, size=13, fill=INK, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{e(str(s))}</text>'
def box(x, y, w, h, fill=BG, rx=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'
def card(name, w, h, body, title=""):
    (out / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Consolas,Menlo,DejaVu Sans Mono,monospace">'
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="8" fill="{BG}" stroke="{LINE}"/>'
        + (t(20, 30, "$ " + title, 14, INK, 'font-weight="700"') if title else "") + body + "</svg>", encoding="utf-8")

# Phông chữ pixel 5x7
F = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", """0E11111F111111 1E11111E11111E 0E11101010110E 1E11111111111E 1F10101E10101F 1F10101E101010 0E11101713110F 1111111F111111 0E04040404040E 0702020202120C 11121418141211 1010101010101F 111B1515111111 11111915131111 0E11111111110E 1E11111E101010 0E11111115120D 1E11111E141211 0F10100E01011E 1F040404040404 11111111110E0E 11111111110A04 1111111515150A 11110A040A1111 11110A04040404 1F01020408101F""".split()))
F[" "] = "00" * 7

def header():
    s = "".join(box(30 + x*3.6, 18 + y*3.6, 3.1, 3.1, SHADES[int(c)], .6)
                for y, row in enumerate((root / "portrait.txt").read_text().split()) for x, c in enumerate(row) if c != "0")
    plain = unicodedata.normalize("NFD", cfg["name"].upper().replace("Đ", "D"))
    plain = "".join(c for c in plain if c in F)
    n = max(len(plain)*6 - 1, 1)
    p = min(11, 570 / n); x0 = 530 - n*p/2
    for i, ch in enumerate(plain):
        for r in range(7):
            bits = int(F[ch][r*2:r*2+2], 16)
            for c in range(5):
                if bits >> (4-c) & 1: s += box(x0 + (i*6+c)*p, 55 + r*p, p*.86, p*.86, RED, 1)
    s += t(530, 176, cfg["role"], 17, INK, 'text-anchor="middle" font-weight="700"') + t(530, 204, "● " + cfg["location"], 13, MUTE, 'text-anchor="middle"')
    card("header", 850, 250, s)

def log():
    rows = cfg["log"]; s = f'<line x1="28" y1="55" x2="28" y2="{55+(len(rows)-1)*28}" stroke="{RED}" stroke-width="2"/>'
    for i, (ref, msg) in enumerate(rows):
        y = 55 + i*28
        s += box(23, y-5, 10, 10, RED) + t(48, y+5, f"({ref})", 13, RED) + t(190, y+5, msg)
    card("log", 850, 62 + len(rows)*28, s, "git log --graph")

def stack():
    s = ""
    for i, (name, d) in enumerate(icons.items()):
        x, y = 20 + (i % 8)*102, 48 + (i//8)*88
        s += f'<rect x="{x}" y="{y}" width="94" height="78" rx="6" fill="#fff8f4" stroke="{LINE}"/>'
        s += f'<path transform="translate({x+32},{y+12}) scale(1.25)" fill="{INK}" d="{d}"/>' if d else box(x+37, y+18, 20, 20, RED)
        s += t(x+47, y+64, name, 11, INK, 'text-anchor="middle"')
    card("stack", 850, 232, s, "ls stack/")

def stats(u):
    c = u and u["contributionsCollection"]
    vals = [c["totalCommitContributions"], c["totalPullRequestContributions"], c["totalIssueContributions"],
            sum(r["stargazerCount"] for r in u["repositories"]["nodes"]), u["repositories"]["totalCount"]] if u else [None]*5
    top = max([v or 0 for v in vals] + [1]); s = ""
    for i, (label, v) in enumerate(zip(["commits", "PRs", "issues", "stars", "repos"], vals)):
        x = 28 + i*78
        n = 0 if not v else max(1, round(v/top*10))
        s += "".join(box(x + (k % 3)*13, 180 - (k//3)*13, 11, 11, RED if k < n*3 else SHADES[0]) for k in range(30))
        s += t(x+18, 53, "–" if v is None else v, 15, INK, 'text-anchor="middle" font-weight="700"') + t(x+18, 212, label, 11, MUTE, 'text-anchor="middle"')
    card("stats", 420, 230, s, "git stats")

def langs(u):
    total = {}
    for r in (u["repositories"]["nodes"] if u else []):
        for x in r["languages"]["edges"]: total[x["node"]["name"]] = total.get(x["node"]["name"], 0) + x["size"]
    allb = sum(total.values())
    top = sorted(total.items(), key=lambda kv: -kv[1])[:5]
    if allb and allb > sum(v for _, v in top): top.append(("Other", allb - sum(v for _, v in top)))
    cols = SHADES[::-1] + ["#b98c84"]
    cells, acc = [], 0
    for i, (_, v) in enumerate(top):
        acc += v; cells += [cols[i]] * (round(acc/allb*100) - len(cells))
    cells += [SHADES[0]] * (100 - len(cells))
    s = "".join(box(20 + (k % 10)*16, 48 + (k//10)*16, 14, 14, col) for k, col in enumerate(cells))
    for i, (n, v) in enumerate(top):
        y = 62 + i*27
        s += box(200, y-10, 11, 11, cols[i]) + t(218, y, n, 12) + t(400, y, f"{v/allb*100:.0f}%", 12, MUTE, 'text-anchor="end"')
    if not top: s += t(200, 125, "chờ dữ liệu", 12, MUTE)
    card("languages", 420, 230, s, "cloc --languages")

def activity(u):
    cal = u and u["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-53:] if cal else [{"contributionDays": [{"contributionCount": 0}]*7}]*53
    days = [d for w in weeks for d in w["contributionDays"]]
    top = max(d["contributionCount"] for d in days) or 1
    s = ""
    for i, w in enumerate(weeks):
        for j, d in enumerate(w["contributionDays"]):
            v = d["contributionCount"]
            s += box(20 + i*11.4, 50 + j*11.4, 9.6, 9.6, SHADES[0] if not v else SHADES[1 + min(3, int(v/top*3.99))])
    run = best = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0; best = max(best, run)
    cur, rest = 0, days[:]
    if rest and not rest[-1]["contributionCount"]: rest.pop()
    while rest and rest.pop()["contributionCount"]: cur += 1
    for i, (label, v) in enumerate([("total contributions", cal["totalContributions"] if cal else "–"), ("current streak (days)", cur if cal else "–"), ("longest streak (days)", best if cal else "–")]):
        s += t(645, 56 + i*34, label, 11, MUTE) + t(645, 73 + i*34, v, 17, RED, 'font-weight="700"')
    card("activity", 850, 155, s, 'git log --since="1 year ago"')

def projects():
    for i, p in enumerate(cfg["projects"]):
        s = box(20, 22, 10, 10, RED) + t(40, 32, p["title"], 15, INK, 'font-weight="700"')
        s += "".join(t(20, 62 + k*19, line, 12, MUTE) for k, line in enumerate(p["desc"]))
        x = 20
        for tag in p["tags"]:
            w = len(tag)*7 + 16
            s += box(x, 104, w, 22, SHADES[0], 4) + t(x+8, 119, tag, 11); x += w + 8
        card(f"project{i+1}", 420, 145, s)

def readme():
    img = lambda n, w="100%", alt=None: f'<img src="profile/{n}.svg" width="{w}" alt="{alt or n}" />'
    md = ['<div align="center">', "", img("header", alt=e(cfg["name"])), img("log"), img("stack", alt="Công nghệ: " + ", ".join(icons)),
          img("stats", "49%"), img("languages", "49%"), img("activity")]
    for i, p in enumerate(cfg["projects"]):
        tag = img(f"project{i+1}", "49%", e(p["title"]))
        md.append(f'<a href="{e(p["url"])}">{tag}</a>' if p["url"] else tag)
    links = [("GitHub", f"https://github.com/{user}" if user else ""), ("LinkedIn", cfg["linkedin"]), ("Email", "mailto:" + cfg["email"] if cfg["email"] else "")]
    md.append("")
    md.append(" · ".join(f'<a href="{e(url)}"><b>{n}</b></a>' for n, url in links if url))
    md += ["", "</div>", ""]
    (root / "README.md").write_text("\n".join(md), encoding="utf-8")

u = fetch()
header(); log(); stack(); stats(u); langs(u); activity(u); projects(); readme()
