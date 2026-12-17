import re, html, base64, markdown, pathlib

ROOT = pathlib.Path(__file__).parent
src = "".join((ROOT / "src" / f).read_text() + "\n" for f in ["01.md", "02.md", "03.md"])

PRELUDE = re.search(r"```pie\n(\.: The starter kit.*?)\n```", src, re.S).group(1) + "\n\n"
PLAY = "https://pielang.org/playground.html#code="

KW = {"class", "union", "enum", "loop", "break", "continue", "match", "space", "use", "import"}
FIX = {"prefix", "infix", "suffix", "exfix", "mixfix"}
VALS = {"true", "false", "self"}

def esc(s): return html.escape(s, quote=False)

def scan_string(s, i):
    """s[i] == '"'. Returns end index (exclusive) of the string literal, honoring {nested}."""
    j, depth = i + 1, 0
    while j < len(s):
        c = s[j]
        if c == "\\": j += 2; continue
        if depth == 0 and c == '"': return j + 1
        if c == "{": depth += 1
        elif c == "}" and depth: depth -= 1
        elif c == '"' and depth: j = scan_string(s, j); continue
        j += 1
    return j

def hl_string(t):
    out, j, buf = [], 1, '"'
    while j < len(t) - 1:
        c = t[j]
        if c == "\\": buf += t[j:j+2]; j += 2; continue
        if c == "{":
            depth, k = 1, j + 1
            while k < len(t) - 1 and depth:
                if t[k] == '"': k = scan_string(t, k); continue
                if t[k] == "{": depth += 1
                elif t[k] == "}": depth -= 1
                k += 1
            out.append(f'<span class="s">{esc(buf)}</span><span class="ip"><span class="i">{{</span>{hl(t[j+1:k-1])}<span class="i">}}</span></span>')
            buf, j = "", k
            continue
        buf += c; j += 1
    out.append(f'<span class="s">{esc(buf + t[-1:])}</span>')
    return "".join(out)

TOK = re.compile(r"""(?P<bc>\.::[\s\S]*?::\.)|(?P<lc>\.:[^\n]*)|(?P<str>")|(?P<syn>`[^`]*`)
  |(?P<num>\b\d+(?:\.\d+)?\b)|(?P<bi>\b__builtin_\w+)|(?P<id>[A-Za-z_]\w*)|(?P<p>=>|->|:=|\.\.\.|\.\.|::)
  |(?P<op>[+\-*/%<>!&|^~?$]+|==|!=)""", re.X)

def hl(code):
    out, i = [], 0
    while i < len(code):
        m = TOK.search(code, i)
        if not m: out.append(esc(code[i:])); break
        out.append(esc(code[i:m.start()]))
        k = m.lastgroup; t = m.group()
        if k == "str":
            e = scan_string(code, m.start()); out.append(hl_string(code[m.start():e])); i = e; continue
        if k in ("bc", "lc"): out.append(f'<span class="c">{esc(t)}</span>')
        elif k == "syn":
            inner = re.sub(r"(\$+(?:\.\.\.)?(?:\{[^}]*\}|[^\s,()`]+))", r'<b>\1</b>', esc(t))
            out.append(f'<span class="y">{inner}</span>')
        elif k == "num": out.append(f'<span class="n">{t}</span>')
        elif k == "bi": out.append(f'<span class="b">{t}</span>')
        elif k == "id":
            prev = code[:m.start()].rstrip()[-1:]
            nxt = code[m.end():m.end()+1]
            cls = ("k" if t in KW else "f" if t in FIX else "v" if t in VALS else "t" if t[0].isupper()
                   else "m" if prev == "." else "fn" if nxt == "(" else None)
            out.append(f'<span class="{cls}">{t}</span>' if cls else t)
        elif k == "op": out.append(f'<span class="o">{esc(t)}</span>')
        else: out.append(f'<span class="p">{esc(t)}</span>')
        i = m.end()
    return "".join(out)

import urllib.parse
def b64(s): return urllib.parse.quote(base64.b64encode(s.encode()).decode(), safe="")

