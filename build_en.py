#!/usr/bin/env python3
"""Builds the English Rytm site into en/.

Each page lives in src-en/pages/<name>.html as two parts split by <!--BODY-->:
the content of the top frame (hero) and the rest of the page. This script wraps
them in the shared head, navigation and footer and writes en/<name>.html. Run:  python3 build_en.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).parent
APP = "https://app.rytmstudio.se"

# name: (title, description, hero classes, extra attributes on <body>, nav key)
PAGES = {
    "index":      ("Rytm Studio", "Rytm: training and nutrition in step with your cycle. A weekly plan that follows your phases, calories and macros for your goal, recipes and statistics.", "home", 'data-cycle', None),
    "cykeln":     ("The cycle · Rytm", "How Rytm adapts training to the four phases of the menstrual cycle, and how the app works out where you are.", "sub", 'data-cycle', "cykeln"),
    "appen":      ("The app · Rytm", "Everything in Rytm: exercises, programs, nutrition, recipes, takeaway, cycle, statistics and a photo library.", "sub", 'style="--flood:#CBDCCD;--phase:#7BA88C"', "appen"),
    "mal":        ("Goals · Rytm", "The five goals in Rytm, and how calories, protein and water are calculated for each one.", "sub", 'style="--flood:#EAD6B8;--phase:#C69B6D"', "mal"),
    "fragor":     ("Questions · Rytm", "Common questions about Rytm: pricing, installation, the cycle, your data and your account.", "sub", 'style="--flood:#D4CCE8;--phase:#9887C0"', "fragor"),
    "pris":       ("Pricing · Rytm", "Rytm is free to use today. No card details, no commitment. See what is included.", "sub", '', "pris"),
    "din-data":   ("Your data · Rytm", "What Rytm stores about your training, nutrition and cycle, who can see it, which providers are used and how to delete everything.", "sub", '', None),
    "kunskap":    ("Knowledge base · Rytm", "Guides on training with the menstrual cycle, phase by phase, with sources: period, follicular phase, ovulation and luteal phase.", "sub", '', "kunskap"),
    "om":         ("About us · Rytm", "Rytm was created by Amanda and Vilma, who missed an app where progress is part of the motivation.", "sub", 'style="--flood:#ECC5CC;--phase:#C0526C"', "om"),
    "integritet": ("Privacy policy · Rytm", "How Rytm processes personal data under the GDPR.", "sub plain", '', None),
    "villkor":    ("Terms and conditions · Rytm", "The terms for using Rytm.", "sub plain", '', None),
}
SV_BASE = "https://rytmstudio.se"
BASE = SV_BASE + "/en"
# Search titles: what the page answers, then the brand.
SEO_TITLE = {
    "index": "Rytm: the training app that follows your menstrual cycle",
    "cykeln": "Train with your menstrual cycle: four phases and what to do | Rytm",
    "appen": "Training app with nutrition, recipes and cycle in one | Rytm",
    "mal": "Calories and protein for your goal: how Rytm calculates | Rytm",
    "fragor": "Common questions about Rytm: pricing, cycle and account | Rytm",
    "pris": "How much does Rytm cost? Free, no card | Rytm",
    "din-data": "Your data: what Rytm stores and how to delete it | Rytm",
    "kunskap": "Knowledge base: train with your cycle, phase by phase | Rytm",
    "om": "About us: Amanda and Vilma behind Rytm | Rytm",
    "integritet": "Privacy policy | Rytm",
    "villkor": "Terms and conditions | Rytm",
}
CRUMB = {"pris": "Pricing", "din-data": "Your data", "kunskap": "Knowledge base", "cykeln": "The cycle", "appen": "The app", "mal": "Goals", "fragor": "Common questions", "om": "About us", "integritet": "Privacy policy", "villkor": "Terms and conditions"}
NAV = [("cykeln", "The cycle"), ("appen", "The app"), ("mal", "Goals"), ("pris", "Pricing"), ("kunskap", "Knowledge"), ("fragor", "Questions"), ("om", "About us")]


def phase_of(d):
    return "menstruation" if d <= 5 else "follikel" if d <= 12 else "agglossning" if d <= 15 else "luteal"


STATUS = """<div class="island"></div>
<div class="status"><span>9:41</span>
<svg viewBox="0 0 58 12" fill="#2B2320"><rect x="0" y="8" width="3" height="4" rx="1"/><rect x="5" y="5.5" width="3" height="6.5" rx="1"/><rect x="10" y="3" width="3" height="9" rx="1"/><rect x="15" y="0" width="3" height="12" rx="1"/><path d="M24 4.2a8 8 0 0 1 11 0l-1.5 1.6a5.8 5.8 0 0 0-8 0zM26.6 7a4.2 4.2 0 0 1 5.8 0L29.5 10z"/><rect x="40" y="1" width="15" height="10" rx="3" fill="none" stroke="#2B2320" stroke-opacity=".45"/><rect x="41.5" y="2.5" width="11" height="7" rx="1.6"/><rect x="56" y="4" width="1.6" height="4" rx=".8" opacity=".5"/></svg></div>"""

TABS = [("Home", '<path d="M4 11l8-7 8 7v9H4z"/>'), ("Training", '<path d="M3 9v6M6 7v10M18 7v10M21 9v6M6 12h12"/>'),
        ("Nutrition", '<path d="M7 3v18M5 3v5a2 2 0 0 0 4 0V3M16 21v-9c-2-2-2-7 0-9z"/>'), ("Recipes", '<path d="M6 3h12v18H6zM9 8h6M9 12h6"/>'),
        ("Cycle", '<circle cx="12" cy="12" r="8"/>'), ("Statistics", '<path d="M5 20v-6M12 20V8M19 20V4"/>'),
        ("Profile", '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>')]


def phone(app_html, active):
    tabs = "".join('<span%s><svg viewBox="0 0 24 24">%s</svg>%s</span>' % (' class="on"' if n == active else "", p, n) for n, p in TABS)  # static phone
    return ('<div class="phone" aria-hidden="true"><div class="screen">%s<div class="app">%s</div>'
            '<div class="tabbar">%s</div></div></div>') % (STATUS, app_html, tabs)


# Real screens from the new app replace the drawn mock-ups.
def shot(name, alt=""):
    return '<img class="shot" src="../assets/app-en/%s.webp" alt="%s" loading="lazy" decoding="async">' % (name, alt)

SCREEN_HEM, SCREEN_TRAIN, SCREEN_KOST, SCREEN_CYKEL = shot("idag"), shot("pass"), shot("kost"), shot("cykel")
SCREEN_RECEPT, SCREEN_STAT, SCREEN_PROFIL = shot("recept"), shot("jag"), shot("jag")
TABS += [("Today", '<path d="M12 20.3s-7.6-4.5-7.6-10.1A4.3 4.3 0 0 1 12 7.6a4.3 4.3 0 0 1 7.6 2.6c0 5.6-7.6 10.1-7.6 10.1z"/>'), ("Me", '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>')]

def gallery(items):
    """A sideways row of phones, each with a real screen and a caption."""
    return '<div class="gallery rv">%s</div>' % "".join(
        '<figure>%s<figcaption><b>%s</b><span>%s</span></figcaption></figure>' % (phone(shot(n), ""), t, d) for n, t, d in items)

GALLERY = gallery([("meny", "Weekly menu", "Pick a day, see calories and protein, move dishes around."), ("snabbmeny", "Quick menu", "A suggestion in ten seconds. Swap what you do not want."),
                   ("klocka", "Timer", "Static exercises are counted in seconds."), ("byt", "Swap exercise", "Three equivalent alternatives for the same muscle."),
                   ("vecka", "Last week", "What you did and a suggestion for next week."), ("hamtmat", "Takeaway", "Dishes from common places, with approximate values."),
                   ("receptsida", "Recipes", "Tick off ingredients and swipe between the steps."), ("ovningar", "Exercises", "Collections, favourites and your best lift.")])

def phone_live(screens):
    """The hero phone: every tab is a button that swaps the screen."""
    apps = "".join('<div class="app" data-screen="%s"%s>%s</div>' % (n, "" if i == 0 else " hidden", h) for i, (n, h) in enumerate(screens))
    icon = dict(TABS)
    tabs = "".join('<button type="button" role="tab" data-tab="%s" aria-selected="%s"%s><svg viewBox="0 0 24 24" aria-hidden="true">%s</svg>%s</button>'
                   % (n, "true" if i == 0 else "false", ' class="on"' if i == 0 else "", icon[n], n) for i, (n, _) in enumerate(screens))
    return ('<div class="phone live"><div class="screen">%s%s<div class="tabbar" role="tablist" aria-label="App tabs">%s</div></div></div>'
            '<span class="phone-hint">Tap the tabs and browse the app</span>') % (STATUS, apps, tabs)


CURVE = """<svg class="curve" viewBox="0 0 1000 300" role="img" aria-label="Suggested training intensity over a 28-day cycle: low during your period, highest in the follicular phase and at ovulation, steady in the luteal phase.">
<defs><linearGradient id="cg" x1="40" x2="960" y1="0" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#E08A9E"/><stop offset=".16" stop-color="#E08A9E"/><stop offset=".3" stop-color="#9CC7AC"/><stop offset=".42" stop-color="#9CC7AC"/><stop offset=".5" stop-color="#E2BB8D"/><stop offset=".56" stop-color="#E2BB8D"/><stop offset=".7" stop-color="#B5A6DC"/><stop offset="1" stop-color="#B5A6DC"/></linearGradient>
<linearGradient id="ca" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="var(--flood)" stop-opacity=".2"/><stop offset="1" stop-color="var(--flood)" stop-opacity="0"/></linearGradient><linearGradient id="fadeG" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="fadeM" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="300"><rect x="0" y="0" width="1000" height="252" fill="url(#fadeG)"/></mask></defs>
<line class="grid" x1="40" x2="960" y1="250" y2="250"/><line class="grid" x1="40" x2="960" y1="150" y2="150"/><line class="grid" x1="40" x2="960" y1="50" y2="50"/>
<g class="seps"><line x1="195" x2="195" y1="30" y2="250"/><line x1="430" x2="430" y1="30" y2="250"/><line x1="532" x2="532" y1="30" y2="250"/></g><g class="bands" mask="url(#fadeM)"><rect x="40" y="20" width="153" height="230" rx="14" fill="#E08A9E"/><rect x="197" y="20" width="231" height="230" rx="14" fill="#9CC7AC"/><rect x="432" y="20" width="98" height="230" rx="14" fill="#E2BB8D"/><rect x="534" y="20" width="426" height="230" rx="14" fill="#B7A9DC"/></g><g class="blabels"><text x="54" y="44">Period</text><text x="211" y="44">Follicular phase</text><text x="481" y="44" text-anchor="middle">Ovulation</text><text x="620" y="44">Luteal phase</text></g><g class="days"><circle class="dd" cx="40.0" cy="262" r="1.7"/><circle class="dd" cx="74.1" cy="262" r="1.7"/><circle class="dd" cx="108.1" cy="262" r="1.7"/><circle class="dd" cx="142.2" cy="262" r="1.7"/><circle class="dd" cx="176.3" cy="262" r="1.7"/><circle class="dd" cx="210.4" cy="262" r="1.7"/><circle class="dd" cx="244.4" cy="262" r="1.7"/><circle class="dd" cx="278.5" cy="262" r="1.7"/><circle class="dd" cx="312.6" cy="262" r="1.7"/><circle class="dd" cx="346.7" cy="262" r="1.7"/><circle class="dd" cx="380.7" cy="262" r="1.7"/><circle class="dd" cx="414.8" cy="262" r="1.7"/><circle class="dd" cx="448.9" cy="262" r="1.7"/><circle class="dd" cx="483.0" cy="262" r="1.7"/><circle class="dd" cx="517.0" cy="262" r="1.7"/><circle class="dd" cx="551.1" cy="262" r="1.7"/><circle class="dd" cx="585.2" cy="262" r="1.7"/><circle class="dd" cx="619.3" cy="262" r="1.7"/><circle class="dd" cx="653.3" cy="262" r="1.7"/><circle class="dd" cx="687.4" cy="262" r="1.7"/><circle class="dd" cx="721.5" cy="262" r="1.7"/><circle class="dd" cx="755.6" cy="262" r="1.7"/><circle class="dd" cx="789.6" cy="262" r="1.7"/><circle class="dd" cx="823.7" cy="262" r="1.7"/><circle class="dd" cx="857.8" cy="262" r="1.7"/><circle class="dd" cx="891.9" cy="262" r="1.7"/><circle class="dd" cx="925.9" cy="262" r="1.7"/><circle class="dd" cx="960.0" cy="262" r="1.7"/></g><path class="area" id="curveArea" d="" mask="url(#fadeM)"/><path class="line" id="curveLine" d=""/>
<line class="rule" id="curveRule" x1="0" x2="0" y1="0" y2="250"/><circle class="rider" id="curveDot" r="9" cx="0" cy="0"/>
<text class="ax" x="40" y="284">Day 1</text><text class="ax" x="500" y="284" text-anchor="middle">Day 14</text><text class="ax" x="960" y="284" text-anchor="end">Day 28</text></svg>
<div class="phase-tabs" role="group" aria-label="Choose phase">
<button class="phase-tab" data-p="menstruation" style="--c:var(--mens-flood)" aria-pressed="false"><small>Days 1–5</small><b>Period</b></button>
<button class="phase-tab" data-p="follikel" style="--c:var(--sage-flood)" aria-pressed="true"><small>Days 6–12</small><b>Follicular phase</b></button>
<button class="phase-tab" data-p="agglossning" style="--c:var(--sand-flood)" aria-pressed="false"><small>Days 13–15</small><b>Ovulation</b></button>
<button class="phase-tab" data-p="luteal" style="--c:var(--lav-flood)" aria-pressed="false"><small>Days 16–28</small><b>Luteal phase</b></button></div>
<div class="phase-panel" aria-live="polite"><div><h3 data-out="lead">Build strength: your strongest phase</h3>
<p data-out="why">Rising oestrogen gives more power and faster recovery. Ideal for progressive overload and setting records.</p></div>
<div class="intensity"><span class="label">Suggested intensity</span><span class="num"><span data-out="intensity">100</span><sup>%</sup></span><div class="meter"><i data-out="meter"></i></div></div></div>"""

RULER = """<div class="ruler" aria-hidden="true"><span class="label">Day <span data-out="day2">09</span> / 28</span>
<div class="ticks" id="ticks"><span class="mark" id="mark"></span></div><span class="label" data-out="label">Follicular phase</span></div>"""

CTA = """<div class="hero-pad" style="padding-top:0"><div class="final rv">
<p class="label">Free to get started</p><h2>Find your <em>rhythm.</em></h2>
<p class="lede">Create an account, choose your goal and log your cycle. After that the plan runs itself.</p>
<a class="btn" href="%s">Create account <i aria-hidden="true">→</i></a></div></div>""" % APP

def phone_story(screens):
    """Sticky phone for the scroll story: the page swaps its screen as each step comes into view."""
    apps = "".join('<div class="app" data-screen="%s"%s>%s</div>' % (n, "" if i == 0 else " hidden", h) for i, (n, h) in enumerate(screens))
    tabs = "".join('<span data-tab="%s"><svg viewBox="0 0 24 24">%s</svg>%s</span>' % (n, p, n) for n, p in TABS)
    return '<div class="phone" aria-hidden="true"><div class="screen">%s%s<div class="tabbar">%s</div></div></div>' % (STATUS, apps, tabs)


CTA_HOME = """<div class="hero-pad" style="padding-top:0"><div class="final has-phone rv">
<p class="label">Free to get started</p><h2>Find your <em>rhythm.</em></h2>
<p class="lede">Create an account, choose your goal and log your cycle. After that the plan runs itself.</p>
<a class="btn" href="%s">Create account <i aria-hidden="true">→</i></a>
<div class="final-phone">%s</div></div></div>""" % (APP, phone(SCREEN_HEM.replace(' id="kcalTop"', ""), "Home"))

BLOCKS = {
    "CTA_HOME": CTA_HOME,
    "PHONE_STORY": phone_story([("Cycle", SCREEN_CYKEL), ("Training", SCREEN_TRAIN), ("Nutrition", SCREEN_KOST), ("Statistics", SCREEN_STAT)]),
    "PHONE_STAT": phone(SCREEN_STAT, "Statistics"),
    "PHONE_APP": phone_live([("Today", shot("idag", "The Rytm home screen with today's phase and session")), ("Training", shot("traning", "The training tab with today's session")), ("Nutrition", shot("kost", "The nutrition diary with energy and what is left today")), ("Cycle", shot("cykel", "The cycle calendar with the four phases")), ("Me", shot("jag", "Statistics with volume and personal bests"))]), "GALLERY": GALLERY, "PHONE_TRAIN": phone(SCREEN_TRAIN, "Training"),
    "PHONE_MAN": phone(shot("man", "The men's version of Rytm: blue, with readiness questions instead of the cycle"), "Today"),
    "PHONE_KOST": phone(SCREEN_KOST, "Nutrition"), "PHONE_CYKEL": phone(SCREEN_CYKEL, "Cycle"),
    "CURVE": CURVE, "RULER": RULER, "CTA": CTA, "APP": APP,
}


def nav(active, name):
    links = "".join('<a href="%s.html"%s>%s</a>' % (k, ' aria-current="page"' if k == active else "", t) for k, t in NAV)
    return ('<header class="nav"><a class="logo" href="index.html" aria-label="Rytm, home page">rytm</a>'
            '<nav class="nav-links" id="menu" aria-label="Main menu">%s</nav>'
            '<div class="nav-cta"><a class="lang" href="../%s.html" lang="sv">Svenska</a><a class="btn small" href="%s">Open the app</a>'
            '<button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu">Menu</button></div></header>') % (links, name, APP)


def footer(name):
    return """<footer><div class="wrap">
