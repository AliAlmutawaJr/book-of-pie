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

def lines(h):
    """Each line in its own span, so a wrapped line can hang in print. Spans open across a line break are closed and reopened."""
    out, open_ = [], []
    for l in h.split("\n"):
        body = "".join(open_) + l
        for t in re.findall(r"<span[^>]*>|</span>", l): open_.pop() if t == "</span>" else open_.append(t)
        out.append(f'<span class="ln">{body}{"</span>" * len(open_)}\n</span>')
    return "".join(out)[:-8] + "</span>"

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
PARTS = []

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
            if "part" in info: PARTS.append(body)
            full = (PRELUDE if starter else "") + ("\n\n".join(PARTS) if "part" in info else body) + "\n"
            btns += f'<a class="run" href="{PLAY}{b64(full)}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4.5v15l12.5-7.5z"/></svg>Run</a>'
        cls = "code err" if run and run.startswith("error") else "code"
        if body.count("\n") > 30: cls += " long"
        blocks.append(f'<figure class="{cls}"><div class="bar">{tags}<span class="sp"></span>{btns}</div><pre><code>{lines(hl(body))}</code></pre></figure>')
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

CHNUM = {cid: n for n, cid in enumerate(re.findall(r"^# .*? \{#([\w-]+)\}", src, flags=re.M), 1)}

def md(t):
    t = re.sub(r"\[\[ch:([\w-]+)\]\]", lambda mm: f"chapter {CHNUM[mm.group(1)]}", t)
    t = re.sub(r"\[\[ref:([\w-]+)\|(.*?)\]\]", lambda mm: f'<span class="web-only">{mm.group(2)}</span><span class="print-only pref" data-ref="{mm.group(1)}">on page 000</span>', t)
    t = re.sub(r"\[\[pg:([\w-]+)\]\]", lambda mm: f'<span class="print-only pref" data-ref="{mm.group(1)}" data-form="paren"> (page 000)</span>', t)
    t = re.sub(r"\[\[(web|print): (.*?)\]\]", lambda mm: f'<span class="{mm.group(1)}-only">{mm.group(2)}</span>', t, flags=re.S)
    h = markdown.markdown(t, extensions=["tables"])
    h = re.sub(r"<code>([^<]{1,16})</code>", lambda mm: "<code>" + mm.group(1).replace(" ", "&nbsp;") + "</code>", h)
    h = re.sub(r"<p>PHBLOCK(\d+)END</p>", lambda mm: blocks[int(mm.group(1))], h)
    h = re.sub(r'(<figure class="code[^"]*">(?:(?!</figure>).)*</figure>)\s*(<div class="output">(?:(?!</pre>).)*</pre></div>)', r'<div class="ex">\1\2</div>', h, flags=re.S)
    h = re.sub(r"<table>(.*?)</table>", lambda mm: f'<div class="tw{" long" if mm.group(1).count("<tr>") > 20 else ""}"><table>{mm.group(1)}</table></div>', h, flags=re.S)
    h = re.sub(r"<code>(.*?)</code>", lambda mm: "<code>" + mm.group(1).replace("\\|", "|") + "</code>", h)
    h = re.sub(r"<td><code>(.*?)</code>", lambda mm: "<td><code>" + mm.group(1).replace(" ", "&nbsp;").replace(",&nbsp;", ", ") + "</code>", h)
    return re.sub(r'<a href="(https?:[^"]+)">', r'<a href="\1" target="_blank" rel="noopener">', h)