blocks = []
def fence(m):
    lang, info, body = m.group(1), (m.group(2) or "").split(), m.group(3)
    n = len(blocks)
    if lang == "output":
        blocks.append(f'<div class="output"><div class="olab">Output</div><pre>{esc(body)}</pre></div>')
    elif lang == "sh":
        blocks.append(f'<figure class="code"><div class="bar"><span class="tag">Shell</span><span class="sp"></span><button class="cp" type="button">Copy</button></div><pre><code>{esc(body)}</code></pre></figure>')
    else:
        run = next((w for w in info if w.startswith(("run", "error"))), None)
        starter = bool(run and run.endswith("+"))
        bake = next((w.split("=")[1] for w in info if w.startswith("bakery=")), None)
        tags = ""
        if bake: tags += f'<span class="tag bake">Bakery, step {bake}</span>'
        if starter: tags += '<span class="tag kit">Starter kit</span>'
        if run and run.startswith("error"): tags += '<span class="tag err">Stops with an error</span>'
        btns = '<button class="cp" type="button">Copy</button>'
        if run:
            full = (PRELUDE if starter else "") + body + "\n"
            btns += f'<a class="run" href="{PLAY}{b64(full)}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4.5v15l12.5-7.5z"/></svg>Run</a>'
        cls = "code err" if run and run.startswith("error") else "code"
        if body.count("\n") > 20: cls += " long"
        blocks.append(f'<figure class="{cls}"><div class="bar">{tags}<span class="sp"></span>{btns}</div><pre><code>{hl(body)}</code></pre></figure>')
    return f"\n\nPHBLOCK{n}END\n\n"

import random, math

def sketch(seed, label="", w=100, h=90, cls=""):
    r = random.Random(seed)
    cx, cy, rx, ry = w / 2, h / 2, w * 0.37, h * 0.37
    rot = r.uniform(-14, 14)
    fill = (f'<ellipse class="f" cx="{cx + r.uniform(-2, 2):.1f}" cy="{cy + r.uniform(-2, 2):.1f}" '
            f'rx="{rx * 0.97:.1f}" ry="{ry * 0.95:.1f}" transform="rotate({rot:.1f} {cx:.1f} {cy:.1f})"/>')
    a0 = r.uniform(0, 2 * math.pi)
    span = r.choice([r.uniform(0.95, 0.975), r.uniform(1.025, 1.06)])
    drift = r.uniform(0.05, 0.08)
    rad = [1 + r.uniform(-0.03, 0.03) for _ in range(6)]
    pts = []
    for i in range(61):
        t = i / 60
        u = t * span * 6; k = int(u) % 6; f = u - int(u); f = f * f * (3 - 2 * f)
        k_r = (rad[k] * (1 - f) + rad[(k + 1) % 6] * f) * (1.14 + drift * t)
        a = a0 + t * span * 2 * math.pi
        pts.append((cx + rx * k_r * math.cos(a), cy + ry * k_r * math.sin(a)))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    svg = (f'<svg viewBox="0 0 {w} {h}" aria-hidden="true" focusable="false">{fill}'
           f'<path class="o" d="{d}"/></svg>')
    return f'<span class="sk {cls}">{svg}<b>{esc(label)}</b></span>'

src = re.sub(r"```(pie|output|sh)([^\n]*)\n(.*?)\n```", fence, src, flags=re.S)
psrc = re.sub(r"```(pie|output|sh)([^\n]*)\n(.*?)\n```", fence, (ROOT / "src" / "puzzles.md").read_text(), flags=re.S)

puzzles = {}
for part in re.split(r"^@@ ", psrc, flags=re.M)[1:]:
    cid, rest = part.split("\n", 1)
    puzzles[cid.strip()] = re.findall(r"^\?\?\? (.*?)\n(.*?)\n!!!\n(.*?)\n\?\?\?$", rest, flags=re.S | re.M)

used = set()
def slug(t):
    s = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    b, k = s, 2
    while s in used: s = f"{b}-{k}"; k += 1
    used.add(s); return s

def inline(t): return markdown.markdown(t).removeprefix("<p>").removesuffix("</p>")

def md(t):
    h = markdown.markdown(t, extensions=["tables"])
    h = re.sub(r"<p>PHBLOCK(\d+)END</p>", lambda mm: blocks[int(mm.group(1))], h)
    h = re.sub(r"<table>(.*?)</table>", lambda mm: f'<div class="tw{" long" if mm.group(1).count("<tr>") > 6 else ""}"><table>{mm.group(1)}</table></div>', h, flags=re.S)
    h = re.sub(r"<code>(.*?)</code>", lambda mm: "<code>" + mm.group(1).replace("\\|", "|") + "</code>", h)
    h = re.sub(r"<td><code>(.*?)</code>", lambda mm: "<td><code>" + mm.group(1).replace(" ", "&nbsp;").replace(",&nbsp;", ", ") + "</code>", h)
    return re.sub(r'<a href="(https?:[^"]+)">', r'<a href="\1" target="_blank" rel="noopener">', h)