<div class="foot-grid">
<div><a class="logo" href="index.html">rytm</a><p>Training and nutrition in step with your cycle. Built in Sweden.</p><p class="social"><a href="https://www.facebook.com/share/1EuusvxUTf/?mibextid=wwXIfr" target="_blank" rel="noopener noreferrer" aria-label="Rytm on Facebook"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.6 20.5v-7.2h2.5l.4-2.9h-2.900V8.600c0-.900.300-1.500 1.600-1.500h1.500V4.500c-.300 0-1.200-.100-2.200-.100-2.300 0-3.800 1.400-3.800 3.900v2.100H8.200v2.900h2.500v7.200z" fill="currentColor"/></svg></a><a href="https://www.tiktok.com/@rytmstudio" target="_blank" rel="noopener noreferrer" aria-label="Rytm on TikTok"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M13.8 4v9.600a3.400 3.400 0 1 1-2.900-3.360"/><path d="M13.800 4c.400 2.400 1.900 3.900 4.200 4.200"/></svg></a></p></div>
<div class="foot-col"><span class="label">Product</span><a href="appen.html">The app</a><a href="cykeln.html">The cycle</a><a href="mal.html">Goals</a><a href="pris.html">Pricing</a><a href="%s">Open the app</a></div>
<div class="foot-col"><span class="label">Rytm</span><a href="om.html">About us</a><a href="kunskap.html">Knowledge base</a><a href="fragor.html">Common questions</a><a href="om.html#kontakt">Contact</a></div>
<div class="foot-col"><span class="label">Legal</span><a href="din-data.html">Your data</a><a href="integritet.html">Privacy policy</a><a href="villkor.html">Terms and conditions</a><button type="button" class="foot-btn" data-kakor>Cookies</button></div>
</div>
<div class="foot-base"><span>© 2026 Rytm · rytmstudio.se</span><span>Rytm is a training tool and does not replace healthcare or medical advice.</span><a class="lang" href="../%s.html" lang="sv">Svenska</a></div>
</div></footer>""" % (APP, name)


HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<!-- Google Analytics laddas först när besökaren har sagt ja i kakrutan (valet sparas i webbläsaren som "rytm-kakor") -->
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  window.rytmGA = function () {{
    if (window.__rytmGA) return; window.__rytmGA = true;
    var s = document.createElement('script'); s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=G-NTW456JWHF'; document.head.appendChild(s);
    gtag('js', new Date()); gtag('config', 'G-NTW456JWHF');
  }};
  try {{ if (localStorage.getItem('rytm-kakor') === 'ja') window.rytmGA(); }} catch (e) {{}}
</script>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{desc}">
<meta name="theme-color" content="#FCF4F2">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="sv" href="{sv_url}">
<link rel="alternate" hreflang="en" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Rytm">
<meta property="og:locale" content="en_GB">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://rytmstudio.se/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
<link rel="icon" type="image/png" sizes="32x32" href="../assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="48x48" href="../assets/favicon-48.png">
<link rel="apple-touch-icon" href="../assets/apple-touch-icon.png">
{jsonld}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400;1,500&family=DM+Sans:wght@300;400;500&display=swap">
<link rel="stylesheet" href="../assets/site.css">
</head>
<body {battr}>
"""


