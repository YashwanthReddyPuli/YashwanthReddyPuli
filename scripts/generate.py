import os, json, textwrap, urllib.request
from xml.sax.saxutils import escape as esc

USER = "YashwanthReddyPuli"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = "assets"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
BG, BORDER, BLUE, PURPLE, TEXT, MUTED = "#0d1117", "#8b5cf6", "#58a6ff", "#8b5cf6", "#c9d1d9", "#8b949e"

# (owner, repo) in the order shown in the README
PROJECTS = [
    ("YashwanthReddyPuli", "Sentinel-Cache"),
    ("YashwanthReddyPuli", "Tapeye"),
    ("gagan-aditya01", "EduBase"),
    ("YashwanthReddyPuli", "RagnirBot"),
]
TECH = ["Java", "Python", "C", "HTML", "CSS", "Angular", "TypeScript", "Node.js",
        "Express", "MySQL", "Git", "Linux", "SVM", "LSTM", "Hadoop", "MATLAB"]
TYPING = ["Building Scalable AI Solutions",
          "AIML + Systems | Full-Stack Engineer",
          "Turning coffee into cache hits ☕",
          "Always shipping, always learning"]


def req(url, data=None):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-gen"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    r = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(r, timeout=30) as resp:
        return json.load(resp)


def save(name, svg):
    os.makedirs(OUT, exist_ok=True)
    with open(f"{OUT}/{name}", "w", encoding="utf-8") as f:
        f.write(svg)


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" font-family="{FONT}">{body}</svg>')


def card(w, h, body):
    return svg(w, h, f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="8" fill="{BG}" '
                     f'stroke="{BORDER}" stroke-width="1.5"/>{body}')