chapters = []
for part in re.split(r"^# ", src, flags=re.M)[1:]:
    head, body = part.split("\n", 1)
    m = re.match(r"(.*?)\s*\{#([\w-]+)\}$", head)
    title, cid = m.group(1), m.group(2); used.add(cid)
    secs = []
    def h2(mm):
        t = mm.group(1); x = re.match(r"(.*?)\s*\{#([\w-]+)\}$", t)
        if x: t, sid = x.group(1), x.group(2); used.add(sid)
        else: sid = slug(t)
        secs.append((t, sid))
        return f'\n\n<h3 id="{sid}">{inline(t)}</h3>\n\n'
    body = re.sub(r"^## (.*)$", h2, body, flags=re.M)
    chapters.append([title, cid, secs, md(body)])

chapters.append(["Solutions", "solutions", [], ""])

BLURB = {
 "first-bite": "Hello world, comments, and a language with no operators.",
 "values": "Numbers, strings, lists, maps, tuples and blocks.",
 "names": "Declaring, typing, scoping and assigning to anything.",
 "functions": "Parameters, named arguments, defaults, packs, walls and currying.",
 "operators": "Five kinds of operator, precedence, and code as arguments.",
 "control-flow": "Conditionals, one loop for everything, comprehensions, defer.",
 "classes": "Objects, methods, self, cascades and structural types.",
 "types": "Types as values, unions, concepts and function types.",
 "unpacking": "Patterns that pull values apart, by position or by name.",
 "matching": "Match by value, type, shape and guard.",
 "enums": "Variants with data, methods, named data and generics.",
 "packs": "Groups of values, mapping over them, and folds.",
 "syntax": "Code as a value, holes, splicing and macros.",
 "namespaces": "Grouping names with space, use and import.",
 "whole-bakery": "Everything, together, in one program.",
 "corners": "The delightful consequences of being consistent.",
 "reference": "Keywords, the command line and every built-in.",
 "solutions": "Answers to every puzzle, with explanations.",
}

sol_html = ""
for i, ch in enumerate(chapters, 1):
    t, cid = ch[0], ch[1]
    ps = puzzles.get(cid)
    if not ps: continue
    cards = ""
    sol_html += f'<h3 id="sol-{cid}">Chapter {i}: {esc(t)}</h3>'
    for j, (pt, q, a) in enumerate(ps, 1):
        n = f"{i}.{j}"
        cards += (f'<div class="puzzle" id="pz-{i}-{j}"><div class="pzh">{sketch(f"pz{n}", n, 76, 66)}'
                  f'<h4>{inline(pt)}</h4></div>{md(q)}'
                  f'<p class="solink"><a href="#sol-{i}-{j}">See the solution</a></p></div>')
        sol_html += (f'<div class="puzzle sol" id="sol-{i}-{j}"><div class="pzh">{sketch(f"sl{n}", n, 76, 66)}'
                     f'<h4>{inline(pt)}</h4></div>{md(a)}'
                     f'<p class="solink"><a href="#pz-{i}-{j}">Back to the puzzle</a></p></div>')
    ch[2].append(("Puzzles", f"puzzles-{cid}"))
    ch[3] += (f'<h3 id="puzzles-{cid}" class="pzt">Puzzles</h3>'
              f'<p>Try these before peeking. The solutions are at the back of the book.</p>{cards}')
chapters[-1][3] = ('<p>Here are the answers, with a short explanation of why. Each one has a Run '
                   'button, so you can poke at it some more.</p>' + sol_html)

nav = "".join(f'<a href="#{cid}" data-p="{cid}">{esc(t)}</a>' for t, cid, _, _ in chapters)
toc = "".join(
    f'<li><a href="#{cid}">{sketch(f"toc{i}", str(i) if cid != "solutions" else "?", 62, 56, "no")}'
    f'<span class="tt"><strong>{esc(t)}</strong><small>{BLURB.get(cid, "")}</small></span></a></li>'
    for i, (t, cid, _, _) in enumerate(chapters, 1))

