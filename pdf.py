import asyncio, pathlib, re
from playwright.async_api import async_playwright
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
F = "/mnt/user-data/outputs/Pie_Slides_Fonts_2026-10-23/fonts/"
C = "/mnt/skills/examples/canvas-design/canvas-fonts/"
D = "/usr/share/fonts/truetype/google-fonts/ofl/dmsans/"
faces = f"""<style>
@font-face{{font-family:"Lilita One";src:url("file://{F}LilitaOne-Regular.ttf")}}
@font-face{{font-family:"JetBrains Mono";font-weight:400;src:url("file://{C}JetBrainsMono-Regular.ttf")}}
@font-face{{font-family:"JetBrains Mono";font-weight:600;src:url("file://{F}JetBrainsMono-SemiBold.ttf")}}
@font-face{{font-family:"JetBrains Mono";font-weight:700;src:url("file://{C}JetBrainsMono-Bold.ttf")}}
@font-face{{font-family:"Nunito";font-weight:100 700;src:url("file://{D}DMSans[opsz,wght].ttf")}}
@font-face{{font-family:"Nunito";font-style:italic;font-weight:100 700;src:url("file://{D}DMSans-Italic[opsz,wght].ttf")}}
@font-face{{font-family:"Nunito";font-weight:800 900;src:url("file://{F}Nunito-ExtraBold.ttf")}}
</style>"""
root = pathlib.Path(__file__).parent
html = (root / "index.html").read_text().replace("</head>", faces + "</head>")
(root / "_pdf.html").write_text(html)
JS_INFO = """() => [...document.querySelectorAll('.receipt')].map(r => ({
  cid: r.querySelector('.rr').dataset.cid, title: r.querySelector('h2').textContent,
  secs: [...r.querySelectorAll('.rp')].map(s => [s.dataset.sid, document.getElementById(s.dataset.sid).textContent.trim()])}))"""
JS_FILL = """(m) => { for (const [k, v] of Object.entries(m)) {
  const e = document.querySelector(`[data-sid="${k}"]`) || document.querySelector(`[data-cid="${k}"]`); if (e) e.textContent = v; } }"""

def norm(s): return " ".join(s.split())

def page_numbers(pdf, info):
    pages = [[norm(l) for l in pg.extract_text().split("\n")] for pg in PdfReader(pdf).pages]
    starts = [i for i, ls in enumerate(pages) if any(l.startswith("THANK YOU, COME AGAIN") for l in ls)]
    out = {}
    for k, ch in enumerate(info):
        r = starts[k]
        end = starts[k + 1] - 1 if k + 1 < len(starts) else next(
            i for i in range(r + 1, len(pages)) if any(l == "Back of the book" for l in pages[i])) - 1
        while not "".join(pages[end]).strip(): end -= 1
        at = r + 1
        for sid, title in ch["secs"]:
            t = norm(title)
            at = next((i for i in range(at, end + 1) if t in pages[i]), at)
            out[sid] = str(at + 1)
        out[ch["cid"]] = f"{r + 2}\u2013{end + 1}"
        out[f"toc-{ch['cid']}"] = str(r + 2)
    out["toc-solutions"] = str(next(i for i in range(starts[-1], len(pages)) if "Back of the book" in pages[i]) + 1)
    return out

JS_BLANKS = """(want) => { const els = [document.querySelector('.titlepage'), document.querySelector('.sheet.contents'), ...document.querySelectorAll('.receipt'), document.getElementById('solutions'), document.querySelector('.kitpage')];
  want.forEach((w, k) => { if (w) { const b = document.createElement('div'); b.className = 'blankp'; els[k].before(b); } }); }"""

