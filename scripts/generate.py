#!/usr/bin/env python3
"""Generate the profile README and its light/dark SVG assets.

Usage: python3 scripts/generate.py <repo-root>
Edit PROJECTS below, then re-run.
"""
import os
import shutil
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
ASSETS = os.path.join(OUT, "assets")
shutil.rmtree(ASSETS, ignore_errors=True)
os.makedirs(ASSETS)

SERIF = ("'Iowan Old Style','Baskerville','Palatino Linotype',Palatino,"
         "'Book Antiqua',Georgia,'Times New Roman',serif")

THEMES = {
    "light": dict(ink="#2A251F", muted="#6B6257", rule="#D9D1C3", frame="#B9AD98",
                  paper="#FBF8F1", accent="#8C2F2B"),
    "dark": dict(ink="#ECE5D6", muted="#A39A8A", rule="#3A342C", frame="#5E5446",
                 paper="#15120F", accent="#C6A66A"),
}

PROJECTS = [
    dict(name="Apache ShenYu", role="Committer", repo="apache/shenyu",
         desc="A Java-native API gateway for service proxy, protocol conversion and API governance."),
    dict(name="Apache Seata-Go", role="Contributor", repo="apache/incubator-seata-go",
         desc="The Go implementation of Apache Seata, for distributed transactions."),
    dict(name="Apache RocketMQ Dashboard", role="Contributor", repo="apache/rocketmq-dashboard",
         desc="Monitoring and operations console for Apache RocketMQ."),
    dict(name="TencentDB Agent Memory", role="Contributor", repo="TencentCloud/TencentDB-Agent-Memory",
         desc="A team-level memory hub for AI agents, shared across frameworks."),
    dict(name="ARGI", role="Contributor", repo="agentic-ai-java/argi",
         desc="Agent Runtime and Graph Intelligence for the Java ecosystem."),
]

W = 960
NUMERALS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]


def svg(h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" '
            f'viewBox="0 0 {W} {h}" role="img" aria-label="{escape(title)}">'
            f'<title>{escape(title)}</title>{body}</svg>\n')


def text(x, y, s, size, fill, italic=False, spacing=0, anchor="start", weight=400, extra=""):
    style = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-family="{SERIF}" font-size="{size}" font-weight="{weight}"'
            f'{style} letter-spacing="{spacing}" fill="{fill}" text-anchor="{anchor}" {extra}>'
            f'{escape(s)}</text>')


def serif_w(s, size):
    """Rough advance width of mixed-case serif text."""
    w = 0.0
    for ch in s:
        if ch == " ":
            w += 0.26
        elif ch in "-.,":
            w += 0.3
        elif ch in "ilIjtf":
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


def ornament(cx, cy, half, t):
    """A rule broken by a lozenge: ——— ◆ ———"""
    d = 5
    return (f'<line x1="{cx - half}" y1="{cy}" x2="{cx - 18}" y2="{cy}" stroke="{t["frame"]}"/>'
            f'<line x1="{cx + 18}" y1="{cy}" x2="{cx + half}" y2="{cy}" stroke="{t["frame"]}"/>'
            f'<path d="M{cx} {cy - d} L{cx + d} {cy} L{cx} {cy + d} L{cx - d} {cy} Z" fill="{t["accent"]}"/>'
            f'<circle cx="{cx - 12}" cy="{cy}" r="1.6" fill="{t["frame"]}"/>'
            f'<circle cx="{cx + 12}" cy="{cy}" r="1.6" fill="{t["frame"]}"/>')


def header(t):
    H = 380
    cx = W / 2
    corner = ""
    for x, y in ((14, 14), (W - 14, 14), (14, H - 14), (W - 14, H - 14)):
        corner += (f'<path d="M{x} {y - 4} L{x + 4} {y} L{x} {y + 4} L{x - 4} {y} Z" '
                   f'fill="{t["frame"]}"/>')
    body = (
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="{t["paper"]}" stroke="{t["frame"]}"/>'
        f'<rect x="14" y="14" width="{W - 28}" height="{H - 28}" fill="none" stroke="{t["frame"]}" stroke-width=".6"/>'
        + corner
        + text(cx, 92, "MMXXVI", 13, t["accent"], spacing=6, anchor="middle")
        + text(cx, 178, "Open Source", 76, t["ink"], spacing=0.5, anchor="middle")
        + text(cx, 226, "Contributions to the Apache Software Foundation", 21, t["muted"], True, anchor="middle")
        + text(cx, 254, "and the AI agent ecosystem.", 21, t["muted"], True, anchor="middle")
        + ornament(cx, 290, 120, t)
        + text(cx, 334, "GATEWAYS  ·  TRANSACTIONS  ·  MESSAGING  ·  AGENTS", 12, t["muted"],
               spacing=4, anchor="middle")
    )
    return svg(H, body, "Open Source — contributions to the Apache Software Foundation and the AI agent ecosystem")


def entry(t, i, p, last):
    H = 118
    nx, tx, rx = 72, 104, W - 24
    title_size = 29
    role = p["role"].upper()
    role_sp, role_size = 3, 12.5
    role_w = caps_w(role, role_size, role_sp)
    title_end = tx + serif_w(p["name"], title_size) + 22
    lead_end = rx - role_w - 14
    leader = ""
    if lead_end - title_end > 20:
        leader = (f'<line x1="{title_end}" y1="46" x2="{lead_end}" y2="46" stroke="{t["frame"]}" '
                  f'stroke-width="1.4" stroke-dasharray="0.1 6" stroke-linecap="round"/>')
    role_fill = t["accent"] if p["role"] == "Committer" else t["muted"]
    body = (
        text(nx, 50, NUMERALS[i] + ".", 20, t["accent"], anchor="end")
        + text(tx, 50, p["name"], title_size, t["ink"])
        + leader
        + text(rx, 50, role, role_size, role_fill, spacing=role_sp, anchor="end")
        + text(tx, 84, p["desc"], 17, t["muted"], True)
        + (f'<line x1="{tx}" y1="{H - 0.5}" x2="{rx}" y2="{H - 0.5}" stroke="{t["rule"]}"/>'
           if not last else "")
    )
    return svg(H, body, f'{NUMERALS[i]}. {p["name"]} — {p["role"]}')


def footer(t):
    H = 90
    return svg(H, ornament(W / 2, 46, 60, t), "")


def write(name, theme, content):
    with open(os.path.join(ASSETS, f"{name}-{theme}.svg"), "w") as f:
        f.write(content)


def slug(p):
    return p["repo"].split("/")[1].lower()


for th, t in THEMES.items():
    write("header", th, header(t))
    for i, p in enumerate(PROJECTS):
        write("entry-" + slug(p), th, entry(t, i, p, i == len(PROJECTS) - 1))
    write("footer", th, footer(t))


def pic(name, alt):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<img src="assets/{name}-light.svg" width="100%" alt="{escape(alt)}"></picture>')


entries = "\n".join(
    f'<a href="https://github.com/{p["repo"]}">{pic("entry-" + slug(p), p["name"] + " — " + p["role"])}</a>'
    for p in PROJECTS)

readme = f"""<div align="center">

{pic("header", "Open Source")}

<br>

{entries}

{pic("footer", "")}

</div>
"""
with open(os.path.join(OUT, "README.md"), "w") as f:
    f.write(readme)
print("ok")
