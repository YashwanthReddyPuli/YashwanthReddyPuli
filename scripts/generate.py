import os, json, math, random, datetime, textwrap, urllib.request
from xml.sax.saxutils import escape as esc

USER = "YashwanthReddyPuli"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = "assets"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"

BG, PANEL, LINE = "#0d1117", "#161b22", "#30363d"
BLUE, PURPLE, PINK, CYAN, GREEN = "#58a6ff", "#8b5cf6", "#ec4899", "#22d3ee", "#4ade80"
TEXT, MUTED = "#c9d1d9", "#8b949e"

# (owner, repo) in the order shown in the README
PROJECTS = [
    ("YashwanthReddyPuli", "Sentinel-Cache"),
    ("YashwanthReddyPuli", "Tapeye"),
    ("gagan-aditya01", "EduBase"),
    ("YashwanthReddyPuli", "RagnirBot"),
]
TECH = {
    "Languages": [("Java", "#f89820"), ("Python", "#5b9bd5"), ("C", "#a8b9cc"),
                  ("TypeScript", "#4a90e2"), ("SQL / MySQL", "#5b9bd5")],
    "Web & Backend": [("HTML5", "#e34f26"), ("CSS3", "#3b9ae1"), ("Angular", "#dd0031"),
                      ("Node.js", "#5fa04e"), ("Express", "#cccccc")],
    "AI / ML & Data": [("SVM", PURPLE), ("LSTM", PINK), ("Hadoop", "#66ccff"), ("MATLAB", "#ff9a3c")],
    "Tools": [("Git", "#f05032"), ("GitHub", "#ffffff"), ("Linux", "#fcc624"), ("VS Code", "#29a8f0")],
}
TYPING = ["Building Scalable AI Solutions", "AIML + Systems | Full-Stack Engineer",
          "Turning coffee into cache hits", "Always shipping, always learning"]
QUOTES = [
    ("Talk is cheap. Show me the code.", "Linus Torvalds"),
    ("Make it work, make it right, make it fast.", "Kent Beck"),
    ("Premature optimization is the root of all evil.", "Donald Knuth"),
    ("Simplicity is prerequisite for reliability.", "Edsger W. Dijkstra"),
    ("First, solve the problem. Then, write the code.", "John Johnson"),
    ("The best way to predict the future is to invent it.", "Alan Kay"),
    ("Code is like humor. When you have to explain it, it's bad.", "Cory House"),
]
LANG_COLORS = {"Python": "#3572A5", "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Java": "#b07219",
               "HTML": "#e34c26", "CSS": "#563d7c", "C": "#8a8a8a", "Jupyter Notebook": "#DA5B0B"}
LV = ["#21262d", "#4c1d95", "#6d28d9", "#8b5cf6", "#d8b4fe"]
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

EMPTY = dict(followers=0, repos=0, stars=0, commits=0, prs=0, langs={}, weeks=[], total=0)
BLANK_WEEKS = [[("", 0, 0)] * 7 for _ in range(53)]

DEFS = (
    f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}"/>'
    f'<stop offset=".5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>'
    '<filter id="glow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="3" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    '<filter id="blur" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="55"/></filter>'
)


# ---------------------------------------------------------------- helpers
def req(url, data=None):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-gen"}
    if data:
        headers["Content-Type"] = "application/json"
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    r = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(r, timeout=30) as resp:
        return json.load(resp)


def safe(fn, *a):
    try:
        return fn(*a)
    except Exception as ex:
        print(f"{fn.__name__} failed, keeping existing assets: {ex}")
        return None