def blanks(pdf):
    """The title page and Solutions go on right-hand (odd) pages; the contents, the receipts and the
    starter kit, the very last page, on left-hand (even) ones."""
    pages = [norm(pg.extract_text()) for pg in PdfReader(pdf).pages]
    rec = [i for i, t in enumerate(pages) if "THANK YOU, COME AGAIN" in t]
    starts = ([next(i for i, t in enumerate(pages) if i > 0 and "A guide to the Pie programming language" in t and "All rights reserved" not in t)]
              + [next(i for i, t in enumerate(pages) if "Contents" in t)] + rec
              + [next(i for i, t in enumerate(pages) if "Back of the book" in t)]
              + [max(i for i, t in enumerate(pages) if "The starter kit" in t)])
    odd = [True, False] + [False] * len(rec) + [True, False]
    want, shift = [], 0
    for i, o in zip(starts, odd):
        page = i + 1 + shift
        need = (page % 2 == 1) != o
        want.append(need); shift += need
    return want

ARROWS = {'loop1': '<svg viewBox="0 0 96 40" width="62"><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M3 26 C18 27 30 27 42 21 C54 14 52 3 43 4 C34 5 35 17 46 23 C58 29 72 27 90 24"/><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M82 18 L91 24 L83 31"/></svg>', 'loop2': '<svg viewBox="0 0 130 40" width="82"><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M3 27 C14 28 24 26 32 20 C40 13 38 4 31 5 C24 6 25 17 34 22 C44 27 54 25 62 19 C70 12 68 3 61 4 C54 5 55 16 64 22 C76 29 98 27 124 24"/><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M116 18 L125 24 L117 31"/></svg>', 'swoop': '<svg viewBox="0 0 96 40" width="62"><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M3 30 C20 32 28 6 46 8 C60 10 54 26 44 22 C36 18 50 8 66 14 C76 18 82 22 90 22"/><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M82 16 L91 22 L83 29"/></svg>', 'over1': '<svg viewBox="0 0 96 52" width="62"><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M3 22 C16 23 28 22 38 16 C48 9 46 2 39 3 C32 4 33 14 42 18 C56 24 76 16 84 26 C90 34 84 44 72 46"/><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M78 39 L71 46 L79 51"/></svg>', 'over2': '<svg viewBox="0 0 110 52" width="70"><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M3 24 C14 25 22 22 28 17 C34 11 32 4 27 5 C22 6 23 14 30 18 C40 23 50 20 56 15 C62 9 60 3 55 4 C50 5 51 13 58 17 C72 25 92 20 98 30 C102 38 96 46 84 47"/><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M90 40 L83 47 L91 52"/></svg>'}
FACING = [("Still hungry? {N} on the right", "loop1"), ("Psst, seconds are next door", "loop2"),
          ("Don't leave yet, dessert's on the right", "swoop"), ("{N}, still warm", "loop1"),
          ("Leftovers are on the right", "loop2"), ("There's more where that came from", "swoop"),
          ("Fresh from the oven, right next door", "loop1"), ("Room for {n}? Look right", "loop2")]
OVERLEAF = [("Save room, {there} {n} overleaf", "over1"), ("Turn over for seconds", "over2"),
            ("Flip the page, not the pie", "over1"), ("Psst, dessert's on the back", "over2"),
            ("The oven's still on, turn over", "over1"), ("More baking on the back", "over2")]
COUNT = ["", "one more slice", "two more slices", "three more slices", "four more slices"]

JS_PZMARK = """(on) => [...document.querySelectorAll('.puzzle'), ...document.querySelectorAll('.pref')].forEach((p, i, all) => {
  const m = p.querySelector('.pzmark') || Object.assign(document.createElement('span'), {className: 'pzmark'});
  m.textContent = on ? (p.classList.contains('pref') ? `@R${[...document.querySelectorAll('.pref')].indexOf(p)}@` : `@P${p.id}@`) : '';
  m.style.cssText = 'position:absolute;top:0;left:0;font-size:2px;color:#fff';
  p.style.position = 'relative'; if (!m.parentNode) p.appendChild(m); if (!on) m.remove(); })"""
