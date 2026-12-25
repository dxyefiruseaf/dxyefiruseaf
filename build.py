import json, os, pathlib, unicodedata, urllib.request
from html import escape as e

root = pathlib.Path(__file__).parent
out = root / "profile"; out.mkdir(exist_ok=True)
cfg = json.loads((root / "config.json").read_text(encoding="utf-8"))
icons = json.loads((root / "icons.json").read_text(encoding="utf-8"))
user = os.getenv("GITHUB_REPOSITORY_OWNER") or cfg.get("username", "dxyefiruseaf")
cache_path = root / "stats_cache.json"

RED, BG, INK, MUTE, LINE = "#d7141c", "#fdf1ea", "#2b1512", "#98706a", "#f0cfc4"
SHADES = ["#f8e0d8", "#f2aaa0", "#e4595a", "#d7141c", "#7d0a10"]

def fetch():
    token = os.getenv("GITHUB_TOKEN")
    if token and user:
        q = """query($u:String!){user(login:$u){
          repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{stargazerCount languages(first:10){edges{size node{name}}}}}
          contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
            contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}"""
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            json.dumps({"query": q, "variables": {"u": user}}).encode(),
            {"Authorization": "bearer " + token},
        )
        data = json.load(urllib.request.urlopen(req))["data"]["user"]
        if data:
            cache_path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            return data
    if cache_path.exists():
        return json.loads(cache_path.read_text(encoding="utf-8"))
    return None