def slug(text):
    t = text.lower()
    for a, b in (("å", "a"), ("ä", "a"), ("ö", "o")):
        t = t.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


LEGAL_NOTE = "This is a translation for convenience. The Swedish version is the one that applies."


def legal(name, label, heading):
    """Policy text is kept verbatim in src-en/legal; this only adds anchors and a contents list."""
    text = (ROOT / "src-en/legal" / (name + ".html")).read_text(encoding="utf8")
    toc = []

    def anchor(m):
        toc.append((slug(m.group(1)), m.group(1)))
        return '<h2 id="%s">%s</h2>' % toc[-1]

    text = re.sub(r"<h2>(.*?)</h2>", anchor, text)
    hero = '<div class="sub-head"><p class="label">%s</p><h1>%s</h1><p class="meta">%s</p></div>' % (label, heading, LEGAL_NOTE)
    body = ('<section><div class="wrap legal"><nav class="toc" aria-label="Contents"><span class="label">Contents</span>%s</nav>'
            '<article class="prose">%s</article></div></section>') % ("".join('<a href="#%s">%s</a>' % t for t in toc), text)
    return hero, body


def strip(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html)).replace("&amp;", "&").strip()


def jsonld(name, url, title, desc, page_html):
    """Structured data so search engines and AI assistants can read the page as facts."""
    import json
    org = {"@type": "Organization", "@id": BASE + "/#org", "name": "Rytm", "url": BASE + "/", "email": "rytmstudio@hotmail.com"}
    graph = [org, {"@type": "WebPage", "@id": url, "url": url, "name": title, "description": desc, "inLanguage": "en", "isPartOf": {"@id": BASE + "/#site"}}]
    if name == "index":
        graph += [
            {"@type": "WebSite", "@id": BASE + "/#site", "url": BASE + "/", "name": "Rytm", "inLanguage": "en", "publisher": {"@id": BASE + "/#org"}},
            {"@type": "WebApplication", "@id": BASE + "/#app", "name": "Rytm", "url": APP, "applicationCategory": "HealthApplication",
             "operatingSystem": "Web browser (iOS, Android, desktop)", "inLanguage": "en", "publisher": {"@id": BASE + "/#org"},
             "description": "Training app that adapts the week's sessions to the phases of the menstrual cycle and calculates calories, macros and water for your goal.",
             "offers": {"@type": "Offer", "price": "0", "priceCurrency": "SEK"},
             "featureList": ["Weekly plan that follows the four phases of the menstrual cycle", "269 exercises with step-by-step guides", "11 ready-made training programs", "Your own sessions and programs",
                             "Calories and macros for your goal", "Food logging with food search", "355 recipes with calculated macros", "Weekly menu with shopping list", "Restaurant and takeaway dishes with nutritional values",
                             "Statistics and personal bests per exercise", "Photo library", "Water log"]},
        ]
    else:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Rytm", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": CRUMB[name], "item": url}]})
    faqs = re.findall(r'<details[^>]*><summary>(.*?)</summary><div class="a">(.*?)</div></details>', page_html, re.S)
    if faqs:
        graph.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in faqs]})
    return '<script type="application/ld+json">%s</script>' % json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


