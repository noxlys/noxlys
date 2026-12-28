#!/usr/bin/env python3
"""Generate the profile's light/dark SVG assets (botanical theme) and the README.

  python3 scripts/generate.py dist                # SVGs into dist/ (CI does this daily)
  python3 scripts/generate.py --readme BASE_URL   # rewrite README.md with images under BASE_URL

CI publishes dist/ to the `output` branch, then rewrites the README with
BASE_URL pinned to that commit, so caches can never serve stale images.
The two steps share the same public top-four snapshot in dist/projects.json.
PROJECTS supplies display names and contribution summaries for known repositories.
"""
import json
import math
import os
import subprocess
import sys
import textwrap
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "noxlys")
ASSET_BASE = f"https://raw.githubusercontent.com/{OWNER}/{OWNER}/output"
EMAIL = "noxlys1235@gmail.com"

SERIF = ("'Iowan Old Style','Baskerville','Palatino Linotype',Palatino,'Book Antiqua',"
         "Georgia,'Times New Roman',serif")

THEMES = {
    "light": dict(ink="#2F3A30", muted="#586654", rule="#E3E2D8", frame="#B9C4AE",
                  paper="#FBF7F1", accent="#A4445C", stem="#7C946F", leaf="#8FAA80",
                  leaf2="#6F8D62", petal="#EAA9B6", petal2="#F6D3DA", heart="#D8A443"),
    "dark": dict(ink="#ECE8DF", muted="#B5C2AE", rule="#29312A", frame="#4D5D49",
                 paper="#131813", accent="#E28EA1", stem="#6F8F64", leaf="#7FA272",
                 leaf2="#5E8455", petal="#D6899B", petal2="#B4687B", heart="#E1B456"),
}

# Contributions in the projects that have appeared on the profile.
PROJECTS = {
    "apache/shenyu": ("Apache ShenYu", "Mapped Kubernetes HTTPRoute filters to ShenYu plugins."),
    "opensandbox-group/opensandbox": ("OpenSandbox", "Added an option to stop running commands on disconnect."),
    "cloudevents/sdk-java": ("CloudEvents Java SDK", "Preserved event IDs when decoding Avro messages."),
    "meshery/meshery": ("Meshery", "Enabled JSON and YAML output for mesheryctl version."),
    "tencentcloud/tencentdb-agent-memory": ("TencentDB Agent Memory", "Improved Wiki imports and resource listings in the panel."),
    "open-telemetry/opentelemetry-java": ("OpenTelemetry Java", "Added support for custom worker threads in the metric reader."),
}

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

W, SMALL = 960, 480
TEXT_SCALE = 0.5
NUMERALS = ("I", "II", "III", "IV")
TAGLINE = "Apache ShenYu Committer · Tencent"


# ---------------------------------------------------------------- primitives
def svg(h, body, title, style="", width=W):
    style = f"<style>{style}</style>" if style else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" '
            f'viewBox="0 0 {width} {h}" role="img" aria-label={quoteattr(title)}>'
            f'<title>{escape(title)}</title>{style}{body}</svg>\n')


