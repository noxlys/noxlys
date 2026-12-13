#!/usr/bin/env python3
"""Generate the profile's light/dark SVG assets (botanical theme) and the README.

  python3 scripts/generate.py dist                # SVGs into dist/ (CI does this daily)
  python3 scripts/generate.py --readme BASE_URL   # rewrite README.md with images under BASE_URL

CI publishes dist/ to the `output` branch, then rewrites the README with
BASE_URL pinned to that commit, so caches can never serve stale images.
Edit PROJECTS / QUOTES / PARTICULARS below, then push.
"""
import datetime
import json
import math
import os
import subprocess
import sys
from xml.sax.saxutils import escape

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "yangjj-iso")
ASSET_BASE = f"https://raw.githubusercontent.com/{OWNER}/{OWNER}/output"
EMAIL = "noxlys1235@gmail.com"

SERIF = ("'Iowan Old Style','Baskerville','Palatino Linotype',Palatino,'Book Antiqua',"
         "Georgia,'Times New Roman',serif")

THEMES = {
    "light": dict(ink="#2F3A30", muted="#6C7768", rule="#E3E2D8", frame="#B9C4AE",
                  paper="#FBF7F1", accent="#B4566A", stem="#7C946F", leaf="#8FAA80",
                  leaf2="#6F8D62", petal="#EAA9B6", petal2="#F6D3DA", heart="#D8A443"),
    "dark": dict(ink="#ECE8DF", muted="#A6AFA0", rule="#29312A", frame="#4D5D49",
                 paper="#131813", accent="#E28EA1", stem="#6F8F64", leaf="#7FA272",
                 leaf2="#5E8455", petal="#D6899B", petal2="#B4687B", heart="#E1B456"),
}

PROJECTS = [
    dict(name="Apache ShenYu", role="Committer", repo="apache/shenyu",
         desc="A Java-native API gateway for service proxy and API governance."),
    dict(name="OpenSandbox", role="Contributor", repo="opensandbox-group/OpenSandbox",
         desc="A secure, fast and extensible sandbox runtime for AI agents."),
    dict(name="TencentDB Agent Memory", role="Contributor", repo="TencentCloud/TencentDB-Agent-Memory",
         desc="A team-level memory hub for AI agents, shared across frameworks."),
    dict(name="OpenTelemetry Java", role="Contributor", repo="open-telemetry/opentelemetry-java",
         desc="The Java SDK for OpenTelemetry, the observability framework."),
]

QUOTES = [
    ("Simplicity is prerequisite for reliability.", "Edsger W. Dijkstra"),
    ("Talk is cheap. Show me the code.", "Linus Torvalds"),
    ("Make it work, make it right, make it fast.", "Kent Beck"),
    ("Premature optimization is the root of all evil.", "Donald Knuth"),
]

PARTICULARS = [
    ("PRESENTLY", "Tencent"),
    ("UNIVERSITY", "Southwest University"),
    ("CORRESPONDENCE", EMAIL),
]

W = 960
NUMERALS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


# ---------------------------------------------------------------- primitives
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


def text(x, y, s, size, fill, italic=False, spacing=0, anchor="middle", weight=400, extra=""):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-family="{SERIF}" font-size="{size}" font-weight="{weight}"'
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


def f2(v):
    return f"{v:.1f}"