# ---------------- knowledge bank ----------------
UPDATED = ("2026-11-29", "29 November 2026")
# slug, phase colour, kicker, h1, lede, meta description, search title, minutes
ARTICLES = [
    ("trana-under-mens", "var(--mens)", "Period", "Training on your period: <em>can you, and how hard?</em>",
     "What the research says about training on your period, whether it helps with period pain and how to adjust the session.",
     "Can you train on your period? Yes. Here is what the research says about performance, period pain and iron, and how to adjust the session.",
     "Training on your period: can you, and how hard? | Rytm", 4),
    ("trana-i-follikelfasen", "var(--sage)", "Follicular phase", "Training in the follicular phase: <em>are you strongest then?</em>",
     "The days after your period are often described as the strongest of the cycle. Here is what holds up and how to use the phase.",
     "Are you strongest in the follicular phase? A Swedish study suggests so, but the research is not unanimous. How to use the phase in your training.",
     "Training in the follicular phase: are you strongest then? | Rytm", 3),
    ("trana-vid-agglossning", "var(--sand)", "Ovulation", "Training at ovulation: <em>peak form and your knees.</em>",
     "Many people feel strong around ovulation. Here is what the research says about performance and why the warm-up matters.",
     "How should you train at ovulation? What the research says about strength and the knee joints, and why you should warm up properly.",
     "Training at ovulation: peak form and your knees | Rytm", 3),
    ("trana-i-lutealfasen", "var(--lav)", "Luteal phase", "Training in the luteal phase: <em>PMS, hunger and steady training.</em>",
     "The time before your period can feel heavy. Here is what actually happens to strength, hunger and energy, and how to plan your training.",
     "How do you train in the luteal phase and before your period? About PMS, why you are hungrier and how to adjust your training.",
     "Training in the luteal phase: PMS, hunger and training before your period | Rytm", 4),
    ("forskning-traning-menscykeln", "var(--accent)", "The research", "What does the research say about <em>training with the menstrual cycle?</em>",
     "A review of the largest summaries of the evidence, claim by claim, and what it means for your training.",
     "Does training with your menstrual cycle work? A review of the research, claim by claim, with sources.",
     "Training with your menstrual cycle: what does the research say? | Rytm", 4),
]
REVIEW = ('<p class="review">The text was written by Rytm based on the sources above and updated on %s. It has not been reviewed by a doctor and does not replace healthcare. '
          'If you have symptoms, contact a healthcare provider.</p>') % UPDATED[1]