JS_SECMARK = """(on) => { document.querySelectorAll('.secmark').forEach(m => m.remove()); if (!on) return;
  const mark = (el, text, where) => { const m = document.createElement('span'); m.className = 'secmark'; m.textContent = text;
    m.style.cssText = `position:absolute;left:0;${where}:0;font-size:2px;color:#fff;line-height:1`; el.style.position = 'relative'; el.appendChild(m); };
  document.querySelectorAll('.receipt .rp').forEach(rp => { const h = document.getElementById(rp.dataset.sid);
    let last = h; for (let n = h.nextElementSibling; n && n.tagName !== 'H3'; n = n.nextElementSibling) if (getComputedStyle(n).display !== 'none') last = n;
    mark(h, `@HS${h.id}@`, 'top'); mark(last, `@HE${h.id}@`, 'bottom'); }); }"""

def quantities(pdf):
    """How many pages each section touches, from markers at its first and last element."""
    seen = {}
    for i, pg in enumerate(PdfReader(pdf).pages, 1):
        for k, sid in re.findall(r"@H([SE])([\w-]+)@", pg.extract_text()): seen[(k, sid)] = i
    return {f"q-{sid}": str(seen[("E", sid)] - seen[("S", sid)] + 1) for k, sid in seen if k == "S" and ("E", sid) in seen}

JS_REFINFO = """() => [...document.querySelectorAll('.pref')].map(r => { const t = document.getElementById(r.dataset.ref);
  return {ref: r.dataset.ref, paren: r.dataset.form === 'paren', before: !!(t.compareDocumentPosition(r) & Node.DOCUMENT_POSITION_FOLLOWING)}; })"""
JS_REFS = """(texts) => document.querySelectorAll('.pref').forEach((r, i) => { const m = r.querySelector('.pzmark');
  r.firstChild.textContent = texts[i]; })"""

def ref_texts(where, refs, pn):
    """In print, a reference says where its target is: above, below, the next or previous page, or a page number."""
    out = []
    for i, r in enumerate(refs):
        own, tgt = where[f"R{i}"], int(pn.get(f"toc-{r['ref']}") or pn[r["ref"]])
        if r["paren"]: out.append(f" (page {tgt})")
        elif tgt == own: out.append("above" if r["before"] else "below")
        elif tgt == own + 1: out.append("on the next page")
        elif tgt == own - 1: out.append("on the previous page")
        else: out.append(f"on page {tgt}")
    return out
JS_MORE = """(notes) => { for (const [id, html] of notes) { const n = document.createElement('p');
  n.className = 'more'; n.innerHTML = html; document.getElementById(id).appendChild(n); } }"""

def more_notes(pdf):
    """A playful note under the last puzzle on a page when that chapter's puzzles carry on over the page."""
    where = {}
    for i, pg in enumerate(PdfReader(pdf).pages, 1):
        for k, pid in re.findall(r"@([PR])([\w-]+)@", pg.extract_text()): where.setdefault(pid if k == "P" else f"R{pid}", i)
    groups = {}
    for pid, page in where.items():
        if pid.startswith("R"): continue
        kind, ch, n = pid.rsplit("-", 2)
        if kind != "pz": continue
        groups.setdefault((kind, int(ch)), []).append((int(n), page, pid))
    notes, k = [], {True: 0, False: 0}
    for key in sorted(groups):
        ps = sorted(groups[key])
        for (_, pa, ida), (_, pb, _) in zip(ps, ps[1:]):
            if pb == pa: continue
            left = pa % 2 == 0
            text, arrow = (FACING if left else OVERLEAF)[k[left] % len(FACING if left else OVERLEAF)]; k[left] += 1
            count = sum(1 for _, p, _ in ps if p == pb)
            text = text.format(n=COUNT[count], N=COUNT[count].capitalize(), there="there's" if count == 1 else "there are")
            notes.append((ida, f"{text}{ARROWS[arrow]}", pa))
    return notes, where

HEAD = """<style>@page{size:6.125in 9.25in;margin:0} body{margin:0} div{height:9.25in;position:relative;break-after:page}
span{position:absolute;top:.6in;font:800 7.5pt/1 Nunito;letter-spacing:.12em;text-transform:uppercase;color:#5C4436}
.l span{left:.675in} .r span{right:.675in}</style>"""