def t(x, y, s, size=13, fill=INK, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{e(str(s))}</text>'

def box(x, y, w, h, fill=BG, rx=2, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'

def px_art(grid, x0, y0, size, palette, rx=0.4):
    """Render a compact pixel-art sprite from string rows."""
    out_rects = []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            col = palette.get(ch)
            if col:
                out_rects.append(
                    f'<rect x="{x0 + c*size:.1f}" y="{y0 + r*size:.1f}" '
                    f'width="{size:.1f}" height="{size:.1f}" rx="{rx}" fill="{col}"/>'
                )
    return "".join(out_rects)

BASE_CSS = f"""
  .card-bg {{ transition: stroke .25s ease, stroke-width .25s ease; }}
  svg:hover .card-bg {{ stroke: {RED}; stroke-width: 1.5; }}
  .cursor {{ animation: blink 1.1s steps(1, end) infinite; }}
  @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
  @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}
"""

def card(name, w, h, body, title="", css="", defs=""):
    title_svg = ""
    if title:
        prompt = "$ " + title
        cursor_x = 20 + len(prompt) * 8.4 + 4
        title_svg = (
            f'<g class="card-title">'
            + t(20, 30, prompt, 14, INK, 'font-weight="700"')
            + f'<rect class="cursor" x="{cursor_x:.1f}" y="18" width="7" height="14" rx="1" fill="{RED}"/>'
            + "</g>"
        )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'font-family="Consolas,Menlo,DejaVu Sans Mono,monospace">'
        f'<defs>{defs}</defs>'
        f'<style><![CDATA[{BASE_CSS}{css}]]></style>'
        f'<rect class="card-bg" x=".5" y=".5" width="{w-1}" height="{h-1}" rx="8" fill="{BG}" stroke="{LINE}"/>'
        + title_svg
        + body
        + "</svg>"
    )
    (out / f"{name}.svg").write_text(svg, encoding="utf-8")

# Phông chữ pixel 5x7
F = dict(zip(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    """0E11111F111111 1E11111E11111E 0E11101010110E 1E11111111111E 1F10101E10101F 1F10101E101010 0E11101713110F 1111111F111111 0E04040404040E 0702020202120C 11121418141211 1010101010101F 111B1515111111 11111915131111 0E11111111110E 1E11111E101010 0E11111115120D 1E11111E141211 0F10100E01011E 1F040404040404 11111111110E0E 11111111110A04 1111111515150A 11110A040A1111 11110A04040404 1F01020408101F""".split()
))
F[" "] = "00" * 7

def header():
    portrait_pixels = "".join(
        box(
            30 + x*3.6, 18 + y*3.6, 3.1, 3.1, SHADES[int(c)], .6,
            f'class="p-px p-d{(x+y)%4}"',
        )
        for y, row in enumerate((root / "portrait.txt").read_text().split())
        for x, c in enumerate(row) if c != "0"
    )
    s = (
        '<g class="portrait">'
        '<rect x="24" y="12" width="186" height="226" rx="8" fill="transparent"/>'
        + portrait_pixels
        + '<rect class="sheen" x="-80" y="12" width="44" height="226" fill="url(#sheenGrad)" clip-path="url(#portraitClip)" pointer-events="none"/>'
        + "</g>"
    )
    plain = unicodedata.normalize("NFD", cfg["name"].upper().replace("Đ", "D"))
    plain = "".join(c for c in plain if c in F)
    n = max(len(plain)*6 - 1, 1)
    p = min(11, 570 / n); x0 = 530 - n*p/2
    for i, ch in enumerate(plain):
        if ch == " ":
            continue
        letter_pixels = []
        for r in range(7):
            bits = int(F[ch][r*2:r*2+2], 16)
            for c in range(5):
                if bits >> (4-c) & 1:
                    col_idx = i*6 + c
                    # Ocean wave sweeps left -> right every 2s
                    delay = (col_idx / n) * 1.45 + r * 0.035
                    dodge_cls = f"l-d{(col_idx + r) % 4}"
                    px_x = x0 + col_idx * p
                    px_y = 55 + r * p
                    letter_pixels.append(
                        f'<g class="l-wrap {dodge_cls}">'
                        + box(px_x, px_y, p*.86, p*.86, RED, 1, f'class="l-px" style="animation-delay:{delay:.3f}s"')
                        + "</g>"
                    )
        s += '<g class="letter">' + "".join(letter_pixels) + "</g>"
    s += (
        '<g class="role-group">'
        f'<rect x="300" y="156" width="460" height="28" rx="6" fill="transparent"/>'
        + t(530, 176, cfg["role"], 17, INK, 'class="role-text" text-anchor="middle" font-weight="700"')
        + "</g>"
    )
    s += (
        '<g class="loc-group">'
        f'<rect x="440" y="188" width="180" height="24" rx="6" fill="transparent"/>'
        f'<circle class="status-ring" cx="487" cy="199.5" r="4" fill="none" stroke="{RED}" stroke-width="1.4"/>'
        f'<circle class="status-dot" cx="487" cy="199.5" r="3.2" fill="{RED}"/>'
        + t(536, 204, cfg["location"], 13, MUTE, 'class="loc-text" text-anchor="middle"')
        + "</g>"
    )
    defs = (
        '<clipPath id="portraitClip"><rect x="26" y="14" width="182" height="222" rx="6"/></clipPath>'
        '<linearGradient id="sheenGrad" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#ffffff" stop-opacity="0.32"/>'
        '<stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>'
        '</linearGradient>'
    )
    css = f"""
      .portrait {{ cursor: pointer; }}
      .p-px {{
        transition: transform .22s cubic-bezier(.22,1,.36,1);
      }}
      .p-d0:hover {{ transform: translate(-10px, -10px); }}
      .p-d1:hover {{ transform: translate(10px, -10px); }}
      .p-d2:hover {{ transform: translate(-10px, 10px); }}
      .p-d3:hover {{ transform: translate(10px, 10px); }}
      .sheen {{ animation: sheenSweep 5.5s ease-in-out infinite; }}

      .l-wrap {{
        transition: transform .2s cubic-bezier(.22,1,.36,1);
        cursor: pointer;
      }}
      .l-d0:hover {{ transform: translate(-14px, -16px); }}
      .l-d1:hover {{ transform: translate(14px, -16px); }}
      .l-d2:hover {{ transform: translate(-14px, 14px); }}
      .l-d3:hover {{ transform: translate(14px, 14px); }}

      .l-px {{
        animation: oceanWave 2s ease-in-out infinite;
      }}
      @keyframes oceanWave {{
        0%, 100% {{ transform: translateY(0px); fill: {RED}; }}
        25% {{ transform: translateY(-7px); fill: #ff4d57; }}
        50% {{ transform: translateY(3px); fill: #f2aaa0; }}
        75% {{ transform: translateY(-2px); fill: #8c0c14; }}
      }}

      .role-group {{
        transform-box: fill-box; transform-origin: center;
        animation: softFloat 4.2s ease-in-out infinite;
        transition: transform .25s ease;
        cursor: pointer;
      }}
      .role-text {{ transition: fill .25s ease; }}
      .role-group:hover {{ transform: scale(1.03); }}
      .role-group:hover .role-text {{ fill: {RED}; }}
      .loc-group {{
        transform-box: fill-box; transform-origin: center;
        transition: transform .25s ease;
        cursor: pointer;
      }}
      .loc-text {{ transition: fill .25s ease; }}
      .loc-group:hover {{ transform: translateY(-2px); }}
      .loc-group:hover .loc-text {{ fill: {INK}; }}
      .status-dot {{
        transform-box: fill-box; transform-origin: center;
        animation: dotPulse 2s ease-in-out infinite;
      }}
      .status-ring {{
        transform-box: fill-box; transform-origin: center;
        animation: ringExpand 2s ease-out infinite;
      }}
      @keyframes sheenSweep {{
        0%, 65% {{ transform: translateX(0px); }}
        100% {{ transform: translateX(340px); }}
      }}
      @keyframes softFloat {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-1.8px); }}
      }}
      @keyframes dotPulse {{
        0%, 100% {{ transform: scale(1); opacity: 1; }}
        50% {{ transform: scale(1.22); opacity: 0.8; }}
      }}
      @keyframes ringExpand {{
        0% {{ transform: scale(0.8); opacity: 0.9; }}
        100% {{ transform: scale(2.5); opacity: 0; }}
      }}
    """
    card("header", 850, 250, s, css=css, defs=defs)

def log():
    rows = cfg["log"]
    y_end = 55 + (len(rows)-1)*28
    s = (
        f'<line x1="28" y1="55" x2="28" y2="{y_end}" stroke="{LINE}" stroke-width="2.5"/>'
        f'<line class="git-line" x1="28" y1="55" x2="28" y2="{y_end}" stroke="{RED}" stroke-width="2" stroke-dasharray="6 4"/>'
        f'<circle class="git-pulse" cx="28" cy="55" r="3.5" fill="{RED}">'
        f'<animate attributeName="cy" values="55;{y_end};55" dur="4.2s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="1;0.45;1" dur="4.2s" repeatCount="indefinite"/>'
        f'</circle>'
    )
    for i, (ref, msg) in enumerate(rows):
        y = 55 + i*28
        s += (
            f'<g class="log-row" style="animation-delay:{i*0.45:.2f}s">'
            f'<rect class="row-bg" x="16" y="{y-12}" width="818" height="24" rx="5" fill="transparent"/>'
            f'<rect class="commit-dot" x="23" y="{y-5}" width="10" height="10" rx="2" fill="{RED}" style="animation-delay:{i*0.45:.2f}s"/>'
            + t(48, y+5, f"({ref})", 13, RED, 'class="ref-txt"')
            + t(190, y+5, msg, 13, INK, 'class="msg-txt"')
            + "</g>"
        )
    css = f"""
      .git-line {{ animation: dashFlow 3s linear infinite; }}
      .log-row {{
        transition: transform .22s ease;
        cursor: pointer;
      }}
      .row-bg {{ transition: fill .22s ease; }}
      .commit-dot {{
        transform-box: fill-box; transform-origin: center;
        animation: nodePulse 3.2s ease-in-out infinite;
        transition: transform .22s ease, fill .22s ease;
      }}
      .ref-txt, .msg-txt {{ transition: transform .22s ease, fill .22s ease; }}
      .log-row:hover .row-bg {{ fill: #f8e0d8; }}
      .log-row:hover .commit-dot {{ transform: scale(1.35) rotate(45deg); fill: #7d0a10; }}
      .log-row:hover .ref-txt {{ transform: translateX(5px); font-weight: 700; }}
      .log-row:hover .msg-txt {{ transform: translateX(7px); fill: {RED}; }}
      @keyframes dashFlow {{
        from {{ stroke-dashoffset: 20; }}
        to {{ stroke-dashoffset: 0; }}
      }}
      @keyframes nodePulse {{
        0%, 70%, 100% {{ transform: scale(1); }}
        20% {{ transform: scale(1.22); }}
      }}
    """
    card("log", 850, 62 + len(rows)*28, s, "git log --graph", css=css)

def stack():
    s = ""
    for i, (name, d) in enumerate(icons.items()):
        col, row = i % 8, i // 8
        x, y = 20 + col*102, 48 + row*88
        delay = (col * 0.14 + row * 0.35)
        icon_el = (
            f'<path class="stack-icon" transform="translate({x+32},{y+12}) scale(1.25)" fill="{INK}" d="{d}"/>'
            if d else box(x+37, y+18, 20, 20, RED, 2, 'class="stack-icon"')
        )
        s += (
            f'<g class="stack-tile" style="animation-delay:{delay:.2f}s">'
            f'<rect class="tile-bg" x="{x}" y="{y}" width="94" height="78" rx="6" fill="#fff8f4" stroke="{LINE}"/>'
            + icon_el
            + t(x+47, y+64, name, 11, INK, 'class="tile-label" text-anchor="middle"')
            + "</g>"
        )
    css = f"""
      .stack-tile {{
        transform-box: fill-box; transform-origin: center;
        animation: tileFloat 3.6s ease-in-out infinite;
        transition: transform .22s ease;
        cursor: pointer;
      }}
      .tile-bg {{ transition: fill .22s ease, stroke .22s ease, stroke-width .22s ease; }}
      .stack-icon {{ transition: fill .22s ease; }}
      .tile-label {{ transition: fill .22s ease; }}
      .stack-tile:hover {{
        animation-play-state: paused;
        transform: translateY(-5px) scale(1.05);
      }}
      .stack-tile:hover .tile-bg {{
        fill: #fff1e8;
        stroke: {RED};
        stroke-width: 1.5;
      }}
      .stack-tile:hover .stack-icon {{ fill: {RED}; }}
      .stack-tile:hover .tile-label {{ fill: {RED}; font-weight: 700; }}
      @keyframes tileFloat {{
        0%, 65%, 100% {{ transform: translateY(0px); }}
        25% {{ transform: translateY(-3px); }}
      }}
    """
    card("stack", 850, 232, s, "ls stack/", css=css)

def stats(u):
    c = u and u["contributionsCollection"]
    vals = [
        c["totalCommitContributions"],
        c["totalPullRequestContributions"],
        c["totalIssueContributions"],
        sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        u["repositories"]["totalCount"],
    ] if u else [None]*5
    top = max([v or 0 for v in vals] + [1])
    s = ""
    for i, (label, v) in enumerate(zip(["commits", "PRs", "issues", "stars", "repos"], vals)):
        x = 28 + i*78
        n = 0 if not v else max(1, round(v/top*10))
        cells = []
        for k in range(30):
            active = k < n*3
            row_idx = k // 3
            delay = row_idx * 0.12 + i * 0.25
            cls = "bar-on" if active else "bar-off"
            cells.append(
                box(
                    x + (k % 3)*13,
                    180 - row_idx*13,
                    11, 11,
                    RED if active else SHADES[0],
                    2,
                    f'class="{cls}" style="animation-delay:{delay:.2f}s"',
                )
            )
        s += (
            f'<g class="stat-col">'
            f'<rect x="{x-6}" y="38" width="50" height="182" rx="6" fill="transparent" class="col-hit"/>'
            + "".join(cells)
            + t(x+18, 53, "–" if v is None else v, 15, INK, 'class="stat-val" text-anchor="middle" font-weight="700"')
            + t(x+18, 212, label, 11, MUTE, 'class="stat-lbl" text-anchor="middle"')
            + "</g>"
        )
    css = f"""
      .stat-col {{
        transform-box: fill-box; transform-origin: center bottom;
        transition: transform .22s ease;
        cursor: pointer;
      }}
      .bar-on {{
        transform-box: fill-box; transform-origin: center;
        animation: barPulse 2.8s ease-in-out infinite;
        transition: fill .2s ease;
      }}
      .bar-off {{ transition: fill .2s ease; }}
      .stat-val, .stat-lbl {{ transition: fill .2s ease, transform .2s ease; }}
      .stat-col:hover {{ transform: translateY(-4px); }}
      .stat-col:hover .bar-on {{ fill: #a90d14; }}
      .stat-col:hover .bar-off {{ fill: #f2d2c8; }}
      .stat-col:hover .stat-val {{ fill: {RED}; }}
      .stat-col:hover .stat-lbl {{ fill: {INK}; font-weight: 700; }}
      @keyframes barPulse {{
        0%, 100% {{ opacity: 1; transform: scale(1); }}
        50% {{ opacity: 0.72; transform: scale(0.92); }}
      }}
    """
    card("stats", 420, 230, s, "git stats", css=css)

def langs(u):
    total = {}
    for r in (u["repositories"]["nodes"] if u else []):
        for x in r["languages"]["edges"]:
            total[x["node"]["name"]] = total.get(x["node"]["name"], 0) + x["size"]
    allb = sum(total.values())
    top = sorted(total.items(), key=lambda kv: -kv[1])[:5]
    if allb and allb > sum(v for _, v in top):
        top.append(("Other", allb - sum(v for _, v in top)))
    cols = SHADES[::-1] + ["#b98c84"]
    cells, acc = [], 0
    for i, (_, v) in enumerate(top):
        acc += v
        cells += [cols[i]] * (round(acc/allb*100) - len(cells))
    cells += [SHADES[0]] * (100 - len(cells))
    s = "".join(
        box(
            20 + (k % 10)*16,
            48 + (k // 10)*16,
            14, 14, col, 2,
            f'class="lang-cell" style="animation-delay:{((k%10)+(k//10))*0.09:.2f}s"',
        )
        for k, col in enumerate(cells)
    )
    for i, (n, v) in enumerate(top):
        y = 62 + i*27
        s += (
            f'<g class="lang-row">'
            f'<rect class="lang-row-bg" x="194" y="{y-15}" width="212" height="22" rx="4" fill="transparent"/>'
            + box(200, y-10, 11, 11, cols[i], 2, 'class="lang-swatch"')
            + t(218, y, n, 12, INK, 'class="lang-name"')
            + t(400, y, f"{v/allb*100:.0f}%", 12, MUTE, 'class="lang-pct" text-anchor="end"')
            + "</g>"
        )
    if not top:
        s += t(200, 125, "chờ dữ liệu", 12, MUTE)
    css = f"""
      .lang-cell {{
        transform-box: fill-box; transform-origin: center;
        animation: waffleWave 4.2s ease-in-out infinite;
        transition: transform .18s ease, stroke .18s ease;
        cursor: pointer;
      }}
      .lang-cell:hover {{
        animation-play-state: paused;
        transform: scale(1.24);
        stroke: {INK};
        stroke-width: 1.2;
      }}
      .lang-row {{
        transition: transform .2s ease;
        cursor: pointer;
      }}
      .lang-row-bg {{ transition: fill .2s ease; }}
      .lang-swatch {{
        transform-box: fill-box; transform-origin: center;
        transition: transform .2s ease;
      }}
      .lang-name, .lang-pct {{ transition: fill .2s ease; }}
      .lang-row:hover {{ transform: translateX(4px); }}
      .lang-row:hover .lang-row-bg {{ fill: #f8e0d8; }}
      .lang-row:hover .lang-swatch {{ transform: scale(1.25); }}
      .lang-row:hover .lang-name {{ fill: {RED}; font-weight: 700; }}
      .lang-row:hover .lang-pct {{ fill: {INK}; font-weight: 700; }}
      @keyframes waffleWave {{
        0%, 72%, 100% {{ opacity: 1; transform: scale(1); }}
        20% {{ opacity: 0.72; transform: scale(0.9); }}
      }}
    """
    card("languages", 420, 230, s, "cloc --languages", css=css)

def activity(u):
    cal = u and u["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-53:] if cal else [{"contributionDays": [{"contributionCount": 0}]*7}]*53
    days = [d for w in weeks for d in w["contributionDays"]]
    top = max(d["contributionCount"] for d in days) or 1

    # Heatmap starts at y=68 to leave a fun pixel-character stage right above the commit grid!
    grid_y = 68
    s = ""
    for i, w in enumerate(weeks):
        for j, d in enumerate(w["contributionDays"]):
            v = d["contributionCount"]
            col = SHADES[0] if not v else SHADES[1 + min(3, int(v/top*3.99))]
            cls = "day-active" if v else "day-empty"
            delay = (i * 0.06 + j * 0.12) % 4.0
            s += box(
                20 + i*11.4,
                grid_y + j*11.4,
                9.6, 9.6, col, 2,
                f'class="day-cell {cls}" style="animation-delay:{delay:.2f}s"',
            )

    # --- Animated Pixel Characters patrolling the Commit History ---
    # 1) Tiny Pixel Hero (cap, eyes, torso, animated legs) chasing a pixel bug across the top of the heatmap
    hero_pal = {"R": RED, "D": INK, "S": "#f2aaa0", "W": "#fff8f4"}
    hero_body = [
        ".RRRR.",
        "RRRRRR",
        ".DSSSD",
        ".SSSS.",
        ".DRRD.",
        "SRRRRS",
        ".DDDD.",
    ]
    hero_legs_a = ["D....D", "DD..DD"]
    hero_legs_b = ["..DD..", ".D..D."]

    # 2) Cute Pixel Bug / Slime scurrying ahead of the hero
    bug_pal = {"D": INK, "R": RED, "L": "#e4595a", "W": "#fff8f4"}
    bug_sprite = [
        ".D..D.",
        "..DD..",
        ".DDDD.",
        "DWDDWD",
        "DRDDRD",
        ".DDDD.",
        "D.DD.D",
    ]

    # 3) Friendly Pixel Cat Dev Buddy sitting on the bottom-right next to streak stats, blinking & wagging tail
    cat_pal = {"D": INK, "R": RED, "P": "#f2aaa0", "W": "#fff8f4"}
    cat_body = [
        "D.....D",
        "DD...DD",
        "DDDDDDD",
        "DWDDWD.",
        "DDPDDD.",
        ".DDDDD.",
        ".DRRRD.",
        ".DDDDD.",
        ".D...D.",
    ]

    stage_clip = '<clipPath id="actStageClip"><rect x="18" y="34" width="608" height="36"/></clipPath>'
    s += '<g clip-path="url(#actStageClip)">'
    # Ground dashed track above the commit graph
    s += f'<line x1="20" y1="65" x2="622" y2="65" stroke="{LINE}" stroke-width="1" stroke-dasharray="4 4"/>'

    # Pixel Bug running ahead
    s += (
        '<g class="act-bug-track">'
        '<g class="act-bug-bob">'
        + px_art(bug_sprite, 0, 48, 2.3, bug_pal, 0.3)
        + "</g></g>"
    )

    # Pixel Hero chasing & hopping over commit peaks
    s += (
        '<g class="act-hero-track">'
        '<g class="act-hero-hop">'
        + px_art(hero_body, 0, 43, 2.3, hero_pal, 0.3)
        + '<g class="leg-a">' + px_art(hero_legs_a, 0, 59.1, 2.3, hero_pal, 0.3) + "</g>"
        + '<g class="leg-b">' + px_art(hero_legs_b, 0, 59.1, 2.3, hero_pal, 0.3) + "</g>"
        + "</g></g>"
    )

    # Floating commit sparkle / coin picked up along the timeline
    s += (
        '<g class="act-coin">'
        f'<rect x="295" y="42" width="7" height="9" rx="2" fill="{RED}"/>'
        f'<rect x="297" y="44" width="3" height="5" rx="1" fill="#fdf1ea"/>'
        "</g>"
    )
    s += (
        '<g class="act-coin" style="animation-delay:1.8s">'
        f'<rect x="475" y="42" width="7" height="9" rx="2" fill="{RED}"/>'
        f'<rect x="477" y="44" width="3" height="5" rx="1" fill="#fdf1ea"/>'
        "</g>"
    )
    s += "</g>"

    # Pixel Cat Buddy near the right stats panel (waving & blinking!)
    s += (
        '<g class="cat-buddy">'
        f'<rect x="782" y="122" width="46" height="44" rx="6" fill="transparent"/>'
        + px_art(cat_body, 796, 130, 3.0, cat_pal, 0.5)
        + f'<rect class="cat-tail" x="818" y="146" width="8" height="3.2" rx="1.5" fill="{INK}"/>'
        + f'<rect class="cat-blink" x="799" y="139" width="3" height="3" fill="{INK}"/>'
        + f'<rect class="cat-blink" x="808" y="139" width="3" height="3" fill="{INK}"/>'
        + t(807, 126, "♥", 10, RED, 'class="cat-heart" text-anchor="middle"')
        + "</g>"
    )

    # Streak calculations (identical logic to original)
    run = best = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    cur, rest = 0, days[:]
    if rest and not rest[-1]["contributionCount"]:
        rest.pop()
    while rest and rest.pop()["contributionCount"]:
        cur += 1

    for i, (label, v) in enumerate([
        ("total contributions", cal["totalContributions"] if cal else "–"),
        ("current streak (days)", cur if cal else "–"),
        ("longest streak (days)", best if cal else "–"),
    ]):
        sy = 58 + i*36
        s += (
            f'<g class="streak-item">'
            f'<rect class="streak-bg" x="638" y="{sy-14}" width="150" height="32" rx="5" fill="transparent"/>'
            + t(645, sy, label, 11, MUTE, 'class="streak-lbl"')
            + t(645, sy+17, v, 17, RED, 'class="streak-val" font-weight="700"')
            + "</g>"
        )

    css = f"""
      .day-cell {{
        transform-box: fill-box; transform-origin: center;
        transition: transform .16s ease, stroke .16s ease;
        cursor: pointer;
      }}
      .day-active {{ animation: dayTwinkle 3.8s ease-in-out infinite; }}
      .day-cell:hover {{
        animation-play-state: paused;
        transform: scale(1.45);
        stroke: {INK};
        stroke-width: 1.2;
      }}
      .act-hero-track {{ animation: heroPatrol 11s linear infinite; }}
      .act-hero-hop {{ animation: heroHop 2.2s ease-in-out infinite; }}
      .act-bug-track {{ animation: bugPatrol 11s linear infinite; }}
      .act-bug-bob {{ animation: bugBob 0.55s ease-in-out infinite; }}
      .leg-a {{ animation: stepA 0.32s steps(1, end) infinite; }}
      .leg-b {{ animation: stepB 0.32s steps(1, end) infinite; }}
      .act-coin {{
        transform-box: fill-box; transform-origin: center;
        animation: coinFloat 2.4s ease-in-out infinite;
      }}
      .cat-buddy {{
        transform-box: fill-box; transform-origin: center bottom;
        animation: catBob 2.6s ease-in-out infinite;
        transition: transform .2s ease;
        cursor: pointer;
      }}
      .cat-buddy:hover {{
        animation-play-state: paused;
        transform: translateY(-5px) scale(1.12);
      }}
      .cat-tail {{
        transform-box: fill-box; transform-origin: left center;
        animation: tailWag 1.2s ease-in-out infinite;
      }}
      .cat-blink {{ animation: eyeBlink 3.6s steps(1, end) infinite; }}
      .cat-heart {{
        transform-box: fill-box; transform-origin: center;
        animation: heartPop 2.6s ease-in-out infinite;
      }}
      .streak-item {{
        transition: transform .2s ease;
        cursor: pointer;
      }}
      .streak-bg {{ transition: fill .2s ease; }}
      .streak-item:hover {{ transform: translateX(4px); }}
      .streak-item:hover .streak-bg {{ fill: #f8e0d8; }}
      @keyframes dayTwinkle {{
        0%, 75%, 100% {{ opacity: 1; }}
        30% {{ opacity: 0.65; }}
      }}
      @keyframes heroPatrol {{
        0% {{ transform: translateX(-20px); }}
        100% {{ transform: translateX(635px); }}
      }}
      @keyframes bugPatrol {{
        0% {{ transform: translateX(55px); }}
        100% {{ transform: translateX(710px); }}
      }}
      @keyframes heroHop {{
        0%, 60%, 100% {{ transform: translateY(0px); }}
        75% {{ transform: translateY(-9px); }}
      }}
      @keyframes bugBob {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-2.5px); }}
      }}
      @keyframes stepA {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes stepB {{ 0%, 49% {{ opacity: 0; }} 50%, 100% {{ opacity: 1; }} }}
      @keyframes coinFloat {{
        0%, 100% {{ transform: translateY(0px) scaleX(1); }}
        50% {{ transform: translateY(-4px) scaleX(0.35); }}
      }}
      @keyframes catBob {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-2px); }}
      }}
      @keyframes tailWag {{
        0%, 100% {{ transform: rotate(-16deg); }}
        50% {{ transform: rotate(22deg); }}
      }}
      @keyframes eyeBlink {{
        0%, 92%, 100% {{ opacity: 0; }}
        93%, 98% {{ opacity: 1; }}
      }}
      @keyframes heartPop {{
        0%, 100% {{ opacity: 0.25; transform: translateY(2px) scale(0.85); }}
        50% {{ opacity: 1; transform: translateY(-4px) scale(1.15); }}
      }}
    """
    card("activity", 850, 178, s, 'git log --since="1 year ago"', css=css, defs=stage_clip)

def projects():
    for i, p in enumerate(cfg["projects"]):
        s = (
            '<g class="proj-head">'
            + box(20, 22, 10, 10, RED, 2, 'class="proj-dot"')
            + t(40, 32, p["title"], 15, INK, 'class="proj-title" font-weight="700"')
            + t(395, 32, "↗", 14, RED, 'class="proj-arrow" text-anchor="end"')
            + "</g>"
        )
        s += "".join(t(20, 62 + k*19, line, 12, MUTE, 'class="proj-desc"') for k, line in enumerate(p["desc"]))
        x = 20
        for idx, tag in enumerate(p["tags"]):
            w = len(tag)*7 + 16
            s += (
                f'<g class="tag-pill" style="animation-delay:{idx*0.35 + i*0.2:.2f}s">'
                + box(x, 104, w, 22, SHADES[0], 4, 'class="tag-bg"')
                + t(x+8, 119, tag, 11, INK, 'class="tag-txt"')
                + "</g>"
            )
            x += w + 8
        css = f"""
          .proj-dot {{
            transform-box: fill-box; transform-origin: center;
            animation: dotBreath 3s ease-in-out infinite;
            transition: transform .25s ease;
          }}
          .proj-title {{ transition: fill .22s ease, transform .22s ease; }}
          .proj-arrow {{
            opacity: 0.45;
            transition: transform .22s ease, opacity .22s ease;
          }}
          .proj-desc {{ transition: fill .22s ease; }}
          svg:hover .proj-dot {{ transform: scale(1.25) rotate(45deg); }}
          svg:hover .proj-title {{ fill: {RED}; transform: translateX(3px); }}
          svg:hover .proj-arrow {{ opacity: 1; transform: translate(3px, -3px); }}
          svg:hover .proj-desc {{ fill: {INK}; }}
          .tag-pill {{
            transform-box: fill-box; transform-origin: center;
            animation: tagFloat 3.6s ease-in-out infinite;
            transition: transform .2s ease;
            cursor: pointer;
          }}
          .tag-bg {{ transition: fill .2s ease; }}
          .tag-txt {{ transition: fill .2s ease; }}
          .tag-pill:hover {{
            animation-play-state: paused;
            transform: translateY(-3px) scale(1.06);
          }}
          .tag-pill:hover .tag-bg {{ fill: {RED}; }}
          .tag-pill:hover .tag-txt {{ fill: {BG}; font-weight: 700; }}
          @keyframes dotBreath {{
            0%, 100% {{ transform: scale(1); }}
            50% {{ transform: scale(1.18); }}
          }}
          @keyframes tagFloat {{
            0%, 70%, 100% {{ transform: translateY(0px); }}
            30% {{ transform: translateY(-1.8px); }}
          }}
        """
        card(f"project{i+1}", 420, 145, s, css=css)

def game():
    """Auto-running retro Mario-style pixel mini-game matching the exact cream & crimson theme."""
    # Viewport: x=20..830 (width=810), y=42..166 (height=124), ground top at y=144
    # Period = 1080px over 12s -> 90 px/s. Hero fixed at x=135.
    # Obstacles duplicated at x + 1080 for x < 860 so loop is 100% seamless!
    W_PERIOD = 1080
    GROUND_Y = 144

    def cloud(cx, cy, sc=1.0):
        return (
            f'<g transform="translate({cx},{cy}) scale({sc})" fill="#f0cfc4" opacity="0.8">'
            '<rect x="6" y="0" width="20" height="6" rx="2"/>'
            '<rect x="0" y="4" width="34" height="8" rx="2"/>'
            '<rect x="10" y="-4" width="12" height="6" rx="2"/>'
            "</g>"
        )

    def hill(hx, w, h):
        return (
            f'<path d="M {hx} {GROUND_Y} Q {hx + w/2} {GROUND_Y - h*1.8} {hx + w} {GROUND_Y} Z" '
            f'fill="#f8e0d8" stroke="#f0cfc4" stroke-width="1"/>'
        )

    def pipe(px, h=28):
        py = GROUND_Y - h
        return (
            f'<g class="game-pipe">'
            f'<rect x="{px}" y="{py+7}" width="24" height="{h-7}" fill="{RED}" stroke="{INK}" stroke-width="1.2"/>'
            f'<rect x="{px+3}" y="{py+8}" width="4" height="{h-9}" fill="#e4595a"/>'
            f'<rect x="{px-3}" y="{py}" width="30" height="9" rx="1.5" fill="{RED}" stroke="{INK}" stroke-width="1.2"/>'
            f'<rect x="{px}" y="{py+1.5}" width="5" height="6" fill="#f2aaa0"/>'
            "</g>"
        )

    def qblock(qx, qy, animated=False):
        cls = "qblock-bump" if animated else ""
        coin_svg = ""
        if animated:
            coin_svg = (
                f'<g class="coin-pop">'
                f'<rect x="{qx+6}" y="{qy-16}" width="8" height="11" rx="2" fill="{RED}" stroke="{INK}" stroke-width="1"/>'
                f'<rect x="{qx+9}" y="{qy-14}" width="2.5" height="7" fill="#fdf1ea"/>'
                f'<text x="{qx+10}" y="{qy-21}" font-size="9" fill="{RED}" font-weight="700" text-anchor="middle">+100</text>'
                "</g>"
            )
        return (
            f'<g class="qblock-wrap">'
            + coin_svg
            + f'<g class="{cls}">'
            f'<rect x="{qx}" y="{qy}" width="20" height="20" rx="2" fill="#f2aaa0" stroke="{INK}" stroke-width="1.2"/>'
            f'<rect x="{qx+2}" y="{qy+2}" width="16" height="16" rx="1" fill="#fdf1ea" opacity="0.5"/>'
            f'<text x="{qx+10}" y="{qy+14}" font-size="12" fill="{RED}" font-weight="700" text-anchor="middle">?</text>'
            "</g></g>"
        )

    def brick(bx, by):
        return (
            f'<rect x="{bx}" y="{by}" width="20" height="20" rx="1.5" fill="#e4595a" stroke="{INK}" stroke-width="1.1"/>'
            f'<line x1="{bx}" y1="{by+10}" x2="{bx+20}" y2="{by+10}" stroke="{INK}" stroke-width="0.9"/>'
            f'<line x1="{bx+10}" y1="{by}" x2="{bx+10}" y2="{by+10}" stroke="{INK}" stroke-width="0.9"/>'
        )

    bug_pal = {"D": INK, "R": RED, "W": "#fff8f4"}
    bug_grid = [
        "..DDDD..",
        ".DDDDDD.",
        "DDWDDWDD",
        "DDRDDRDD",
        ".DDDDDD.",
        "DD....DD",
    ]
    def bug(gx, animated=False):
        cls = "bug-squish" if animated else ""
        fixed_tag = (
            f'<text class="fixed-pop" x="{gx+10}" y="{GROUND_Y-24}" font-size="9" fill="{RED}" font-weight="700" text-anchor="middle">FIXED!</text>'
            if animated else ""
        )
        return (
            f'<g class="bug-wrap">'
            + fixed_tag
            + f'<g class="{cls}">'
            + px_art(bug_grid, gx, GROUND_Y - 15, 2.5, bug_pal, 0.3)
            + "</g></g>"
        )

    # Mario-style pixel hero (at x=135, feet at GROUND_Y=144)
    mario_pal = {"R": RED, "D": INK, "S": "#f2aaa0", "B": "#7d0a10", "W": "#fff8f4"}
    mario_top = [
        "..RRRRR..",
        ".RRRRRRRR",
        ".BBBSSDS.",
        "BSBSSSDS.",
        "BSBBSSSSD",
        ".BSSSSBB.",
        "..RRRRR..",
        ".RDRRRDR.",
        "SRDRRRDRS",
        "..DDDDD..",
    ]
    mario_leg1 = ["..DD.DD..", ".DD...DD."]
    mario_leg2 = ["...DDD...", "..DD.DD.."]

    # Build clouds layer (period 1080)
    clouds_svg = ""
    for offset in (0, W_PERIOD):
        clouds_svg += (
            cloud(80 + offset, 56, 1.0)
            + cloud(310 + offset, 66, 0.85)
            + cloud(570 + offset, 52, 1.1)
            + cloud(840 + offset, 62, 0.9)
        )

    # Build hills layer (period 1080)
    hills_svg = ""
    for offset in (0, W_PERIOD):
        hills_svg += (
            hill(40 + offset, 120, 26)
            + hill(340 + offset, 160, 34)
            + hill(680 + offset, 130, 28)
            + hill(910 + offset, 150, 30)
        )

    # Build foreground world layer (period 1080, duplicated for seamless wrap)
    world_svg = ""
    # Repeating pixel brick floor across 2 * W_PERIOD
    for bx in range(0, W_PERIOD * 2, 24):
        world_svg += (
            f'<rect x="{bx}" y="{GROUND_Y}" width="24" height="11" fill="#f0cfc4" stroke="#d8b0a4" stroke-width="0.8"/>'
            f'<rect x="{bx+12}" y="{GROUND_Y+11}" width="24" height="11" fill="#e8bfb2" stroke="#d8b0a4" stroke-width="0.8"/>'
        )
    world_svg += f'<line x1="0" y1="{GROUND_Y}" x2="{W_PERIOD*2}" y2="{GROUND_Y}" stroke="{RED}" stroke-width="2"/>'

    # Obstacles timed with heroJump:
    # 1) Pipe 1 at x=315 (hero hits peak at t=2.0s = 16.7%)
    # 2) Brick + ? Block + Brick at x=565, 585, 605 (hero bumps ? at t=5.0s = 41.7%)
    # 3) Pixel Bug at x=810 (hero stomps at t=7.5s = 62.5%)
    # 4) Tall Pipe 2 at x=1035 (hero hits peak at t=10.0s = 83.3%)
    for offset in (0, W_PERIOD):
        is_main = offset == 0
        world_svg += pipe(315 + offset, 26)
        world_svg += brick(565 + offset, 94) + qblock(585 + offset, 94, animated=is_main) + brick(605 + offset, 94)
        world_svg += bug(810 + offset, animated=is_main)
        world_svg += pipe(1035 + offset, 30)

    # HUD right side
    hud = (
        '<g class="game-hud">'
        f'<rect x="592" y="14" width="238" height="22" rx="4" fill="#f8e0d8"/>'
        f'<rect class="hud-coin" x="602" y="20" width="7" height="10" rx="2" fill="{RED}"/>'
        + t(616, 29, "AUTO-RUN  WORLD 1-1  ★ QA", 11, INK, 'font-weight="700"')
        + "</g>"
    )

    defs = '<clipPath id="gameClip"><rect x="20" y="42" width="810" height="124" rx="6"/></clipPath>'
    s = (
        hud
        + '<g clip-path="url(#gameClip)">'
        + '<rect x="20" y="42" width="810" height="124" fill="#fff8f4"/>'
        + f'<g class="g-clouds">{clouds_svg}</g>'
        + f'<g class="g-hills">{hills_svg}</g>'
        + f'<g class="g-world">{world_svg}</g>'
        # Hero at x=135, bottom at GROUND_Y=144 (12 rows * 2.5 = 30px tall -> y=114)
        + '<g class="g-hero">'
        + '<g class="hero-hover">'
        + px_art(mario_top, 124, 114, 2.5, mario_pal, 0.3)
        + '<g class="m-leg-a">' + px_art(mario_leg1, 124, 139, 2.5, mario_pal, 0.3) + "</g>"
        + '<g class="m-leg-b">' + px_art(mario_leg2, 124, 139, 2.5, mario_pal, 0.3) + "</g>"
        + "</g></g>"
        + "</g>"
        + f'<rect x="20" y="42" width="810" height="124" rx="6" fill="none" stroke="{LINE}" stroke-width="1.2" class="game-frame"/>'
    )

    css = f"""
      .g-clouds {{ animation: scrollSlow 32s linear infinite; }}
      .g-hills {{ animation: scrollMid 20s linear infinite; }}
      .g-world {{ animation: scrollWorld 12s linear infinite; }}
      .g-hero {{ animation: heroJump 12s linear infinite; }}
      .hero-hover {{
        transform-box: fill-box; transform-origin: center bottom;
        transition: transform .2s ease;
        cursor: pointer;
      }}
      .hero-hover:hover {{ transform: scale(1.18); }}
      .m-leg-a {{ animation: mStepA 0.26s steps(1, end) infinite; }}
      .m-leg-b {{ animation: mStepB 0.26s steps(1, end) infinite; }}
      .qblock-bump {{ animation: qBump 12s ease-out infinite; }}
      .coin-pop {{ animation: coinPop 12s ease-out infinite; opacity: 0; }}
      .bug-squish {{
        transform-box: fill-box; transform-origin: center bottom;
        animation: bugSquish 12s ease-out infinite;
      }}
      .fixed-pop {{ animation: fixedPop 12s ease-out infinite; opacity: 0; }}
      .hud-coin {{
        transform-box: fill-box; transform-origin: center;
        animation: hudSpin 1.8s ease-in-out infinite;
      }}
      .game-hud {{
        transition: transform .2s ease;
        cursor: pointer;
      }}
      .game-hud:hover {{ transform: translateY(-2px); }}
      svg:hover .game-frame {{ stroke: {RED}; stroke-width: 1.6; }}

      @keyframes scrollSlow {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-{W_PERIOD}px); }} }}
      @keyframes scrollMid {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-{W_PERIOD}px); }} }}
      @keyframes scrollWorld {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-{W_PERIOD}px); }} }}

      /* Precisely synchronized jumps for Pipe 1 (16.7%), ? Block (41.7%), Bug stomp (62.5%), Pipe 2 (83.3%) */
      @keyframes heroJump {{
        0%, 11% {{ transform: translateY(0px); }}
        16.7% {{ transform: translateY(-44px); }}
        22.5%, 36.5% {{ transform: translateY(0px); }}
        41.7% {{ transform: translateY(-34px); }}
        47%, 57% {{ transform: translateY(0px); }}
        60.5% {{ transform: translateY(-30px); }}
        62.5% {{ transform: translateY(-12px); }}
        65.5% {{ transform: translateY(-24px); }}
        69.5%, 77% {{ transform: translateY(0px); }}
        83.3% {{ transform: translateY(-48px); }}
        89.5%, 100% {{ transform: translateY(0px); }}
      }}
      @keyframes qBump {{
        0%, 41% {{ transform: translateY(0px); }}
        42.5% {{ transform: translateY(-7px); }}
        45%, 100% {{ transform: translateY(0px); }}
      }}
      @keyframes coinPop {{
        0%, 41.2% {{ opacity: 0; transform: translateY(4px); }}
        42.2% {{ opacity: 1; transform: translateY(-6px); }}
        47% {{ opacity: 1; transform: translateY(-18px); }}
        51%, 100% {{ opacity: 0; transform: translateY(-22px); }}
      }}
      @keyframes bugSquish {{
        0%, 62% {{ transform: scaleY(1); opacity: 1; }}
        63.5% {{ transform: scaleY(0.28); opacity: 1; }}
        68% {{ transform: scaleY(0.28); opacity: 0; }}
        69%, 100% {{ transform: scaleY(0.28); opacity: 0; }}
      }}
      @keyframes fixedPop {{
        0%, 62% {{ opacity: 0; transform: translateY(6px); }}
        63.5% {{ opacity: 1; transform: translateY(-4px); }}
        69% {{ opacity: 1; transform: translateY(-14px); }}
        73%, 100% {{ opacity: 0; transform: translateY(-18px); }}
      }}
      @keyframes mStepA {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes mStepB {{ 0%, 49% {{ opacity: 0; }} 50%, 100% {{ opacity: 1; }} }}
      @keyframes hudSpin {{
        0%, 100% {{ transform: scaleX(1); }}
        50% {{ transform: scaleX(0.25); }}
      }}
    """
    card("game", 850, 180, s, "./mario-runner --auto", css=css, defs=defs)

def readme():
    img = lambda n, w="100%", alt=None: f'<img src="profile/{n}.svg" width="{w}" alt="{alt or n}" />'
    md = [
        '<div align="center">', "",
        img("header", alt=e(cfg["name"])),
        img("log"),
        img("stack", alt="Công nghệ: " + ", ".join(icons)),
        img("stats", "49%"),
        img("languages", "49%"),
        img("activity"),
    ]
    for i, p in enumerate(cfg["projects"]):
        tag = img(f"project{i+1}", "49%", e(p["title"]))
        md.append(f'<a href="{e(p["url"])}">{tag}</a>' if p["url"] else tag)
    md.append(img("game", alt="Mario Auto-Runner Mini Game"))
    links = [
        ("GitHub", f"https://github.com/{user}" if user else ""),
        ("LinkedIn", cfg["linkedin"]),
        ("Email", "mailto:" + cfg["email"] if cfg["email"] else ""),
    ]
    md.append("")
    md.append(" · ".join(f'<a href="{e(url)}"><b>{n}</b></a>' for n, url in links if url))
    md += ["", "</div>", ""]
    (root / "README.md").write_text("\n".join(md), encoding="utf-8")

def preview():
    header_svg = (out / "header.svg").read_text(encoding="utf-8")
    html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>GitHub Profile Preview — {e(cfg["name"])}</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 28px 16px 48px;
      background: #161010;
      display: flex;
      justify-content: center;
      font-family: Consolas, Menlo, "DejaVu Sans Mono", monospace;
    }}
    .wrap {{
      width: 100%;
      max-width: 850px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .row {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }}
    #banner-box svg {{
      width: 100%;
      height: auto;
      display: block;
    }}
    /* Smooth 60fps spring-physics takes over dodge inside the top banner */
    #banner-box .p-px,
    #banner-box .l-wrap {{
      transition: none !important;
    }}
    #banner-box .p-d0:hover, #banner-box .p-d1:hover, #banner-box .p-d2:hover, #banner-box .p-d3:hover,
    #banner-box .l-d0:hover, #banner-box .l-d1:hover, #banner-box .l-d2:hover, #banner-box .l-d3:hover {{
      transform: none;
    }}
    object {{
      width: 100%;
      display: block;
    }}
    .links {{
      text-align: center;
      margin-top: 8px;
      color: #f0cfc4;
      font-size: 14px;
    }}
    .links a {{
      color: #fdf1ea;
      text-decoration: none;
      font-weight: 700;
    }}
    .links a:hover {{ color: #e4595a; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div id="banner-box">{header_svg}</div>
    <object type="image/svg+xml" data="profile/log.svg"></object>
    <object type="image/svg+xml" data="profile/stack.svg"></object>
    <div class="row">
      <object type="image/svg+xml" data="profile/stats.svg"></object>
      <object type="image/svg+xml" data="profile/languages.svg"></object>
    </div>
    <object type="image/svg+xml" data="profile/activity.svg"></object>
    <div class="row">
      <object type="image/svg+xml" data="profile/project1.svg"></object>
      <object type="image/svg+xml" data="profile/project2.svg"></object>
    </div>
    <div class="row">
      <object type="image/svg+xml" data="profile/project3.svg"></object>
      <div></div>
    </div>
    <object type="image/svg+xml" data="profile/game.svg"></object>
    <div class="links">
      <a href="https://github.com/{e(user)}" target="_blank">GitHub</a> ·
      <a href="{e(cfg['linkedin'])}" target="_blank">LinkedIn</a> ·
      <a href="mailto:{e(cfg['email'])}">Email</a>
    </div>
  </div>
  <script>
    (() => {{
      const svg = document.querySelector("#banner-box svg");
      if (!svg) return;
      const items = [];
      svg.querySelectorAll(".p-px").forEach((el) => {{
        const x = parseFloat(el.getAttribute("x")) + parseFloat(el.getAttribute("width")) / 2;
        const y = parseFloat(el.getAttribute("y")) + parseFloat(el.getAttribute("height")) / 2;
        items.push({{ el, cx: x, cy: y, x: 0, y: 0, vx: 0, vy: 0, r: 58, force: 36, dirty: false }});
      }});
      svg.querySelectorAll(".l-wrap").forEach((el) => {{
        const rect = el.querySelector(".l-px");
        if (!rect) return;
        const x = parseFloat(rect.getAttribute("x")) + parseFloat(rect.getAttribute("width")) / 2;
        const y = parseFloat(rect.getAttribute("y")) + parseFloat(rect.getAttribute("height")) / 2;
        items.push({{ el, cx: x, cy: y, x: 0, y: 0, vx: 0, vy: 0, r: 72, force: 44, dirty: false }});
      }});

      const mouse = {{ x: -9999, y: -9999, active: false }};
      let rafId = null;

      function startLoop() {{
        if (!rafId) rafId = requestAnimationFrame(tick);
      }}

      svg.addEventListener("mousemove", (ev) => {{
        const b = svg.getBoundingClientRect();
        mouse.x = ((ev.clientX - b.left) / b.width) * 850;
        mouse.y = ((ev.clientY - b.top) / b.height) * 250;
        mouse.active = true;
        startLoop();
      }});
      svg.addEventListener("mouseleave", () => {{
        mouse.active = false;
        startLoop();
      }});

      function tick() {{
        let anyMoving = false;
        for (let i = 0; i < items.length; i++) {{
          const p = items[i];
          let tx = 0, ty = 0;
          if (mouse.active) {{
            const dx = p.cx - mouse.x;
            const dy = p.cy - mouse.y;
            const distSq = dx * dx + dy * dy;
            if (distSq < p.r * p.r && distSq > 0.001) {{
              const dist = Math.sqrt(distSq);
              const t = 1 - dist / p.r;
              const push = t * t * p.force;
              tx = (dx / dist) * push;
              ty = (dy / dist) * push;
            }}
          }}
          if (tx !== 0 || ty !== 0 || p.dirty) {{
            p.vx = (p.vx + (tx - p.x) * 0.22) * 0.74;
            p.vy = (p.vy + (ty - p.y) * 0.22) * 0.74;
            p.x += p.vx;
            p.y += p.vy;
            if (Math.abs(p.x) < 0.06 && Math.abs(p.y) < 0.06 && Math.abs(p.vx) < 0.06 && Math.abs(p.vy) < 0.06 && tx === 0 && ty === 0) {{
              p.x = p.y = p.vx = p.vy = 0;
              p.el.removeAttribute("transform");
              p.dirty = false;
            }} else {{
              p.el.setAttribute("transform", `translate(${{p.x.toFixed(2)}},${{p.y.toFixed(2)}})`);
              p.dirty = true;
              anyMoving = true;
            }}
          }}
        }}
        if (anyMoving || mouse.active) {{
          rafId = requestAnimationFrame(tick);
        }} else {{
          rafId = null;
        }}
      }}
    }})();
  </script>
</body>
</html>
"""
    (root / "preview.html").write_text(html, encoding="utf-8")

u = fetch()
header(); log(); stack(); stats(u); langs(u); activity(u); projects(); game(); readme(); preview()