def article_list():
    rows = "".join('<a class="art-row rv" href="%s.html" style="--c:%s"><span class="label"><span class="dot"></span>%s · %d min</span>'
                   '<b>%s</b><span class="desc">%s</span><span class="go" aria-hidden="true">→</span></a>'
                   % (slug_, col, kick, mins, strip(h1), lede) for slug_, col, kick, h1, lede, _d, _t, mins in ARTICLES)
    return '<div class="art-list">%s</div>' % rows


BLOCKS["ARTICLE_LIST"] = article_list()


def render(name, title, desc, hero_cls, battr, active, hero, body, ld):
    url = BASE + "/" + ("" if name == "index" else name)
    sv_url = SV_BASE + "/" + ("" if name == "index" else name)
    page = (HEAD.format(title=title, desc=desc, battr=battr, url=url, jsonld=ld, sv_url=sv_url)
            + '<div class="progress" aria-hidden="true"><i></i></div>\n<main id="top">\n<div class="hero-pad"><div class="hero %s" id="hero">\n%s\n%s\n</div></div>\n%s\n</main>\n%s\n'
            % (hero_cls, nav(active, name), hero.strip(), body.strip(), footer(name))
            + '<a class="float-cta" href="%s">Open the app <i aria-hidden="true">→</i></a>\n<script src="../assets/site.js"></script>\n</body>\n</html>\n' % APP)
    for key, val in BLOCKS.items():
        page = page.replace("{{%s}}" % key, val)
    left = re.findall(r"\{\{\w+\}\}", page)
    assert not left, (name, left)
    (ROOT / "en" / (name + ".html")).write_text(page, encoding="utf8")
    print("built en/" + name + ".html", len(page))