chapters = []
words = {}
for part in re.split(r"^# ", src, flags=re.M)[1:]:
    head, body = part.split("\n", 1)
    m = re.match(r"(.*?)\s*\{#([\w-]+)\}$", head)
    title, cid = m.group(1), m.group(2); used.add(cid)
    code = sum(blocks[int(n)].count("\n") + 1 for n in re.findall(r"PHBLOCK(\d+)END", body))
    words[cid] = len(re.sub(r"PHBLOCK\d+END", "", body).split()) / 150 + code / 8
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
 "solutions": "",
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
                  f'<h4>{inline(pt)}</h4><span class="solref">Solution: page <span data-sid="solp-{i}-{j}">000</span></span></div>{md(q)}'
                  f'<p class="solink"><a href="#sol-{i}-{j}">See the solution</a></p></div>')
        sol_html += (f'<div class="puzzle sol" id="sol-{i}-{j}"><div class="pzh">{sketch(f"sl{n}", n, 76, 66)}'
                     f'<h4>{inline(pt)}</h4></div>{md(a)}'
                     f'<p class="solink"><a href="#pz-{i}-{j}">Back to the puzzle</a></p></div>')
    ch[2].append(("Puzzles", f"puzzles-{cid}"))
    intro = md("[[web: Open the [playground](https://pielang.org/playground.html) in another tab. For each puzzle, "
               "write your answer there, or press the puzzle's Run button to load its code, then press **Run** to check it.]]"
               "[[print: Open the playground at pielang.org/playground.html. For each puzzle, type your answer "
               "or the puzzle's code in, then press **Run** to check it.]]") if cid == chapters[0][1] else ""
    ch[3] += (f'<h3 id="puzzles-{cid}" class="pzt">Puzzles</h3>'
              f'{intro}{cards}')
chapters[-1][3] = sol_html

nav = "".join(f'<a href="#{cid}" data-p="{cid}">{esc(t)}</a>' for t, cid, _, _ in chapters)
toc = "".join(
    f'<li><a href="#{cid}">{sketch(f"toc{i}", str(i) if cid != "solutions" else "?", 62, 56, "no")}'
    f'<span class="tt"><strong>{esc(t)}</strong>{f"<small>{BLURB[cid]}</small>" if BLURB.get(cid) else ""}</span><span class="pg" data-sid="toc-{cid}">000</span></a></li>'
    for i, (t, cid, _, _) in enumerate(chapters, 1))

P = ("212222 222122 222221 121223 121322 131222 122213 122312 132212 221213 221312 231212 112232 122132 122231 113222 "
     "123122 123221 223211 221132 221231 213212 223112 312131 311222 321122 321221 312212 322112 322211 212123 212321 "
     "232121 111323 131123 131321 112313 132113 132311 211313 231113 231311 112133 112331 132131 113123 113321 133121 "
     "313121 211331 231131 213113 213311 213131 311123 311321 331121 312113 312311 332111 314111 221411 431111 111224 "
     "111422 121124 121421 141122 141221 112214 112412 122114 122411 142112 142211 241211 221114 413111 241112 134111 "
     "111242 121142 121241 114212 124112 124211 411212 421112 421211 212141 214121 412121 111143 111341 131141 114113 "
     "114311 411113 411311 113141 114131 311141 411131 211412 211214 211232 2331112").split()
def code128(text):
    vals = [104] + [ord(c) - 32 for c in text]
    vals.append(sum(v * max(i, 1) for i, v in enumerate(vals)) % 103)
    return "".join(P[v] for v in vals) + P[106]

EGG = {
 "first-bite": "314159265358979", "values": "TYPES ARE VALUES", "names": "NOTHING IS SACRED",
 "functions": "NO RETURN POLICY", "operators": "SOME ASSEMBLY REQUIRED", "control-flow": "BABY ONE MORE TIME!",
 "classes": "SELF-CHECKOUT", "types": "VALUES ARE TYPES", "unpacking": "AVENGERS, DISASSEMBLE!",
 "matching": "THANK YOU, NEXT!", "enums": "Some(Pie)", "packs": "TWO-FOLD", "syntax": "$WHAT $IF",
 "namespaces": "use the::force;", "whole-bakery": "EVERYTHING, ALL AT ONCE", "corners": "2 + 2 = 5",
 "reference": "__builtin_everything",
}