def save(name, content, fallback=False):
    """fallback=True: only write if the file doesn't exist yet (never overwrite good data)."""
    path = os.path.join(OUT, name)
    if fallback and os.path.exists(path):
        return
    os.makedirs(OUT, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def svg(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}"><defs>{DEFS}{defs}</defs>{body}</svg>')


def card(w, h, body, defs=""):
    return svg(w, h, f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{PANEL}" '
                     f'stroke="{LINE}"/>{body}', defs)


def timeline(pairs):
    """(t, v) pairs -> keyTimes/values strings that are monotonic and span 0..1."""
    out = []
    for t, v in pairs:
        t = min(t, 1.0)
        if out and t <= out[-1][0]:
            t = min(out[-1][0] + 1e-4, 1.0)
        out.append((t, v))
    if out[0][0] > 0:
        out.insert(0, (0.0, out[0][1]))
    if out[-1][0] < 1:
        out.append((1.0, out[-1][1]))
    return ";".join(f"{t:.4f}" for t, _ in out), ";".join(f"{v:.1f}" for _, v in out)


def shade(hx, f):
    r, g, b = (int(hx[k:k + 2], 16) for k in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


def ago(iso):
    try:
        dt = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
        days = (datetime.datetime.now(datetime.timezone.utc) - dt).days
    except Exception:
        return ""
    if days >= 30:
        return f"updated {days // 30}mo ago"
    return f"updated {days}d ago" if days >= 1 else "updated today"


def streaks(weeks):
    days = [d for w in weeks for d in w]
    best = cur = 0
    for d in days:
        cur = cur + 1 if d[1] > 0 else 0
        best = max(best, cur)
    seq = days[:-1] if days and days[-1][1] == 0 else days
    run = 0
    for d in reversed(seq):
        if d[1] > 0:
            run += 1
        else:
            break
    return run, best


# ---------------------------------------------------------------- static assets
def wave(W, base, amp, period, color, op, dur, phase=0):
    pts = [f"{x},{base + amp * math.sin(2 * math.pi * (x + phase) / period):.1f}"
           for x in range(0, W + period + 1, 10)]
    d = "M" + " L".join(pts) + f" L{W + period},400 L0,400 Z"
    return (f'<path d="{d}" fill="{color}" opacity="{op}"><animateTransform attributeName="transform" '
            f'type="translate" from="0 0" to="-{period} 0" dur="{dur}s" repeatCount="indefinite"/></path>')


def banner():
    W, H = 1000, 300
    rnd = random.Random(7)
    stars = ""
    for _ in range(70):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H - 70)
        r, dur, d = rnd.choice([0.8, 1.1, 1.6]), rnd.uniform(2, 5), rnd.uniform(0, 5)
        stars += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity=".2">'
                  f'<animate attributeName="opacity" values=".1;.9;.1" dur="{dur:.1f}s" begin="-{d:.1f}s" '
                  f'repeatCount="indefinite"/></circle>')
    blobs = ""
    for cx, cy, r, c, dx, dur in [(190, 110, 170, BLUE, 70, 9), (520, 70, 190, PURPLE, -90, 11),
                                  (830, 130, 170, PINK, 60, 10)]:
        blobs += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}" opacity=".35" filter="url(#blur)">'
                  f'<animate attributeName="cx" values="{cx};{cx + dx};{cx}" dur="{dur}s" '
                  f'repeatCount="indefinite"/></circle>')
    chips = ["AI / ML", "BACKEND", "SYSTEMS", "FULL-STACK"]
    widths = [len(c) * 9 + 30 for c in chips]
    x = (W - (sum(widths) + 12 * (len(chips) - 1))) / 2
    chip_svg = ""
    for c, w in zip(chips, widths):
        chip_svg += (f'<rect x="{x:.0f}" y="205" width="{w}" height="28" rx="14" fill="#fff" fill-opacity=".08" '
                     f'stroke="#fff" stroke-opacity=".35"/><text x="{x + w / 2:.0f}" y="224" font-size="12" '
                     f'fill="#fff" text-anchor="middle" letter-spacing="2">{c}</text>')
        x += w + 12
    body = (f'<rect width="{W}" height="{H}" fill="{BG}"/>{blobs}<rect width="{W}" height="{H}" fill="url(#grid)"/>'
            f'{stars}'
            f'<text x="40" y="46" font-size="14" fill="{CYAN}">{esc("</> hello, world")}</text>'
            f'<text x="500" y="140" font-size="56" font-weight="800" fill="#fff" text-anchor="middle" '
            f'letter-spacing="3" filter="url(#glow)">YASHWANTH REDDY PULI</text>'
            f'<text x="500" y="180" font-size="18" fill="#e5e7eb" text-anchor="middle">'
            f'B.Tech CSE (AIML) · Christ University · Class of 2028</text>{chip_svg}'
            + wave(W, 262, 10, 250, PURPLE, .35, 9) + wave(W, 272, 8, 250, BLUE, .3, 6, 60)
            + wave(W, 282, 6, 250, PINK, .45, 12, 120))
    grid = ('<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">'
            '<path d="M40 0H0V40" fill="none" stroke="#fff" stroke-opacity=".05"/></pattern>')
    return svg(W, H, body, grid)