# ---------------------------------------------------------------- botanicals
def flower(x, y, r, t, petals=5, rot=0, cls="bloom", delay=0.0):
    """Five-petal blossom: outer petals, lighter inner petals, golden heart."""
    outer = "".join(
        f'<ellipse cx="0" cy="{f2(-r * .52)}" rx="{f2(r * .38)}" ry="{f2(r * .56)}" '
        f'fill="{t["petal"]}" transform="rotate({k * 360 / petals:.1f})"/>' for k in range(petals))
    inner = "".join(
        f'<ellipse cx="0" cy="{f2(-r * .32)}" rx="{f2(r * .17)}" ry="{f2(r * .3)}" '
        f'fill="{t["petal2"]}" transform="rotate({k * 360 / petals + 36:.1f})"/>' for k in range(petals))
    dots = "".join(
        f'<circle cx="{f2(math.cos(a) * r * .3)}" cy="{f2(math.sin(a) * r * .3)}" r="{f2(max(r * .05, .7))}" '
        f'fill="{t["heart"]}"/>' for a in (k * 2 * math.pi / 8 for k in range(8)))
    style = f' style="animation-delay:{delay:.2f}s"' if cls else ""
    c = f' class="{cls}"' if cls else ""
    return (f'<g transform="translate({f2(x)} {f2(y)}) rotate({rot})"><g{c}{style}>'
            f'{outer}{inner}<circle r="{f2(r * .2)}" fill="{t["heart"]}"/>{dots}</g></g>')


def leaf(x, y, length, angle, t, dark=False):
    fill = t["leaf2"] if dark else t["leaf"]
    L = length
    return (f'<g transform="translate({f2(x)} {f2(y)}) rotate({angle:.1f})">'
            f'<path d="M0 0 Q{f2(L * .42)} {f2(-L * .34)} {f2(L)} 0 Q{f2(L * .42)} {f2(L * .34)} 0 0Z" fill="{fill}"/>'
            f'<path d="M{f2(L * .08)} 0 L{f2(L * .82)} 0" stroke="{t["paper"]}" stroke-opacity=".45" stroke-width=".8"/>'
            f'</g>')


def bud(x, y, angle, size, t):
    s = size
    return (f'<g transform="translate({f2(x)} {f2(y)}) rotate({angle:.1f})">'
            f'<path d="M0 0 C{f2(s * .5)} {f2(-s * .2)} {f2(s * .55)} {f2(-s * .9)} 0 {f2(-s * 1.25)} '
            f'C{f2(-s * .55)} {f2(-s * .9)} {f2(-s * .5)} {f2(-s * .2)} 0 0Z" fill="{t["petal"]}"/>'
            f'<path d="M0 0 C{f2(s * .4)} {f2(-s * .1)} {f2(s * .45)} {f2(-s * .45)} {f2(s * .2)} {f2(-s * .6)} '
            f'L0 {f2(-s * .3)} L{f2(-s * .2)} {f2(-s * .6)} C{f2(-s * .45)} {f2(-s * .45)} {f2(-s * .4)} {f2(-s * .1)} 0 0Z" '
            f'fill="{t["leaf2"]}"/></g>')


def bez(p, u):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p
    m = 1 - u
    x = m ** 3 * x0 + 3 * m * m * u * x1 + 3 * m * u * u * x2 + u ** 3 * x3
    y = m ** 3 * y0 + 3 * m * m * u * y1 + 3 * m * u * u * y2 + u ** 3 * y3
    dx = 3 * m * m * (x1 - x0) + 6 * m * u * (x2 - x1) + 3 * u * u * (x3 - x2)
    dy = 3 * m * m * (y1 - y0) + 6 * m * u * (y2 - y1) + 3 * u * u * (y3 - y2)
    return x, y, math.degrees(math.atan2(dy, dx))


