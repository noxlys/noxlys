#!/usr/bin/env python3
"""Generate the profile's light/dark SVG assets (and, optionally, the README).

  python3 scripts/generate.py dist                 # SVGs into dist/ (CI does this daily)
  python3 scripts/generate.py --readme             # rewrite README.md
  python3 scripts/generate.py --readme BASE_URL    # README pointing at another asset base

Edit PROJECTS / QUOTES / PARTICULARS below, then re-run.
"""
import datetime
import json
import os
import subprocess
import sys
from xml.sax.saxutils import escape

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "yangjj-iso")
ASSET_BASE = f"https://raw.githubusercontent.com/{OWNER}/{OWNER}/output"
EMAIL = "yangjj12345@gmail.com"

CJK = "'Songti SC','STSong','SimSun','Noto Serif CJK SC','Source Han Serif SC',serif"
SERIF = ("'Iowan Old Style','Baskerville','Palatino Linotype',Palatino,'Book Antiqua',"
         "Georgia,'Times New Roman'," + CJK)

THEMES = {
    "light": dict(ink="#2A251F", muted="#6B6257", rule="#E2DACB", frame="#B9AD98",
                  paper="#FBF8F1", accent="#8C2F2B", seal="#B5382C"),
    "dark": dict(ink="#ECE5D6", muted="#A39A8A", rule="#332E27", frame="#5E5446",
                 paper="#15120F", accent="#C6A66A", seal="#A8392E"),
}

PROJECTS = [
    dict(name="Apache ShenYu", role="Committer", repo="apache/shenyu",
         desc="A Java-native API gateway for service proxy and API governance."),
    dict(name="OpenSandbox", role="Contributor", repo="opensandbox-group/OpenSandbox",
         desc="A secure, fast and extensible sandbox runtime for AI agents."),
    dict(name="TencentDB Agent Memory", role="Contributor", repo="TencentCloud/TencentDB-Agent-Memory",
         desc="A team-level memory hub for AI agents, shared across frameworks."),
    dict(name="jetcd", role="Contributor", repo="etcd-io/jetcd",
         desc="The Java client for etcd, the distributed key-value store."),
]

QUOTES = [
    ("Simplicity is prerequisite for reliability.", "Edsger W. Dijkstra"),
    ("Talk is cheap. Show me the code.", "Linus Torvalds"),
    ("Make it work, make it right, make it fast.", "Kent Beck"),
    ("Premature optimization is the root of all evil.", "Donald Knuth"),
]

PARTICULARS = [
    ("PRESENTLY", "Tencent", "腾讯"),
    ("UNIVERSITY", "Southwest University", "西南大学"),
    ("CORRESPONDENCE", EMAIL, "欢迎来信"),
]

W = 960
NUMERALS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def roman(n):
    out = ""
    for v, s in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                 (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out, n = out + s, n - v
    return out


def svg(h, body, title, style=""):
    style = f"<style>{style}</style>" if style else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" '
            f'viewBox="0 0 {W} {h}" role="img" aria-label="{escape(title)}">'
            f'<title>{escape(title)}</title>{style}{body}</svg>\n')


def text(x, y, s, size, fill, italic=False, spacing=0, anchor="middle", weight=400, family=SERIF, extra=""):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}"'
            f'{st} letter-spacing="{spacing}" fill="{fill}" text-anchor="{anchor}" {extra}>'
            f'{escape(s)}</text>')


def serif_w(s, size):
    w = 0.0
    for ch in s:
        if ch == " ":
            w += 0.26
        elif ch in "-.,ilIjtf":
            w += 0.3
        elif ch in "mwMW":
            w += 0.85
        elif ch.isupper():
            w += 0.72
        else:
            w += 0.54
    return w * size


def caps_w(s, size, spacing):
    return len(s) * (size * 0.74 + spacing)