def footer():
    return svg(1000, 100, wave(1000, 45, 10, 250, "url(#g)", .35, 9)
               + wave(1000, 58, 8, 250, "url(#g)", .5, 6, 60) + wave(1000, 72, 6, 250, "url(#g)", .8, 12, 120))


def typing():
    W, H, cw, fs, seg = 700, 56, 12.6, 21, 4.4
    total = seg * len(TYPING)
    f = seg / total
    clips = texts = ""
    cur = []
    for i, line in enumerate(TYPING):
        wpx = (len(line) + 2) * cw
        x0 = (W - wpx) / 2
        a = i * f
        kt, vals = timeline([(0, 0), (a, 0), (a + .40 * f, wpx), (a + .82 * f, wpx), (a + .96 * f, 0), (1, 0)])
        clips += (f'<clipPath id="c{i}"><rect x="{x0:.1f}" y="0" width="0" height="{H}"><animate '
                  f'attributeName="width" keyTimes="{kt}" values="{vals}" dur="{total:.1f}s" '
                  f'repeatCount="indefinite"/></rect></clipPath>')
        texts += (f'<text x="{x0:.1f}" y="35" font-size="{fs}" fill="{TEXT}" textLength="{wpx:.1f}" '
                  f'lengthAdjust="spacingAndGlyphs" clip-path="url(#c{i})"><tspan fill="{GREEN}">$ </tspan>'
                  f'{esc(line)}</text>')
        cur += [(a, x0), (a + .40 * f, x0 + wpx), (a + .82 * f, x0 + wpx), (a + .96 * f, x0)]
    kt, vals = timeline(cur)
    cursor = (f'<rect y="14" width="10" height="26" fill="{CYAN}"><animate attributeName="x" keyTimes="{kt}" '
              f'values="{vals}" dur="{total:.1f}s" repeatCount="indefinite"/><animate attributeName="opacity" '
              f'values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>')
    return svg(W, H, texts + cursor, clips)


def pill(label, color):
    w = int(len(label) * 9.4 + 40)
    P = 2 * (w + 32)
    body = (f'<rect x="1" y="1" width="{w-2}" height="34" rx="8" fill="{PANEL}" stroke="{color}" stroke-opacity=".7"/>'
            f'<rect x="1" y="1" width="6" height="34" rx="3" fill="{color}"/>'
            f'<text x="{w / 2 + 3:.0f}" y="23" font-size="13" font-weight="700" fill="#fff" text-anchor="middle" '
            f'letter-spacing="1">{esc(label)}</text>'
            f'<rect x="1" y="1" width="{w-2}" height="34" rx="8" fill="none" stroke="{color}" stroke-width="2" '
            f'stroke-dasharray="40 {P - 40}"><animate attributeName="stroke-dashoffset" from="0" to="-{P}" '
            f'dur="4s" repeatCount="indefinite"/></rect>')
    return svg(w, 36, body)


def header(num, title):
    W, tx = 820, 46
    cx = tx + len(title) * 14.2 + 6
    body = (f'<text x="0" y="32" font-size="15" font-weight="700" fill="{PURPLE}">0{num}</text>'
            f'<text x="{tx}" y="34" font-size="22" font-weight="800" fill="#fff" letter-spacing="1">{esc(title)}</text>'
            f'<rect x="{cx:.0f}" y="16" width="11" height="20" fill="{CYAN}"><animate attributeName="opacity" '
            f'values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>'
            f'<rect x="0" y="48" width="{W}" height="2" fill="#21262d"/>'
            f'<rect x="0" y="48" width="0" height="2" fill="url(#g)"><animate attributeName="width" '
            f'values="0;{W};{W};0" keyTimes="0;.35;.85;1" dur="6s" repeatCount="indefinite"/></rect>')
    return svg(W, 56, body)