async def running_heads(b, out, info):
    """The chapter's name at the top of each of its pages, except its first, on the outer side."""
    pages = [pg.extract_text() for pg in PdfReader(out).pages]
    rec = [i for i, t in enumerate(pages) if "THANK YOU, COME AGAIN" in t]
    sol = next(i for i in range(rec[-1], len(pages)) if "Back of the book" in pages[i])
    kit = len(pages) - 1
    title = {}
    for k, r in enumerate(rec):
        for i in range(r + 2, (rec + [sol])[k + 1]): title[i] = info[k]["title"]
    for i in range(sol + 1, kit): title[i] = "Solutions"
    title = {i: t for i, t in title.items() if pages[i].strip()}
    divs = "".join(f'<div class="{"l" if i % 2 else "r"}"><span>{title.get(i, "")}</span></div>' for i in range(len(pages)))
    hp = await b.new_page()
    (root / "_heads.html").write_text(faces + HEAD + divs)
    await hp.goto(f"file://{root}/_heads.html")
    await hp.evaluate("document.fonts.ready")
    heads = PdfReader(__import__("io").BytesIO(await hp.pdf(prefer_css_page_size=True)))
    w = PdfWriter(clone_from=out)
    for i in title: w.pages[i].merge_page(heads.pages[i])
    w.write(out)
    (root / "_heads.html").unlink()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        pg = await b.new_page()
        await pg.goto(f"file://{root}/_pdf.html")
        await pg.emulate_media(media="print")
        await pg.evaluate("document.fonts.ready")
        await pg.wait_for_timeout(800)
        info = await pg.evaluate(JS_INFO)
        await pg.evaluate(JS_FILL, {k: "00" for ch in info for k in [ch["cid"]] + [s for s, _ in ch["secs"]]})
        out = str(root / "_book.pdf")
        await pg.pdf(path=out, prefer_css_page_size=True, print_background=True)
        await pg.evaluate(JS_BLANKS, blanks(out))
        await pg.pdf(path=out, prefer_css_page_size=True, print_background=True)
        refs = await pg.evaluate(JS_REFINFO)
        await pg.evaluate(JS_PZMARK, True)
        await pg.evaluate(JS_SECMARK, True)
        last = None
        for _ in range(5):          # filling in page numbers can reflow text, so repeat until nothing moves
            await pg.pdf(path=out, prefer_css_page_size=True, print_background=True)
            pn = page_numbers(out, info)
            notes, where = more_notes(out)
            state = (pn, ref_texts(where, refs, pn), {f"solp-{k[4:]}": str(v) for k, v in where.items() if k.startswith("sol-")}, quantities(out))
            if state == last: break
            await pg.evaluate(JS_FILL, {**state[0], **state[2], **state[3]})
            await pg.evaluate(JS_REFS, state[1])
            last = state
        await pg.evaluate(JS_PZMARK, False)
        await pg.evaluate(JS_SECMARK, False)
        await pg.evaluate(JS_MORE, [(i, h) for i, h, _ in notes])
        for i, h, page in notes: print(f"page {page}: {re.sub('<.*', '', h)}")
        await pg.pdf(path=out, prefer_css_page_size=True, print_background=True)
        await running_heads(b, out, info)
        await b.close()
    trim(out)

def trim(out):
    """KDP gets the pages with bleed and a blank first page instead of the cover."""
    kdp = PdfWriter(clone_from=out)
    w, h = 441, 666               # 6.125 x 9.25in; Chrome rounds the page to whole pixels
    for pg in kdp.pages: pg.mediabox = pg.cropbox = RectangleObject((0, 0, w, h))
    blank = PdfWriter(); blank.add_blank_page(w, h)
    kdp.insert_page(blank.pages[0], 0); kdp.remove_page(1)
    kdp.write(str(root / "The-Book-of-Pie-KDP.pdf"))
    pathlib.Path(out).unlink()
asyncio.run(main())