def ornament(cx, cy, half, t, cls=""):
    d = 5
    c = f' class="{cls}"' if cls else ""
    return (f'<g{c}>'
            f'<line class="l" x1="{cx - 18}" y1="{cy}" x2="{cx - half}" y2="{cy}" stroke="{t["frame"]}"/>'
            f'<line class="l" x1="{cx + 18}" y1="{cy}" x2="{cx + half}" y2="{cy}" stroke="{t["frame"]}"/>'
            f'<g class="g"><path d="M{cx} {cy - d} L{cx + d} {cy} L{cx} {cy + d} L{cx - d} {cy} Z" fill="{t["accent"]}"/>'
            f'<circle cx="{cx - 12}" cy="{cy}" r="1.6" fill="{t["frame"]}"/>'
            f'<circle cx="{cx + 12}" cy="{cy}" r="1.6" fill="{t["frame"]}"/></g></g>')


DRAW_CSS = """
.draw .l{stroke-dasharray:140;stroke-dashoffset:140;animation:draw 1.6s .5s ease-out forwards}
.draw .g{opacity:0;animation:fade .8s 1.6s ease-out forwards}
.rise{opacity:0;animation:rise 1.1s .1s ease-out forwards}
.stamp{opacity:0;transform-origin:860px 290px;animation:stamp .5s 2.1s cubic-bezier(.3,1.6,.6,1) forwards}
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes fade{to{opacity:1}}
@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes stamp{from{opacity:0;transform:scale(1.6) rotate(-6deg)}to{opacity:.92;transform:scale(1) rotate(-6deg)}}
@media (prefers-reduced-motion:reduce){.draw .l,.draw .g,.rise,.stamp{animation:none;opacity:1;stroke-dashoffset:0}
.stamp{opacity:.92;transform:rotate(-6deg)}}
"""


def seal(cx, cy, t):
    s = 62
    x, y = cx - s / 2, cy - s / 2
    seal_font = "'Songti SC','STSong','SimSun','Noto Serif CJK SC',serif"
    return (f'<g class="stamp">'
            f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="5" fill="{t["seal"]}"/>'
            f'<rect x="{x + 4}" y="{y + 4}" width="{s - 8}" height="{s - 8}" rx="3" fill="none" '
            f'stroke="#FBF3EA" stroke-width="1.3" opacity=".9"/>'
            + text(cx, cy - 4, "開", 23, "#FBF3EA", weight=700, family=seal_font)
            + text(cx, cy + 21, "源", 23, "#FBF3EA", weight=700, family=seal_font)
            + '</g>')


def header(t, year):
    H = 380
    cx = W / 2
    corners = "".join(
        f'<path d="M{x} {y - 4} L{x + 4} {y} L{x} {y + 4} L{x - 4} {y} Z" fill="{t["frame"]}"/>'
        for x, y in ((14, 14), (W - 14, 14), (14, H - 14), (W - 14, H - 14)))
    body = (
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="{t["paper"]}" stroke="{t["frame"]}"/>'
        f'<rect x="14" y="14" width="{W - 28}" height="{H - 28}" fill="none" stroke="{t["frame"]}" stroke-width=".6"/>'
        + corners
        + '<g class="rise">'
        + text(cx, 90, roman(year), 13, t["accent"], spacing=6)
        + text(cx, 176, "redyyang", 78, t["ink"], spacing=0.5)
        + text(cx, 226, "Apache ShenYu Committer, presently at Tencent.", 21, t["muted"], True)
        + '</g>'
        + ornament(cx, 268, 120, t, "draw")
        + text(cx, 316, "GATEWAYS  ·  SANDBOXES  ·  AGENT MEMORY  ·  CONSENSUS", 12, t["muted"], spacing=4)
        + seal(860, 290, t)
    )
    return svg(H, body, "redyyang — Apache ShenYu Committer, presently at Tencent", DRAW_CSS)