def sprig(t, delay=0.0):
    """A corner spray in local coordinates (origin at the corner, growing right and down)."""
    p = ((10, 168), (14, 96), (52, 38), (176, 14))
    d = (f'<path d="M{p[0][0]} {p[0][1]} C{p[1][0]} {p[1][1]} {p[2][0]} {p[2][1]} {p[3][0]} {p[3][1]}" '
         f'fill="none" stroke="{t["stem"]}" stroke-width="1.4" stroke-linecap="round"/>')
    for i, u in enumerate((.12, .26, .4, .55, .7, .84)):
        x, y, a = bez(p, u)
        side = 1 if i % 2 == 0 else -1
        d += leaf(x, y, 22 - i * 1.6, a + side * 52, t, dark=i % 3 == 1)
    # a short side stem carrying the main blossom
    x, y, a = bez(p, .47)
    fx, fy = x + 26, y + 22
    d += (f'<path d="M{f2(x)} {f2(y)} Q{f2(x + 6)} {f2(y + 18)} {f2(fx)} {f2(fy)}" fill="none" '
          f'stroke="{t["stem"]}" stroke-width="1.1"/>')
    d += leaf(x + 12, y + 14, 14, 20, t, dark=True)
    d += flower(fx, fy, 19, t, rot=12, delay=delay + .2)
    x, y, a = bez(p, .2)
    d += flower(x + 2, y, 12, t, rot=-20, delay=delay + .5)
    x, y, a = bez(p, .78)
    d += flower(x + 4, y + 10, 10, t, rot=30, delay=delay + .8)
    x, y, a = bez(p, 1)
    d += bud(x + 2, y, a + 90, 11, t)
    return d


def ornament(cx, cy, half, t, cls=""):
    """A horizontal sprig: stems with leaves either side of a small blossom."""
    c = f' class="{cls}"' if cls else ""
    out = f'<g{c}>'
    for sgn in (-1, 1):
        out += (f'<line class="l" x1="{cx + sgn * 14}" y1="{cy}" x2="{cx + sgn * half}" y2="{cy}" '
                f'stroke="{t["stem"]}" stroke-width="1.1"/>')
        for k, frac in enumerate((.42, .72)):
            x = cx + sgn * half * frac
            up = -1 if k == 0 else 1
            ang = (180 if sgn < 0 else 0) + sgn * up * 38
            out += f'<g class="g">{leaf(x, cy, 13 - k * 2, ang, t, dark=k == 1)}</g>'
        out += f'<circle class="g" cx="{cx + sgn * half}" cy="{cy}" r="2" fill="{t["petal"]}"/>'
    out += f'<g class="g">{flower(cx, cy, 10, t, cls="")}</g></g>'
    return out


ANIM_CSS = """
.bloom{transform-box:fill-box;transform-origin:center;transform:scale(0);animation:bloom 1s ease-out forwards}
.draw .l{stroke-dasharray:140;stroke-dashoffset:140;animation:draw 1.6s .5s ease-out forwards}
.draw .g{opacity:0;animation:fade .8s 1.5s ease-out forwards}
.rise{opacity:0;animation:rise 1.1s .1s ease-out forwards}
.petal{transform-box:fill-box;transform-origin:center;opacity:0;animation:fall linear infinite}
@keyframes bloom{60%{transform:scale(1.08)}to{transform:scale(1)}}
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes fade{to{opacity:1}}
@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes fall{0%{opacity:0;transform:translate(0,0) rotate(0)}12%{opacity:.75}
88%{opacity:.6}100%{opacity:0;transform:translate(70px,330px) rotate(300deg)}}
@media (prefers-reduced-motion:reduce){.bloom{animation:none;transform:none}
.draw .l,.draw .g,.rise{animation:none;opacity:1;stroke-dashoffset:0}.petal{display:none}}
"""

PETALS = [  # x, start y, duration, delay (negative = already falling on load)
    (96, -20, 13, -2), (190, -40, 16, -9), (262, -10, 14, -5), (640, -30, 15, -11),
    (728, -20, 12, -1), (812, -50, 17, -7), (884, -10, 13, -4), (420, -60, 19, -14),
]


