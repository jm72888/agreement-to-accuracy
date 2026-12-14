"""Build paper/paper.html from paper/paper.md, for reading in a browser.

paper.md stays the one source: edit it, then re-run this script. Figures are linked from
results/figures (relative paths), so keep paper.html inside paper/. "[to verify]" markers and other
bracketed notes are shown in red so they're easy to spot.
Run (from the study folder):  python scripts/build_paper_html.py
"""
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "paper" / "paper.md"
OUT = ROOT / "paper" / "paper.html"

CSS = """
:root { --ink:#1b1b1b; --gray:#6b6b6b; --rule:#d9d9d9; --flag:#ae2e2a; }
* { box-sizing: border-box; }
body { margin: 0; background: #fff; color: var(--ink);
       font-family: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif;
       font-size: 18px; line-height: 1.6; }
main { max-width: 760px; margin: 0 auto; padding: 56px 24px 96px; }
h1 { font-size: 1.9rem; line-height: 1.25; margin: 0 0 20px; }
h2 { font-size: 1.35rem; margin: 48px 0 12px; padding-top: 12px; border-top: 1px solid var(--rule); }
h3 { font-size: 1.1rem; margin: 32px 0 8px; }
p, li { hyphens: auto; }
hr { border: 0; border-top: 1px solid var(--rule); margin: 32px 0; }
a { color: inherit; }
table { border-collapse: collapse; width: 100%; margin: 16px 0 8px;
        font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; font-size: 14px; line-height: 1.4; }
th, td { text-align: left; padding: 6px 10px 6px 0; vertical-align: top; }
thead th { border-top: 2px solid var(--ink); border-bottom: 1px solid var(--ink); font-weight: 600; }
tbody tr:last-child td { border-bottom: 2px solid var(--ink); }
img { max-width: 100%; height: auto; display: block; margin: 24px auto 8px; }
blockquote { margin: 16px 0; padding-left: 16px; border-left: 2px solid var(--rule); color: #333; }
code { font-size: 0.85em; }
.flag { color: var(--flag); font-weight: 600; }
.toc { font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; font-size: 14px; color: var(--gray); }
.toc a { text-decoration: none; margin-right: 14px; white-space: nowrap; }
.toc a:hover { text-decoration: underline; }
@page { size: Letter; margin: 0.9in 1in; }
@media print { body { font-size: 10.5pt; } main { padding: 0; max-width: none; } .toc { display: none; }
  h2, h3, p:has(+ table), p:has(+ p > img) { break-after: avoid; } img, table, blockquote { break-inside: avoid; } a { color: inherit; text-decoration: none; }
  table { font-size: 9pt; } img { max-height: 4.2in; width: auto; } }
"""


def main():
    md = SRC.read_text()
    html = markdown.markdown(md, extensions=["tables", "toc", "sane_lists"])
    # Bracketed notes for the author ([to verify], [Decision pending ...], [To add ...]) in red.
    html = re.sub(r"\[(to verify|title to verify|Decision pending[^\]]*|To add[^\]]*)\]",
                  lambda m: f'<span class="flag">[{m.group(1)}]</span>', html)
    # Short contents line built from the section headings.
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', html)
    toc = '<p class="toc">' + "".join(f'<a href="#{i}">{re.sub("<.*?>", "", t)}</a>' for i, t in heads) + "</p>"
    html = html.replace("<hr />", toc + "\n<hr />", 1)
    title = re.search(r"<h1[^>]*>(.*?)</h1>", html).group(1)
    page = (f'<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{title}</title>\n'
            f"<style>{CSS}</style>\n</head>\n<body>\n<main>\n{html}\n</main>\n</body>\n</html>\n")
    OUT.write_text(page)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
