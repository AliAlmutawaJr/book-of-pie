import asyncio, pathlib
from playwright.async_api import async_playwright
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
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        pg = await b.new_page()
        await pg.goto(f"file://{root}/_pdf.html")
        await pg.evaluate("document.fonts.ready")
        await pg.wait_for_timeout(800)
        await pg.pdf(path=str(root / "The-Book-of-Pie.pdf"), prefer_css_page_size=True, print_background=True)
        await b.close()
asyncio.run(main())