def build_article(idx):
    import json
    slug_, col, kick, h1, lede, desc, title, mins = ARTICLES[idx]
    url = BASE + "/" + slug_
    text = (ROOT / "src-en/kunskap" / (slug_ + ".html")).read_text(encoding="utf8")
    toc = []

    def anchor(m):
        toc.append((slug(m.group(1)), m.group(1)))
        return '<h2 id="%s">%s</h2>' % toc[-1]

    text = re.sub(r"<h2>(.*?)</h2>", anchor, text)
    toc.append(("kallor", "Sources"))
    prev_, next_ = ARTICLES[idx - 1], ARTICLES[(idx + 1) % len(ARTICLES)]
    hero = ('<div class="sub-head"><p class="label"><a href="kunskap.html">Knowledge base</a> · %s</p><h1>%s</h1><p class="lede">%s</p>'
            '<p class="meta"><time datetime="%s">Updated %s</time> · %d min read · By Rytm</p></div>') % (kick, h1, lede, UPDATED[0], UPDATED[1], mins)
    body = ('<section><div class="wrap legal"><nav class="toc" aria-label="Contents"><span class="label">Contents</span>%s'
            '<a class="toc-app" href="%s">Try it in the app →</a></nav>'
            '<article class="prose" style="--c:%s">%s%s</article></div></section>'
            '<section class="pt0"><div class="wrap art-nav">'
            '<a href="%s.html"><span class="label">← Previous</span><b>%s</b></a>'
            '<a href="%s.html"><span class="label">Next →</span><b>%s</b></a></div></section>{{CTA}}'
            ) % ("".join('<a href="#%s">%s</a>' % t for t in toc), APP, col, text, REVIEW,
                 prev_[0], strip(prev_[3]), next_[0], strip(next_[3]))
    org = {"@type": "Organization", "@id": BASE + "/#org", "name": "Rytm", "url": BASE + "/", "email": "rytmstudio@hotmail.com"}
    graph = [org,
             {"@type": "Article", "@id": url + "#article", "headline": strip(h1), "description": desc, "inLanguage": "en",
              "datePublished": UPDATED[0], "dateModified": UPDATED[0], "author": {"@id": BASE + "/#org"}, "publisher": {"@id": BASE + "/#org"},
              "mainEntityOfPage": url, "image": SV_BASE + "/assets/og.png",
              "citation": re.findall(r'<li id="k\d+">.*?<a href="([^"]+)"', text)},
             {"@type": "BreadcrumbList", "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "Rytm", "item": BASE + "/"},
                 {"@type": "ListItem", "position": 2, "name": "Knowledge base", "item": BASE + "/kunskap"},
                 {"@type": "ListItem", "position": 3, "name": strip(h1), "item": url}]}]
    faqs = re.findall(r'<details[^>]*><summary>(.*?)</summary><div class="a">(.*?)</div></details>', text, re.S)
    if faqs:
        graph.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in faqs]})
    ld = '<script type="application/ld+json">%s</script>' % json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    render(slug_, title, desc, "sub", "", "kunskap", hero, body, ld)


