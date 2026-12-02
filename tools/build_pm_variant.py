#!/usr/bin/env python3
"""Build product/index.html: the PM page without the Tabletki.ua case (unlisted, noindex).

Also writes tools/cv/cv_pm_product.html, the PM CV with links to /product/; its PDF is
product/Pavlo_Chenchyk_CV_Product_Manager.pdf.

Run after tools/build_pm.py (build_pm.py calls it at the end).
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "pm" / "index.html"
OUT = ROOT / "product" / "index.html"
CV_SRC = ROOT / "tools" / "cv" / "cv_pm.html"
CV_OUT = ROOT / "tools" / "cv" / "cv_pm_product.html"


def once(h, old, new, label):
    if h.count(old) != 1:
        sys.exit(f"build_pm_variant: '{label}' found {h.count(old)} times")
    return h.replace(old, new)


def main():
    h = SRC.read_text(encoding="utf-8")
    # project card
    m = re.search(r'<article class="project">(?:(?!</article>).)*?href="#tabletki"(?:(?!</article>).)*?</article>\n?', h, flags=re.S)
    if not m:
        sys.exit("build_pm_variant: tabletki card not found")
    h = h.replace(m.group(0), "", 1)
    # case view
    s = h.index('<section class="view" id="view-tabletki"')
    e = h.find('<section class="view"', s + 10)
    if e < 0:
        sys.exit("build_pm_variant: end of tabletki view not found")
    h = h[:s] + h[e:]
    # order for this version: marketplace, Readberry, Develux, Rocken
    cards = {}
    for key in ("writers", "readberry"):
        cm = re.search(r'<article class="project">(?:(?!</article>).)*?href="#' + key + r'"(?:(?!</article>).)*?</article>\n?', h, flags=re.S)
        if not cm:
            sys.exit(f"build_pm_variant: {key} card not found")
        cards[key] = cm.group(0)
        h = h.replace(cm.group(0), "", 1)
    h = once(h, '<div class="projects">\n', '<div class="projects">\n' + cards["writers"] + cards["readberry"], "projects start")
    # next-case chain in the same order: writers -> readberry -> develux -> rocken -> writers
    for view_id, target in (("writers", "readberry"), ("readberry", "develux"), ("rocken", "writers")):
        pat = r'(<section class="view" id="view-' + view_id + r'"[^>]*>(?:(?!<section class="view").)*?class="back back--next" href="#)[a-z]+(")'
        if len(re.findall(pat, h, flags=re.S)) != 1:
            sys.exit("build_pm_variant: next link of " + view_id + " not found")
        h = re.sub(pat, r"\g<1>" + target + r"\g<2>", h, count=1, flags=re.S)
    if 'href="#tabletki"' in h:
        sys.exit("build_pm_variant: a link to #tabletki is left")
    # router and reveal
    h = once(h, "tabletki:'view-tabletki',", "", "router map")
    h = once(h, "    if(/^(tabletki-|tab-)/.test(h)) return {view:'tabletki',anchor:h};\n", "", "router rule")
    h = once(h, "v==='tabletki'||", "", "isCase")
    h = once(h, "'tabletki',", "", "CASES")
    # unlisted page: no indexing, own URL
    h = once(h, '<meta property="og:url" content="https://pavlochenchyk.github.io/pm/">',
             '<meta property="og:url" content="https://pavlochenchyk.github.io/product/"><meta name="robots" content="noindex">', "og:url")
    # own CV copy, with portfolio links to this page
    n = h.count('href="../assets/Pavlo_Chenchyk_CV_Product_Manager.pdf"')
    if n == 0:
        sys.exit("build_pm_variant: CV link not found")
    h = h.replace('href="../assets/Pavlo_Chenchyk_CV_Product_Manager.pdf"', 'href="Pavlo_Chenchyk_CV_Product_Manager.pdf"')
    cv = CV_SRC.read_text(encoding="utf-8")
    if "https://pavlochenchyk.github.io/pm/" not in cv:
        sys.exit("build_pm_variant: CV portfolio links not found")
    CV_OUT.write_text(cv.replace("https://pavlochenchyk.github.io/pm/", "https://pavlochenchyk.github.io/product/"), encoding="utf-8")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(h, encoding="utf-8")
    print(f"build_pm_variant: wrote {OUT.relative_to(ROOT)} ({len(h):,} chars)")


if __name__ == "__main__":
    main()
