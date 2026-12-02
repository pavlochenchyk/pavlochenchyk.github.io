#!/usr/bin/env python3
"""Build pm2/index.html: the PM page without the Tabletki.ua case (unlisted, noindex).

Run after tools/build_pm.py (build_pm.py calls it at the end).
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "pm" / "index.html"
OUT = ROOT / "pm2" / "index.html"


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
    # next-case chain: rocken -> readberry
    h = re.sub(r'(<section class="view" id="view-rocken"[^>]*>(?:(?!<section class="view").)*?class="back back--next" href="#)tabletki(")',
               r"\g<1>readberry\g<2>", h, count=1, flags=re.S)
    if 'href="#tabletki"' in h:
        sys.exit("build_pm_variant: a link to #tabletki is left")
    # router and reveal
    h = once(h, "tabletki:'view-tabletki',", "", "router map")
    h = once(h, "    if(/^(tabletki-|tab-)/.test(h)) return {view:'tabletki',anchor:h};\n", "", "router rule")
    h = once(h, "v==='tabletki'||", "", "isCase")
    h = once(h, "'tabletki',", "", "CASES")
    # unlisted page: no indexing, own URL
    h = once(h, '<meta property="og:url" content="https://pavlochenchyk.github.io/pm/">',
             '<meta property="og:url" content="https://pavlochenchyk.github.io/pm2/"><meta name="robots" content="noindex">', "og:url")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(h, encoding="utf-8")
    print(f"build_pm_variant: wrote {OUT.relative_to(ROOT)} ({len(h):,} chars)")


if __name__ == "__main__":
    main()