def extras():
    arts = "\n".join("- [%s](%s/%s): %s" % (strip(a[3]), BASE, a[0], a[5]) for a in ARTICLES)
    txt = (ROOT / "src-en/llms.txt").read_text(encoding="utf8").replace("{{ARTICLES}}", arts)
    txt = txt.replace("](https://rytmstudio.se/", "](https://rytmstudio.se/en/").replace("](https://rytmstudio.se/en/en/", "](https://rytmstudio.se/en/")
    (ROOT / "en" / "llms.txt").write_text(txt, encoding="utf8")
    print("built en/llms.txt")


def build():
    (ROOT / "en").mkdir(exist_ok=True)
    for name, (title, desc, hero_cls, battr, active) in PAGES.items():
        if name == "integritet":
            hero, body = legal(name, "Privacy", "Privacy policy")
        elif name == "villkor":
            hero, body = legal(name, "Terms", "Terms and conditions")
        else:
            hero, body = (ROOT / "src-en/pages" / (name + ".html")).read_text(encoding="utf8").split("<!--BODY-->")
        title = SEO_TITLE[name]
        url = BASE + "/" + ("" if name == "index" else name)
        render(name, title, desc, hero_cls, battr, active, hero, body, jsonld(name, url, title, desc, body))
    for i in range(len(ARTICLES)):
        build_article(i)
    extras()


if __name__ == "__main__":
    build()
