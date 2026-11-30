#!/usr/bin/env python3
"""Build the Product Manager version of the site: pm/index.html.

The design version (index.html) is the single source. This script copies it,
swaps the PM-specific parts and rewrites asset paths for the /pm/ folder.
Every swap must match exactly once, otherwise the build fails, so a change
in index.html that breaks a swap is caught instead of silently skipped.

Run from the repo root after any change to index.html:
    python3 tools/build_pm.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "index.html"
OUT = ROOT / "pm" / "index.html"
CV_PM = "assets/Pavlo_Chenchyk_CV_Product_Manager.pdf"
CV_DESIGN = "assets/Pavlo_Chenchyk_CV_Head_of_Design.pdf"
PARTS = ROOT / "tools" / "pm_parts"  # PM-only blocks (Readberry case); the design version never sees them


def swap(html, pattern, repl, name, count=1, regex=False):
    if regex:
        found = len(re.findall(pattern, html, flags=re.S))
    else:
        found = html.count(pattern)
    if found != count:
        sys.exit(f"build_pm: '{name}' matched {found} times, expected {count}")
    if regex:
        return re.sub(pattern, lambda m: repl, html, flags=re.S)
    return html.replace(pattern, repl)


def drop_card(html, href, name):
    pattern = r'<article class="project">(?:(?!</article>).)*?href="' + re.escape(href) + r'"(?:(?!</article>).)*?</article>\n?'
    return swap(html, pattern, "", f"card {name}", regex=True)


def company(html, marker, new_block, name):
    pattern = r'<div class="company"><p class="company__name"><strong>' + re.escape(marker) + r'.*?</div></div>(?=\n)'
    return swap(html, pattern, new_block, f"company {name}", regex=True)


ROLE = "Product Manager &middot; Acquisition, Activation, Retention, Monetization"

SUMMARY = (
    "Product manager with 10+ years in web and mobile, 4+ of them in product ownership roles, with a UX and research background. I work across the whole growth loop, from acquisition and activation to retention and monetization, in subscription, marketplace and e-commerce products. Most recently I led a subscription iOS app at NODERA Group, a venture builder, from idea to MVP in 2 months: CAC −74%, predicted LTV +44% from pricing, activation 36% → 55%, week-3 retention ×2. Before that, as Head of Product &amp; Design at Develux, a multi-product EdTech company (C-level), I grew marketplace first-order conversion by 12.5% and repeat-order conversion by 6.9% through A/B tests. Earlier I founded an e-commerce business. I work AI-first, from prototypes in code to data analysis."
)

SKILLS = {
    "designer": ("Product", "Product skills", [
        "Product strategy and roadmap", "Discovery and customer research",
        "Hypothesis prioritization", "A/B testing", "Product analytics"]),
    "founder": ("Growth &amp; business", "Growth and business skills", [
        "Conversion funnels (web-to-app, marketplace)", "Activation and retention", "Onboarding and paywall optimization", "Pricing experiments",
        "Subscription monetization", "User acquisition across paid and organic channels", "Creative testing",
        "P&amp;L and financial forecasting", "Unit economics"]),
    "manager": ("Leadership", "Leadership skills", [
        "Cross-functional teams", "OKRs and goal setting",
        "Hiring and team growth", "Work with C-level stakeholders"]),
    "ai": ("AI &amp; tools", "AI and tools", [
        "Claude Code", "AI-assisted data analysis", "Mixpanel", "Google Analytics 4", "GrowthBook", "Adapty", "AppsFlyer",
        "FunnelFox", "Meta Ads Manager", "Google Ads", "Figma"]),
}


def skills_markup():
    tabs = '<button type="button" class="skills__tab" data-f="all" aria-pressed="true">All</button>'
    rows = ""
    for key, (label, aria, items) in SKILLS.items():
        tabs += f'<button type="button" class="skills__tab" data-f="{key}" aria-pressed="false">{label}</button>'
        lis = "".join(f'<li data-g="{key}">{i}</li>' for i in items)
        rows += f'<ul class="skills__list" data-g="{key}" aria-label="{aria}">{lis}</ul>'
    return tabs, rows


def job(title, dates, bullets, note=None):
    n = f'<p class="job__note">{note}</p>' if note else ""
    ul = "<ul>" + "".join(f"<li>{b}</li>" for b in bullets) + "</ul>" if bullets else ""
    return (f'<div class="job"><p class="job__head"><span class="job__title">{title}</span>'
            f'<span class="job__dates">{dates}</span></p>{n}{ul}</div>')


def company_block(name, kind, jobs, tail=""):
    return (f'<div class="company"><p class="company__name"><strong>{name}</strong> <span>{kind}</span></p>'
            + "".join(jobs) + tail + "</div>")


READBERRY = company_block("&#8220;NODERA-Group&#8221;", "Venture builder", [job(
    'Venture Lead &amp; Product Manager',
    "Mar 2026 &ndash; Nov 2026", [
        'Took a subscription iOS app from discovery to an MVP launch in 2 months to test unit economics on real traffic; owned strategy, roadmap and P&amp;L.',
        'Cut customer acquisition cost by 74% by finding a high-intent audience and scaling creative testing in Meta and Apple Search Ads.',
        'Built a web-to-app funnel (web quiz &#8594; paywall &#8594; app) and grew 30-day ARPPU by 37% with intro offers and longer plans.',
        'Doubled week-3 retention and raised activation by 53% by improving the core product, including turning quizzes into a standalone feature.',
    ])])

DEVELUX = company_block("&#8220;DEVELUX&#8221;", "Multiproduct EdTech company", [job(
    'Head of Product &amp; Design <span class="job__off">&middot; official title: Chief Design Officer</span>', "Jan 2024 &ndash; Mar 2026", [
        'Part of the C-level team reporting to the CEO; set product strategy and priorities for 3+ products and grew the product design and research team from 2 to 17 people.',
        'Co-owned product discovery and delivery: feature roadmap, hypothesis backlog and success metrics.',
        'Cut time from hypothesis to release by 43% and raised the share of initiatives hitting their success metric 1.5&#215; (<a href="#develux">case study</a>).',
        'On a freelance marketplace, ran A/B tests that improved first purchase and retention: first-order conversion +12.5%, repeat-order conversion +6.9% (<a href="#writers">case study</a>).',
        'Set up UX Research and UX Writing and a shared insight hub that feeds product discovery.',
    ], note="Promoted from Lead Product Designer (Mar 2023 &ndash; Jan 2024)")])

ROCKEN = company_block("&#8220;ROCKEN&#8221;", "HR tech", [job(
    "Product Designer", "May 2022 &ndash; Mar 2023", [
        "Worked across a job board, CRM, candidate service and internal dashboard on web, desktop and mobile.",
        "Combined quantitative data and user research to find problem areas, turned findings into hypotheses with success metrics, and validated changes through A/B tests.",
        'Raised visitor-to-application conversion by 14% year over year and cut searches with no results by 26% (<a href="#rocken">case study</a>).',
    ])])

PUSHOK = company_block("&#8220;PUSH-OK&#8221;", "Pet supplies e-commerce", [job(
    "Founder", "Sep 2019 &ndash; Feb 2022", [
        "Founded and ran an online store: business strategy, marketing and customer acquisition.",
        "Oversaw the store&#8217;s technical development and supporting business systems; managed finances and accounting.",
    ], note="Alongside the role at Promodo")])

PROMODO = company_block("&#8220;PROMODO&#8221;", "Digital marketing agency", [
    job("Team Lead UX/UI Designer", "Feb 2022 &ndash; May 2022", []),
    job("UX/UI Designer", "Nov 2018 &ndash; Feb 2022", []),
], tail="<ul>"
    "<li>Built the agency&#8217;s Conversion Rate Optimization service: audit framework and hypothesis backlog for client e-commerce sites.</li>"
    "<li>Led a team of 5 designers.</li></ul>")


def build():
    h = SRC.read_text(encoding="utf-8")

    h = swap(h, "<title>Pavlo Chenchyk — Head of Design · Design Lead</title>",
             "<title>Pavlo Chenchyk — Product &amp; Design Manager</title>", "title")

    desc_design = ("Pavlo Chenchyk — Head of Design and Design Lead with 10+ years in product design. "
                   "Former Chief Design Officer who grew a design and research team from 2 to 17 people.")
    desc_pm = ("Pavlo Chenchyk — product and design manager with 10+ years of building web and mobile products. "
               "Growth across acquisition, activation, retention and monetization in subscription, marketplace and e-commerce products.")
    h = swap(h, f'content="{desc_design}"', f'content="{desc_pm}"', "meta descriptions", count=2)
    h = swap(h, '<meta property="og:title" content="Pavlo Chenchyk — Head of Design · Design Lead">',
             '<meta property="og:title" content="Pavlo Chenchyk — Product &amp; Design Manager">', "og title")
    h = swap(h, '<meta property="og:url" content="https://pavlochenchyk.github.io/">',
             '<meta property="og:url" content="https://pavlochenchyk.github.io/pm/">', "og url")

    # Home: roles ring, product first (same length, so the ring keeps its spacing).

    # Develux case: product framing (Head of Product & Design, official title CDO).
    h = swap(h, "Building a design &amp; research function", "Rebuilding product discovery and delivery", "develux title", count=2)
    h = swap(h, "<dd>Lead Product Designer &#8594; Chief Design Officer</dd>",
             '<dd>Head of Product &amp; Design</dd>', "develux role")
    h = swap(h, "Two designers drew what product managers asked for, and only 9% of initiatives hit their success metric. Over three years I built a 17-person design and research function that works in every stage of the product process. The success rate grew to 14%, and hypotheses now reach release in 2&nbsp;weeks instead of 3.5.",
             "Only 9% of product initiatives hit their success metric, and a hypothesis took 3.5&nbsp;weeks to reach release. Over three years I co-owned product discovery and delivery across 3+ products and built a 17-person product design and research team that works in every stage of the process. The success rate grew to 14%, and hypotheses now reach release in 2&nbsp;weeks.", "develux in short")
    h = swap(h, "The product process we built: design became a partner in every stage",
             "The product process we built: product, design and research own it together", "develux after sub")
    h = swap(h, '<p class="dx-qd__t">Goals &amp; vision</p><p class="dx-qd__d">Company OKRs turned into quarterly goals each person could act on. Our vision',
             '<p class="dx-qd__t">Strategy &amp; goals</p><p class="dx-qd__d">Co-set product strategy and priorities for 3+ products, and turned company OKRs into quarterly goals each person could act on. Our vision', "develux goals")
    h = swap(h, "Design&#8217;s inputs, outputs and checkpoints, agreed with every team it touches.", "Inputs, outputs and checkpoints for every stage of the product process, agreed with every team involved.", "develux delivery card")
    h = swap(h, '<p class="project__role">Chief Design Officer</p>', '<p class="project__role">Head of Product &amp; Design</p>', "develux card role")
    h = swap(h, '<img src="assets/cover-develux.jpg?v=3" width="580" height="355" alt="Develux — building a design and research function, leadership case"',
             '<img src="assets/cover-develux-pm.jpg" width="580" height="355" alt="Develux — product processes across product management, design and research"', "develux cover")
    # Scroll reveal: include the Readberry case.
    h = swap(h, "var CASES=['rocken','tabletki','develux','writers'];", "var CASES=['readberry','rocken','tabletki','develux','writers'];", "reveal cases")
    # Roles ring: PM version reads "Product • Manager • Designer" from the start.
    h = swap(h, 'aria-label="Designer, manager, product"', 'aria-label="Product, manager, designer"', "ring label")
    h = swap(h, 'DESIGNER&#160;&#8226;&#160;MANAGER&#160;&#8226;&#160;PRODUCT&#160;&#8226;&#160;',
             'PRODUCT&#160;&#8226;&#160;MANAGER&#160;&#8226;&#160;DESIGNER&#160;&#8226;&#160;', "ring order")
    # Rocken case: product work only, no pure UI/design parts (CRM, Dashboard, UI block).
    h = swap(h, r'<article class="product">\s*<img src="assets/r-crm\.jpg".*?</article>\s*', "", "rocken crm card", regex=True)
    h = swap(h, r'<article class="product">\s*<img src="assets/r-dash\.jpg".*?</article>\s*', "", "rocken dash card", regex=True)
    h = swap(h, "<br>Refresh the UI.", "", "rocken refresh ui")
    h = swap(h, r'<li><a href="#jobs-ui">.*?</a></li>', "", "rocken ui subnav", regex=True)
    h = swap(h, r'\s*<div class="block" id="jobs-ui">.*?(?=\n    </div>\n  </div>\n\n  <!-- =+ CRM)', "", "rocken ui block", regex=True)
    h = swap(h, r'  <!-- =+ CRM =+ -->.*?(?=  <!-- =+ TALENT)', "", "rocken crm section", regex=True)
    h = swap(h, r'\n  <!-- =+ DASHBOARD =+ -->.*?(?=\n</div>\n<a class="totop" href="#rocken-top")', "", "rocken dashboard section", regex=True)
    h = swap(h, "which gave us a chance to do a full redesign.<br><br>2. Design and propose a monetisation model",
             "which gave us a chance to rethink what motivates candidates to come back.<br><br>2. Propose a monetisation model", "rocken talent challenge")
    # Projects: PM-relevant cases only.
    h = drop_card(h, "https://www.behance.net/gallery/134924403/UIUX-Epul-Payment-system", "epul")
    h = drop_card(h, "https://asalart.ua/", "asalart")
    # Marketplace card: lead with the result.
    h = swap(h, '<p class="project__domain">Freelance marketplace for student writing</p>',
             '<p class="project__domain">Three winning experiments that grew first and repeat orders</p>', "writers card")
    h = swap(h, '<p class="project__role">Chief Design Officer (hands-on)</p><p class="project__sub">2025</p>',
             '<p class="project__role">Chief Design Officer (hands-on)</p><p class="project__sub">2024&#8211;2025</p>', "writers card year")
    h = swap(h, '<img src="assets/cover-writers.jpg?v=2" width="580" height="355" alt="Freelance marketplace for student writing — choosing a writer, product design case"',
             '<img src="assets/cover-writers-pm.jpg" width="580" height="355" alt="Freelance marketplace: three A/B tests that grew first and repeat orders"', "writers card cover")
    h = swap(h, 'aria-label="Freelance marketplace for student writing — choosing a writer, product design case"',
             'aria-label="Freelance marketplace: three A/B tests that grew first and repeat orders"', "writers card label")
    # Marketplace case header: lead with the problem solved.
    h = swap(h, '<p class="wr-head__name">Freelance marketplace for student writing</p>',
             '<p class="wr-head__name">Three winning experiments that grew first and repeat orders</p>', "writers header")
    # Marketplace case: three experiments (offer card, sorting by repeat rate, step-by-step order form).
    # Marketplace case roles: one line, level first; the team without a separate PM.
    h = swap(h, '<div><dt>Role</dt><dd>Chief Design Officer (hands-on)</dd></div>',
             '<div><dt>Role</dt><dd>Head of Product &amp; Design (hands-on)</dd></div>', "writers role")
    h = swap(h, '<p class="project__role">Chief Design Officer (hands-on)</p>',
             '<p class="project__role">Head of Product &amp; Design (hands-on)</p>', "writers card role")
    h = swap(h, '<div><dt>Team</dt><dd>Analyst, UX Researcher</dd></div>\n    <div><dt>Period of time</dt><dd>2025</dd></div>',
             '<div><dt>Team</dt><dd>Analyst, UX Researcher</dd></div>\n    <div><dt>Period of time</dt><dd>2024&#8211;2025</dd></div>', "writers period")
    # In short: one card per experiment, each with its own summary, numbers and a link to its section.
    h = swap(h, r'<div class="wr-sum">\s*<p class="wr-sum__k">In short</p>\s*<p class="wr-sum__text">Choosing a writer was the biggest drop-off.*?<p class="wr-sum__note">A/B test, all results statistically significant</p>\s*</div>',
             (PARTS / "wr_cards.html").read_text(encoding="utf-8").strip(), "writers in short", regex=True)
    h = swap(h, '<hr class="rule" id="wr-context">\n  <div class="tab__section">\n    <h2 class="tab__h">Context</h2>',
             '<hr class="rule" id="wr-exp1">\n  <div class="tab__section" id="wr-context">\n    <div class="wx-band"><span class="wx-band__n">Experiment 1</span><h2 class="tab__h wx-band__t">Offer card redesign</h2></div>\n    <h2 class="tab__h">Context</h2>', "writers exp1 band")
    exp = (PARTS / "wr_exp.html").read_text(encoding="utf-8")
    h = swap(h, r'\n    <div class="wr-why wr-why--next">.*?</div>\n  </div>\n</div>\n<a class="totop" href="#wr-top"',
             '\n  </div>' + exp + '</div>\n<a class="totop" href="#wr-top"', "writers exp2+3", regex=True)
    h = swap(h, "</head>", "<style>" + (PARTS / "wr_exp.css").read_text(encoding="utf-8") + "</style></head>", "writers exp css")
    h = swap(h, "</body>", (PARTS / "wr_exp.js.html").read_text(encoding="utf-8") + "</body>", "writers exp js")
    # Order: Readberry, marketplace, Develux, Rocken, Tabletki.
    card = re.search(r'<article class="project">(?:(?!</article>).)*?href="#writers"(?:(?!</article>).)*?</article>\n?', h, flags=re.S)
    if not card:
        sys.exit("build_pm: writers card not found")
    h = h.replace(card.group(0), "", 1)
    rb_card = (PARTS / "readberry_card.html").read_text(encoding="utf-8")
    h = swap(h, '<div class="projects">\n<article class="project">',
             '<div class="projects">\n' + rb_card + card.group(0) + '<article class="project">', "projects start")
    if not (h.find('href="#readberry" aria-label') < h.find('href="#writers" aria-label') < h.find('href="#develux" aria-label')):
        sys.exit("build_pm: cards are not in the order readberry, writers, develux")
    # Next-case chain in the same order: readberry -> writers -> develux -> rocken -> tabletki -> readberry.
    nxt = 'class="back back--next" href="#'
    h = swap(h, nxt + 'develux"', nxt + '@readberry"', "next after tabletki")
    h = swap(h, nxt + 'rocken"', nxt + '@develux"', "next after writers")
    h = swap(h, nxt + 'writers"', nxt + '@rocken"', "next after develux")
    h = h.replace(nxt + '@', nxt)

    # Readberry case (PM only): view, styles, router, show-reel modal.
    view = (PARTS / "readberry_view.html").read_text(encoding="utf-8")
    h = swap(h, '</section><section class="view" id="view-writers" hidden>',
             '</section>' + view + '<section class="view" id="view-writers" hidden>', "readberry view")
    css = (PARTS / "readberry.css").read_text(encoding="utf-8")
    # Before the main stylesheet, so the dark-theme --bg rules that follow win over the beige canvas.
    h = swap(h, "<style>:root{color-scheme:light;box-sizing:border-box}",
             "<style>" + css + "</style><style>:root{color-scheme:light;box-sizing:border-box}", "readberry css")
    h = swap(h, "develux:'view-develux'};", "develux:'view-develux',readberry:'view-readberry'};", "router views")
    h = swap(h, "if(/^dx-/.test(h)) return {view:'develux',anchor:h};",
             "if(/^dx-/.test(h)) return {view:'develux',anchor:h};\n    if(/^rb-/.test(h)) return {view:'readberry',anchor:h};", "router rb anchors")
    h = swap(h, "all.forEach(function(v){v.hidden=v.id!==views[r.view];});",
             "all.forEach(function(v){v.hidden=v.id!==views[r.view];});document.documentElement.setAttribute('data-view',r.view);", "router data-view")
    js = (PARTS / "readberry.js.html").read_text(encoding="utf-8")
    h = swap(h, "</body>", js + "</body>", "readberry js")

    # About.
    h = swap(h, '<p class="about__role">Head of Design &middot; Design Lead &middot; Wroclaw, Poland</p>',
             f'<p class="about__role">{ROLE} &middot; Wroclaw, Poland</p>', "about role")
    h = swap(h, f'href="{CV_DESIGN}"', f'href="{CV_PM}"', "cv links", count=2)
    h = re_sub_once(h, r'(<h2 class="about__h">Summary</h2><p>).*?(</p>)', r"\g<1>" + SUMMARY + r"\g<2>", "summary")

    tabs, rows = skills_markup()
    h = re_sub_once(h, r'(<div class="skills__tabs" role="group" aria-label="Filter skills">).*?(</div>)',
                    r"\g<1>" + tabs + r"\g<2>", "skill tabs")
    h = re_sub_once(h, r'(<div class="skills__rows" id="skills-rows">).*?(</div>)',
                    r"\g<1>" + rows + r"\g<2>", "skill rows")

    h = company(h, "&#8220;NODERA-Group&#8221;", READBERRY, "readberry")
    h = company(h, "&#8220;DEVELUX&#8221;", DEVELUX, "develux")
    h = company(h, "&#8220;ROCKEN&#8221;", ROCKEN, "rocken")
    h = company(h, "&#8220;PROMODO&#8221;", PUSHOK + "\n        " + PROMODO, "promodo")

    # Paths: pm/ sits one level down.
    h, n = re.subn(r'(?<![\w./-])assets/', "../assets/", h)
    if n < 50:
        sys.exit(f"build_pm: only {n} asset paths rewritten, expected many more")

    banner = "<!-- Generated by tools/build_pm.py from ../index.html. Do not edit by hand. -->\n"
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(banner + h, encoding="utf-8")
    print(f"build_pm: wrote {OUT.relative_to(ROOT)} ({len(h):,} chars, {n} asset paths)")


def re_sub_once(h, pattern, repl, name):
    found = len(re.findall(pattern, h, flags=re.S))
    if found != 1:
        sys.exit(f"build_pm: '{name}' matched {found} times, expected 1")
    return re.sub(pattern, lambda m: m.expand(repl), h, count=1, flags=re.S)


if __name__ == "__main__":
    build()
