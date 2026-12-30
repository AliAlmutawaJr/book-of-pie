# The Book of Pie

A guide to the Pie programming language. Read it at the site this repo publishes.


## Editing
src/01.md, 02.md, 03.md   The chapters (Markdown, with ```pie fences).
src/puzzles.md            Puzzles and their solutions, grouped by chapter.
template.html             Page layout, styles and scripts.
build.py                  Rebuilds index.html:  python3 build.py  (needs the "markdown" package)
pdf.py                    Builds the printed book with headless Chrome (Playwright) and pypdf
                          (pip install playwright pypdf). It renders the book a few
                          times to place receipts, blank pages and page numbers.
                          It writes The-Book-of-Pie-KDP.pdf, the KDP interior
                          (6 x 9 in, 0.125 in bleed on the top, bottom and outer
                          edge, page 1 blank). It's kept out of git, so the site
                          doesn't serve it.
                          Change the font paths at the top to your own copies of
                          Lilita One, Nunito and JetBrains Mono.

Web-only and print-only text:  [[web: ...]]  [[print: ...]]
Chapter number:                [[ch:packs]]                -> chapter 12
Pointer to a section:          [[ref:enums|above]]         -> "above" online; in print
                               "above", "below", "on the next page" or "on page N"
Page in brackets (print only): [[pg:assign-to-anything]]   -> " (page 26)"

Code fences:  ```pie run   (Run button)   ```pie run+   (runs with the starter kit)
              ```pie error / error+   (stops with an error)   bakery=N   (Bakery tag)
              ```output   (the output box under the code above it)
              part        (the Run button also runs the chapter's earlier parts)