def epigraph(t):
    H = 170
    n = len(QUOTES)
    per = 6
    total = per * n
    a, b = 1 / total * 100, (per - 1) / total * 100
    css = (f".q{{opacity:0;animation:cycle {total}s linear infinite}}"
           f"@keyframes cycle{{0%{{opacity:0}}{a:.2f}%{{opacity:1}}{b:.2f}%{{opacity:1}}"
           f"{per / total * 100:.2f}%{{opacity:0}}100%{{opacity:0}}}}"
           "@media (prefers-reduced-motion:reduce){.q{animation:none}.q0{opacity:1}}")
    body = text(W / 2, 62, "“", 64, t["accent"], extra='opacity=".55"')
    for i, (q, who) in enumerate(QUOTES):
        body += (f'<g class="q q{i}" style="animation-delay:{i * per}s">'
                 + text(W / 2, 104, q, 25, t["ink"], True)
                 + text(W / 2, 140, "— " + who.upper(), 11.5, t["muted"], spacing=3.2)
                 + '</g>')
    return svg(H, body, "Epigraph: " + " / ".join(f"{q} — {w}" for q, w in QUOTES), css)


def label(t, title, sub=None):
    H = 104 if sub else 72
    cx = W / 2
    size, sp = 13.5, 5
    tw = caps_w(title, size, sp)
    y = 44
    body = (f'<line x1="{cx - tw / 2 - 86}" y1="{y - 4.5}" x2="{cx - tw / 2 - 22}" y2="{y - 4.5}" stroke="{t["frame"]}"/>'
            f'<line x1="{cx + tw / 2 + 22}" y1="{y - 4.5}" x2="{cx + tw / 2 + 86}" y2="{y - 4.5}" stroke="{t["frame"]}"/>'
            + text(cx, y, title, size, t["ink"], spacing=sp))
    if sub:
        body += text(cx, 78, sub, 16, t["muted"], True)
    return svg(H, body, title.title())


def merged_count(repo):
    try:
        out = subprocess.run(
            ["gh", "search", "prs", "--author", OWNER, "--repo", repo, "--merged",
             "--limit", "1000", "--json", "number"],
            capture_output=True, text=True, timeout=60, check=True).stdout
        return len(json.loads(out))
    except Exception as e:  # offline, no gh, rate limit: just omit the count
        print(f"count unavailable for {repo}: {e}", file=sys.stderr)
        return None


def entry(t, i, p, count, last):
    H = 118
    nx, tx, rx = 72, 104, W - 24
    title_size = 29
    role = p["role"].upper()
    role_sp, role_size = 3, 12.5
    title_end = tx + serif_w(p["name"], title_size) + 22
    lead_end = rx - caps_w(role, role_size, role_sp) - 14
    leader = ""
    if lead_end - title_end > 20:
        leader = (f'<line x1="{title_end}" y1="46" x2="{lead_end}" y2="46" stroke="{t["frame"]}" '
                  f'stroke-width="1.4" stroke-dasharray="0.1 6" stroke-linecap="round"/>')
    role_fill = t["accent"] if p["role"] == "Committer" else t["muted"]
    body = (text(nx, 50, NUMERALS[i] + ".", 20, t["accent"], anchor="end")
            + text(tx, 50, p["name"], title_size, t["ink"], anchor="start")
            + leader
            + text(rx, 50, role, role_size, role_fill, spacing=role_sp, anchor="end")
            + text(tx, 84, p["desc"], 17, t["muted"], True, anchor="start"))
    if count:
        noun = "pull request" if count == 1 else "pull requests"
        body += text(rx, 84, f"{count} merged {noun}", 14, t["accent"], True, anchor="end")
    if not last:
        body += f'<line x1="{tx}" y1="{H - 0.5}" x2="{rx}" y2="{H - 0.5}" stroke="{t["rule"]}"/>'
    return svg(H, body, f'{NUMERALS[i]}. {p["name"]} — {p["role"]}')