# ---------- static assets ----------
def banner(flip=False, h=200, text=True):
    colors = ["#1e3a8a", "#6d28d9", "#be185d"]
    if flip:
        colors = colors[::-1]
    grad = "".join(f'<stop offset="{o}" stop-color="{c}"/>'
                   for o, c in zip(["0%", "50%", "100%"], colors))
    body = (f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="0">{grad}</linearGradient></defs>'
            f'<rect width="1000" height="{h}" fill="url(#g)"/>')
    if text:
        body += ('<text x="500" y="85" font-size="44" font-weight="700" fill="#fff" text-anchor="middle">'
                 'Yashwanth Reddy Puli</text>'
                 '<text x="500" y="125" font-size="18" fill="#e5e7eb" text-anchor="middle">'
                 'B.Tech CSE (AIML) @ Christ University</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {h}" font-family="{FONT}">{body}</svg>'


def typing():
    n, per = len(TYPING), 3.5
    total = n * per
    e = 0.02
    texts = ""
    for i, line in enumerate(TYPING):
        a, b = i / n, (i + 1) / n
        pts = [(0, 0), (a, 0), (a + e, 1), (b - e, 1), (b, 0), (1, 0)]
        clean = []
        for t, v in pts:
            if not clean or t > clean[-1][0]:
                clean.append((t, v))
        kt = ";".join(f"{t:.4f}" for t, _ in clean)
        vals = ";".join(str(v) for _, v in clean)
        texts += (f'<text x="300" y="32" font-size="20" fill="{BLUE}" text-anchor="middle" opacity="0">'
                  f'{esc(line)}<animate attributeName="opacity" values="{vals}" keyTimes="{kt}" '
                  f'dur="{total}s" repeatCount="indefinite"/></text>')
    return svg(600, 50, texts)


def pill(label, color, width=None):
    w = width or (len(label) * 10 + 36)
    return svg(w, 28, f'<rect width="{w}" height="28" rx="4" fill="#161b22"/>'
                      f'<rect width="6" height="28" rx="2" fill="{color}"/>'
                      f'<text x="{w/2+3}" y="19" font-size="13" font-weight="700" fill="#fff" '
                      f'text-anchor="middle" letter-spacing="1">{esc(label)}</text>')


def techstack():
    x, y, parts = 10, 10, ""
    for t in TECH:
        w = len(t) * 9 + 28
        if x + w > 780:
            x, y = 10, y + 40
        parts += (f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="15" fill="#161b22" '
                  f'stroke="{BORDER}"/><text x="{x+w/2}" y="{y+20}" font-size="13" fill="{TEXT}" '
                  f'text-anchor="middle">{esc(t)}</text>')
        x += w + 10
    return svg(790, y + 45, parts)


# ---------- dynamic assets (GitHub API) ----------
QUERY = """query($login:String!){user(login:$login){followers{totalCount}
repositories(ownerAffiliations:OWNER,isFork:false,first:100,privacy:PUBLIC){totalCount
nodes{stargazerCount primaryLanguage{name color}}}
contributionsCollection{totalCommitContributions totalPullRequestContributions
totalIssueContributions restrictedContributionsCount}}}"""


def dynamic():
    d = req("https://api.github.com/graphql",
            json.dumps({"query": QUERY, "variables": {"login": USER}}).encode())["data"]["user"]
    repos = d["repositories"]["nodes"]
    c = d["contributionsCollection"]
    stars = sum(r["stargazerCount"] for r in repos)
    commits = c["totalCommitContributions"] + c["restrictedContributionsCount"]
    total_repos = d["repositories"]["totalCount"]

    rows = [("Total Stars", stars), ("Commits (this year)", commits),
            ("Pull Requests", c["totalPullRequestContributions"]),
            ("Issues", c["totalIssueContributions"]),
            ("Public Repos", total_repos), ("Followers", d["followers"]["totalCount"])]
    body = f'<text x="25" y="35" font-size="18" font-weight="700" fill="{BLUE}">GitHub Stats</text>'
    for i, (k, v) in enumerate(rows):
        y = 65 + i * 20
        body += (f'<text x="25" y="{y}" font-size="13" fill="{TEXT}">{k}:</text>'
                 f'<text x="300" y="{y}" font-size="13" font-weight="700" fill="#fff" '
                 f'text-anchor="end">{v}</text>')
    save("stats.svg", card(325, 195, body))

    # top languages by repo count
    langs = {}
    for r in repos:
        p = r["primaryLanguage"]
        if p:
            langs.setdefault(p["name"], [0, p["color"] or MUTED])[0] += 1
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]
    tot = sum(v[0] for _, v in top) or 1
    body = f'<text x="25" y="35" font-size="18" font-weight="700" fill="{BLUE}">Top Languages</text>'
    x = 25
    for _, (cnt, col) in top:
        w = 275 * cnt / tot
        body += f'<rect x="{x}" y="50" width="{w}" height="8" fill="{col}"/>'
        x += w
    for i, (name, (cnt, col)) in enumerate(top):
        cx, cy = 25 + (i % 2) * 140, 85 + (i // 2) * 26
        body += (f'<circle cx="{cx+5}" cy="{cy-4}" r="5" fill="{col}"/>'
                 f'<text x="{cx+16}" y="{cy}" font-size="12" fill="{TEXT}">{esc(name)} '
                 f'{100*cnt/tot:.0f}%</text>')
    save("langs.svg", card(325, 195, body))
    save("badge-repos.svg", pill(f"REPOS  {total_repos}", PURPLE))


def projects():
    for i, (owner, repo) in enumerate(PROJECTS, 1):
        r = req(f"https://api.github.com/repos/{owner}/{repo}")
        desc = textwrap.wrap(r.get("description") or "No description yet.", 46)[:2]
        body = (f'<text x="20" y="32" font-size="16" font-weight="700" fill="{BLUE}">'
                f'📁 {esc(r["name"])}</text>')
        for j, line in enumerate(desc):
            body += f'<text x="20" y="{58 + j*18}" font-size="12" fill="{MUTED}">{esc(line)}</text>'
        lang = r.get("language") or "—"
        body += (f'<circle cx="26" cy="104" r="5" fill="{PURPLE}"/>'
                 f'<text x="36" y="108" font-size="12" fill="{TEXT}">{esc(lang)}</text>'
                 f'<text x="170" y="108" font-size="12" fill="{TEXT}">★ {r["stargazers_count"]}</text>'
                 f'<text x="240" y="108" font-size="12" fill="{TEXT}">⑂ {r["forks_count"]}</text>')
        save(f"project-{i}.svg", card(400, 125, body))


if __name__ == "__main__":
    # static first (can't fail), dynamic after; on API failure old files are kept
    save("banner.svg", banner())
    save("footer.svg", banner(flip=True, h=100, text=False))
    save("typing.svg", typing())
    save("badge-email.svg", pill("EMAIL  CONTACT ME", BLUE))
    save("badge-linkedin.svg", pill("LINKEDIN  CONNECT", "#0A66C2"))
    save("techstack.svg", techstack())
    try:
        dynamic()
        projects()
    except Exception as ex:
        print("API refresh failed, keeping existing assets:", ex)