# ---------------------------------------------------------------- sections
def header(t, year):
    H = 300
    cx = W / 2
    petals = "".join(
        f'<ellipse class="petal" cx="{x}" cy="{y}" rx="4" ry="6.5" fill="{t["petal"]}" '
        f'style="animation-duration:{d}s;animation-delay:{dl}s"/>' for x, y, d, dl in PETALS)
    body = (
        '<defs><clipPath id="c"><rect x="1" y="1" width="958" height="298" rx="6"/></clipPath></defs>'
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="6" fill="{t["paper"]}" stroke="{t["frame"]}"/>'
        f'<rect x="12" y="12" width="{W - 24}" height="{H - 24}" rx="3" fill="none" stroke="{t["frame"]}" stroke-width=".6"/>'
        '<g clip-path="url(#c)">'
        f'<g transform="translate(4 4)">{sprig(t, 0)}</g>'
        f'<g transform="translate({W - 4} {H - 4}) rotate(180)">{sprig(t, .4)}</g>'
        f'<g transform="translate({W - 4} 4) scale(-.62 .62)">{sprig(t, .8)}</g>'
        f'<g transform="translate(4 {H - 4}) scale(.62 -.62)">{sprig(t, 1.0)}</g>'
        f'{petals}</g>'
        '<g class="rise">'
        + text(cx, 70, roman(year), 13, t["accent"], spacing=6)
        + text(cx, 146, "redyyang", 76, t["ink"], spacing=0.5)
        + text(cx, 188, "Apache ShenYu Committer, presently at Tencent.", 21, t["muted"], True)
        + '</g>'
        + ornament(cx, 220, 120, t, "draw")
        + text(cx, 258, "GATEWAYS  ·  SANDBOXES  ·  AGENT MEMORY  ·  CONSENSUS", 12, t["muted"], spacing=4)
    )
    return svg(H, body, "redyyang — Apache ShenYu Committer, presently at Tencent", ANIM_CSS)


def epigraph(t):
    H = 120
    n = len(QUOTES)
    per = 6
    total = per * n
    a, b = 1 / total * 100, (per - 1) / total * 100
    css = (f".q{{opacity:0;animation:cycle {total}s linear infinite}}"
           f"@keyframes cycle{{0%{{opacity:0}}{a:.2f}%{{opacity:1}}{b:.2f}%{{opacity:1}}"
           f"{per / total * 100:.2f}%{{opacity:0}}100%{{opacity:0}}}}"
           "@media (prefers-reduced-motion:reduce){.q{animation:none}.q0{opacity:1}}")
    body = (leaf(W / 2 - 8, 30, 15, 200, t) + leaf(W / 2 + 8, 30, 15, -20, t)
            + flower(W / 2, 30, 9, t, cls=""))
    for i, (q, who) in enumerate(QUOTES):
        body += (f'<g class="q q{i}" style="animation-delay:{i * per}s">'
                 + text(W / 2, 76, q, 24, t["ink"], True)
                 + text(W / 2, 104, "— " + who.upper(), 11.5, t["muted"], spacing=3.2)
                 + '</g>')
    return svg(H, body, "Epigraph: " + " / ".join(f"{q} — {w}" for q, w in QUOTES), css)


