#!/usr/bin/env python3
"""Generate the profile README and its light/dark SVG assets."""
import os
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1]
ASSETS = os.path.join(OUT, "assets")
os.makedirs(ASSETS, exist_ok=True)

SERIF = "'Iowan Old Style','Palatino Linotype',Palatino,Georgia,'Times New Roman',serif"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "dark": dict(fg="#E6EDF3", muted="#8B949E", faint="#3D444D", line="#2A3038",
                 panel="#0F141A", accent="#C9A86A", glow="#C9A86A", dot="#2F363E"),
    "light": dict(fg="#1F2328", muted="#59636E", faint="#C9D1D9", line="#E1E4E8",
                  panel="#FBFBFA", accent="#8A6A2F", glow="#C9A86A", dot="#D8DDE2"),
}
LANG = {"Java": "#B07219", "Go": "#00ADD8", "TypeScript": "#3178C6", "Markdown": "#6E7681"}

W = 960            # canonical width (header, label, wide card, footer)
HALF = W // 2      # half-width card canvas; the 16px gutter is baked into the canvas
GUT = 8


def mono_w(text, size, spacing=0.0):
    return len(text) * (size * 0.6 + spacing)


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">'
            f'<title>{escape(title)}</title>{body}</svg>\n')


def text(x, y, s, size, fill, family=SANS, weight=400, spacing=0, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" letter-spacing="{spacing}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def panel(x, y, w, h, t, r=18):
    return (f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{r}" '
            f'fill="{t["panel"]}" stroke="{t["line"]}"/>')


def pill(x, y, label, t):
    size, sp = 10.5, 1.6
    w = mono_w(label, size, sp) + 20
    return (f'<rect x="{x + .5}" y="{y + .5}" width="{w}" height="21" rx="10.5" fill="none" '
            f'stroke="{t["accent"]}" stroke-opacity=".55"/>'
            + text(x + 10.5, y + 15, label, size, t["accent"], MONO, 500, sp))


def arrow(x, y, t):
    return (f'<path d="M{x} {y + 10} L{x + 10} {y} M{x + 3} {y} H{x + 10} V{y + 7}" '
            f'fill="none" stroke="{t["muted"]}" stroke-width="1.4" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity=".7"/>')


def meta(x, y, lang, rest, t):
    out, cx = "", x
    if lang:
        out += f'<circle cx="{cx + 4.5}" cy="{y - 4}" r="4.5" fill="{LANG[lang]}"/>'
        out += text(cx + 16, y, lang, 12.5, t["muted"], MONO)
        cx += 16 + mono_w(lang, 12.5) + 18
    for item in rest:
        out += text(cx, y, item, 12.5, t["muted"], MONO)
        cx += mono_w(item, 12.5) + 18
    return out


# ---------------------------------------------------------------- header
def header(t, name):
    H = 340
    nodes = [(700, 92), (790, 70), (858, 128), (760, 168), (884, 214), (812, 262),
             (690, 236), (640, 160)]
    edges = [(0, 1), (1, 2), (0, 3), (1, 3), (2, 3), (2, 4), (3, 4), (4, 5), (3, 5),
             (5, 6), (6, 3), (6, 7), (7, 0), (7, 3)]
    graph = "".join(
        f'<line x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}" '
        f'stroke="{t["muted"]}" stroke-opacity=".28" stroke-width="1"/>' for a, b in edges)
    for i, (x, y) in enumerate(nodes):
        if i == 3:
            graph += (f'<circle cx="{x}" cy="{y}" r="13" fill="{t["accent"]}" fill-opacity=".10"/>'
                      f'<circle cx="{x}" cy="{y}" r="4.5" fill="{t["accent"]}"/>')
        else:
            graph += (f'<circle cx="{x}" cy="{y}" r="3.2" fill="{t["panel"]}" '
                      f'stroke="{t["muted"]}" stroke-opacity=".7" stroke-width="1.2"/>')
    defs = (
        '<defs>'
        f'<pattern id="d" width="22" height="22" patternUnits="userSpaceOnUse">'
        f'<circle cx="1" cy="1" r="1" fill="{t["dot"]}"/></pattern>'
        '<radialGradient id="f" cx="78%" cy="45%" r="55%">'
        '<stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
        '</radialGradient><mask id="m"><rect width="100%" height="100%" fill="url(#f)"/></mask>'
        '<radialGradient id="g" cx="80%" cy="40%" r="45%">'
        f'<stop offset="0" stop-color="{t["glow"]}" stop-opacity=".10"/>'
        f'<stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient>'
        '<clipPath id="c"><rect x="1" y="1" width="958" height="338" rx="20"/></clipPath>'
        '</defs>')
    body = defs + panel(0, 0, W, H, t, 20) + (
        '<g clip-path="url(#c)">'
        '<rect width="100%" height="100%" fill="url(#d)" mask="url(#m)"/>'
        '<rect width="100%" height="100%" fill="url(#g)"/>'
        f'{graph}</g>')
    x = 56
    body += text(x, 84, "BACKEND · DISTRIBUTED SYSTEMS · AI AGENTS", 12.5, t["accent"], MONO, 500, 2.4)
    body += text(x, 172, name, 78, t["fg"], SERIF, 400, -1.5)
    body += f'<line x1="{x}" y1="202" x2="{x + 40}" y2="202" stroke="{t["accent"]}" stroke-width="1.5"/>'
    body += text(x, 240, "Apache ShenYu Committer. I build gateways,", 19, t["muted"])
    body += text(x, 268, "distributed transactions and runtimes for AI agents.", 19, t["muted"])
    body += text(x, 306, "SOUTHWEST UNIVERSITY", 11, t["muted"], MONO, 400, 2.2, extra='opacity=".75"')
    body += text(W - 40, 306, "github.com/yangjj-iso", 11, t["muted"], MONO, 400, 1.2, "end", 'opacity=".75"')
    return svg(W, H, body, f"{name} — Backend, distributed systems, AI agents")


# ---------------------------------------------------------------- section label
def label(t, num, title):
    H = 72
    sp, size = 3.2, 13
    tx = 46
    end = tx + mono_w(title, size, sp) + 18
    body = (text(0, 44, num, size, t["accent"], MONO, 500, 1)
            + text(tx, 44, title, size, t["fg"], MONO, 500, sp)
            + f'<line x1="{end}" y1="39.5" x2="{W}" y2="39.5" stroke="{t["line"]}"/>')
    return svg(W, H, body, title.title())


# ---------------------------------------------------------------- cards
def wide_card(t, c):
    H = 184
    x = 40
    body = panel(0, 0, W, H, t)
    body += pill(x, 34, c["tag"], t) + arrow(W - 48, 36, t)
    body += text(x, 96, c["title"], 34, t["fg"], SERIF, 400, -0.6)
    body += text(x, 126, c["desc"][0], 16, t["muted"])
    body += meta(x, 158, c["lang"], c["meta"], t)
    return svg(W, H + 16, body, c["title"])


def half_card(t, c, side):
    H = 212
    ox = 0 if side == "left" else GUT * 2
    cw = HALF - GUT * 2
    x = ox + 32
    body = panel(ox, 0, cw, H, t)
    body += pill(x, 30, c["tag"], t) + arrow(ox + cw - 42, 32, t)
    body += text(x, 90, c["title"], 26, t["fg"], SERIF, 400, -0.4)
    for i, line in enumerate(c["desc"]):
        body += text(x, 122 + i * 22, line, 14.5, t["muted"])
    body += meta(x, 186, c["lang"], c["meta"], t)
    return svg(HALF, H + 16, body, c["title"])


# ---------------------------------------------------------------- footer
def footer(t, stack):
    H = 120
    sep = "  ·  "
    line = sep.join(stack)
    body = (f'<line x1="0" y1="0.5" x2="{W}" y2="0.5" stroke="{t["line"]}"/>'
            + text(W / 2, 50, "STACK", 11, t["accent"], MONO, 500, 3.2, "middle")
            + text(W / 2, 84, line, 15, t["muted"], MONO, 400, 0.4, "middle"))
    return svg(W, H, body, "Stack: " + ", ".join(stack))


# ---------------------------------------------------------------- content
FEATURED = dict(slug="shenyu", url="https://github.com/apache/shenyu", tag="COMMITTER",
                title="Apache ShenYu", lang="Java", meta=["API Gateway", "apache/shenyu"],
                desc=["Java-native API gateway for service proxy, protocol conversion and API governance."])
OSS = [
    dict(slug="seata-go", url="https://github.com/apache/incubator-seata-go", tag="CONTRIBUTOR",
         title="Apache Seata-Go", lang="Go", meta=["apache/incubator-seata-go"],
         desc=["Go implementation of Apache Seata —", "distributed transactions for microservices."]),
    dict(slug="rocketmq-dashboard", url="https://github.com/apache/rocketmq-dashboard", tag="CONTRIBUTOR",
         title="RocketMQ Dashboard", lang="Java", meta=["apache/rocketmq-dashboard"],
         desc=["Monitoring and operations console", "for Apache RocketMQ clusters."]),
    dict(slug="agent-memory", url="https://github.com/TencentCloud/TencentDB-Agent-Memory", tag="CONTRIBUTOR",
         title="TencentDB Agent Memory", lang="TypeScript", meta=["TencentCloud"],
         desc=["Team-level memory hub for AI agents —", "shared, governed, reusable across frameworks."]),
    dict(slug="argi", url="https://github.com/agentic-ai-java/argi", tag="CONTRIBUTOR",
         title="ARGI", lang="Java", meta=["agentic-ai-java/argi"],
         desc=["Agent Runtime and Graph Intelligence", "for the Java ecosystem."]),
]
WORK = [
    dict(slug="turnforge", url="https://github.com/yangjj-iso/TurnForge", tag="AGENT RUNTIME",
         title="TurnForge", lang="Java", meta=["Java 17", "MCP"],
         desc=["Durable sessions, a bounded tool harness,", "function handoff and replayable SSE."]),
    dict(slug="orchflow", url="https://github.com/yangjj-iso/OrchFlow", tag="ORCHESTRATION",
         title="OrchFlow", lang="Java", meta=["Workflow", "LLM"],
         desc=["Visual workflow orchestration for LLM", "agents, with plugins and branching."]),
    dict(slug="cloudchunk", url="https://github.com/yangjj-iso/Cloud-Storage", tag="STORAGE",
         title="CloudChunk", lang="Java", meta=["Spring Boot", "MinIO"],
         desc=["AI-native cloud storage: resumable upload,", "deduplication and semantic search."]),
    dict(slug="bullet-okr", url="https://github.com/yangjj-iso/bullet-okr-skills", tag="CODEX SKILL",
         title="bullet-okr-skills", lang="Markdown", meta=["OKR", "STAR"],
         desc=["Turns engineering work into OKR-driven,", "interview-ready resume bullets."]),
]
STACK = ["Java", "Go", "Python", "Spring", "Kafka", "RocketMQ", "Redis", "MySQL", "Docker"]


def write(name, theme, content):
    with open(os.path.join(ASSETS, f"{name}-{theme}.svg"), "w") as f:
        f.write(content)


for th, t in THEMES.items():
    write("header", th, header(t, "redyyang"))
    write("label-oss", th, label(t, "01", "OPEN SOURCE"))
    write("label-work", th, label(t, "02", "SELECTED WORK"))
    write("card-" + FEATURED["slug"], th, wide_card(t, FEATURED))
    for group in (OSS, WORK):
        for i, c in enumerate(group):
            write("card-" + c["slug"], th, half_card(t, c, "left" if i % 2 == 0 else "right"))
    write("footer", th, footer(t, STACK))


def pic(name, alt, width="100%"):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<img src="assets/{name}-light.svg" width="{width}" alt="{escape(alt)}"></picture>')


def link(c, width):
    return f'<a href="{c["url"]}">{pic("card-" + c["slug"], c["title"], width)}</a>'


def grid(cards):
    rows = []
    for i in range(0, len(cards), 2):
        rows.append("".join(link(c, "50%") for c in cards[i:i + 2]))
    return "<br>".join(rows)


readme = f"""<div align="center">

{pic("header", "redyyang — Backend, distributed systems, AI agents")}

{pic("label-oss", "Open source")}

{link(FEATURED, "100%")}
{grid(OSS)}

{pic("label-work", "Selected work")}

{grid(WORK)}

<br>

{pic("footer", "Stack: " + ", ".join(STACK))}

<sub><a href="mailto:yangjj1235@163.com">yangjj1235@163.com</a></sub>

</div>
"""
with open(os.path.join(OUT, "README.md"), "w") as f:
    f.write(readme)
print("ok")