def receipt(i, t, cid, secs):
    x = 0; bars = ""
    for k, w in enumerate(map(int, code128(EGG[cid]))):
        if k % 2 == 0: bars += f'<rect x="{x}" y="0" width="{w}" height="46"/>'
        x += w
    items = "".join(f'<div class="rc-it"><span data-sid="q-{sid}">1</span><span class="rc-n">{inline(st)}</span><span class="rc-d"></span><span class="rp" data-sid="{sid}"></span></div>' for st, sid in secs)
    bake = max(5, round(words[cid] / 5) * 5)
    n = len(chapters) - 1
    return f'''<section class="receipt" aria-hidden="true"><div class="rw"><div class="rc">
<svg class="rpie" viewBox="0 0 500 473">{PIE}</svg><div class="rc-shop">THE BAKERY</div><div class="rc-sm">thebookofpie.com · est. 2026</div>
<div class="rc-rule"></div><div class="rc-c">ORDER #{i:02d}</div><h2>{esc(t)}</h2><div class="rc-rule"></div>
<div class="rc-row rc-sm"><span>QTY ITEM</span><span>PAGE</span></div>{items}<div class="rc-rule"></div>
<div class="rc-row"><span>{len(secs)} ITEM{"S" if len(secs) != 1 else ""}</span><span>PAGES <span class="rr" data-cid="{cid}"></span></span></div>
<div class="rc-row rc-tot"><span>TOTAL BAKE TIME</span><span>~{bake} MIN</span></div><div class="rc-rule"></div>
<div class="rc-c">THANK YOU, COME AGAIN!</div><svg class="rc-bar" viewBox="0 0 {x} 46" preserveAspectRatio="none" shape-rendering="crispEdges">{bars}</svg>
<div class="rc-c rc-sm">{i:02d}/{n}-{re.sub(r"[^A-Z]+", "-", t.upper()).strip("-")}</div></div></div></section>
'''

PIE = re.search(r"<svg[^>]*>(.*)</svg>", (ROOT / "pie.svg").read_text(), re.S).group(1)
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
    if cid != "solutions": body += receipt(i, t, cid, secs)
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
body += ('<section class="kitpage" aria-hidden="true"><h2>The starter kit</h2>'
         '<p>Examples tagged <strong>starter kit</strong> need this code above them to run in the playground. '
         'It\'s ready to copy at thebookofpie.com.</p>'
         f'<figure class="code"><div class="bar"><span class="tag kit">Starter kit</span></div>'
         f'<pre><code>{lines(hl(PRELUDE.strip()))}</code></pre></figure>'
         '</section>\n')
COPY = ('<section class="copypage" aria-hidden="true"><div class="cr">'
        '<p class="t">The Book of Pie</p><p>A guide to the Pie programming language</p>'
        '<p><b>© 2027 Ali Almutawa Jr.</b><br>All rights reserved.</p>'
        '<p>Read it online at thebookofpie.com<br>The Pie programming language: pielang.org</p>'
        '<p>First edition, 2027</p></div></section>\n')
TITLE = (f'<section class="titlepage" aria-hidden="true"><svg viewBox="0 0 500 473">{PIE}</svg>'
         '<h2>The Book of Pie</h2><p>A guide to the Pie programming language</p>'
         '<p class="where">pielang.org<span>·</span>thebookofpie.com</p></section>\n')
out = (tpl.replace("{{NAV}}", nav).replace("{{TOC}}", toc).replace("{{BODY}}", body)
          .replace("{{DECO}}", deco).replace("{{WALL}}", wall()).replace("{{BIGPIE}}", bigpie).replace("{{COUNT}}", str(len(chapters))))
out = out.replace('<section class="sheet contents"', COPY + TITLE + '<section class="sheet contents"', 1)
(ROOT / "index.html").write_text(out)
print("chapters", len(chapters), "blocks", len(blocks), "puzzles", sum(len(v) for v in puzzles.values()), "bytes", len(out))
