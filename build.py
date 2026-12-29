import json, os, pathlib, unicodedata, urllib.request
from html import escape as e

root = pathlib.Path(__file__).parent
out_root = root / "profile"
out_root.mkdir(exist_ok=True)
(out_root / "en").mkdir(exist_ok=True)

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
"""

def save_svg(dest_dir, name, w, h, body, title="", css="", defs=""):
    title_svg = ""
    if title:
        prompt = "$ " + title
        cursor_x = 20 + len(prompt) * 8.4 + 4
        title_svg = (
            '<g class="card-title">'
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
    (dest_dir / f"{name}.svg").write_text(svg, encoding="utf-8")

def lang_badges():
    """Generate crisp VI / EN toggle button SVGs for the top of README.md & README.en.md."""
    specs = [
        ("btn_vi_on",  "VN  Tiếng Việt ●", True),
        ("btn_vi_off", "VN  Tiếng Việt",   False),
        ("btn_en_on",  "EN  English ●",    True),
        ("btn_en_off", "EN  English",      False),
    ]
    for fname, label, active in specs:
        bg = RED if active else BG
        fg = BG if active else INK
        stroke = RED if active else LINE
        css = f"""
          .pill {{ transition: transform .2s ease, fill .2s ease; }}
          svg:hover .pill {{ stroke: {RED}; stroke-width: 1.6; }}
          .glow {{ animation: pillPulse 2.4s ease-in-out infinite; }}
          @keyframes pillPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.78; }} }}
        """
        cls = "pill glow" if active else "pill"
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="152" height="32" viewBox="0 0 152 32" '
            'font-family="Consolas,Menlo,DejaVu Sans Mono,monospace">'
            f'<style><![CDATA[{css}]]></style>'
            f'<rect class="{cls}" x="1" y="1" width="150" height="30" rx="15" fill="{bg}" stroke="{stroke}" stroke-width="1.2"/>'
            + t(76, 20, label, 12, fg, 'text-anchor="middle" font-weight="700"')
            + "</svg>"
        )
        (out_root / f"{fname}.svg").write_text(svg, encoding="utf-8")

# Pixel font 5x7
F = dict(zip(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    """0E11111F111111 1E11111E11111E 0E11101010110E 1E11111111111E 1F10101E10101F 1F10101E101010 0E11101713110F 1111111F111111 0E04040404040E 0702020202120C 11121418141211 1010101010101F 111B1515111111 11111915131111 0E11111111110E 1E11111E101010 0E11111115120D 1E11111E141211 0F10100E01011E 1F040404040404 11111111110E0E 11111111110A04 1111111515150A 11110A040A1111 11110A04040404 1F01020408101F""".split()
))
F[" "] = "00" * 7

def header(dest, loc):
    portrait_pixels = "".join(
        box(
            30 + x*3.6, 20 + y*3.6, 3.1, 3.1, SHADES[int(c)], .6,
            f'class="p-px p-d{(x+y)%4}"',
        )
        for y, row in enumerate((root / "portrait.txt").read_text().split())
        for x, c in enumerate(row) if c != "0"
    )
    s = (
        '<g class="portrait">'
        '<rect x="24" y="14" width="186" height="228" rx="8" fill="transparent"/>'
        + portrait_pixels
        + '<rect class="sheen" x="-80" y="14" width="44" height="228" fill="url(#sheenGrad)" clip-path="url(#portraitClip)" pointer-events="none"/>'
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
                    delay = (col_idx / n) * 1.45 + r * 0.035
                    dodge_cls = f"l-d{(col_idx + r) % 4}"
                    px_x = x0 + col_idx * p
                    px_y = 46 + r * p
                    letter_pixels.append(
                        f'<g class="l-wrap {dodge_cls}">'
                        + box(px_x, px_y, p*.86, p*.86, RED, 1, f'class="l-px" style="animation-delay:{delay:.3f}s"')
                        + "</g>"
                    )
        s += '<g class="letter">' + "".join(letter_pixels) + "</g>"

    s += (
        '<g class="role-group">'
        '<rect x="275" y="140" width="510" height="28" rx="6" fill="transparent"/>'
        + t(530, 160, loc["role"], 16, INK, 'class="role-text" text-anchor="middle" font-weight="700"')
        + "</g>"
    )
    # CV Contact Strip inside banner
    contact = f'Tel: {cfg["phone"]}  ·  {cfg["email"]}'
    s += (
        '<g class="contact-group">'
        + t(530, 188, contact, 12, MUTE, 'class="loc-text" text-anchor="middle"')
        + t(530, 208, loc["location"], 12, MUTE, 'class="loc-text" text-anchor="middle"')
        + "</g>"
    )
    # Open-to-work pulsing pill
    pill_w = min(310, len(loc["status"]) * 7.2 + 34)
    pill_x = 530 - pill_w / 2
    s += (
        '<g class="loc-group">'
        f'<rect x="{pill_x:.1f}" y="220" width="{pill_w:.1f}" height="24" rx="12" fill="#f8e0d8" stroke="{LINE}"/>'
        f'<circle class="status-ring" cx="{pill_x + 16:.1f}" cy="232" r="4" fill="none" stroke="{RED}" stroke-width="1.4"/>'
        f'<circle class="status-dot" cx="{pill_x + 16:.1f}" cy="232" r="3.2" fill="{RED}"/>'
        + t(pill_x + 28, 236, loc["status"], 11.5, INK, 'font-weight="700"')
        + "</g>"
    )
    defs = (
        '<clipPath id="portraitClip"><rect x="26" y="16" width="182" height="224" rx="6"/></clipPath>'
        '<linearGradient id="sheenGrad" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#ffffff" stop-opacity="0.32"/>'
        '<stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>'
        '</linearGradient>'
    )
    css = f"""
      .portrait {{ cursor: pointer; }}
      .p-px {{ transition: transform .22s cubic-bezier(.22,1,.36,1); }}
      .p-d0:hover {{ transform: translate(-10px, -10px); }}
      .p-d1:hover {{ transform: translate(10px, -10px); }}
      .p-d2:hover {{ transform: translate(-10px, 10px); }}
      .p-d3:hover {{ transform: translate(10px, 10px); }}
      .sheen {{ animation: sheenSweep 5.5s ease-in-out infinite; }}
      .l-wrap {{ transition: transform .2s cubic-bezier(.22,1,.36,1); cursor: pointer; }}
      .l-d0:hover {{ transform: translate(-14px, -16px); }}
      .l-d1:hover {{ transform: translate(14px, -16px); }}
      .l-d2:hover {{ transform: translate(-14px, 14px); }}
      .l-d3:hover {{ transform: translate(14px, 14px); }}
      .l-px {{ animation: oceanWave 2s ease-in-out infinite; }}
      @keyframes oceanWave {{
        0%, 100% {{ transform: translateY(0px); fill: {RED}; }}
        25% {{ transform: translateY(-7px); fill: #ff4d57; }}
        50% {{ transform: translateY(3px); fill: #f2aaa0; }}
        75% {{ transform: translateY(-2px); fill: #8c0c14; }}
      }}
      .role-group {{
        transform-box: fill-box; transform-origin: center;
        animation: softFloat 4.2s ease-in-out infinite;
        transition: transform .25s ease; cursor: pointer;
      }}
      .role-text {{ transition: fill .25s ease; }}
      .role-group:hover {{ transform: scale(1.03); }}
      .role-group:hover .role-text {{ fill: {RED}; }}
      .loc-group {{
        transform-box: fill-box; transform-origin: center;
        transition: transform .25s ease; cursor: pointer;
      }}
      .loc-group:hover {{ transform: translateY(-2px) scale(1.03); }}
      .status-dot {{ transform-box: fill-box; transform-origin: center; animation: dotPulse 2s ease-in-out infinite; }}
      .status-ring {{ transform-box: fill-box; transform-origin: center; animation: ringExpand 2s ease-out infinite; }}
      @keyframes sheenSweep {{ 0%, 65% {{ transform: translateX(0px); }} 100% {{ transform: translateX(340px); }} }}
      @keyframes softFloat {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-1.8px); }} }}
      @keyframes dotPulse {{ 0%, 100% {{ transform: scale(1); opacity: 1; }} 50% {{ transform: scale(1.22); opacity: 0.8; }} }}
      @keyframes ringExpand {{ 0% {{ transform: scale(0.8); opacity: 0.9; }} 100% {{ transform: scale(2.5); opacity: 0; }} }}
    """
    save_svg(dest, "header", 850, 260, s, css=css, defs=defs)

def summary(dest, loc):
    s = "".join(
        t(24, 58 + i*20, line, 12.5, INK, 'class="sum-line"')
        for i, line in enumerate(loc["summary_lines"])
    )
    x = 24
    for i, b in enumerate(loc["summary_badges"]):
        w = len(b) * 7.2 + 22
        s += (
            f'<g class="sum-badge" style="animation-delay:{i*0.35:.2f}s">'
            + box(x, 112, w, 24, SHADES[0], 5, f'class="badge-bg" stroke="{LINE}"')
            + t(x + w/2, 128, b, 11.5, RED, 'class="badge-txt" text-anchor="middle" font-weight="700"')
            + "</g>"
        )
        x += w + 10

    # Animated pixel rocket floating on the right side
    rocket_pal = {"R": RED, "D": INK, "W": "#fff8f4", "F": "#f2aaa0"}
    rocket_grid = [
        "...R...",
        "..RRR..",
        ".RRWRR.",
        ".RRWRR.",
        ".RRRRR.",
        "DRRRRRD",
        "D.DDD.D",
    ]
    flame_grid = ["..F.F..", "...R..."]
    s += (
        '<g class="rocket-box">'
        + px_art(rocket_grid, 780, 56, 4.0, rocket_pal, 0.6)
        + '<g class="rocket-flame">' + px_art(flame_grid, 780, 84, 4.0, rocket_pal, 0.6) + "</g>"
        + "</g>"
    )
    css = f"""
      .sum-badge {{
        transform-box: fill-box; transform-origin: center;
        animation: badgeBob 3.2s ease-in-out infinite;
        transition: transform .2s ease; cursor: pointer;
      }}
      .badge-bg, .badge-txt {{ transition: fill .2s ease; }}
      .sum-badge:hover {{ animation-play-state: paused; transform: translateY(-3px) scale(1.06); }}
      .sum-badge:hover .badge-bg {{ fill: {RED}; }}
      .sum-badge:hover .badge-txt {{ fill: {BG}; }}
      .rocket-box {{
        transform-box: fill-box; transform-origin: center;
        animation: rocketFloat 2.4s ease-in-out infinite;
      }}
      .rocket-flame {{ animation: flameFlicker 0.35s steps(1, end) infinite; }}
      @keyframes badgeBob {{ 0%, 70%, 100% {{ transform: translateY(0px); }} 30% {{ transform: translateY(-2.5px); }} }}
      @keyframes rocketFloat {{ 0%, 100% {{ transform: translateY(2px) rotate(-2deg); }} 50% {{ transform: translateY(-6px) rotate(2deg); }} }}
      @keyframes flameFlicker {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.35; }} }}
    """
    save_svg(dest, "summary", 850, 150, s, loc["summary_title"], css=css)

def experience(dest, loc):
    exps = loc["experience"]
    y = 58
    node_ys = []
    blocks = []
    for idx, item in enumerate(exps):
        node_ys.append(y)
        pill_w = len(item["period"]) * 7.2 + 16
        blk = (
            f'<g class="exp-block">'
            f'<rect class="exp-node" x="23" y="{y-5}" width="10" height="10" rx="2" fill="{RED}" style="animation-delay:{idx*0.6:.2f}s"/>'
            + box(46, y-12, pill_w, 20, SHADES[0], 4)
            + t(46 + pill_w/2, y+2, item["period"], 11, RED, 'text-anchor="middle" font-weight="700"')
            + t(56 + pill_w, y+2, item["company"], 14, INK, 'font-weight="700"')
            + t(56 + pill_w + len(item["company"])*9.2 + 10, y+2, "— " + item["role"], 12.5, MUTE)
        )
        by = y + 24
        for b in item["bullets"]:
            blk += (
                f'<g class="exp-bullet">'
                f'<rect class="bul-bg" x="44" y="{by-13}" width="784" height="19" rx="4" fill="transparent"/>'
                f'<rect x="52" y="{by-6}" width="4.5" height="4.5" rx="1" fill="{RED}"/>'
                + t(65, by, b, 12, INK, 'class="bul-txt"')
                + "</g>"
            )
            by += 21
        blk += "</g>"
        blocks.append(blk)
        y = by + 16

    y_start, y_end = node_ys[0], node_ys[-1] + 24
    timeline = (
        f'<line x1="28" y1="{y_start}" x2="28" y2="{y_end}" stroke="{LINE}" stroke-width="2.5"/>'
        f'<line class="git-line" x1="28" y1="{y_start}" x2="28" y2="{y_end}" stroke="{RED}" stroke-width="2" stroke-dasharray="6 4"/>'
        f'<circle cx="28" cy="{y_start}" r="3.5" fill="{RED}">'
        f'<animate attributeName="cy" values="{y_start};{y_end};{y_start}" dur="4.5s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="1;0.45;1" dur="4.5s" repeatCount="indefinite"/>'
        f'</circle>'
    )
    # Animated QA Bug-Radar pulse in top-right corner
    radar = (
        '<g class="radar">'
        f'<circle cx="806" cy="24" r="10" fill="none" stroke="{LINE}" stroke-width="1.2"/>'
        f'<circle class="radar-wave" cx="806" cy="24" r="5" fill="none" stroke="{RED}" stroke-width="1.2"/>'
        f'<circle cx="806" cy="24" r="2.6" fill="{RED}"/>'
        "</g>"
    )
    s = timeline + "".join(blocks) + radar
    css = f"""
      .git-line {{ animation: dashFlow 3s linear infinite; }}
      .exp-node {{ transform-box: fill-box; transform-origin: center; animation: nodePulse 3s ease-in-out infinite; }}
      .exp-bullet {{ transition: transform .2s ease; cursor: pointer; }}
      .bul-bg {{ transition: fill .2s ease; }}
      .bul-txt {{ transition: fill .2s ease; }}
      .exp-bullet:hover {{ transform: translateX(5px); }}
      .exp-bullet:hover .bul-bg {{ fill: #f8e0d8; }}
      .exp-bullet:hover .bul-txt {{ fill: {RED}; }}
      .radar-wave {{ transform-box: fill-box; transform-origin: center; animation: radarPing 2.2s ease-out infinite; }}
      @keyframes dashFlow {{ from {{ stroke-dashoffset: 20; }} to {{ stroke-dashoffset: 0; }} }}
      @keyframes nodePulse {{ 0%, 70%, 100% {{ transform: scale(1); }} 20% {{ transform: scale(1.24); }} }}
      @keyframes radarPing {{ 0% {{ transform: scale(0.7); opacity: 0.95; }} 100% {{ transform: scale(2.4); opacity: 0; }} }}
    """
    save_svg(dest, "experience", 850, y + 6, s, loc["exp_title"], css=css)

def skills(dest, loc):
    s = t(24, 56, loc["qa_heading"], 12.5, RED, 'font-weight="700"')
    for i, sk in enumerate(loc["qa_skills"]):
        y = 82 + i * 24
        s += (
            f'<g class="sk-row">'
            f'<rect class="sk-bg" x="18" y="{y-14}" width="468" height="20" rx="4" fill="transparent"/>'
            f'<rect class="sk-pip" x="26" y="{y-7}" width="6" height="6" rx="1" fill="{RED}" style="animation-delay:{i*0.28:.2f}s"/>'
            + t(40, y, sk, 12, INK, 'class="sk-txt"')
            + "</g>"
        )

    # Divider
    s += f'<line x1="504" y1="44" x2="504" y2="214" stroke="{LINE}" stroke-width="1.2" stroke-dasharray="4 4"/>'
    s += t(524, 56, loc["tools_heading"], 12.5, RED, 'font-weight="700"')

    for i, (tool, lvl) in enumerate(loc["tools"]):
        y = 82 + i * 24
        bars = []
        for k in range(5):
            on = k < lvl
            cls = "meter-on" if on else "meter-off"
            bars.append(
                box(
                    706 + k * 23, y - 10, 19, 10,
                    RED if on else SHADES[0], 2,
                    f'class="{cls}" style="animation-delay:{(i*0.18 + k*0.12):.2f}s"',
                )
            )
        s += (
            f'<g class="tool-row">'
            f'<rect class="tool-bg" x="518" y="{y-14}" width="312" height="20" rx="4" fill="transparent"/>'
            + t(524, y, tool, 12, INK, 'class="tool-txt"')
            + "".join(bars)
            + "</g>"
        )

    css = f"""
      .sk-row, .tool-row {{ transition: transform .2s ease; cursor: pointer; }}
      .sk-bg, .tool-bg {{ transition: fill .2s ease; }}
      .sk-txt, .tool-txt {{ transition: fill .2s ease; }}
      .sk-pip {{ transform-box: fill-box; transform-origin: center; animation: pipSpin 3.6s ease-in-out infinite; }}
      .sk-row:hover {{ transform: translateX(4px); }}
      .sk-row:hover .sk-bg {{ fill: #f8e0d8; }}
      .sk-row:hover .sk-txt {{ fill: {RED}; }}
      .tool-row:hover {{ transform: translateX(4px); }}
      .tool-row:hover .tool-bg {{ fill: #f8e0d8; }}
      .tool-row:hover .tool-txt {{ fill: {RED}; font-weight: 700; }}
      .meter-on {{ transform-box: fill-box; transform-origin: center; animation: meterPulse 2.8s ease-in-out infinite; }}
      @keyframes pipSpin {{ 0%, 75%, 100% {{ transform: rotate(0deg); }} 35% {{ transform: rotate(45deg); }} }}
      @keyframes meterPulse {{ 0%, 100% {{ opacity: 1; transform: scale(1); }} 50% {{ opacity: 0.72; transform: scale(0.92); }} }}
    """
    save_svg(dest, "skills", 850, 230, s, loc["skills_title"], css=css)

def stack(dest):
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
        transition: transform .22s ease; cursor: pointer;
      }}
      .tile-bg {{ transition: fill .22s ease, stroke .22s ease, stroke-width .22s ease; }}
      .stack-icon, .tile-label {{ transition: fill .22s ease; }}
      .stack-tile:hover {{ animation-play-state: paused; transform: translateY(-5px) scale(1.05); }}
      .stack-tile:hover .tile-bg {{ fill: #fff1e8; stroke: {RED}; stroke-width: 1.5; }}
      .stack-tile:hover .stack-icon {{ fill: {RED}; }}
      .stack-tile:hover .tile-label {{ fill: {RED}; font-weight: 700; }}
      @keyframes tileFloat {{ 0%, 65%, 100% {{ transform: translateY(0px); }} 25% {{ transform: translateY(-3px); }} }}
    """
    save_svg(dest, "stack", 850, 232, s, "ls stack/", css=css)

def achievements(dest, loc):
    # Pixel icons: graduation cap, gleaming trophy, certificate medal
    pal = {"R": RED, "D": INK, "G": "#f2aaa0", "W": "#fff8f4"}
    cap_grid = [
        "...DDD...",
        ".DDDDDDD.",
        "DDDDDDDDD",
        ".DRDRDRD.",
        "..DDDDD..",
        "........R",
    ]
    trophy_grid = [
        ".RRRRRRR.",
        "RRRRWRRRR",
        "R.RRRRR.R",
        "..RRRRR..",
        "...RRR...",
        "..DDDDD..",
        ".DDDDDDD.",
    ]
    medal_grid = [
        "..RRRRR..",
        ".RRWWWRR.",
        ".RRWRWRR.",
        "..RRRRR..",
        "..DD.DD..",
        ".DD...DD.",
    ]

    # Row 1: Education
    s = (
        '<g class="ach-card">'
        f'<rect class="ach-bg" x="20" y="46" width="810" height="58" rx="6" fill="#fff8f4" stroke="{LINE}"/>'
        '<g class="icon-bob">' + px_art(cap_grid, 36, 60, 3.2, pal, 0.4) + "</g>"
        + t(80, 66, f'{loc["edu_label"]}  ·  {loc["edu_period"]}', 11, RED, 'font-weight="700"')
        + t(80, 86, f'{loc["edu_school"]} — {loc["edu_detail"]}', 13, INK, 'font-weight="700"')
        + "</g>"
    )

    # Row 2: Awards & Scientific Research
    s += (
        '<g class="ach-card">'
        f'<rect class="ach-bg" x="20" y="114" width="810" height="84" rx="6" fill="#fff8f4" stroke="{LINE}"/>'
        '<g class="icon-bob" style="animation-delay:0.4s">' + px_art(trophy_grid, 36, 140, 3.2, pal, 0.4) + "</g>"
        + t(62, 136, "✦", 10, RED, 'class="star-twinkle"')
        + t(80, 134, f'{loc["award_label"]}  ·  {loc["award_period"]}', 11, RED, 'font-weight="700"')
        + t(80, 154, loc["award_title"], 13, INK, 'font-weight="700"')
        + t(80, 172, loc["award_topic"], 11.5, INK)
        + t(80, 189, loc["award_role"], 11.5, MUTE)
        + "</g>"
    )

    # Row 3: Certificates
    s += (
        '<g class="ach-card">'
        f'<rect class="ach-bg" x="20" y="208" width="810" height="58" rx="6" fill="#fff8f4" stroke="{LINE}"/>'
        '<g class="icon-bob" style="animation-delay:0.8s">' + px_art(medal_grid, 36, 224, 3.2, pal, 0.4) + "</g>"
        + t(80, 228, loc["cert_label"], 11, RED, 'font-weight="700"')
        + t(80, 248, f'{loc["cert_title"]}  ·  {loc["cert_detail"]}', 12.5, INK, 'font-weight="700"')
        + "</g>"
    )

    css = f"""
      .ach-card {{ transition: transform .22s ease; cursor: pointer; }}
      .ach-bg {{ transition: stroke .22s ease, fill .22s ease; }}
      .ach-card:hover {{ transform: translateX(4px); }}
      .ach-card:hover .ach-bg {{ stroke: {RED}; fill: #fdf1ea; }}
      .icon-bob {{ transform-box: fill-box; transform-origin: center; animation: iconFloat 2.6s ease-in-out infinite; }}
      .star-twinkle {{ transform-box: fill-box; transform-origin: center; animation: starPop 1.8s ease-in-out infinite; }}
      @keyframes iconFloat {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-3px); }} }}
      @keyframes starPop {{ 0%, 100% {{ opacity: 0.3; transform: scale(0.75); }} 50% {{ opacity: 1; transform: scale(1.25); }} }}
    """
    save_svg(dest, "achievements", 850, 280, s, loc["ach_title"], css=css)

def projects(dest, loc):
    for i, p in enumerate(loc["projects"]):
        has_url = bool(p.get("url"))
        arrow = t(396, 30, "↗", 14, RED, 'class="proj-arrow" text-anchor="end"') if has_url else t(396, 30, "QA", 10.5, RED, 'class="proj-arrow" text-anchor="end" font-weight="700"')
        s = (
            '<g class="proj-head">'
            + box(20, 20, 10, 10, RED, 2, 'class="proj-dot"')
            + t(38, 30, p["title"], 14.5, INK, 'class="proj-title" font-weight="700"')
            + arrow
            + t(20, 49, p["meta"], 11, RED)
            + "</g>"
        )
        s += "".join(t(20, 72 + k*18, line, 11.5, MUTE, 'class="proj-desc"') for k, line in enumerate(p["desc"]))
        x = 20
        for idx, tag in enumerate(p["tags"]):
            w = len(tag)*6.8 + 16
            s += (
                f'<g class="tag-pill" style="animation-delay:{idx*0.35 + i*0.2:.2f}s">'
                + box(x, 114, w, 22, SHADES[0], 4, 'class="tag-bg"')
                + t(x+8, 129, tag, 11, INK, 'class="tag-txt"')
                + "</g>"
            )
            x += w + 8
        css = f"""
          .proj-dot {{ transform-box: fill-box; transform-origin: center; animation: dotBreath 3s ease-in-out infinite; transition: transform .25s ease; }}
          .proj-title {{ transition: fill .22s ease, transform .22s ease; }}
          .proj-arrow {{ opacity: 0.65; transition: transform .22s ease, opacity .22s ease; }}
          .proj-desc {{ transition: fill .22s ease; }}
          svg:hover .proj-dot {{ transform: scale(1.25) rotate(45deg); }}
          svg:hover .proj-title {{ fill: {RED}; transform: translateX(3px); }}
          svg:hover .proj-arrow {{ opacity: 1; transform: translate(2px, -2px); }}
          svg:hover .proj-desc {{ fill: {INK}; }}
          .tag-pill {{ transform-box: fill-box; transform-origin: center; animation: tagFloat 3.6s ease-in-out infinite; transition: transform .2s ease; cursor: pointer; }}
          .tag-bg, .tag-txt {{ transition: fill .2s ease; }}
          .tag-pill:hover {{ animation-play-state: paused; transform: translateY(-3px) scale(1.06); }}
          .tag-pill:hover .tag-bg {{ fill: {RED}; }}
          .tag-pill:hover .tag-txt {{ fill: {BG}; font-weight: 700; }}
          @keyframes dotBreath {{ 0%, 100% {{ transform: scale(1); }} 50% {{ transform: scale(1.18); }} }}
          @keyframes tagFloat {{ 0%, 70%, 100% {{ transform: translateY(0px); }} 30% {{ transform: translateY(-1.8px); }} }}
        """
        save_svg(dest, f"project{i+1}", 420, 152, s, css=css)

def stats(dest, loc, u):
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
    for i, (label, v) in enumerate(zip(loc["stats_labels"], vals)):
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
                    x + (k % 3)*13, 180 - row_idx*13, 11, 11,
                    RED if active else SHADES[0], 2,
                    f'class="{cls}" style="animation-delay:{delay:.2f}s"',
                )
            )
        s += (
            '<g class="stat-col">'
            f'<rect x="{x-6}" y="38" width="50" height="182" rx="6" fill="transparent"/>'
            + "".join(cells)
            + t(x+18, 53, "–" if v is None else v, 15, INK, 'class="stat-val" text-anchor="middle" font-weight="700"')
            + t(x+18, 212, label, 11, MUTE, 'class="stat-lbl" text-anchor="middle"')
            + "</g>"
        )
    css = f"""
      .stat-col {{ transform-box: fill-box; transform-origin: center bottom; transition: transform .22s ease; cursor: pointer; }}
      .bar-on {{ transform-box: fill-box; transform-origin: center; animation: barPulse 2.8s ease-in-out infinite; transition: fill .2s ease; }}
      .bar-off {{ transition: fill .2s ease; }}
      .stat-val, .stat-lbl {{ transition: fill .2s ease; }}
      .stat-col:hover {{ transform: translateY(-4px); }}
      .stat-col:hover .bar-on {{ fill: #a90d14; }}
      .stat-col:hover .bar-off {{ fill: #f2d2c8; }}
      .stat-col:hover .stat-val {{ fill: {RED}; }}
      .stat-col:hover .stat-lbl {{ fill: {INK}; font-weight: 700; }}
      @keyframes barPulse {{ 0%, 100% {{ opacity: 1; transform: scale(1); }} 50% {{ opacity: 0.72; transform: scale(0.92); }} }}
    """
    save_svg(dest, "stats", 420, 230, s, "git stats", css=css)

def langs(dest, loc, u):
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
            20 + (k % 10)*16, 48 + (k // 10)*16, 14, 14, col, 2,
            f'class="lang-cell" style="animation-delay:{((k%10)+(k//10))*0.09:.2f}s"',
        )
        for k, col in enumerate(cells)
    )
    for i, (n, v) in enumerate(top):
        y = 62 + i*27
        s += (
            '<g class="lang-row">'
            f'<rect class="lang-row-bg" x="194" y="{y-15}" width="212" height="22" rx="4" fill="transparent"/>'
            + box(200, y-10, 11, 11, cols[i], 2, 'class="lang-swatch"')
            + t(218, y, n, 12, INK, 'class="lang-name"')
            + t(400, y, f"{v/allb*100:.0f}%", 12, MUTE, 'class="lang-pct" text-anchor="end"')
            + "</g>"
        )
    if not top:
        s += t(200, 125, loc["lang_empty"], 12, MUTE)
    css = f"""
      .lang-cell {{ transform-box: fill-box; transform-origin: center; animation: waffleWave 4.2s ease-in-out infinite; transition: transform .18s ease, stroke .18s ease; cursor: pointer; }}
      .lang-cell:hover {{ animation-play-state: paused; transform: scale(1.24); stroke: {INK}; stroke-width: 1.2; }}
      .lang-row {{ transition: transform .2s ease; cursor: pointer; }}
      .lang-row-bg {{ transition: fill .2s ease; }}
      .lang-swatch {{ transform-box: fill-box; transform-origin: center; transition: transform .2s ease; }}
      .lang-name, .lang-pct {{ transition: fill .2s ease; }}
      .lang-row:hover {{ transform: translateX(4px); }}
      .lang-row:hover .lang-row-bg {{ fill: #f8e0d8; }}
      .lang-row:hover .lang-swatch {{ transform: scale(1.25); }}
      .lang-row:hover .lang-name {{ fill: {RED}; font-weight: 700; }}
      .lang-row:hover .lang-pct {{ fill: {INK}; font-weight: 700; }}
      @keyframes waffleWave {{ 0%, 72%, 100% {{ opacity: 1; transform: scale(1); }} 20% {{ opacity: 0.72; transform: scale(0.9); }} }}
    """
    save_svg(dest, "languages", 420, 230, s, "cloc --languages", css=css)

def activity(dest, loc, u):
    cal = u and u["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-53:] if cal else [{"contributionDays": [{"contributionCount": 0}]*7}]*53
    days = [d for w in weeks for d in w["contributionDays"]]
    top = max(d["contributionCount"] for d in days) or 1

    grid_y = 68
    s = ""
    for i, w in enumerate(weeks):
        for j, d in enumerate(w["contributionDays"]):
            v = d["contributionCount"]
            col = SHADES[0] if not v else SHADES[1 + min(3, int(v/top*3.99))]
            cls = "day-active" if v else "day-empty"
            delay = (i * 0.06 + j * 0.12) % 4.0
            s += box(
                20 + i*11.4, grid_y + j*11.4, 9.6, 9.6, col, 2,
                f'class="day-cell {cls}" style="animation-delay:{delay:.2f}s"',
            )

    hero_pal = {"R": RED, "D": INK, "S": "#f2aaa0", "W": "#fff8f4"}
    hero_body = [".RRRR.", "RRRRRR", ".DSSSD", ".SSSS.", ".DRRD.", "SRRRRS", ".DDDD."]
    hero_legs_a = ["D....D", "DD..DD"]
    hero_legs_b = ["..DD..", ".D..D."]

    bug_pal = {"D": INK, "R": RED, "W": "#fff8f4"}
    bug_sprite = [".D..D.", "..DD..", ".DDDD.", "DWDDWD", "DRDDRD", ".DDDD.", "D.DD.D"]

    cat_pal = {"D": INK, "R": RED, "P": "#f2aaa0", "W": "#fff8f4"}
    cat_body = ["D.....D", "DD...DD", "DDDDDDD", "DWDDWD.", "DDPDDD.", ".DDDDD.", ".DRRRD.", ".DDDDD.", ".D...D."]

    stage_clip = '<clipPath id="actStageClip"><rect x="18" y="34" width="608" height="36"/></clipPath>'
    s += '<g clip-path="url(#actStageClip)">'
    s += f'<line x1="20" y1="65" x2="622" y2="65" stroke="{LINE}" stroke-width="1" stroke-dasharray="4 4"/>'
    s += '<g class="act-bug-track"><g class="act-bug-bob">' + px_art(bug_sprite, 0, 48, 2.3, bug_pal, 0.3) + "</g></g>"
    s += (
        '<g class="act-hero-track"><g class="act-hero-hop">'
        + px_art(hero_body, 0, 43, 2.3, hero_pal, 0.3)
        + '<g class="leg-a">' + px_art(hero_legs_a, 0, 59.1, 2.3, hero_pal, 0.3) + "</g>"
        + '<g class="leg-b">' + px_art(hero_legs_b, 0, 59.1, 2.3, hero_pal, 0.3) + "</g>"
        + "</g></g>"
    )
    for cx, dly in ((295, "0s"), (475, "1.8s")):
        s += (
            f'<g class="act-coin" style="animation-delay:{dly}">'
            f'<rect x="{cx}" y="42" width="7" height="9" rx="2" fill="{RED}"/>'
            f'<rect x="{cx+2}" y="44" width="3" height="5" rx="1" fill="#fdf1ea"/>'
            "</g>"
        )
    s += "</g>"

    s += (
        '<g class="cat-buddy">'
        '<rect x="782" y="122" width="46" height="44" rx="6" fill="transparent"/>'
        + px_art(cat_body, 796, 130, 3.0, cat_pal, 0.5)
        + f'<rect class="cat-tail" x="818" y="146" width="8" height="3.2" rx="1.5" fill="{INK}"/>'
        + f'<rect class="cat-blink" x="799" y="139" width="3" height="3" fill="{INK}"/>'
        + f'<rect class="cat-blink" x="808" y="139" width="3" height="3" fill="{INK}"/>'
        + t(807, 126, "♥", 10, RED, 'class="cat-heart" text-anchor="middle"')
        + "</g>"
    )

    run = best = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    cur, rest = 0, days[:]
    if rest and not rest[-1]["contributionCount"]:
        rest.pop()
    while rest and rest.pop()["contributionCount"]:
        cur += 1

    act_vals = [cal["totalContributions"] if cal else "–", cur if cal else "–", best if cal else "–"]
    for i, (label, v) in enumerate(zip(loc["act_labels"], act_vals)):
        sy = 58 + i*36
        s += (
            '<g class="streak-item">'
            f'<rect class="streak-bg" x="638" y="{sy-14}" width="150" height="32" rx="5" fill="transparent"/>'
            + t(645, sy, label, 11, MUTE, 'class="streak-lbl"')
            + t(645, sy+17, v, 17, RED, 'class="streak-val" font-weight="700"')
            + "</g>"
        )

    css = f"""
      .day-cell {{ transform-box: fill-box; transform-origin: center; transition: transform .16s ease, stroke .16s ease; cursor: pointer; }}
      .day-active {{ animation: dayTwinkle 3.8s ease-in-out infinite; }}
      .day-cell:hover {{ animation-play-state: paused; transform: scale(1.45); stroke: {INK}; stroke-width: 1.2; }}
      .act-hero-track {{ animation: heroPatrol 11s linear infinite; }}
      .act-hero-hop {{ animation: heroHop 2.2s ease-in-out infinite; }}
      .act-bug-track {{ animation: bugPatrol 11s linear infinite; }}
      .act-bug-bob {{ animation: bugBob 0.55s ease-in-out infinite; }}
      .leg-a {{ animation: stepA 0.32s steps(1, end) infinite; }}
      .leg-b {{ animation: stepB 0.32s steps(1, end) infinite; }}
      .act-coin {{ transform-box: fill-box; transform-origin: center; animation: coinFloat 2.4s ease-in-out infinite; }}
      .cat-buddy {{ transform-box: fill-box; transform-origin: center bottom; animation: catBob 2.6s ease-in-out infinite; transition: transform .2s ease; cursor: pointer; }}
      .cat-buddy:hover {{ animation-play-state: paused; transform: translateY(-5px) scale(1.12); }}
      .cat-tail {{ transform-box: fill-box; transform-origin: left center; animation: tailWag 1.2s ease-in-out infinite; }}
      .cat-blink {{ animation: eyeBlink 3.6s steps(1, end) infinite; }}
      .cat-heart {{ transform-box: fill-box; transform-origin: center; animation: heartPop 2.6s ease-in-out infinite; }}
      .streak-item {{ transition: transform .2s ease; cursor: pointer; }}
      .streak-bg {{ transition: fill .2s ease; }}
      .streak-item:hover {{ transform: translateX(4px); }}
      .streak-item:hover .streak-bg {{ fill: #f8e0d8; }}
      @keyframes dayTwinkle {{ 0%, 75%, 100% {{ opacity: 1; }} 30% {{ opacity: 0.65; }} }}
      @keyframes heroPatrol {{ 0% {{ transform: translateX(-20px); }} 100% {{ transform: translateX(635px); }} }}
      @keyframes bugPatrol {{ 0% {{ transform: translateX(55px); }} 100% {{ transform: translateX(710px); }} }}
      @keyframes heroHop {{ 0%, 60%, 100% {{ transform: translateY(0px); }} 75% {{ transform: translateY(-9px); }} }}
      @keyframes bugBob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-2.5px); }} }}
      @keyframes stepA {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes stepB {{ 0%, 49% {{ opacity: 0; }} 50%, 100% {{ opacity: 1; }} }}
      @keyframes coinFloat {{ 0%, 100% {{ transform: translateY(0px) scaleX(1); }} 50% {{ transform: translateY(-4px) scaleX(0.35); }} }}
      @keyframes catBob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-2px); }} }}
      @keyframes tailWag {{ 0%, 100% {{ transform: rotate(-16deg); }} 50% {{ transform: rotate(22deg); }} }}
      @keyframes eyeBlink {{ 0%, 92%, 100% {{ opacity: 0; }} 93%, 98% {{ opacity: 1; }} }}
      @keyframes heartPop {{ 0%, 100% {{ opacity: 0.25; transform: translateY(2px) scale(0.85); }} 50% {{ opacity: 1; transform: translateY(-4px) scale(1.15); }} }}
    """
    save_svg(dest, "activity", 850, 178, s, 'git log --since="1 year ago"', css=css, defs=stage_clip)

def game(dest):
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
        return f'<path d="M {hx} {GROUND_Y} Q {hx + w/2} {GROUND_Y - h*1.8} {hx + w} {GROUND_Y} Z" fill="#f8e0d8" stroke="#f0cfc4" stroke-width="1"/>'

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
            '<g class="qblock-wrap">'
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
    bug_grid = ["..DDDD..", ".DDDDDD.", "DDWDDWDD", "DDRDDRDD", ".DDDDDD.", "DD....DD"]
    def bug(gx, animated=False):
        cls = "bug-squish" if animated else ""
        fixed_tag = f'<text class="fixed-pop" x="{gx+10}" y="{GROUND_Y-24}" font-size="9" fill="{RED}" font-weight="700" text-anchor="middle">FIXED!</text>' if animated else ""
        return '<g class="bug-wrap">' + fixed_tag + f'<g class="{cls}">' + px_art(bug_grid, gx, GROUND_Y - 15, 2.5, bug_pal, 0.3) + "</g></g>"

    mario_pal = {"R": RED, "D": INK, "S": "#f2aaa0", "B": "#7d0a10", "W": "#fff8f4"}
    mario_top = ["..RRRRR..", ".RRRRRRRR", ".BBBSSDS.", "BSBSSSDS.", "BSBBSSSSD", ".BSSSSBB.", "..RRRRR..", ".RDRRRDR.", "SRDRRRDRS", "..DDDDD.."]
    mario_leg1 = ["..DD.DD..", ".DD...DD."]
    mario_leg2 = ["...DDD...", "..DD.DD.."]

    clouds_svg = "".join(cloud(80+o, 56, 1.0) + cloud(310+o, 66, 0.85) + cloud(570+o, 52, 1.1) + cloud(840+o, 62, 0.9) for o in (0, W_PERIOD))
    hills_svg = "".join(hill(40+o, 120, 26) + hill(340+o, 160, 34) + hill(680+o, 130, 28) + hill(910+o, 150, 30) for o in (0, W_PERIOD))

    world_svg = ""
    for bx in range(0, W_PERIOD * 2, 24):
        world_svg += (
            f'<rect x="{bx}" y="{GROUND_Y}" width="24" height="11" fill="#f0cfc4" stroke="#d8b0a4" stroke-width="0.8"/>'
            f'<rect x="{bx+12}" y="{GROUND_Y+11}" width="24" height="11" fill="#e8bfb2" stroke="#d8b0a4" stroke-width="0.8"/>'
        )
    world_svg += f'<line x1="0" y1="{GROUND_Y}" x2="{W_PERIOD*2}" y2="{GROUND_Y}" stroke="{RED}" stroke-width="2"/>'

    for offset in (0, W_PERIOD):
        is_main = offset == 0
        world_svg += pipe(315 + offset, 26)
        world_svg += brick(565 + offset, 94) + qblock(585 + offset, 94, animated=is_main) + brick(605 + offset, 94)
        world_svg += bug(810 + offset, animated=is_main)
        world_svg += pipe(1035 + offset, 30)

    hud = (
        '<g class="game-hud">'
        '<rect x="592" y="14" width="238" height="22" rx="4" fill="#f8e0d8"/>'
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
        + '<g class="g-hero"><g class="hero-hover">'
        + px_art(mario_top, 124, 114, 2.5, mario_pal, 0.3)
        + '<g class="m-leg-a">' + px_art(mario_leg1, 124, 139, 2.5, mario_pal, 0.3) + "</g>"
        + '<g class="m-leg-b">' + px_art(mario_leg2, 124, 139, 2.5, mario_pal, 0.3) + "</g>"
        + "</g></g></g>"
        + f'<rect x="20" y="42" width="810" height="124" rx="6" fill="none" stroke="{LINE}" stroke-width="1.2" class="game-frame"/>'
    )
    css = f"""
      .g-clouds {{ animation: scrollSlow 32s linear infinite; }}
      .g-hills {{ animation: scrollMid 20s linear infinite; }}
      .g-world {{ animation: scrollWorld 12s linear infinite; }}
      .g-hero {{ animation: heroJump 12s linear infinite; }}
      .hero-hover {{ transform-box: fill-box; transform-origin: center bottom; transition: transform .2s ease; cursor: pointer; }}
      .hero-hover:hover {{ transform: scale(1.18); }}
      .m-leg-a {{ animation: mStepA 0.26s steps(1, end) infinite; }}
      .m-leg-b {{ animation: mStepB 0.26s steps(1, end) infinite; }}
      .qblock-bump {{ animation: qBump 12s ease-out infinite; }}
      .coin-pop {{ animation: coinPop 12s ease-out infinite; opacity: 0; }}
      .bug-squish {{ transform-box: fill-box; transform-origin: center bottom; animation: bugSquish 12s ease-out infinite; }}
      .fixed-pop {{ animation: fixedPop 12s ease-out infinite; opacity: 0; }}
      .hud-coin {{ transform-box: fill-box; transform-origin: center; animation: hudSpin 1.8s ease-in-out infinite; }}
      .game-hud {{ transition: transform .2s ease; cursor: pointer; }}
      .game-hud:hover {{ transform: translateY(-2px); }}
      svg:hover .game-frame {{ stroke: {RED}; stroke-width: 1.6; }}
      @keyframes scrollSlow {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-{W_PERIOD}px); }} }}
      @keyframes scrollMid {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-{W_PERIOD}px); }} }}
      @keyframes scrollWorld {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-{W_PERIOD}px); }} }}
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
      @keyframes qBump {{ 0%, 41% {{ transform: translateY(0px); }} 42.5% {{ transform: translateY(-7px); }} 45%, 100% {{ transform: translateY(0px); }} }}
      @keyframes coinPop {{ 0%, 41.2% {{ opacity: 0; transform: translateY(4px); }} 42.2% {{ opacity: 1; transform: translateY(-6px); }} 47% {{ opacity: 1; transform: translateY(-18px); }} 51%, 100% {{ opacity: 0; transform: translateY(-22px); }} }}
      @keyframes bugSquish {{ 0%, 62% {{ transform: scaleY(1); opacity: 1; }} 63.5% {{ transform: scaleY(0.28); opacity: 1; }} 68%, 100% {{ transform: scaleY(0.28); opacity: 0; }} }}
      @keyframes fixedPop {{ 0%, 62% {{ opacity: 0; transform: translateY(6px); }} 63.5% {{ opacity: 1; transform: translateY(-4px); }} 69% {{ opacity: 1; transform: translateY(-14px); }} 73%, 100% {{ opacity: 0; transform: translateY(-18px); }} }}
      @keyframes mStepA {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes mStepB {{ 0%, 49% {{ opacity: 0; }} 50%, 100% {{ opacity: 1; }} }}
      @keyframes hudSpin {{ 0%, 100% {{ transform: scaleX(1); }} 50% {{ transform: scaleX(0.25); }} }}
    """
    save_svg(dest, "game", 850, 180, s, "./mario-runner --auto", css=css, defs=defs)

def render_cv_blocks(lang_code):
    is_vi = lang_code == "vi"
    loc = cfg[lang_code]
    prefix = "profile" if is_vi else "profile/en"
    pages_base = cfg.get("pages_url") or f"https://{user}.github.io/{user}/"
    lang_q = "" if is_vi else "?lang=en"

    def section_url(sec):
        return f"{pages_base}{lang_q}#{sec}"

    def box_link(path, w, alt, sec, custom_url=""):
        href = custom_url or section_url(sec)
        return f'<a href="{e(href)}"><picture><img src="{path}" width="{w}" alt="{e(alt)}" /></picture></a>'

    p = loc["projects"]
    blocks = [
        f'<p align="center">{box_link(f"{prefix}/header.svg", "100%", cfg["display_name"], "header")}</p>',
        f'<p align="center">{box_link(f"{prefix}/summary.svg", "100%", "CV Summary", "summary")}</p>',
        f'<p align="center">{box_link(f"{prefix}/experience.svg", "100%", "Work Experience", "experience")}</p>',
        f'<p align="center">{box_link(f"{prefix}/skills.svg", "100%", "Unified Dev & QA Skills", "skills")}</p>',
        f'<p align="center">{box_link("profile/stack.svg", "100%", "Tech Stack: " + ", ".join(icons), "stack")}</p>',
        f'<p align="center">{box_link(f"{prefix}/achievements.svg", "100%", "Education, Awards & Certificates", "achievements")}</p>',
        (
            '<p align="center">\n'
            f'  {box_link(f"{prefix}/project1.svg", "49%", p[0]["title"], "projects", p[0].get("url"))}\n'
            f'  {box_link(f"{prefix}/project2.svg", "49%", p[1]["title"], "projects", p[1].get("url"))}\n'
            '</p>'
        ),
        (
            '<p align="center">\n'
            f'  {box_link(f"{prefix}/project3.svg", "49%", p[2]["title"], "projects", p[2].get("url"))}\n'
            f'  {box_link(f"{prefix}/project4.svg", "49%", p[3]["title"], "projects", p[3].get("url"))}\n'
            '</p>'
        ),
        f'<p align="center">{box_link(f"{prefix}/project5.svg", "49%", p[4]["title"], "projects", p[4].get("url"))}</p>',
        (
            '<p align="center">\n'
            f'  {box_link(f"{prefix}/stats.svg", "49%", "GitHub Stats", "stats")}\n'
            f'  {box_link(f"{prefix}/languages.svg", "49%", "Top Languages", "stats")}\n'
            '</p>'
        ),
        f'<p align="center">{box_link(f"{prefix}/activity.svg", "100%", "Commit Activity", "activity")}</p>',
        f'<p align="center">{box_link("profile/game.svg", "100%", "Mario Auto-Runner Mini Game", "game")}</p>',
    ]
    return "\n".join(blocks)

def write_readmes():
    links_html = " · ".join(
        f'<a href="{e(url)}"><b>{n}</b></a>'
        for n, url in [
            ("Interactive CV", cfg.get("pages_url") or (f"https://{user}.github.io/{user}/" if user else "")),
            ("GitHub", f"https://github.com/{user}" if user else ""),
            ("LinkedIn", cfg["linkedin"]),
            ("Email", "mailto:" + cfg["email"]),
            (f"Tel: {cfg['phone']}", f"tel:{cfg['phone']}"),
        ] if url
    )

    # README.md: single clean 1-row language bar in <summary> (no duplicate bar, no navigation to /blob/main/)
    lang_bar_row = (
        '<picture><img src="profile/btn_vi_on.svg" height="32" alt="Tiếng Việt" /></picture>'
        ' &nbsp; '
        '<picture><img src="profile/btn_en_off.svg" height="32" alt="English" /></picture>'
    )
    md_vi = [
        '<div align="center">',
        "",
        '<details>',
        f'<summary>{lang_bar_row}</summary>',
        '<br/>',
        render_cv_blocks("en"),
        '<hr/>',
        '</details>',
        "",
        render_cv_blocks("vi"),
        "",
        f'<p align="center">{links_html}</p>',
        "",
        "</div>",
        "",
    ]
    (root / "README.md").write_text("\n".join(md_vi), encoding="utf-8")

    # README.en.md: English CV ONLY (zero stacking/duplication) + 1-click return to GitHub Profile (Vietnamese)
    vi_home = f"https://github.com/{user}" if user else "README.md"
    en_bar = (
        '<p align="center">\n'
        f'  <a href="{e(vi_home)}"><picture><img src="profile/btn_vi_off.svg" height="32" alt="Tiếng Việt" /></picture></a>\n'
        '  &nbsp;\n'
        '  <picture><img src="profile/btn_en_on.svg" height="32" alt="English" /></picture>\n'
        '</p>'
    )
    md_en = [
        '<div align="center">',
        "",
        en_bar,
        "",
        render_cv_blocks("en"),
        "",
        f'<p align="center">{links_html}</p>',
        "",
        "</div>",
        "",
    ]
    (root / "README.en.md").write_text("\n".join(md_en), encoding="utf-8")

def write_interactive_page():
    header_vi = (out_root / "header.svg").read_text(encoding="utf-8")
    header_en = (out_root / "en" / "header.svg").read_text(encoding="utf-8")
    html = f"""<!DOCTYPE html>
<html lang="vi" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Interactive CV — {e(cfg["display_name"])} | Full-Stack Dev &amp; Software Tester</title>
  <meta name="description" content="Interactive CV of {e(cfg['display_name'])} — Full-Stack Developer &amp; Software Tester (QA)" />
  <style>
    :root {{
      --page-bg: #161010;
      --bar-bg: rgba(29, 19, 18, 0.88);
      --bar-border: rgba(240, 207, 196, 0.25);
      --bar-text: #fdf1ea;
      --cream: #fdf1ea;
      --red: #d7141c;
      --ink: #2b1512;
      --mute: #98706a;
      --line: #f0cfc4;
    }}
    [data-theme="light"] {{
      --page-bg: #f6e7df;
      --bar-bg: rgba(253, 241, 234, 0.92);
      --bar-border: #f0cfc4;
      --bar-text: #2b1512;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      padding: 68px 16px 56px;
      background: var(--page-bg);
      color: var(--bar-text);
      display: flex;
      justify-content: center;
      font-family: Consolas, Menlo, "DejaVu Sans Mono", monospace;
      transition: background .3s ease, color .3s ease;
      overflow-x: hidden;
    }}

    /* Top scroll progress bar */
    #scroll-progress {{
      position: fixed;
      top: 0; left: 0;
      height: 3px;
      width: 0%;
      background: linear-gradient(90deg, #d7141c, #ff5e62, #f2aaa0);
      z-index: 1000;
      transition: width .08s linear;
    }}

    /* Sticky Terminal Control Bar */
    .topbar {{
      position: fixed;
      top: 8px;
      left: 50%;
      transform: translateX(-50%);
      width: min(850px, calc(100% - 24px));
      background: var(--bar-bg);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
      border: 1px solid var(--bar-border);
      border-radius: 12px;
      padding: 8px 12px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
      z-index: 900;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
    }}
    .brand {{
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 12px;
      font-weight: 700;
    }}
    .bug-counter {{
      background: rgba(215, 20, 28, 0.16);
      border: 1px solid rgba(215, 20, 28, 0.45);
      color: #ff6b72;
      padding: 3px 8px;
      border-radius: 999px;
      font-size: 11px;
      white-space: nowrap;
      transition: transform .2s ease;
    }}
    [data-theme="light"] .bug-counter {{ color: #d7141c; background: #f8e0d8; }}
    .bug-counter.pop {{ transform: scale(1.18); }}

    .lang-bar {{
      display: flex;
      align-items: center;
      gap: 6px;
    }}
    .lang-btn {{
      border: 1.3px solid var(--line);
      background: var(--cream);
      color: var(--ink);
      font-family: inherit;
      font-size: 12px;
      font-weight: 700;
      padding: 5px 14px;
      border-radius: 999px;
      cursor: pointer;
      transition: all .2s ease;
    }}
    .lang-btn:hover {{ border-color: var(--red); transform: translateY(-1px); }}
    .lang-btn.active {{
      background: var(--red);
      color: var(--cream);
      border-color: var(--red);
      box-shadow: 0 2px 10px rgba(215, 20, 28, 0.35);
    }}

    .actions {{
      display: flex;
      align-items: center;
      gap: 6px;
    }}
    .act-btn {{
      border: 1px solid var(--bar-border);
      background: transparent;
      color: var(--bar-text);
      font-family: inherit;
      font-size: 11.5px;
      font-weight: 700;
      padding: 5px 9px;
      border-radius: 7px;
      cursor: pointer;
      transition: all .2s ease;
      white-space: nowrap;
    }}
    .act-btn:hover {{
      border-color: var(--red);
      color: var(--red);
      transform: translateY(-1px);
    }}

    .wrap {{
      width: 100%;
      max-width: 850px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      transition: opacity .2s ease;
    }}
    .wrap.fading {{ opacity: 0.45; }}

    /* Subtle 3D tilt + hover glow container */
    .card-shell, .anchor-sec {{
      scroll-margin-top: 76px;
    }}
    .card-shell {{
      position: relative;
      border-radius: 9px;
      transition: transform .18s ease-out, box-shadow .25s ease;
      will-change: transform;
    }}
    .card-shell:hover {{
      box-shadow: 0 10px 26px rgba(215, 20, 28, 0.16);
    }}
    .target-flash {{
      animation: targetGlow 1.5s ease-out;
    }}
    @keyframes targetGlow {{
      0% {{ box-shadow: 0 0 0 3px #d7141c, 0 0 28px rgba(215, 20, 28, 0.55); }}
      100% {{ box-shadow: 0 0 0 0 rgba(215, 20, 28, 0); }}
    }}
    .row {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
    }}
    .row-center {{
      display: flex;
      justify-content: center;
    }}
    .row-center .card-shell {{
      width: calc(50% - 6px);
    }}
    @media (max-width: 720px) {{
      body {{ padding-top: 108px; }}
      .row {{ grid-template-columns: 1fr; }}
      .row-center .card-shell {{ width: 100%; }}
    }}

    .banner-box svg {{
      width: 100%;
      height: auto;
      display: block;
    }}
    .banner-box .p-px, .banner-box .l-wrap {{ transition: none !important; }}
    .banner-box .p-d0:hover, .banner-box .p-d1:hover, .banner-box .p-d2:hover, .banner-box .p-d3:hover,
    .banner-box .l-d0:hover, .banner-box .l-d1:hover, .banner-box .l-d2:hover, .banner-box .l-d3:hover {{
      transform: none;
    }}
    .hidden {{ display: none !important; }}
    object {{ width: 100%; display: block; }}

    .proj-link {{
      position: relative;
      display: block;
      text-decoration: none;
    }}
    .proj-open-badge {{
      position: absolute;
      right: 10px;
      bottom: 10px;
      background: var(--red);
      color: var(--cream);
      font-size: 10px;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 4px;
      opacity: 0;
      transform: translateY(4px);
      transition: all .2s ease;
      pointer-events: none;
    }}
    .proj-link:hover .proj-open-badge {{
      opacity: 1;
      transform: translateY(0);
    }}

    /* Interactive Playable + Auto-Run Mario Card */
    .game-card {{
      background: var(--cream);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 12px 18px 16px;
      color: var(--ink);
      transition: border-color .25s ease;
    }}
    .game-card:hover {{ border-color: var(--red); }}
    .game-top {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 10px;
    }}
    .game-title {{
      font-size: 14px;
      font-weight: 700;
      display: flex;
      align-items: center;
      gap: 6px;
    }}
    .blink-cur {{
      display: inline-block;
      width: 7px; height: 14px;
      background: var(--red);
      border-radius: 1px;
      animation: curBlink 1.1s steps(1, end) infinite;
    }}
    @keyframes curBlink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    .game-hud {{
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 11.5px;
      font-weight: 700;
    }}
    .hud-pill {{
      background: #f8e0d8;
      color: var(--ink);
      padding: 4px 10px;
      border-radius: 4px;
    }}
    .hud-pill span {{ color: var(--red); }}
    .mode-btn {{
      border: 1px solid var(--red);
      background: var(--red);
      color: var(--cream);
      font-family: inherit;
      font-size: 11px;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 4px;
      cursor: pointer;
    }}
    .mode-btn.auto {{ background: #f8e0d8; color: var(--red); }}
    #mario-canvas {{
      width: 100%;
      height: auto;
      display: block;
      border: 1.2px solid var(--line);
      border-radius: 6px;
      background: #fff8f4;
      cursor: pointer;
    }}
    .game-hint {{
      margin-top: 6px;
      font-size: 11px;
      color: var(--mute);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 6px;
    }}

    /* Toast notification */
    #toast {{
      position: fixed;
      bottom: 22px;
      left: 50%;
      transform: translateX(-50%) translateY(20px);
      background: var(--ink);
      color: var(--cream);
      border: 1.2px solid var(--red);
      padding: 8px 16px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 700;
      opacity: 0;
      pointer-events: none;
      transition: all .22s ease;
      z-index: 1200;
    }}
    #toast.show {{ opacity: 1; transform: translateX(-50%) translateY(0); }}

    /* Crawling QA Bug Hunter sprite */
    .roam-bug {{
      position: fixed;
      z-index: 950;
      cursor: crosshair;
      user-select: none;
      padding: 6px;
      transition: transform .15s ease;
    }}
    .roam-bug:hover {{ transform: scale(1.25); }}
    .bug-burst {{
      position: fixed;
      z-index: 960;
      color: var(--red);
      font-size: 12px;
      font-weight: 700;
      pointer-events: none;
      animation: burstUp .85s ease-out forwards;
    }}
    @keyframes burstUp {{
      0% {{ opacity: 1; transform: translateY(0) scale(1); }}
      100% {{ opacity: 0; transform: translateY(-28px) scale(1.25); }}
    }}

    .links {{
      text-align: center;
      margin-top: 6px;
      color: var(--mute);
      font-size: 13.5px;
    }}
    .links a {{ color: var(--bar-text); text-decoration: none; font-weight: 700; }}
    .links a:hover {{ color: var(--red); }}

    @media print {{
      body {{ background: #ffffff !important; padding: 0 !important; }}
      .topbar, #scroll-progress, .game-card, .roam-bug, #toast {{ display: none !important; }}
      .card-shell {{ box-shadow: none !important; transform: none !important; break-inside: avoid; }}
    }}
  </style>
</head>
<body>
  <div id="scroll-progress"></div>

  <header class="topbar">
    <div class="brand">
      <span>$ ./duy-cv</span>
      <span id="bug-counter" class="bug-counter" title="Click crawling pixel bugs to fix them!">Bugs Fixed: 0</span>
    </div>
    <div class="lang-bar">
      <button id="btn-vi" class="lang-btn active" onclick="setLang('vi')">VN Tiếng Việt ●</button>
      <button id="btn-en" class="lang-btn" onclick="setLang('en')">EN English</button>
    </div>
    <div class="actions">
      <button class="act-btn" onclick="copyText('{e(cfg['email'])}', 'Email')" title="Copy Email">✉ Email</button>
      <button class="act-btn" onclick="copyText('{e(cfg['phone'])}', 'SĐT')" title="Copy Phone">📞 Tel</button>
      <button class="act-btn" onclick="window.print()" title="Print / Save PDF">⬇ PDF</button>
      <button id="theme-btn" class="act-btn" onclick="toggleTheme()" title="Toggle Light/Dark">☀</button>
    </div>
  </header>

  <main id="cv-wrap" class="wrap">
    <div id="header" class="card-shell">
      <div id="banner-vi" class="banner-box">{header_vi}</div>
      <div id="banner-en" class="banner-box hidden">{header_en}</div>
    </div>

    <div id="summary" class="card-shell tilt"><object id="c-summary" type="image/svg+xml" data="profile/summary.svg"></object></div>
    <div id="experience" class="card-shell tilt"><object id="c-experience" type="image/svg+xml" data="profile/experience.svg"></object></div>
    <div id="skills" class="card-shell tilt"><object id="c-skills" type="image/svg+xml" data="profile/skills.svg"></object></div>
    <div id="stack" class="card-shell tilt"><object type="image/svg+xml" data="profile/stack.svg"></object></div>
    <div id="achievements" class="card-shell tilt"><object id="c-achievements" type="image/svg+xml" data="profile/achievements.svg"></object></div>

    <div id="projects" class="row anchor-sec">
      <div class="card-shell tilt"><object id="c-project1" type="image/svg+xml" data="profile/project1.svg"></object></div>
      <div class="card-shell tilt"><object id="c-project2" type="image/svg+xml" data="profile/project2.svg"></object></div>
    </div>
    <div class="row">
      <div class="card-shell tilt">
        <a class="proj-link" href="https://github.com/PhanQuangHuy2310/DATN" target="_blank" rel="noopener">
          <object id="c-project3" type="image/svg+xml" data="profile/project3.svg" style="pointer-events:none"></object>
          <span class="proj-open-badge">Open Repo ↗</span>
        </a>
      </div>
      <div class="card-shell tilt">
        <a class="proj-link" href="https://bitcoinadvisor.vercel.app/" target="_blank" rel="noopener">
          <object id="c-project4" type="image/svg+xml" data="profile/project4.svg" style="pointer-events:none"></object>
          <span class="proj-open-badge">Live Demo ↗</span>
        </a>
      </div>
    </div>
    <div class="row-center">
      <div class="card-shell tilt">
        <a class="proj-link" href="https://github.com/PhanQuangHuy2310/ttcn" target="_blank" rel="noopener">
          <object id="c-project5" type="image/svg+xml" data="profile/project5.svg" style="pointer-events:none"></object>
          <span class="proj-open-badge">Open Repo ↗</span>
        </a>
      </div>
    </div>

    <div id="stats" class="row anchor-sec">
      <div class="card-shell tilt"><object id="c-stats" type="image/svg+xml" data="profile/stats.svg"></object></div>
      <div class="card-shell tilt"><object id="c-languages" type="image/svg+xml" data="profile/languages.svg"></object></div>
    </div>
    <div id="activity" class="card-shell tilt"><object id="c-activity" type="image/svg+xml" data="profile/activity.svg"></object></div>

    <!-- Interactive Auto-Run + Playable Mario QA Mini-Game -->
    <section id="game" class="game-card card-shell">
      <div class="game-top">
        <div class="game-title">$ ./mario-runner --interactive <span class="blink-cur"></span></div>
        <div class="game-hud">
          <span class="hud-pill">SCORE <span id="g-score">0000</span></span>
          <span class="hud-pill">HI <span id="g-hi">0000</span></span>
          <button id="g-mode-btn" class="mode-btn auto" onclick="toggleGameMode()">AUTO-RUN</button>
        </div>
      </div>
      <canvas id="mario-canvas" width="810" height="132"></canvas>
      <div class="game-hint">
        <span id="g-hint-txt">Click vào game hoặc bấm [Space / ↑] để nhảy &amp; dẫm bug!</span>
        <span>WORLD 1-1 · QA EDITION</span>
      </div>
    </section>

    <div class="links">
      <a href="https://github.com/{e(user)}" target="_blank">GitHub</a> ·
      <a href="{e(cfg['linkedin'])}" target="_blank">LinkedIn</a> ·
      <a href="mailto:{e(cfg['email'])}">Email</a> ·
      <a href="tel:{e(cfg['phone'])}">Tel: {e(cfg['phone'])}</a>
    </div>
  </main>

  <div id="toast">Copied!</div>

  <script>
    let currentLang = "vi";
    let bugsFixed = 0;

    function showToast(msg) {{
      const el = document.getElementById("toast");
      el.textContent = msg;
      el.classList.add("show");
      clearTimeout(showToast._t);
      showToast._t = setTimeout(() => el.classList.remove("show"), 1800);
    }}

    function copyText(text, label) {{
      navigator.clipboard?.writeText(text).then(
        () => showToast(`${{label}}: ${{text}} — Copied ✓`),
        () => showToast(`${{label}}: ${{text}}`)
      );
    }}

    function toggleTheme() {{
      const root = document.documentElement;
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      document.getElementById("theme-btn").textContent = next === "dark" ? "☀" : "☾";
    }}

    function setLang(lang) {{
      if (lang === currentLang) return;
      currentLang = lang;
      const wrap = document.getElementById("cv-wrap");
      wrap.classList.add("fading");
      const prefix = lang === "vi" ? "profile/" : "profile/en/";
      const bVi = document.getElementById("btn-vi");
      const bEn = document.getElementById("btn-en");
      bVi.classList.toggle("active", lang === "vi");
      bEn.classList.toggle("active", lang === "en");
      bVi.textContent = lang === "vi" ? "VN Tiếng Việt ●" : "VN Tiếng Việt";
      bEn.textContent = lang === "en" ? "EN English ●" : "EN English";
      document.getElementById("banner-vi").classList.toggle("hidden", lang !== "vi");
      document.getElementById("banner-en").classList.toggle("hidden", lang !== "en");
      document.getElementById("g-hint-txt").textContent = lang === "vi"
        ? "Click vào game hoặc bấm [Space / ↑] để nhảy & dẫm bug!"
        : "Click game or press [Space / ↑] to jump & stomp bugs!";
      ["summary", "experience", "skills", "achievements", "project1", "project2", "project3", "project4", "project5", "stats", "languages", "activity"].forEach((id) => {{
        const el = document.getElementById("c-" + id);
        if (el) el.setAttribute("data", prefix + id + ".svg");
      }});
      setTimeout(() => wrap.classList.remove("fading"), 160);
    }}

    // Handle initial ?lang=en and #section anchor highlight on arrival from GitHub Profile
    (() => {{
      const params = new URLSearchParams(window.location.search);
      if (params.get("lang") === "en") setLang("en");
      function focusHash() {{
        const hash = window.location.hash.replace("#", "");
        if (!hash) return;
        const target = document.getElementById(hash);
        if (target) {{
          target.scrollIntoView({{ behavior: "smooth", block: "start" }});
          target.classList.remove("target-flash");
          void target.offsetWidth;
          target.classList.add("target-flash");
        }}
      }}
      window.addEventListener("hashchange", focusHash);
      if (window.location.hash) setTimeout(focusHash, 220);
    }})();

    // Scroll progress bar
    window.addEventListener("scroll", () => {{
      const h = document.documentElement;
      const pct = (h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight)) * 100;
      document.getElementById("scroll-progress").style.width = pct.toFixed(1) + "%";
    }}, {{ passive: true }});

    // Subtle 3D tilt on card shells
    document.querySelectorAll(".tilt").forEach((el) => {{
      el.addEventListener("mousemove", (ev) => {{
        const r = el.getBoundingClientRect();
        const x = (ev.clientX - r.left) / r.width - 0.5;
        const y = (ev.clientY - r.top) / r.height - 0.5;
        el.style.transform = `perspective(900px) rotateX(${{(-y * 2.6).toFixed(2)}}deg) rotateY(${{(x * 2.6).toFixed(2)}}deg) translateY(-2px)`;
      }});
      el.addEventListener("mouseleave", () => {{
        el.style.transform = "";
      }});
    }});

    // 60fps spring-physics cursor repel on top banner (portrait + ocean-wave letters)
    function attachRepel(containerId) {{
      const svg = document.querySelector("#" + containerId + " svg");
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
      const startLoop = () => {{ if (!rafId) rafId = requestAnimationFrame(tick); }};

      svg.addEventListener("mousemove", (ev) => {{
        const b = svg.getBoundingClientRect();
        mouse.x = ((ev.clientX - b.left) / b.width) * 850;
        mouse.y = ((ev.clientY - b.top) / b.height) * 260;
        mouse.active = true;
        startLoop();
      }});
      svg.addEventListener("mouseleave", () => {{ mouse.active = false; startLoop(); }});

      function tick() {{
        let anyMoving = false;
        for (let i = 0; i < items.length; i++) {{
          const p = items[i];
          let tx = 0, ty = 0;
          if (mouse.active) {{
            const dx = p.cx - mouse.x, dy = p.cy - mouse.y;
            const d2 = dx * dx + dy * dy;
            if (d2 < p.r * p.r && d2 > 0.001) {{
              const d = Math.sqrt(d2), t = 1 - d / p.r, push = t * t * p.force;
              tx = (dx / d) * push; ty = (dy / d) * push;
            }}
          }}
          if (tx !== 0 || ty !== 0 || p.dirty) {{
            p.vx = (p.vx + (tx - p.x) * 0.22) * 0.74;
            p.vy = (p.vy + (ty - p.y) * 0.22) * 0.74;
            p.x += p.vx; p.y += p.vy;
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
        rafId = (anyMoving || mouse.active) ? requestAnimationFrame(tick) : null;
      }}
    }}
    attachRepel("banner-vi");
    attachRepel("banner-en");

    // QA Bug Hunter: cute crawling pixel bugs you can click to fix!
    function bumpBugCounter() {{
      bugsFixed += 1;
      const el = document.getElementById("bug-counter");
      el.textContent = `Bugs Fixed: ${{bugsFixed}}`;
      el.classList.add("pop");
      setTimeout(() => el.classList.remove("pop"), 220);
    }}

    function spawnRoamBug() {{
      if (document.querySelectorAll(".roam-bug").length >= 2) return;
      const bug = document.createElement("div");
      bug.className = "roam-bug";
      bug.title = "Click to fix bug!";
      bug.innerHTML = `<svg width="24" height="20" viewBox="0 0 8 6"><rect x="2" y="0" width="4" height="1" fill="#2b1512"/><rect x="1" y="1" width="6" height="4" fill="#2b1512"/><rect x="2" y="2" width="1" height="1" fill="#fff8f4"/><rect x="5" y="2" width="1" height="1" fill="#fff8f4"/><rect x="2" y="3" width="1" height="1" fill="#d7141c"/><rect x="5" y="3" width="1" height="1" fill="#d7141c"/><rect x="0" y="5" width="2" height="1" fill="#2b1512"/><rect x="6" y="5" width="2" height="1" fill="#2b1512"/></svg>`;
      const fromLeft = Math.random() > 0.5;
      let x = fromLeft ? -26 : window.innerWidth + 10;
      const y = Math.floor(110 + Math.random() * Math.max(180, window.innerHeight - 200));
      const speed = (fromLeft ? 1 : -1) * (0.7 + Math.random() * 0.7);
      bug.style.left = x + "px";
      bug.style.top = y + "px";
      let alive = true;
      bug.addEventListener("click", (ev) => {{
        alive = false;
        bug.remove();
        bumpBugCounter();
        const burst = document.createElement("div");
        burst.className = "bug-burst";
        burst.textContent = "FIXED! +1 ✓";
        burst.style.left = ev.clientX + "px";
        burst.style.top = ev.clientY + "px";
        document.body.appendChild(burst);
        setTimeout(() => burst.remove(), 850);
      }});
      document.body.appendChild(bug);
      function step() {{
        if (!alive) return;
        x += speed;
        bug.style.left = x + "px";
        bug.style.top = (y + Math.sin(x * 0.08) * 3) + "px";
        if (x < -40 || x > window.innerWidth + 40) {{
          bug.remove();
          return;
        }}
        requestAnimationFrame(step);
      }}
      requestAnimationFrame(step);
    }}
    setTimeout(spawnRoamBug, 4500);
    setInterval(spawnRoamBug, 12000);

    // Playable + Auto-Run Mario QA Mini-Game (HTML5 Canvas)
    (() => {{
      const cv = document.getElementById("mario-canvas");
      const ctx = cv.getContext("2d");
      const W = cv.width, H = cv.height, GY = 108;
      let autoMode = true;
      let score = 0;
      let hi = parseInt(localStorage.getItem("duy_mario_hi") || "0", 10);
      document.getElementById("g-hi").textContent = String(hi).padStart(4, "0");

      const hero = {{ x: 118, y: GY, vy: 0, w: 22, h: 28, onGround: true, step: 0 }};
      let scroll = 0;
      let obstacles = [];
      let popups = [];
      let spawnTimer = 55;

      function updateModeBtn() {{
        const btn = document.getElementById("g-mode-btn");
        btn.textContent = autoMode ? "AUTO-RUN" : "PLAY MODE";
        btn.classList.toggle("auto", autoMode);
      }}
      window.toggleGameMode = () => {{
        autoMode = !autoMode;
        if (!autoMode) score = 0;
        updateModeBtn();
      }};

      function jump(manual = false) {{
        if (manual && autoMode) {{
          autoMode = false;
          score = 0;
          updateModeBtn();
        }}
        if (hero.onGround) {{
          hero.vy = -10.4;
          hero.onGround = false;
        }}
      }}

      cv.addEventListener("click", () => jump(true));
      window.addEventListener("keydown", (ev) => {{
        if (ev.code === "Space" || ev.code === "ArrowUp") {{
          if (document.activeElement?.tagName !== "BUTTON") {{
            ev.preventDefault();
            jump(true);
          }}
        }}
      }});

      function addPopup(x, y, txt) {{
        popups.push({{ x, y, txt, life: 36 }});
      }}

      function addScore(pts) {{
        score += pts;
        if (score > hi) {{
          hi = score;
          localStorage.setItem("duy_mario_hi", String(hi));
          document.getElementById("g-hi").textContent = String(hi).padStart(4, "0");
        }}
        document.getElementById("g-score").textContent = String(score).padStart(4, "0");
      }}

      function spawnObstacle() {{
        const r = Math.random();
        if (r < 0.38) {{
          obstacles.push({{ type: "pipe", x: W + 20, w: 26, h: 24 + Math.floor(Math.random() * 10), passed: false }});
        }} else if (r < 0.72) {{
          obstacles.push({{ type: "bug", x: W + 20, w: 20, h: 16, squished: false, fade: 22 }});
        }} else {{
          obstacles.push({{ type: "qblock", x: W + 20, y: 58, w: 20, h: 20, hit: false, bump: 0 }});
        }}
      }}

      function drawMario(x, y, frame) {{
        const top = y - hero.h;
        ctx.fillStyle = "#d7141c";
        ctx.fillRect(x + 4, top, 14, 5);
        ctx.fillRect(x + 2, top + 4, 18, 3);
        ctx.fillStyle = "#f2aaa0";
        ctx.fillRect(x + 5, top + 7, 12, 7);
        ctx.fillStyle = "#2b1512";
        ctx.fillRect(x + 13, top + 8, 2, 2);
        ctx.fillStyle = "#d7141c";
        ctx.fillRect(x + 4, top + 14, 14, 8);
        ctx.fillStyle = "#2b1512";
        ctx.fillRect(x + 7, top + 14, 8, 8);
        if (frame % 2 === 0 || !hero.onGround) {{
          ctx.fillRect(x + 4, top + 22, 5, 6);
          ctx.fillRect(x + 13, top + 22, 5, 6);
        }} else {{
          ctx.fillRect(x + 7, top + 22, 8, 6);
        }}
      }}

      function loop() {{
        const speed = 3.2;
        scroll = (scroll + speed) % 48;
        hero.step += 0.18;

        // Auto-pilot AI
        if (autoMode && hero.onGround) {{
          for (const o of obstacles) {{
            const dist = o.x - hero.x;
            if (o.type === "pipe" && dist > 18 && dist < 58) {{ jump(false); break; }}
            if (o.type === "bug" && !o.squished && dist > 26 && dist < 62) {{ jump(false); break; }}
            if (o.type === "qblock" && !o.hit && dist > -4 && dist < 30) {{ jump(false); break; }}
          }}
        }}

        // Physics
        hero.vy += 0.58;
        hero.y += hero.vy;
        if (hero.y >= GY) {{
          hero.y = GY;
          hero.vy = 0;
          hero.onGround = true;
        }}

        spawnTimer -= 1;
        if (spawnTimer <= 0) {{
          spawnObstacle();
          spawnTimer = 68 + Math.floor(Math.random() * 44);
        }}

        // Clear sky
        ctx.fillStyle = "#fff8f4";
        ctx.fillRect(0, 0, W, H);

        // Clouds
        ctx.fillStyle = "#f0cfc4";
        for (let i = 0; i < 4; i++) {{
          const cx = ((i * 230 - scroll * 0.4) % (W + 80) + W + 80) % (W + 80) - 40;
          const cy = 18 + (i % 2) * 14;
          ctx.fillRect(cx + 6, cy, 20, 6);
          ctx.fillRect(cx, cy + 4, 34, 7);
        }}

        // Brick ground
        ctx.fillStyle = "#f0cfc4";
        ctx.fillRect(0, GY, W, H - GY);
        ctx.strokeStyle = "#d8b0a4";
        ctx.lineWidth = 1;
        for (let bx = -scroll; bx < W + 24; bx += 24) {{
          ctx.strokeRect(bx, GY, 24, 12);
          ctx.strokeRect(bx + 12, GY + 12, 24, 12);
        }}
        ctx.fillStyle = "#d7141c";
        ctx.fillRect(0, GY, W, 2);

        // Obstacles & Collisions
        for (let i = obstacles.length - 1; i >= 0; i--) {{
          const o = obstacles[i];
          o.x -= speed;

          if (o.type === "pipe") {{
            const py = GY - o.h;
            ctx.fillStyle = "#d7141c";
            ctx.fillRect(o.x, py + 7, o.w, o.h - 7);
            ctx.fillRect(o.x - 3, py, o.w + 6, 8);
            ctx.strokeStyle = "#2b1512";
            ctx.strokeRect(o.x, py + 7, o.w, o.h - 7);
            ctx.strokeRect(o.x - 3, py, o.w + 6, 8);
            if (!o.passed && o.x + o.w < hero.x) {{
              o.passed = true;
              addScore(25);
            }}
            if (!autoMode && hero.x + hero.w - 4 > o.x && hero.x + 4 < o.x + o.w && hero.y > py + 4) {{
              score = 0;
              document.getElementById("g-score").textContent = "0000";
              addPopup(hero.x, hero.y - 34, "RETRY!");
              obstacles.splice(i, 1);
              continue;
            }}
          }} else if (o.type === "qblock") {{
            if (o.bump > 0) o.bump -= 1;
            const by = o.y - (o.bump > 0 ? 5 : 0);
            ctx.fillStyle = o.hit ? "#f0cfc4" : "#f2aaa0";
            ctx.fillRect(o.x, by, o.w, o.h);
            ctx.strokeStyle = "#2b1512";
            ctx.strokeRect(o.x, by, o.w, o.h);
            ctx.fillStyle = "#d7141c";
            ctx.font = "bold 12px Consolas, monospace";
            ctx.fillText(o.hit ? "✓" : "?", o.x + 6, by + 14);
            if (!o.hit && hero.vy < 0 && hero.x + hero.w > o.x && hero.x < o.x + o.w && hero.y - hero.h <= o.y + o.h + 4 && hero.y - hero.h >= o.y - 4) {{
              o.hit = true;
              o.bump = 8;
              addScore(100);
              addPopup(o.x + 2, o.y - 8, "+100");
            }}
          }} else if (o.type === "bug") {{
            const bh = o.squished ? 5 : o.h;
            const by = GY - bh;
            ctx.fillStyle = "#2b1512";
            ctx.fillRect(o.x, by, o.w, bh);
            if (!o.squished) {{
              ctx.fillStyle = "#fff8f4";
              ctx.fillRect(o.x + 4, by + 4, 3, 3);
              ctx.fillRect(o.x + 13, by + 4, 3, 3);
              ctx.fillStyle = "#d7141c";
              ctx.fillRect(o.x + 5, by + 6, 2, 2);
              ctx.fillRect(o.x + 14, by + 6, 2, 2);
              if (hero.x + hero.w - 3 > o.x && hero.x + 3 < o.x + o.w && hero.y >= by && hero.y <= GY + 2) {{
                if (hero.vy > 0 || autoMode) {{
                  o.squished = true;
                  hero.vy = -6.5;
                  addScore(150);
                  bumpBugCounter();
                  addPopup(o.x, by - 10, "FIXED!");
                }} else {{
                  score = 0;
                  document.getElementById("g-score").textContent = "0000";
                  addPopup(hero.x, hero.y - 34, "BUG HIT!");
                  obstacles.splice(i, 1);
                  continue;
                }}
              }}
            }} else {{
              o.fade -= 1;
              if (o.fade <= 0) {{ obstacles.splice(i, 1); continue; }}
            }}
          }}

          if (o.x < -50) obstacles.splice(i, 1);
        }}

        drawMario(hero.x, hero.y, Math.floor(hero.step));

        // Floating popups
        ctx.font = "bold 11px Consolas, monospace";
        for (let i = popups.length - 1; i >= 0; i--) {{
          const p = popups[i];
          p.y -= 0.7;
          p.life -= 1;
          ctx.fillStyle = `rgba(215, 20, 28, ${{(p.life / 36).toFixed(2)}})`;
          ctx.fillText(p.txt, p.x, p.y);
          if (p.life <= 0) popups.splice(i, 1);
        }}

        requestAnimationFrame(loop);
      }}
      requestAnimationFrame(loop);
    }})();
  </script>
</body>
</html>
"""
    (root / "index.html").write_text(html, encoding="utf-8")
    (root / "preview.html").write_text(html, encoding="utf-8")

u = fetch()
lang_badges()
stack(out_root)
game(out_root)

for code, dest in (("vi", out_root), ("en", out_root / "en")):
    loc = cfg[code]
    header(dest, loc)
    summary(dest, loc)
    experience(dest, loc)
    skills(dest, loc)
    achievements(dest, loc)
    projects(dest, loc)
    stats(dest, loc, u)
    langs(dest, loc, u)
    activity(dest, loc, u)

write_readmes()
write_interactive_page()