body = ""
for i, (t, cid, secs, h) in enumerate(chapters, 1):
    minis = "".join(f'<a href="#{sid}">{inline(st)}</a>' for st, sid in secs)
    label = "Back of the book" if cid == "solutions" else f"Chapter {i}"
    big = sketch(f"big{i}", "?" if cid == "solutions" else str(i), 150, 132, "big")
    prev = chapters[i - 2] if i > 1 else None
    nxt = chapters[i] if i < len(chapters) else None
    pn = '<nav class="pn" aria-label="Chapters">'
    pn += (f'<a class="prev" href="#{prev[1]}"><small>Previous</small><span>{esc(prev[0])}</span></a>' if prev
           else '<a class="prev" href="#home"><small>Back to</small><span>The cover</span></a>')
    pn += (f'<a class="next" href="#{nxt[1]}"><small>Next</small><span>{esc(nxt[0])}</span></a>' if nxt
           else '<a class="next" href="#home"><small>Back to</small><span>The cover</span></a>')
    pn += '</nav>'
    mini = f'<nav class="mini" aria-label="In this chapter"><span>In this chapter</span>{minis}</nav>' if minis else ""
    body += f'''<section class="page sheet ch" id="{cid}">
<header class="opener">{big}<p class="cno">{label}</p><h2>{esc(t)}</h2>
{mini}</header>
{h}
{pn}</section>
'''

def pattern():
    r = random.Random(7)
    glyphs = ["+", "=>", "::", "...", "{ }", "( )", ":=", "->", "`x`", "$a", "| x |", ";", "..", "{:}"]
    W, H = 794, 1123
    out = []
    for gy in range(0, H + 60, 62):
        for gx in range(0, W + 60, 96):
            x = gx + (31 if (gy // 62) % 2 else 0) + r.uniform(-14, 14)
            y = gy + r.uniform(-10, 10)
            out.append(f'<text x="{x:.0f}" y="{y:.0f}" transform="rotate({r.uniform(-18, 18):.0f} {x:.0f} {y:.0f})">{esc(r.choice(glyphs))}</text>')
    rings = ""
    for k, (cx, cy, rr) in enumerate([(700, 120, 70), (60, 640, 54), (690, 1050, 90)]):
        sk = sketch(f"bk{k}", "", 100, 90)
        inner = re.search(r'<path class="o" d="([^"]+)"', sk).group(1)
        sc = rr / 37
        rings += (f'<g transform="translate({cx - 50 * sc:.0f} {cy - 45 * sc:.0f}) scale({sc:.2f})">'
                  f'<ellipse class="dot" cx="50" cy="45" rx="34" ry="31"/><path class="ring" d="{inner}" style="stroke-width:{2.2 / sc:.2f}"/></g>')
    return f'<svg class="pat" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">{"".join(out)}{rings}</svg>'

PIE = re.search(r"<svg[^>]*>(.*)</svg>", (ROOT / "pie.svg").read_text(), re.S).group(1)
def wall():
    r = random.Random(9); out = ""
    for gy in range(-40, 1180, 130):
        for gx in range(-40, 860, 150):
            x = gx + (75 if (gy // 130) % 2 else 0)
            out += (f'<g transform="translate({x} {gy}) rotate({r.uniform(-12, 12):.0f} 45 42) scale(0.18)" opacity=".16">{PIE}</g>')
    return f'<svg class="wall" viewBox="0 0 794 1123" preserveAspectRatio="xMidYMid slice">{out}</svg>'
bigpie = f'<svg class="pie" viewBox="0 0 500 473" style="left:247px;top:548px;width:300px">{PIE}</svg>'

deco = "".join(sketch(f"cover{k}", "", 100, 90, f"d{k}") for k in range(1, 4))
tpl = (ROOT / "template.html").read_text()
out = (tpl.replace("{{NAV}}", nav).replace("{{TOC}}", toc).replace("{{BODY}}", body)
          .replace("{{DECO}}", deco).replace("{{WALL}}", wall()).replace("{{BIGPIE}}", bigpie).replace("{{COUNT}}", str(len(chapters))))
(ROOT / "index.html").write_text(out)
print("chapters", len(chapters), "blocks", len(blocks), "puzzles", sum(len(v) for v in puzzles.values()), "bytes", len(out))
