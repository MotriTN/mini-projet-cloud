"""Construit docs/rapport.pdf à partir de docs/rapport.md.

pandoc (modèle HTML + CSS d'impression) → Chrome headless → PDF.
Deux passes : la première sert à relever la page de chaque titre,
la seconde écrit ces numéros dans le sommaire.

Usage :  python docs/build/build_pdf.py
Prérequis : pandoc, Google Chrome / Chromium (ou Edge), pymupdf (pip install pymupdf).
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

import pymupdf

BUILD = Path(__file__).resolve().parent
DOCS = BUILD.parent
SRC = DOCS / "rapport.md"
OUT = DOCS / "rapport.pdf"


def find_chrome():
    env = os.environ.get("CHROME")
    if env:
        return env
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"):
        if Path(p).exists():
            return p
    sys.exit("Chrome/Edge introuvable : définir la variable CHROME.")


def pandoc_html():
    cmd = ["pandoc", str(SRC), "-s", "--from", "markdown",
           "--template", str(BUILD / "template.html"),
           "--toc", "--toc-depth=2",
           "-V", f"css={(BUILD / 'rapport.css').as_uri()}",
           "-V", f"base={DOCS.as_uri()}/",
           "--highlight-style=pygments"]
    return subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8").stdout


TOC_LINK = re.compile(r'(<nav id="TOC".*?</nav>)', re.S)


def with_page_numbers(html, pages):
    """Ajoute <span class="pg">N</span> à chaque entrée du sommaire."""
    def fix_nav(m):
        def link(a):
            anchor, text = a.group(1), a.group(2)
            return (f'<a href="#{anchor}" id="toc-{anchor}"><span class="t">{text}</span>'
                    f'<span class="pg">{pages.get(anchor, "00")}</span></a>')
        return re.sub(r'<a href="#([^"]+)"[^>]*>(.*?)</a>', link, m.group(1), flags=re.S)
    return TOC_LINK.sub(fix_nav, html, count=1)


def print_pdf(chrome, html, dest):
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "rapport.html"
        page.write_text(html, encoding="utf-8")
        subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu",
                        "--no-pdf-header-footer", "--virtual-time-budget=5000",
                        f"--print-to-pdf={dest}", page.as_uri()],
                       check=True, capture_output=True)


def heading_pages(pdf_path):
    """Relit les liens internes du sommaire : ancre → numéro de page (1 = couverture)."""
    doc = pymupdf.open(pdf_path)
    pages = {}
    for page in doc:
        if not page.get_links():
            if pages:  # fin du sommaire
                break
            continue
        for lk in page.get_links():
            name = unquote(lk.get("nameddest") or "")
            if name and lk.get("page", -1) >= 0:
                pages.setdefault(name, lk["page"] + 1)
    doc.close()
    return pages


def main():
    chrome = find_chrome()
    html = pandoc_html()
    anchors = re.findall(r'<a href="#([^"]+)"', TOC_LINK.search(html).group(1))
    first = with_page_numbers(html, {})
    with tempfile.TemporaryDirectory() as tmp:
        p1 = Path(tmp) / "pass1.pdf"
        print_pdf(chrome, first, p1)
        pages = heading_pages(p1)
    missing = [a for a in anchors if a not in pages]
    if missing:
        sys.exit(f"Sommaire : page introuvable pour {missing}")
    print_pdf(chrome, with_page_numbers(html, pages), OUT)
    if heading_pages(OUT) != pages:
        sys.exit("Les numéros de page ont changé entre les deux passes.")
    print(f"{OUT.name} : {pymupdf.open(OUT).page_count} pages, {len(pages)} entrées au sommaire.")


if __name__ == "__main__":
    main()