def label(t, title, sub=None):
    H = 76 if sub else 48
    cx = W / 2
    size, sp = 13.5, 5
    tw = caps_w(title, size, sp)
    y = 30
    ly = y - 4.5
    body = ""
    for sgn in (-1, 1):
        x0, x1 = cx + sgn * (tw / 2 + 22), cx + sgn * (tw / 2 + 92)
        body += (f'<line x1="{f2(x0)}" y1="{ly}" x2="{f2(x1)}" y2="{ly}" stroke="{t["stem"]}" stroke-width="1"/>'
                 + leaf(x1, ly, 12, (0 if sgn > 0 else 180) - 32, t)
                 + leaf(x1 - sgn * 14, ly, 9, (0 if sgn > 0 else 180) + 36, t, dark=True))
    body += text(cx, y, title, size, t["ink"], spacing=sp)
    if sub:
        body += text(cx, 60, sub, 16, t["muted"], True)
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
    H = 88
    nx, tx, rx = 72, 104, W - 24
    title_size = 29
    role = p["role"].upper()
    role_sp, role_size = 3, 12.5
    title_end = tx + serif_w(p["name"], title_size) + 22
    lead_end = rx - caps_w(role, role_size, role_sp) - 14
    leader = ""
    if lead_end - title_end > 20:
        leader = (f'<line x1="{f2(title_end)}" y1="32" x2="{f2(lead_end)}" y2="32" stroke="{t["frame"]}" '
                  f'stroke-width="1.4" stroke-dasharray="0.1 6" stroke-linecap="round"/>')
    role_fill = t["accent"] if p["role"] == "Committer" else t["muted"]
    body = (text(nx, 36, NUMERALS[i] + ".", 20, t["accent"], anchor="end")
            + text(tx, 36, p["name"], title_size, t["ink"], anchor="start")
            + leader
            + text(rx, 36, role, role_size, role_fill, spacing=role_sp, anchor="end")
            + text(tx, 66, p["desc"], 17, t["muted"], True, anchor="start"))
    if count:
        noun = "pull request" if count == 1 else "pull requests"
        body += text(rx, 66, f"{count} merged {noun}", 14, t["accent"], True, anchor="end")
    if not last:
        body += f'<line x1="{tx}" y1="{H - 0.5}" x2="{rx}" y2="{H - 0.5}" stroke="{t["rule"]}"/>'
    return svg(H, body, f'{NUMERALS[i]}. {p["name"]} — {p["role"]}')


def particulars(t):
    H = 116
    col = W / len(PARTICULARS)
    body = (f'<line x1="0" y1="6" x2="{W}" y2="6" stroke="{t["frame"]}"/>'
            f'<line x1="0" y1="{H - 6}" x2="{W}" y2="{H - 6}" stroke="{t["frame"]}"/>')
    for x, y, flip in ((0, 6, 1), (W, 6, -1), (0, H - 6, 1), (W, H - 6, -1)):
        body += leaf(x + flip * 4, y, 13, 0 if flip > 0 else 180, t)
    body += flower(W / 2, 6, 7, t, cls="") + flower(W / 2, H - 6, 7, t, cls="", rot=36)
    for i, (cap, main) in enumerate(PARTICULARS):
        cx = col * i + col / 2
        if i:
            body += f'<line x1="{col * i}" y1="34" x2="{col * i}" y2="{H - 34}" stroke="{t["rule"]}"/>'
        size = 24 if len(main) < 16 else 20
        body += (text(cx, 48, cap, 11.5, t["accent"], spacing=3.5)
                 + text(cx, 84, main, size, t["ink"]))
    return svg(H, body, "Particulars: " + "; ".join(f"{c.title()}: {m}" for c, m in PARTICULARS))


def footer(t, today):
    H = 72
    date = f"{today.day} {MONTHS[today.month - 1]} {roman(today.year)}"
    body = (ornament(W / 2, 22, 60, t)
            + text(W / 2, 58, f"Set in Iowan Old Style  ·  refreshed daily  ·  last on {date}",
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
    readme = f"""<div align="center">

{pic("header", "redyyang — Apache ShenYu Committer, presently at Tencent")}

{pic("epigraph", "Epigraph")}

{pic("label-oss", "Open source")}
{entries}

{pic("label-ledger", "The ledger of days")}
{pic("snake", "Contribution graph being eaten by a snake")}

{pic("label-particulars", "Particulars")}
<a href="mailto:{EMAIL}">{pic("particulars", f"Presently at Tencent · Southwest University · {EMAIL}")}</a>
{pic("footer", "")}

</div>
"""
    with open("README.md", "w") as f:
        f.write(readme)
    print(f"wrote README.md (assets from {base})")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--readme"]:
        build_readme(sys.argv[2] if len(sys.argv) > 2 else ASSET_BASE)
    else:
        build_assets(sys.argv[1] if len(sys.argv) > 1 else "dist")