def particulars(t):
    H = 196
    col = W / len(PARTICULARS)
    body = (f'<line x1="0" y1="1" x2="{W}" y2="1" stroke="{t["frame"]}"/>'
            f'<line x1="0" y1="6" x2="{W}" y2="6" stroke="{t["frame"]}" stroke-width=".6"/>'
            f'<line x1="0" y1="{H - 6}" x2="{W}" y2="{H - 6}" stroke="{t["frame"]}" stroke-width=".6"/>'
            f'<line x1="0" y1="{H - 1}" x2="{W}" y2="{H - 1}" stroke="{t["frame"]}"/>')
    for i, (cap, main, zh) in enumerate(PARTICULARS):
        cx = col * i + col / 2
        if i:
            body += f'<line x1="{col * i}" y1="48" x2="{col * i}" y2="{H - 48}" stroke="{t["rule"]}"/>'
        size = 24 if len(main) < 22 else 19
        body += (text(cx, 66, cap, 11.5, t["accent"], spacing=3.5)
                 + text(cx, 110, main, size, t["ink"])
                 + text(cx, 144, zh, 15, t["muted"], spacing=5))
    return svg(H, body, "Particulars: " + "; ".join(f"{c.title()}: {m}" for c, m, _ in PARTICULARS))


def footer(t, today):
    H = 120
    date = f"{today.day} {MONTHS[today.month - 1]} {roman(today.year)}"
    body = (ornament(W / 2, 40, 60, t)
            + text(W / 2, 86, f"Set in Iowan Old Style  ·  refreshed daily  ·  last on {date}",
                   13.5, t["muted"], True))
    return svg(H, body, f"Refreshed {today.isoformat()}")


def slug(p):
    return p["repo"].split("/")[1].lower()


def build_assets(out):
    os.makedirs(out, exist_ok=True)
    today = datetime.date.today()
    counts = [merged_count(p["repo"]) for p in PROJECTS]
    files = {}
    for th, t in THEMES.items():
        files[f"header-{th}.svg"] = header(t, today.year)
        files[f"epigraph-{th}.svg"] = epigraph(t)
        files[f"label-oss-{th}.svg"] = label(t, "OPEN SOURCE", "Where my pull requests have found a home.")
        for i, p in enumerate(PROJECTS):
            files[f"entry-{slug(p)}-{th}.svg"] = entry(t, i, p, counts[i], i == len(PROJECTS) - 1)
        files[f"label-ledger-{th}.svg"] = label(t, "THE LEDGER OF DAYS", "A year of commits, and a serpent with an appetite for them.")
        files[f"label-particulars-{th}.svg"] = label(t, "PARTICULARS", "Should you wish to write.")
        files[f"particulars-{th}.svg"] = particulars(t)
        files[f"footer-{th}.svg"] = footer(t, today)
    for name, content in files.items():
        with open(os.path.join(out, name), "w") as f:
            f.write(content)
    print(f"wrote {len(files)} files to {out}; merged PR counts: {counts}")


def build_readme(base):
    def pic(name, alt):
        return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{base}/{name}-dark.svg">'
                f'<img src="{base}/{name}-light.svg" width="100%" alt="{escape(alt)}"></picture>')

    entries = "\n".join(
        f'<a href="https://github.com/{p["repo"]}">{pic("entry-" + slug(p), p["name"] + " — " + p["role"])}</a>'
        for p in PROJECTS)
    snake = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{base}/snake-dark.svg">'
             f'<img src="{base}/snake-light.svg" width="100%" alt="Contribution graph being eaten by a snake"></picture>')
    readme = f"""<div align="center">

{pic("header", "redyyang — Apache ShenYu Committer, presently at Tencent")}

{pic("epigraph", "Epigraph")}

{pic("label-oss", "Open source")}

{entries}

<br>

{pic("label-ledger", "The ledger of days")}

{snake}

<br>

{pic("label-particulars", "Particulars")}

<a href="mailto:{EMAIL}">{pic("particulars", f"Presently at Tencent · Southwest University · {EMAIL}")}</a>

{pic("footer", "")}

</div>
"""
    with open("README.md", "w") as f:
        f.write(readme)
    print("wrote README.md")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--readme"]:
        build_readme(sys.argv[2] if len(sys.argv) > 2 else ASSET_BASE)
    else:
        build_assets(sys.argv[1] if len(sys.argv) > 1 else "dist")