def text(x, y, s, size, fill, italic=False, spacing=0, anchor="middle", weight=400, extra=""):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-family="{SERIF}" font-size="{size * TEXT_SCALE:g}" font-weight="{weight}"'
            f'{st} letter-spacing="{spacing * TEXT_SCALE:g}" fill="{fill}" text-anchor="{anchor}" {extra}>'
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
.petal{transform-box:fill-box;transform-origin:center;opacity:0;animation:fall linear infinite}
@keyframes bloom{60%{transform:scale(1.08)}to{transform:scale(1)}}
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes fade{to{opacity:1}}
@keyframes fall{0%{opacity:0;transform:translate(0,0) rotate(0)}12%{opacity:.75}
88%{opacity:.6}100%{opacity:0;transform:translate(70px,330px) rotate(300deg)}}
@media (prefers-reduced-motion:reduce){.bloom{animation:none;transform:none}
.draw .l,.draw .g{animation:none;opacity:1;stroke-dashoffset:0}.petal{display:none}}
"""

PETALS = [  # x, start y, duration, delay (negative = already falling on load)
    (96, -20, 13, -2), (190, -40, 16, -9), (262, -10, 14, -5), (640, -30, 15, -11),
    (728, -20, 12, -1), (812, -50, 17, -7), (884, -10, 13, -4), (420, -60, 19, -14),
]


# ---------------------------------------------------------------- sections
def header(t, compact=False):
    width = SMALL if compact else W
    H = 96
    cx = width / 2
    petals = "".join(
        f'<ellipse class="petal" cx="{x * width / W}" cy="{y}" rx="4" ry="6.5" fill="{t["petal"]}" '
        f'style="animation-duration:{d}s;animation-delay:{dl}s"/>' for x, y, d, dl in PETALS)
    body = (
        f'<defs><clipPath id="c"><rect x="1" y="1" width="{width - 2}" height="{H - 2}" rx="6"/></clipPath></defs>'
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{H - 1}" rx="6" fill="{t["paper"]}" stroke="{t["frame"]}"/>'
        f'<rect x="8" y="8" width="{width - 16}" height="{H - 16}" rx="3" fill="none" stroke="{t["frame"]}" stroke-width=".6"/>'
        '<g clip-path="url(#c)">'
        f'<g transform="translate(4 4) scale(.26)">{sprig(t, 0)}</g>'
        f'<g transform="translate({width - 4} {H - 4}) rotate(180) scale(.26)">{sprig(t, .4)}</g>'
        f'<g transform="translate({width - 4} 4) scale(-.26 .26)">{sprig(t, .8)}</g>'
        f'<g transform="translate(4 {H - 4}) scale(.26 -.26)">{sprig(t, 1.0)}</g>'
        f'{petals}</g>'
        + text(cx, 39, "noxlys", 52, t["ink"], spacing=0.5)
        + text(cx, 56, TAGLINE, 18 if compact else 20, t["muted"], True)
        + ornament(cx, 73, 72, t, "draw")
    )
    return svg(H, body, f"noxlys — {TAGLINE}", ANIM_CSS, width)


def epigraph(t, compact=False):
    width = SMALL if compact else W
    H = 34
    n = len(QUOTES)
    per = 6
    total = per * n
    a, b = 1 / total * 100, (per - 1) / total * 100
    css = (f".q{{opacity:0;animation:cycle {total}s linear infinite}}"
           f"@keyframes cycle{{0%{{opacity:0}}{a:.2f}%{{opacity:1}}{b:.2f}%{{opacity:1}}"
           f"{per / total * 100:.2f}%{{opacity:0}}100%{{opacity:0}}}}"
           ".q0{opacity:1}@media (prefers-reduced-motion:reduce){.q{animation:none}}")
    body = ""
    for i, (q, who) in enumerate(QUOTES):
        body += (f'<g class="q q{i}" style="animation-delay:{i * per - 1}s">'
                 + text(width / 2, 14, q, 18 if compact else 20, t["ink"], True)
                 + text(width / 2, 26, "— " + who.upper(), 13, t["muted"], spacing=3.2)
                 + '</g>')
    return svg(H, body, "Epigraph: " + " / ".join(f"{q} — {w}" for q, w in QUOTES), css, width)


def label(t, title, sub=None, compact=False):
    width = SMALL if compact else W
    H = 36 if sub else 24
    cx = width / 2
    size, sp = 15, 3 if compact else 4.5
    tw = caps_w(title, size, sp) * TEXT_SCALE
    y = 15
    ly = y - 4.5 * TEXT_SCALE
    body = ""
    for sgn in (-1, 1):
        x0, x1 = cx + sgn * (tw / 2 + 12), cx + sgn * (tw / 2 + 62)
        body += (f'<line x1="{f2(x0)}" y1="{ly}" x2="{f2(x1)}" y2="{ly}" stroke="{t["stem"]}" stroke-width="1"/>'
                 + leaf(x1, ly, 12, (0 if sgn > 0 else 180) - 32, t)
                 + leaf(x1 - sgn * 14, ly, 9, (0 if sgn > 0 else 180) + 36, t, dark=True))
    body += text(cx, y, title, size, t["ink"], spacing=sp)
    if sub:
        body += text(cx, 28, sub, 17 if compact else 16, t["muted"], True)
    return svg(H, body, title.title() + (f" · {sub}" if sub else ""), width=width)


MERGED_PRS = """
query($login: String!, $endCursor: String) {
  user(login: $login) {
    pullRequests(states: MERGED, first: 100, after: $endCursor) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes { repository { nameWithOwner visibility } }
    }
  }
}
"""


def top_projects(pages):
    """Rank external public repositories. Never publish a partial result."""
    if not pages:
        raise ValueError("No merged pull request data")
    counts = Counter()
    seen = 0
    for page in pages:
        if page.get("errors"):
            raise ValueError("GitHub returned errors while reading merged pull requests")
        prs = page["data"]["user"]["pullRequests"]
        seen += len(prs["nodes"])
        for node in prs["nodes"]:
            repo = node and node["repository"]
            if repo and repo["visibility"] == "PUBLIC":
                name = repo["nameWithOwner"]
                if name.split("/")[0].casefold() != OWNER.casefold():
                    counts[name] += 1
    if prs["pageInfo"]["hasNextPage"] or seen != prs["totalCount"]:
        raise ValueError("Incomplete merged pull request history")
    if len(counts) < len(NUMERALS):
        raise ValueError("Too few public projects to replace the existing profile")
    order = sorted(counts, key=lambda name: (-counts[name], name.casefold()))
    return [{"repo": name, "count": counts[name]} for name in order[:len(NUMERALS)]]


def fetch_projects():
    result = subprocess.run(
        ["gh", "api", "graphql", "--paginate", "--slurp", "-f", f"login={OWNER}",
         "-f", f"query={MERGED_PRS}"],
        capture_output=True, text=True, timeout=90, check=True)
    return top_projects(json.loads(result.stdout))


def details(repo):
    key = repo.casefold()
    role = "Committer" if key == "apache/shenyu" else "Contributor"
    owner, name = repo.split("/")
    title, summary = PROJECTS.get(key, (name, f"Open source contributions to {owner}."))
    return title, role, summary


def entry(t, index, project, last, compact=False):
    """One row with independent links for the project and its merged PRs."""
    title, role, summary = details(project["repo"])
    rank, count = NUMERALS[index], project["count"]
    w, h = (SMALL * 4 // 5, 48) if compact else (W * 4 // 5, 44)
    tx = 52 if compact else 83
    ty = 15 if compact else 18
    size = 21 if compact else 26
    role_color = t["accent"] if role == "Committer" else t["muted"]
    title_space = w - tx - (12 if compact else 177)
    # Keep exceptionally long repository names inside the title column.
    display = title if len(title) <= 32 else title[:31] + "…"
    size = min(size, int(title_space / serif_w(display, 1)))
    left = (text(tx - (18 if compact else 24), ty, rank + ".", 17 if compact else 20, t["accent"])
            + text(tx, ty, display, size, t["ink"], anchor="start"))
    if compact:
        for line, words in enumerate(textwrap.wrap(summary, width=31, max_lines=2, placeholder="…")):
            left += text(tx, 28 + line * 11, words, 16, t["muted"], True, anchor="start")
    else:
        start = tx + serif_w(display, size) * TEXT_SCALE + 10
        end = w - caps_w(role, 12, 2.4) * TEXT_SCALE - 9
        if end > start:
            left += (f'<line x1="{f2(start)}" y1="{ty - 3}" x2="{f2(end)}" y2="{ty - 3}" '
                     f'stroke="{t["frame"]}" stroke-width="1.8" stroke-dasharray="0.1 7" stroke-linecap="round"/>')
        left += text(w - 2, ty - 1, role.upper(), 12, role_color, spacing=2.4, anchor="end")
        left += text(tx, 32, summary, 18, t["muted"], True, anchor="start")
    cw = w // 4
    cx = cw / 2 + (3 if compact else 11)
    right = (f'<path d="M{cw // 8} 8 V{h - 8}" stroke="{t["rule"]}"/>'
             + text(cx, 23 if compact else 22, str(count), 27 if compact else 34, t["accent"])
             + text(cx, 35 if compact else 33, "PRs" if compact else "MERGED PRs",
                    14 if compact else 12, t["muted"], spacing=1.8))
    if not last:
        left += f'<path d="M{tx} {h - .5} H{w}" stroke="{t["rule"]}"/>'
        right += f'<path d="M0 {h - .5} H{cw - 10}" stroke="{t["rule"]}"/>'
    return (svg(h, left, f"{rank}. {title} — {role}. {summary}", width=w),
            svg(h, right, f"{count} merged pull requests in {title}", width=cw))


def particulars(t, compact=False):
    width, H = (SMALL, 66) if compact else (W, 52)
    col = width / (2 if compact else len(PARTICULARS))
    body = (f'<line x1="0" y1="6" x2="{width}" y2="6" stroke="{t["frame"]}"/>'
            f'<line x1="0" y1="{H - 6}" x2="{width}" y2="{H - 6}" stroke="{t["frame"]}"/>')
    for x, y, flip in ((0, 6, 1), (width, 6, -1), (0, H - 6, 1), (width, H - 6, -1)):
        body += leaf(x + flip * 4, y, 13, 0 if flip > 0 else 180, t)
    body += flower(width / 2, 6, 5, t, cls="") + flower(width / 2, H - 6, 5, t, cls="", rot=36)
    for i, (cap, main) in enumerate(PARTICULARS):
        if compact and main == EMAIL:
            body += text(width / 2, 48, main, 17, t["accent"], True)
            continue
        cx = col * i + col / 2
        if i:
            body += f'<line x1="{col * i}" y1="15" x2="{col * i}" y2="37" stroke="{t["rule"]}"/>'
        size = 20 if len(main) < 16 else 18
        body += (text(cx, 21, cap, 13, t["accent"], spacing=3.5)
                 + text(cx, 34, main, size, t["ink"]))
    return svg(H, body, " · ".join(main for _, main in PARTICULARS), width=width)


def build_assets(out, projects):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for theme, t in THEMES.items():
        for compact in (False, True):
            suffix = "-small" if compact else ""
            files = {
                "header": header(t, compact),
                "label-oss": label(t, "OPEN SOURCE", "Top four projects by merged pull requests", compact),
                "label-ledger": label(t, "THE LEDGER OF DAYS", compact=compact),
                "epigraph": epigraph(t, compact),
                "particulars": particulars(t, compact),
            }
            for index, project in enumerate(projects):
                name = f"entry-{index + 1}"
                left, right = entry(t, index, project, index == len(projects) - 1, compact)
                files[name] = left
                files[name + "-count"] = right
            for name, content in files.items():
                (out / f"{name}{suffix}-{theme}.svg").write_text(content, encoding="utf-8")
    # Share one snapshot so the images and links always refer to the same projects.
    (out / "projects.json").write_text(json.dumps(projects, indent=2) + "\n", encoding="utf-8")
    print("Featured public contributions:", projects)


def build_readme(base, projects):
    def pic(name, alt, width=100, responsive=True):
        small = ""
        if responsive:
            small = (f'<source media="(max-width: 680px) and (prefers-color-scheme: dark)" srcset="{base}/{name}-small-dark.svg">'
                     f'<source media="(max-width: 680px)" srcset="{base}/{name}-small-light.svg">')
        return (f'<picture>{small}<source media="(prefers-color-scheme: dark)" srcset="{base}/{name}-dark.svg">'
                f'<img src="{base}/{name}-light.svg" width="{width}%" alt={quoteattr(alt)}></picture>')

    rows = []
    for rank, project in enumerate(projects, 1):
        repo, count = project["repo"], project["count"]
        title, role, summary = details(repo)
        url = f"https://github.com/{repo}"
        prs = f"{url}/pulls?q=is%3Apr+is%3Amerged+author%3A{OWNER}"
        left = pic(f"entry-{rank}", f"{rank}. {title} — {role}. {summary}", 80)
        right = pic(f"entry-{rank}-count", f"{count} merged pull requests in {title}", 20)
        rows.append(f'<a href="{url}">{left}</a><a href="{prs}">{right}</a>')

    # Single line breaks avoid GitHub's paragraph margins between the SVGs.
    sections = [
        pic("header", f"noxlys — {TAGLINE}"),
        pic("label-oss", "Open source · Top four projects by merged pull requests"),
        *rows,
        pic("label-ledger", "The ledger of days"),
        pic("snake", "GitHub contribution activity over the past year", responsive=False),
        pic("epigraph", "Rotating quotes on software development"),
        f'<a href="mailto:{EMAIL}">{pic("particulars", f"Tencent · Southwest University · {EMAIL}")}</a>',
    ]
    return '<div align="center">\n\n' + "<br>\n".join(sections) + "\n\n</div>\n"


if __name__ == "__main__":
    if sys.argv[1:2] == ["--readme"]:
        snapshot = Path(sys.argv[3] if len(sys.argv) > 3 else "dist") / "projects.json"
        base = sys.argv[2] if len(sys.argv) > 2 else ASSET_BASE
        projects = json.loads(snapshot.read_text(encoding="utf-8"))
        Path("README.md").write_text(build_readme(base, projects), encoding="utf-8")
        print(f"wrote README.md (assets from {base})")
    else:
        build_assets(sys.argv[1] if len(sys.argv) > 1 else "dist", fetch_projects())