def techstack():
    pw, ph, gap = 400, 140, 20
    body = ""
    for idx, (title, items) in enumerate(TECH.items()):
        px, py = (idx % 2) * (pw + gap), (idx // 2) * (ph + gap)
        body += (f'<rect x="{px + 1}" y="{py + 1}" width="{pw - 2}" height="{ph - 2}" rx="12" fill="#0f141c" '
                 f'stroke="{LINE}"/><text x="{px + 20}" y="{py + 30}" font-size="13" font-weight="700" '
                 f'fill="{CYAN}" letter-spacing="1">{esc(title.upper())}</text>')
        x, y = px + 20, py + 48
        for k, (name, col) in enumerate(items):
            w = len(name) * 8.4 + 38
            if x + w > px + pw - 16:
                x, y = px + 20, y + 40
            body += (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -3;0 0" '
                     f'dur="3.2s" begin="-{(idx * 5 + k) * 0.37:.2f}s" repeatCount="indefinite"/>'
                     f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="30" rx="15" fill="{PANEL}" stroke="{col}" '
                     f'stroke-opacity=".55"/><circle cx="{x + 16:.1f}" cy="{y + 15}" r="5" fill="{col}"/>'
                     f'<text x="{x + 28:.1f}" y="{y + 20}" font-size="13" fill="{TEXT}">{esc(name)}</text></g>')
            x += w + 10
    return svg(2 * pw + gap, 2 * ph + gap, body)


def quote():
    q, a = QUOTES[datetime.date.today().timetuple().tm_yday % len(QUOTES)]
    body = (f'<text x="26" y="66" font-size="64" font-weight="800" fill="url(#g)">“</text>'
            f'<text x="80" y="42" font-size="16" fill="{TEXT}">{esc(q)}</text>'
            f'<text x="80" y="68" font-size="12" fill="{MUTED}">— {esc(a)}</text>')
    return card(820, 90, body)


# ---------------------------------------------------------------- dynamic assets
def terminal(commits):
    W, LH = 820, 25
    rows = [("cmd", "whoami"),
            ("out", "yashwanth · B.Tech CSE (AIML) · Christ University · class of 2028"),
            ("cmd", "cat now.txt"),
            ("kv", ("building", "SentinelCache — semantic caching + dynamic LLM routing")),
            ("kv", ("exploring", "multi-provider LLM routing, edge ML deployment")),
            ("kv", ("off-screen", "football · badminton · PC modding")),
            ("cmd", "git log --oneline -4")]
    rows += [("log", c) for c in commits[:4]]
    rows.append(("cmd", ""))
    H = 48 + LH * len(rows) + 18
    body = (f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="#0b0f16" stroke="{LINE}"/>'
            f'<rect x="1" y="1" width="{W-2}" height="34" rx="12" fill="{PANEL}"/>'
            f'<rect x="1" y="24" width="{W-2}" height="12" fill="{PANEL}"/>'
            '<circle cx="24" cy="18" r="6" fill="#ff5f56"/><circle cx="44" cy="18" r="6" fill="#ffbd2e"/>'
            '<circle cx="64" cy="18" r="6" fill="#27c93f"/>'
            f'<text x="{W / 2}" y="23" font-size="12" fill="{MUTED}" text-anchor="middle">yashwanth@portfolio: ~</text>')
    for k, (kind, val) in enumerate(rows):
        y = 64 + k * LH
        if kind == "cmd":
            inner = (f'<text x="24" y="{y}" font-size="14" fill="{GREEN}">$</text>'
                     f'<text x="42" y="{y}" font-size="14" fill="#fff">{esc(val)}</text>')
            if not val:
                inner += (f'<rect x="42" y="{y - 12}" width="8" height="16" fill="{GREEN}"><animate '
                          f'attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>')
        elif kind == "out":
            inner = f'<text x="24" y="{y}" font-size="14" fill="{TEXT}">{esc(val)}</text>'
        elif kind == "kv":
            inner = (f'<text x="24" y="{y}" font-size="14" fill="{BLUE}">{esc(val[0])}</text>'
                     f'<text x="130" y="{y}" font-size="14" fill="{MUTED}">→</text>'
                     f'<text x="152" y="{y}" font-size="14" fill="{TEXT}">{esc(val[1])}</text>')
        else:
            inner = (f'<text x="24" y="{y}" font-size="14" fill="{CYAN}">{esc(val[0])}</text>'
                     f'<text x="100" y="{y}" font-size="14" fill="{TEXT}">{esc(val[1][:62])}</text>')
        body += (f'<g opacity="0">{inner}<animate attributeName="opacity" from="0" to="1" dur=".25s" '
                 f'begin="{k * 0.3 + 0.2:.2f}s" fill="freeze"/></g>')
    return svg(W, H, body)


def stats(p):
    W, tw, gap = 820, 150, 17.5
    tiles = [("STARS", p["stars"]), ("COMMITS / YEAR", p["commits"]), ("PULL REQUESTS", p["prs"]),
             ("PUBLIC REPOS", p["repos"]), ("FOLLOWERS", p["followers"])]
    body = ""
    for i, (lab, val) in enumerate(tiles):
        body += (f'<g transform="translate({i * (tw + gap)},0)"><rect x="1" y="1" width="{tw-2}" height="86" rx="10" '
                 f'fill="{PANEL}" stroke="{LINE}"/><text x="{tw / 2}" y="50" font-size="34" font-weight="800" '
                 f'text-anchor="middle" fill="url(#g)">{val}</text><text x="{tw / 2}" y="72" font-size="11" '
                 f'fill="{MUTED}" text-anchor="middle" letter-spacing="1">{lab}</text>'
                 f'<rect x="20" y="81" width="{tw - 40}" height="3" rx="1.5" fill="url(#g)"><animate '
                 f'attributeName="opacity" values=".2;1;.2" dur="3s" begin="-{i * 0.5}s" repeatCount="indefinite"/>'
                 f'</rect></g>')
    weekly = [sum(d[1] for d in w) for w in p["weeks"]][-52:] or [0] * 52
    mx, n = (max(weekly) or 1), len(weekly)
    bw = (W - 40) / n
    body += (f'<rect x="1" y="104" width="{W-2}" height="86" rx="10" fill="{PANEL}" stroke="{LINE}"/>'
             f'<text x="20" y="126" font-size="11" fill="{MUTED}" letter-spacing="1">'
             f'CONTRIBUTIONS PER WEEK · LAST 52 WEEKS</text>')
    for i, v in enumerate(weekly):
        h = max(2, 44 * v / mx)
        x, y, b = 20 + i * bw, 178 - h, f"{i * 0.03:.2f}s"
        body += (f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw - 3:.1f}" height="{h:.1f}" rx="2" fill="url(#gx)">'
                 f'<animate attributeName="height" values="2;{h:.1f}" dur="1.2s" begin="{b}" fill="freeze"/>'
                 f'<animate attributeName="y" values="178;{y:.1f}" dur="1.2s" begin="{b}" fill="freeze"/></rect>')
    gx = (f'<linearGradient id="gx" gradientUnits="userSpaceOnUse" x1="20" y1="0" x2="{W - 20}" y2="0">'
          f'<stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="{PURPLE}"/>'
          f'<stop offset="1" stop-color="{PINK}"/></linearGradient>')
    return svg(W, 196, body, gx)


def streak(p):
    cur, best = streaks(p["weeks"])
    C = 2 * math.pi * 46
    arc = C * (min(1, cur / best) if best else 0)
    body = (f'<circle cx="200" cy="92" r="46" fill="none" stroke="{LINE}" stroke-width="8"/>'
            f'<circle cx="200" cy="92" r="46" fill="none" stroke="url(#g)" stroke-width="8" stroke-linecap="round" '
            f'stroke-dasharray="{arc:.1f} {C:.1f}" transform="rotate(-90 200 92)"><animate '
            f'attributeName="stroke-dasharray" from="0 {C:.1f}" to="{arc:.1f} {C:.1f}" dur="1.5s" fill="freeze"/>'
            f'</circle><text x="200" y="102" font-size="30" font-weight="800" fill="#fff" text-anchor="middle">{cur}</text>'
            f'<text x="200" y="164" font-size="11" fill="{MUTED}" text-anchor="middle" letter-spacing="1">'
            f'CURRENT STREAK (DAYS)</text>'
            f'<text x="62" y="98" font-size="28" font-weight="800" fill="url(#g)" text-anchor="middle">{p["total"]}</text>'
            f'<text x="62" y="120" font-size="11" fill="{MUTED}" text-anchor="middle" letter-spacing="1">THIS YEAR</text>'
            f'<text x="338" y="98" font-size="28" font-weight="800" fill="url(#g)" text-anchor="middle">{best}</text>'
            f'<text x="338" y="120" font-size="11" fill="{MUTED}" text-anchor="middle" letter-spacing="1">BEST STREAK</text>')
    return card(400, 190, body)


def langs(p):
    items = sorted(p["langs"].items(), key=lambda kv: -kv[1][0])[:6]
    tot = sum(v[0] for _, v in items)
    body = f'<text x="24" y="30" font-size="13" font-weight="700" fill="{CYAN}" letter-spacing="1">TOP LANGUAGES</text>'
    if not tot:
        return card(400, 190, body + f'<text x="200" y="105" font-size="13" fill="{MUTED}" text-anchor="middle">no data yet</text>')
    r = 50
    C, off = 2 * math.pi * r, 0
    for name, (cnt, col) in items:
        col = LANG_COLORS.get(name, col)
        L = C * cnt / tot
        body += (f'<circle cx="105" cy="105" r="{r}" fill="none" stroke="{col}" stroke-width="18" '
                 f'stroke-dasharray="{max(L - 1.5, 0.5):.1f} {C - L + 1.5:.1f}" stroke-dashoffset="{-off:.1f}" '
                 f'transform="rotate(-90 105 105)"><animate attributeName="stroke-dasharray" '
                 f'from="0 {C:.1f}" to="{max(L - 1.5, 0.5):.1f} {C - L + 1.5:.1f}" dur="1.2s" fill="freeze"/></circle>')
        off += L
    for i, (name, (cnt, col)) in enumerate(items):
        col = LANG_COLORS.get(name, col)
        y = 62 + i * 22
        body += (f'<circle cx="215" cy="{y - 4}" r="5" fill="{col}"/><text x="228" y="{y}" font-size="13" '
                 f'fill="{TEXT}">{esc(name)}</text><text x="376" y="{y}" font-size="13" fill="{MUTED}" '
                 f'text-anchor="end">{100 * cnt / tot:.0f}%</text>')
    return card(400, 190, body)


def trophies(p):
    _, best = streaks(p["weeks"])
    items = [("COMMITS", p["commits"], [1, 50, 200, 500]), ("STARS", p["stars"], [1, 5, 25, 100]),
             ("REPOS", p["repos"], [1, 5, 15, 30]), ("FOLLOWERS", p["followers"], [1, 10, 50, 200]),
             ("PULL REQ.", p["prs"], [1, 5, 20, 50]), ("BEST STREAK", best, [1, 3, 7, 30])]
    tiers = [("–", "#484f58"), ("C", "#cd7f32"), ("B", "#c0c0c0"), ("A", "#facc15"), ("S", "url(#g)")]
    W, H, cell = 820, 135, 820 / 6
    body = ""
    for i, (lab, val, th) in enumerate(items):
        letter, col = tiers[sum(val >= t for t in th)]
        cx = cell * (i + .5)
        hexa = " ".join(f"{cx + 34 * math.cos(math.pi / 3 * k - math.pi / 6):.1f},"
                        f"{48 + 34 * math.sin(math.pi / 3 * k - math.pi / 6):.1f}" for k in range(6))
        body += (f'<polygon points="{hexa}" fill="{PANEL}" stroke="{col}" stroke-width="2.5"><animate '
                 f'attributeName="stroke-opacity" values=".5;1;.5" dur="3s" begin="-{i * 0.5}s" repeatCount="indefinite"/>'
                 f'</polygon><text x="{cx:.1f}" y="58" font-size="28" font-weight="800" fill="{col}" '
                 f'text-anchor="middle">{letter}</text><text x="{cx:.1f}" y="106" font-size="17" font-weight="700" '
                 f'fill="#fff" text-anchor="middle">{val}</text><text x="{cx:.1f}" y="124" font-size="10" '
                 f'fill="{MUTED}" text-anchor="middle" letter-spacing="1">{lab}</text>')
    return svg(W, H, body)


def skyline(weeks, total):
    cw, gap, sx, sy, hmax, padx = 13, 2, 6, 4.5, 64, 20
    n = len(weeks)
    W, base = int(padx * 2 + n * cw + 7 * sx), 16 + hmax + 7 * sy
    H = int(base + 44)
    mx = max([d[1] for wk in weeks for d in wk] + [1])
    w, dx, dy = cw - gap, sx * .8, sy * .8
    body, last = "", None
    for i, wk in enumerate(weeks):
        g = ""
        for j in range(len(wk) - 1, -1, -1):
            date, cnt, lvl = wk[j]
            h = 2 + (hmax - 2) * (cnt / mx) ** .75 if cnt else 1.5
            top = LV[lvl]
            X, Y = padx + i * cw + j * sx, base - j * sy
            g += (f'<rect x="{X:.1f}" y="{Y - h:.1f}" width="{w}" height="{h:.1f}" fill="{shade(top, .7)}"/>'
                  f'<polygon points="{X + w:.1f},{Y:.1f} {X + w:.1f},{Y - h:.1f} {X + w + dx:.1f},{Y - h - dy:.1f} '
                  f'{X + w + dx:.1f},{Y - dy:.1f}" fill="{shade(top, .48)}"/>'
                  f'<polygon points="{X:.1f},{Y - h:.1f} {X + w:.1f},{Y - h:.1f} {X + w + dx:.1f},{Y - h - dy:.1f} '
                  f'{X + dx:.1f},{Y - h - dy:.1f}" fill="{top}"/>')
        body += (f'<g><animate attributeName="opacity" values=".5;1;.5" dur="4s" begin="{-4 + i * 0.07:.2f}s" '
                 f'repeatCount="indefinite"/>{g}</g>')
        if wk and wk[0][0] and wk[0][0][5:7] != last:
            last = wk[0][0][5:7]
            m = datetime.date.fromisoformat(wk[0][0]).strftime("%b")
            body += f'<text x="{padx + i * cw}" y="{base + 20:.0f}" font-size="10" fill="{MUTED}">{m}</text>'
    body += f'<text x="{padx}" y="{H - 8}" font-size="11" fill="{MUTED}">{total} contributions in the last year</text>'
    lx = W - padx - 150
    body += f'<text x="{lx}" y="{H - 8}" font-size="10" fill="{MUTED}">less</text>'
    for k, c in enumerate(LV):
        body += f'<rect x="{lx + 30 + k * 14}" y="{H - 17}" width="10" height="10" rx="2" fill="{c}"/>'
    body += f'<text x="{lx + 106}" y="{H - 8}" font-size="10" fill="{MUTED}">more</text>'
    return svg(W, H, body)


def project_card(r):
    W, H = 400, 150
    P = 2 * (W - 3 + H - 3)
    desc = textwrap.wrap(r.get("description") or "No description yet.", 50)[:2]
    body = (f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="12" fill="{BG}" stroke="{LINE}"/>'
            f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="12" fill="none" stroke="url(#g)" stroke-width="2" '
            f'stroke-dasharray="170 {P - 170}"><animate attributeName="stroke-dashoffset" from="0" to="-{P}" '
            f'dur="6s" repeatCount="indefinite"/></rect>'
            f'<text x="20" y="34" font-size="17" font-weight="700" fill="{BLUE}">{esc(r["name"])}</text>')
    for j, line in enumerate(desc):
        body += f'<text x="20" y="{58 + j * 18}" font-size="12" fill="{MUTED}">{esc(line)}</text>'
    x = 20
    for t in (r.get("topics") or [])[:3]:
        tw = len(t) * 6.6 + 16
        body += (f'<rect x="{x:.0f}" y="92" width="{tw:.0f}" height="20" rx="10" fill="{PURPLE}" fill-opacity=".18" '
                 f'stroke="{PURPLE}" stroke-opacity=".5"/><text x="{x + tw / 2:.0f}" y="106" font-size="10" '
                 f'fill="#c4b5fd" text-anchor="middle">{esc(t)}</text>')
        x += tw + 8
    lang = r.get("language") or "—"
    body += (f'<circle cx="26" cy="130" r="5" fill="{LANG_COLORS.get(lang, PURPLE)}"/>'
             f'<text x="36" y="134" font-size="12" fill="{TEXT}">{esc(lang)}</text>'
             f'<text x="150" y="134" font-size="12" fill="{TEXT}">★ {r.get("stargazers_count", 0)}</text>'
             f'<text x="200" y="134" font-size="12" fill="{TEXT}">{r.get("forks_count", 0)} forks</text>'
             f'<text x="{W - 20}" y="134" font-size="11" fill="{MUTED}" text-anchor="end">{ago(r.get("pushed_at", ""))}</text>')
    return svg(W, H, body)


QUERY = """query($login:String!){user(login:$login){followers{totalCount}
repositories(ownerAffiliations:OWNER,isFork:false,first:100,privacy:PUBLIC){totalCount
nodes{stargazerCount primaryLanguage{name color}}}
contributionsCollection{totalCommitContributions totalPullRequestContributions restrictedContributionsCount
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""


def fetch_profile():
    d = req("https://api.github.com/graphql",
            json.dumps({"query": QUERY, "variables": {"login": USER}}).encode())["data"]["user"]
    c, repos = d["contributionsCollection"], d["repositories"]["nodes"]
    langs = {}
    for r in repos:
        pl = r["primaryLanguage"]
        if pl:
            langs.setdefault(pl["name"], [0, pl["color"] or MUTED])[0] += 1
    cal = c["contributionCalendar"]
    weeks = [[(x["date"], x["contributionCount"], LEVEL.get(x["contributionLevel"], 0))
              for x in w["contributionDays"]] for w in cal["weeks"]]
    return dict(followers=d["followers"]["totalCount"], repos=d["repositories"]["totalCount"],
                stars=sum(r["stargazerCount"] for r in repos),
                commits=c["totalCommitContributions"] + c["restrictedContributionsCount"],
                prs=c["totalPullRequestContributions"], langs=langs, weeks=weeks, total=cal["totalContributions"])


def fetch_commits():
    out = []
    for e in req(f"https://api.github.com/users/{USER}/events/public?per_page=50"):
        if e.get("type") != "PushEvent":
            continue
        pl, repo = e.get("payload", {}), e["repo"]["name"].split("/")[-1]
        cs = pl.get("commits") or []
        if cs:
            out.append((cs[-1]["sha"][:7], cs[-1]["message"].splitlines()[0]))
        elif pl.get("head"):
            out.append((pl["head"][:7], f"push to {repo}"))
        if len(out) == 4:
            break
    return out


def fetch_repo(owner, name):
    return req(f"https://api.github.com/repos/{owner}/{name}")


# ---------------------------------------------------------------- main
if __name__ == "__main__":
    # static assets: cannot fail
    save("banner.svg", banner())
    save("footer.svg", footer())
    save("typing.svg", typing())
    save("badge-email.svg", pill("EMAIL  CONTACT ME", BLUE))
    save("badge-linkedin.svg", pill("LINKEDIN  CONNECT", "#0A66C2"))
    save("techstack.svg", techstack())
    save("quote.svg", quote())
    keys = ["about", "stack", "projects", "stats", "trophies", "activity"]
    titles = ["ABOUT", "TECH STACK", "FEATURED PROJECTS", "GITHUB STATS", "ACHIEVEMENTS", "CONTRIBUTION SKYLINE"]
    for n, (k, t) in enumerate(zip(keys, titles), 1):
        save(f"h-{k}.svg", header(n, t))

    # dynamic assets: on API failure, existing files are kept (placeholders only if missing)
    prof = safe(fetch_profile)
    fb = prof is None
    p = prof or EMPTY
    save("badge-repos.svg", pill("REPOS  " + ("—" if fb else str(p["repos"])), PURPLE), fb)
    save("stats.svg", stats(p), fb)
    save("streak.svg", streak(p), fb)
    save("langs.svg", langs(p), fb)
    save("trophies.svg", trophies(p), fb)
    save("skyline.svg", skyline(p["weeks"] or BLANK_WEEKS, p["total"]), fb)

    commits = safe(fetch_commits)
    save("terminal.svg", terminal(commits or [("-------", "no recent public pushes")]), commits is None)

    for i, (owner, name) in enumerate(PROJECTS, 1):
        r = safe(fetch_repo, owner, name)
        save(f"project-{i}.svg",
             project_card(r or dict(name=name, description="Refreshing soon…")), r is None)
