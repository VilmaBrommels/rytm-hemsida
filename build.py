#!/usr/bin/env python3
"""Builds the static Rytm site.

Each page lives in src/pages/<name>.html as two parts split by <!--BODY-->:
the content of the top frame (hero) and the rest of the page. This script wraps
them in the shared head, navigation and footer and writes <name>.html next to
this file. Run:  python3 build.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).parent
APP = "https://app.rytmstudio.se"

# name: (title, description, hero classes, extra attributes on <body>, nav key)
PAGES = {
    "index":      ("Rytm Studio", "Rytm – träning och kost i takt med din cykel. Veckoplan efter dina faser, kalorier och makron efter ditt mål, recept och statistik.", "home", 'data-cycle', None),
    "cykeln":     ("Cykeln · Rytm", "Så anpassar Rytm träningen efter menscykelns fyra faser, och hur appen räknar ut var du är.", "sub", 'data-cycle', "cykeln"),
    "appen":      ("Appen · Rytm", "Allt i Rytm: övningar, program, kost, recept, hämtmat, cykel, statistik och bildbibliotek.", "sub", 'style="--flood:#CBDCCD;--phase:#7BA88C"', "appen"),
    "mal":        ("Mål · Rytm", "Fem mål i Rytm och hur kalorier, protein och vatten räknas ut för vart och ett.", "sub", 'style="--flood:#EAD6B8;--phase:#C69B6D"', "mal"),
    "fragor":     ("Frågor · Rytm", "Vanliga frågor om Rytm: pris, installation, cykeln, uppgifter och konto.", "sub", 'style="--flood:#D4CCE8;--phase:#9887C0"', "fragor"),
    "pris":       ("Pris · Rytm", "Rytm är gratis att använda i dag. Inga kortuppgifter, ingen bindningstid. Se vad som ingår.", "sub", '', "pris"),
    "din-data":   ("Din data · Rytm", "Vad Rytm sparar om din träning, kost och cykel, vem som kan se det, vilka leverantörer som används och hur du raderar allt.", "sub", '', None),
    "kunskap":    ("Kunskapsbank · Rytm", "Guider om att träna efter menscykeln, fas för fas, med källor: mens, follikelfas, ägglossning och lutealfas.", "sub", '', "kunskap"),
    "om":         ("Om oss · Rytm", "Rytm är skapad av Amanda och Vilma, som saknade en app där utvecklingen blir en del av motivationen.", "sub", 'style="--flood:#ECC5CC;--phase:#C0526C"', "om"),
    "integritet": ("Integritetspolicy · Rytm", "Hur Rytm behandlar personuppgifter enligt GDPR.", "sub plain", '', None),
    "villkor":    ("Allmänna villkor · Rytm", "Villkoren för att använda Rytm.", "sub plain", '', None),
}
BASE = "https://rytmstudio.se"
# Search titles: what the page answers, then the brand.
SEO_TITLE = {
    "index": "Rytm – träningsappen som följer din menscykel",
    "cykeln": "Träna efter menscykeln: fyra faser och vad du ska göra | Rytm",
    "appen": "Träningsapp med kost, recept och cykel i ett | Rytm",
    "mal": "Kalorier och protein efter ditt mål: så räknar Rytm | Rytm",
    "fragor": "Vanliga frågor om Rytm: pris, cykel och konto | Rytm",
    "pris": "Vad kostar Rytm? Gratis, utan kort | Rytm",
    "din-data": "Din data: vad Rytm sparar och hur du raderar det | Rytm",
    "kunskap": "Kunskapsbank: träna efter menscykeln, fas för fas | Rytm",
    "om": "Om oss: Amanda och Vilma bakom Rytm | Rytm",
    "integritet": "Integritetspolicy | Rytm",
    "villkor": "Allmänna villkor | Rytm",
}
CRUMB = {"pris": "Pris", "din-data": "Din data", "kunskap": "Kunskapsbank", "cykeln": "Cykeln", "appen": "Appen", "mal": "Mål", "fragor": "Vanliga frågor", "om": "Om oss", "integritet": "Integritetspolicy", "villkor": "Allmänna villkor"}
NAV = [("cykeln", "Cykeln"), ("appen", "Appen"), ("mal", "Mål"), ("pris", "Pris"), ("kunskap", "Kunskap"), ("fragor", "Frågor"), ("om", "Om oss")]


def phase_of(d):
    return "menstruation" if d <= 5 else "follikel" if d <= 12 else "agglossning" if d <= 15 else "luteal"


STATUS = """<div class="island"></div>
<div class="status"><span>9:41</span>
<svg viewBox="0 0 58 12" fill="#2B2320"><rect x="0" y="8" width="3" height="4" rx="1"/><rect x="5" y="5.5" width="3" height="6.5" rx="1"/><rect x="10" y="3" width="3" height="9" rx="1"/><rect x="15" y="0" width="3" height="12" rx="1"/><path d="M24 4.2a8 8 0 0 1 11 0l-1.5 1.6a5.8 5.8 0 0 0-8 0zM26.6 7a4.2 4.2 0 0 1 5.8 0L29.5 10z"/><rect x="40" y="1" width="15" height="10" rx="3" fill="none" stroke="#2B2320" stroke-opacity=".45"/><rect x="41.5" y="2.5" width="11" height="7" rx="1.6"/><rect x="56" y="4" width="1.6" height="4" rx=".8" opacity=".5"/></svg></div>"""

TABS = [("Hem", '<path d="M4 11l8-7 8 7v9H4z"/>'), ("Träning", '<path d="M3 9v6M6 7v10M18 7v10M21 9v6M6 12h12"/>'),
        ("Kost", '<path d="M7 3v18M5 3v5a2 2 0 0 0 4 0V3M16 21v-9c-2-2-2-7 0-9z"/>'), ("Recept", '<path d="M6 3h12v18H6zM9 8h6M9 12h6"/>'),
        ("Cykel", '<circle cx="12" cy="12" r="8"/>'), ("Statistik", '<path d="M5 20v-6M12 20V8M19 20V4"/>'),
        ("Profil", '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>')]


def phone(app_html, active):
    tabs = "".join('<span%s><svg viewBox="0 0 24 24">%s</svg>%s</span>' % (' class="on"' if n == active else "", p, n) for n, p in TABS)  # static phone
    return ('<div class="phone" aria-hidden="true"><div class="screen">%s<div class="app">%s</div>'
            '<div class="tabbar">%s</div></div></div>') % (STATUS, app_html, tabs)


TOP = '<div class="ph-top"><span class="logo">rytm</span><span class="ph-kcal"><b>%s / 2664</b>KCAL IDAG</span></div>'

SCREEN_HEM = (TOP % '<span id="kcalTop">1 440</span>') + """
<div><div class="ph-hello">God morgon.</div><div class="ph-goal">BYGGA MUSKLER</div></div>
<div class="ph-card ph-phase"><div class="ph-eyebrow"><span data-out="label">Follikelfas</span> · dag <span data-out="day">9</span></div>
<div class="ph-lead" data-out="lead">Bygg styrka — din starkaste fas</div><div class="meter"><i data-out="meter"></i></div></div>
<div class="ph-card"><div class="ph-eyebrow">Din vecka · 4 pass</div>
<div class="week"><span class="w now"><b>Idag</b>Rumpa</span><span><b>Mån</b>Vila</span><span class="w"><b>Tis</b>Över</span><span><b>Ons</b>Vila</span><span class="w"><b>Tor</b>Core</span><span><b>Fre</b>Vila</span><span class="w"><b>Lör</b>Ben</span></div></div>
<div class="ph-card ph-daily"><div><div class="ph-eyebrow">Dagligt mål</div><div class="big">2664</div></div><div class="left"><b>1 224</b> kvar</div><div class="meter"><i></i></div></div>
<div class="ph-macros"><div class="m-p"><b>143g</b>Protein</div><div class="m-k"><b>343g</b>Kolhydr.</div><div class="m-f"><b>80g</b>Fett</div></div>
<div class="ph-card ph-water"><div class="ph-eyebrow">Vatten <span>6/11 glas</span></div>
<div class="ph-glasses"><i class="f"></i><i class="f"></i><i class="f"></i><i class="f"></i><i class="f"></i><i class="f"></i><i></i><i></i><i></i><i></i><i></i></div></div>"""

SCREEN_TRAIN = """<div class="ph-back">← Övningar</div>
<div><div class="ph-title">Höftlyft</div></div>
<div class="ph-tags"><span>Rumpa</span><span>Baksida lår</span><span>Nybörjare</span></div>
<div class="ph-card"><div class="ph-eyebrow">Så gör du</div>
<ol class="ph-steps"><li>Övre ryggen mot en bänk, vikt över höften</li><li>Fötter i marken, hakan neutral</li><li>Driv höften rakt upp</li><li>Kläm sätet hårt i toppen 1 sek</li></ol></div>
<div class="ph-card ph-tip">Känns det i ländryggen? Flytta fötterna längre bort.</div>
<div class="ph-card"><div class="ph-eyebrow">Dagens set</div>
<div class="ph-sets"><div><b>Set 1</b><span>40 kg</span><span>× 10</span></div><div><b>Set 2</b><span>40 kg</span><span>× 10</span></div><div><b>Set 3</b><span>42,5 kg</span><span>× 8</span></div></div></div>
<div class="ph-btn">Logga</div>"""

SCREEN_KOST = (TOP % "1 440") + """
<div><div class="ph-title">Kost</div></div>
<div class="ph-card ph-daily"><div><div class="ph-eyebrow">Ätit idag</div><div class="big">1 440</div></div><div class="left"><b>1 224</b> kvar</div><div class="meter"><i></i></div></div>
<div class="ph-macros"><div class="m-p"><b>112g</b>Protein</div><div class="m-k"><b>116g</b>Kolhydr.</div><div class="m-f"><b>57g</b>Fett</div></div>
<div class="ph-card"><div class="ph-eyebrow">Loggat</div>
<div class="ph-meals"><div><b><small>Frukost</small>Overnight oats med bär</b><span>430 kcal</span></div><div><b><small>Lunch</small>Kycklingsallad med fetaost</b><span>420 kcal</span></div><div><b><small>Middag</small>Laxbowl med ris</b><span>590 kcal</span></div></div></div>
<div class="ph-row2"><div class="ph-btn alt">Sök livsmedel</div><div class="ph-btn">Skanna streckkod</div></div>"""

CAL = "".join('<i data-d="%d" data-p="%s"%s>%d</i>' % (d, phase_of(d), ' class="today"' if d == 9 else "", d) for d in range(1, 29))
SCREEN_CYKEL = """<div><div class="ph-title">Cykel</div></div>
<div class="ph-card ph-phase"><div class="ph-eyebrow"><span data-out="label">Follikelfas</span> · dag <span data-out="day">9</span></div>
<div class="ph-lead" data-out="lead">Bygg styrka — din starkaste fas</div><div class="meter"><i data-out="meter"></i></div></div>
<div class="ph-card"><div class="ph-eyebrow">Din cykel · 28 dagar</div><div class="ph-cal">""" + CAL + """</div></div>
<div class="ph-legend"><span style="--c:#E3A3B2">Mens</span><span style="--c:#A9CDB6">Follikel</span><span style="--c:#E2C49A">Ägglossning</span><span style="--c:#BBAEDD">Luteal</span></div>
<div class="ph-btn">Logga mens idag</div>"""

SCREEN_RECEPT = """<div><div class="ph-title">Recept</div></div>
<div class="ph-card" style="background:#F1EEF8;border-color:#DDD6EE"><div class="ph-eyebrow">För ditt mål · Bygga muskler</div>
<div class="ph-lead" style="min-height:0">Ett litet överskott ger material att bygga muskler.</div></div>
<div class="ph-card"><div class="ph-meals">
<div><b><small>Frukost · 5 min</small>Overnight oats med bär</b><span>430 kcal</span></div>
<div><b><small>Lunch · 15 min</small>Kycklingsallad med fetaost</b><span>420 kcal</span></div>
<div><b><small>Middag · 25 min</small>Laxbowl med ris</b><span>590 kcal</span></div>
<div><b><small>Efter pass · 3 min</small>Proteinshake efter passet</b><span>400 kcal</span></div>
<div><b><small>Mellanmål · 3 min</small>Grekisk yoghurt med nötter</b><span>290 kcal</span></div>
</div></div>"""

SCREEN_STAT = """<div><div class="ph-title">Statistik</div></div>
<div class="ph-tiles"><div><b>24</b>loggade dagar</div><div><b>2 480</b>snitt kcal/dag</div><div><b>138</b>snitt protein (g)</div></div>
<div class="ph-card"><div class="ph-eyebrow">Personbästa per övning</div>
<div class="ph-meals"><div><b>Knäböj</b><span>60 kg</span></div><div><b>Höftlyft</b><span>80 kg</span></div><div><b>Rumänsk marklyft</b><span>55 kg</span></div><div><b>Axelpress</b><span>22,5 kg</span></div></div></div>
<div class="ph-card"><div class="ph-eyebrow">Vikt</div>
<div class="ph-wbars"><i style="--h:52"></i><i style="--h:56"></i><i style="--h:60"></i><i style="--h:63"></i><i style="--h:70"></i><i style="--h:74"></i><i style="--h:82"></i><i style="--h:90"></i></div></div>"""

SCREEN_PROFIL = """<div><div class="ph-title">Din profil</div><div class="ph-sub">63 kg · 167 cm · 28 år</div></div>
<div class="ph-card"><div class="ph-eyebrow">Bildbibliotek</div><div class="ph-photos"><i></i><i></i><i></i><i></i></div></div>
<div class="ph-card"><div class="ph-eyebrow">Ditt mål</div>
<div class="ph-goals"><div>Gå ner i vikt<span>↓</span></div><div class="sel">Bygga muskler<span>△</span></div><div>Gå upp i vikt<span>↑</span></div><div>Rörlighet &amp; styrka<span>∿</span></div><div>Behålla &amp; må bra<span>○</span></div></div></div>"""


# Real screens from the new app replace the drawn mock-ups.
def shot(name, alt=""):
    return '<img class="shot" src="assets/app/%s.webp" alt="%s" loading="lazy" decoding="async">' % (name, alt)

SCREEN_HEM, SCREEN_TRAIN, SCREEN_KOST, SCREEN_CYKEL = shot("idag"), shot("pass"), shot("kost"), shot("cykel")
SCREEN_RECEPT, SCREEN_STAT, SCREEN_PROFIL = shot("recept"), shot("jag"), shot("jag")
TABS += [("Idag", '<path d="M12 20.3s-7.6-4.5-7.6-10.1A4.3 4.3 0 0 1 12 7.6a4.3 4.3 0 0 1 7.6 2.6c0 5.6-7.6 10.1-7.6 10.1z"/>'), ("Jag", '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>')]

def gallery(items):
    """A sideways row of phones, each with a real screen and a caption."""
    return '<div class="gallery rv">%s</div>' % "".join(
        '<figure>%s<figcaption><b>%s</b><span>%s</span></figcaption></figure>' % (phone(shot(n), ""), t, d) for n, t, d in items)

GALLERY = gallery([("meny", "Veckomeny", "Välj dag, se kalorier och protein, flytta rätter."), ("snabbmeny", "Snabbmeny", "Ett förslag på tio sekunder. Byt det du inte vill ha."),
                   ("klocka", "Klocka", "Statiska övningar räknas i sekunder."), ("byt", "Byt övning", "Tre likvärdiga alternativ för samma muskel."),
                   ("vecka", "Veckan som gick", "Vad du gjorde och ett förslag till nästa vecka."), ("hamtmat", "Hämtmat", "Rätter från vanliga ställen, med ungefärliga värden."),
                   ("receptsida", "Recept", "Bocka av ingredienser och svep mellan stegen."), ("ovningar", "Övningar", "Samlingar, favoriter och ditt bästa lyft.")])

def phone_live(screens):
    """The hero phone: every tab is a button that swaps the screen."""
    apps = "".join('<div class="app" data-screen="%s"%s>%s</div>' % (n, "" if i == 0 else " hidden", h) for i, (n, h) in enumerate(screens))
    icon = dict(TABS)
    tabs = "".join('<button type="button" role="tab" data-tab="%s" aria-selected="%s"%s><svg viewBox="0 0 24 24" aria-hidden="true">%s</svg>%s</button>'
                   % (n, "true" if i == 0 else "false", ' class="on"' if i == 0 else "", icon[n], n) for i, (n, _) in enumerate(screens))
    return ('<div class="phone live"><div class="screen">%s%s<div class="tabbar" role="tablist" aria-label="Appens flikar">%s</div></div></div>'
            '<span class="phone-hint">Tryck på flikarna och bläddra i appen</span>') % (STATUS, apps, tabs)


CURVE = """<svg class="curve" viewBox="0 0 1000 300" role="img" aria-label="Föreslagen träningsintensitet över en 28-dagarscykel: låg under mens, högst i follikelfasen och vid ägglossning, jämn i lutealfasen.">
<defs><linearGradient id="cg" x1="40" x2="960" y1="0" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#E08A9E"/><stop offset=".16" stop-color="#E08A9E"/><stop offset=".3" stop-color="#9CC7AC"/><stop offset=".42" stop-color="#9CC7AC"/><stop offset=".5" stop-color="#E2BB8D"/><stop offset=".56" stop-color="#E2BB8D"/><stop offset=".7" stop-color="#B5A6DC"/><stop offset="1" stop-color="#B5A6DC"/></linearGradient>
<linearGradient id="ca" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="var(--flood)" stop-opacity=".2"/><stop offset="1" stop-color="var(--flood)" stop-opacity="0"/></linearGradient><linearGradient id="fadeG" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="fadeM" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="300"><rect x="0" y="0" width="1000" height="252" fill="url(#fadeG)"/></mask></defs>
<line class="grid" x1="40" x2="960" y1="250" y2="250"/><line class="grid" x1="40" x2="960" y1="150" y2="150"/><line class="grid" x1="40" x2="960" y1="50" y2="50"/>
<g class="seps"><line x1="195" x2="195" y1="30" y2="250"/><line x1="430" x2="430" y1="30" y2="250"/><line x1="532" x2="532" y1="30" y2="250"/></g><g class="bands" mask="url(#fadeM)"><rect x="40" y="20" width="153" height="230" rx="14" fill="#E08A9E"/><rect x="197" y="20" width="231" height="230" rx="14" fill="#9CC7AC"/><rect x="432" y="20" width="98" height="230" rx="14" fill="#E2BB8D"/><rect x="534" y="20" width="426" height="230" rx="14" fill="#B7A9DC"/></g><g class="blabels"><text x="54" y="44">Mens</text><text x="211" y="44">Follikelfas</text><text x="481" y="44" text-anchor="middle">Ägglossning</text><text x="620" y="44">Lutealfas</text></g><g class="days"><circle class="dd" cx="40.0" cy="262" r="1.7"/><circle class="dd" cx="74.1" cy="262" r="1.7"/><circle class="dd" cx="108.1" cy="262" r="1.7"/><circle class="dd" cx="142.2" cy="262" r="1.7"/><circle class="dd" cx="176.3" cy="262" r="1.7"/><circle class="dd" cx="210.4" cy="262" r="1.7"/><circle class="dd" cx="244.4" cy="262" r="1.7"/><circle class="dd" cx="278.5" cy="262" r="1.7"/><circle class="dd" cx="312.6" cy="262" r="1.7"/><circle class="dd" cx="346.7" cy="262" r="1.7"/><circle class="dd" cx="380.7" cy="262" r="1.7"/><circle class="dd" cx="414.8" cy="262" r="1.7"/><circle class="dd" cx="448.9" cy="262" r="1.7"/><circle class="dd" cx="483.0" cy="262" r="1.7"/><circle class="dd" cx="517.0" cy="262" r="1.7"/><circle class="dd" cx="551.1" cy="262" r="1.7"/><circle class="dd" cx="585.2" cy="262" r="1.7"/><circle class="dd" cx="619.3" cy="262" r="1.7"/><circle class="dd" cx="653.3" cy="262" r="1.7"/><circle class="dd" cx="687.4" cy="262" r="1.7"/><circle class="dd" cx="721.5" cy="262" r="1.7"/><circle class="dd" cx="755.6" cy="262" r="1.7"/><circle class="dd" cx="789.6" cy="262" r="1.7"/><circle class="dd" cx="823.7" cy="262" r="1.7"/><circle class="dd" cx="857.8" cy="262" r="1.7"/><circle class="dd" cx="891.9" cy="262" r="1.7"/><circle class="dd" cx="925.9" cy="262" r="1.7"/><circle class="dd" cx="960.0" cy="262" r="1.7"/></g><path class="area" id="curveArea" d="" mask="url(#fadeM)"/><path class="line" id="curveLine" d=""/>
<line class="rule" id="curveRule" x1="0" x2="0" y1="0" y2="250"/><circle class="rider" id="curveDot" r="9" cx="0" cy="0"/>
<text class="ax" x="40" y="284">Dag 1</text><text class="ax" x="500" y="284" text-anchor="middle">Dag 14</text><text class="ax" x="960" y="284" text-anchor="end">Dag 28</text></svg>
<div class="phase-tabs" role="group" aria-label="Välj fas">
<button class="phase-tab" data-p="menstruation" style="--c:var(--mens-flood)" aria-pressed="false"><small>Dag 1–5</small><b>Menstruation</b></button>
<button class="phase-tab" data-p="follikel" style="--c:var(--sage-flood)" aria-pressed="true"><small>Dag 6–12</small><b>Follikelfas</b></button>
<button class="phase-tab" data-p="agglossning" style="--c:var(--sand-flood)" aria-pressed="false"><small>Dag 13–15</small><b>Ägglossning</b></button>
<button class="phase-tab" data-p="luteal" style="--c:var(--lav-flood)" aria-pressed="false"><small>Dag 16–28</small><b>Lutealfas</b></button></div>
<div class="phase-panel" aria-live="polite"><div><h3 data-out="lead">Bygg styrka — din starkaste fas</h3>
<p data-out="why">Stigande östrogen ger mer kraft och snabbare återhämtning. Perfekt för progressiv överbelastning och att slå rekord.</p></div>
<div class="intensity"><span class="label">Föreslagen intensitet</span><span class="num"><span data-out="intensity">100</span><sup>%</sup></span><div class="meter"><i data-out="meter"></i></div></div></div>"""

RULER = """<div class="ruler" aria-hidden="true"><span class="label">Dag <span data-out="day2">09</span> / 28</span>
<div class="ticks" id="ticks"><span class="mark" id="mark"></span></div><span class="label" data-out="label">Follikelfas</span></div>"""

CTA = """<div class="hero-pad" style="padding-top:0"><div class="final rv">
<p class="label">Gratis att komma igång</p><h2>Hitta din <em>rytm.</em></h2>
<p class="lede">Skapa ett konto, välj ditt mål och logga din cykel. Sedan sköter planen sig själv.</p>
<a class="btn" href="%s">Skapa konto <i aria-hidden="true">→</i></a></div></div>""" % APP

def phone_story(screens):
    """Sticky phone for the scroll story: the page swaps its screen as each step comes into view."""
    apps = "".join('<div class="app" data-screen="%s"%s>%s</div>' % (n, "" if i == 0 else " hidden", h) for i, (n, h) in enumerate(screens))
    tabs = "".join('<span data-tab="%s"><svg viewBox="0 0 24 24">%s</svg>%s</span>' % (n, p, n) for n, p in TABS)
    return '<div class="phone" aria-hidden="true"><div class="screen">%s%s<div class="tabbar">%s</div></div></div>' % (STATUS, apps, tabs)


CTA_HOME = """<div class="hero-pad" style="padding-top:0"><div class="final has-phone rv">
<p class="label">Gratis att komma igång</p><h2>Hitta din <em>rytm.</em></h2>
<p class="lede">Skapa ett konto, välj ditt mål och logga din cykel. Sedan sköter planen sig själv.</p>
<a class="btn" href="%s">Skapa konto <i aria-hidden="true">→</i></a>
<div class="final-phone">%s</div></div></div>""" % (APP, phone(SCREEN_HEM.replace(' id="kcalTop"', ""), "Hem"))

BLOCKS = {
    "CTA_HOME": CTA_HOME,
    "PHONE_STORY": phone_story([("Cykel", SCREEN_CYKEL), ("Träning", SCREEN_TRAIN), ("Kost", SCREEN_KOST), ("Statistik", SCREEN_STAT)]),
    "PHONE_STAT": phone(SCREEN_STAT, "Statistik"),
    "PHONE_APP": phone_live([("Idag", shot("idag", "Startsidan i Rytm med dagens fas och pass")), ("Träning", shot("traning", "Träningsfliken med dagens pass")), ("Kost", shot("kost", "Kostdagboken med energi och vad som är kvar idag")), ("Cykel", shot("cykel", "Cykelkalendern med de fyra faserna")), ("Jag", shot("jag", "Statistik med volym och personbästa"))]), "GALLERY": GALLERY, "PHONE_TRAIN": phone(SCREEN_TRAIN, "Träning"),
    "PHONE_MAN": phone(shot("man", "Mansversionen av Rytm: blå, med frågor om dagsform i stället för cykel"), "Idag"),
    "PHONE_KOST": phone(SCREEN_KOST, "Kost"), "PHONE_CYKEL": phone(SCREEN_CYKEL, "Cykel"),
    "CURVE": CURVE, "RULER": RULER, "CTA": CTA, "APP": APP,
}


def nav(active, name="index"):
    links = "".join('<a href="%s.html"%s>%s</a>' % (k, ' aria-current="page"' if k == active else "", t) for k, t in NAV)
    return ('<header class="nav"><a class="logo" href="index.html" aria-label="Rytm, startsidan">rytm</a>'
            '<nav class="nav-links" id="menu" aria-label="Huvudmeny">%s</nav>'
            '<div class="nav-cta"><a class="lang" href="en/%s.html" lang="en">English</a><a class="btn small" href="%s">Öppna appen</a>'
            '<button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu">Meny</button></div></header>') % (links, name, APP)


FOOTER = """<footer><div class="wrap">
<div class="foot-grid">
<div><a class="logo" href="index.html">rytm</a><p>Träning och kost i takt med din cykel. Byggd i Sverige.</p><p class="social"><a href="https://www.facebook.com/share/1EuusvxUTf/?mibextid=wwXIfr" target="_blank" rel="noopener noreferrer" aria-label="Rytm på Facebook"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.6 20.5v-7.2h2.5l.4-2.9h-2.900V8.600c0-.900.300-1.500 1.600-1.500h1.500V4.500c-.300 0-1.200-.100-2.200-.100-2.300 0-3.800 1.400-3.800 3.900v2.100H8.200v2.900h2.500v7.200z" fill="currentColor"/></svg></a><a href="https://www.tiktok.com/@rytmstudio" target="_blank" rel="noopener noreferrer" aria-label="Rytm på TikTok"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M13.8 4v9.600a3.400 3.400 0 1 1-2.900-3.360"/><path d="M13.800 4c.400 2.400 1.900 3.900 4.200 4.200"/></svg></a></p></div>
<div class="foot-col"><span class="label">Produkt</span><a href="appen.html">Appen</a><a href="cykeln.html">Cykeln</a><a href="mal.html">Mål</a><a href="pris.html">Pris</a><a href="%s">Öppna appen</a></div>
<div class="foot-col"><span class="label">Rytm</span><a href="om.html">Om oss</a><a href="kunskap.html">Kunskapsbank</a><a href="fragor.html">Vanliga frågor</a><a href="om.html#kontakt">Kontakt</a></div>
<div class="foot-col"><span class="label">Juridik</span><a href="din-data.html">Din data</a><a href="integritet.html">Integritetspolicy</a><a href="villkor.html">Allmänna villkor</a><button type="button" class="foot-btn" data-kakor>Kakor</button></div>
</div>
<div class="foot-base"><span>© 2026 Rytm · rytmstudio.se</span><span>Rytm är ett träningsverktyg och ersätter inte sjukvård eller medicinsk rådgivning.</span></div>
</div></footer>""" % APP

HEAD = """<!DOCTYPE html>
<html lang="sv">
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
<link rel="alternate" hreflang="sv" href="{url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Rytm">
<meta property="og:locale" content="sv_SE">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://rytmstudio.se/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="icon" type="image/png" sizes="32x32" href="assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="48x48" href="assets/favicon-48.png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
{jsonld}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400;1,500&family=DM+Sans:wght@300;400;500&display=swap">
<link rel="stylesheet" href="assets/site.css">
</head>
<body {battr}>
"""


def slug(text):
    t = text.lower()
    for a, b in (("å", "a"), ("ä", "a"), ("ö", "o")):
        t = t.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def legal(name, label, heading):
    """Policy text is kept verbatim in src/legal; this only adds anchors and a contents list."""
    text = (ROOT / "src/legal" / (name + ".html")).read_text(encoding="utf8")
    toc = []

    def anchor(m):
        toc.append((slug(m.group(1)), m.group(1)))
        return '<h2 id="%s">%s</h2>' % toc[-1]

    text = re.sub(r"<h2>(.*?)</h2>", anchor, text)
    hero = '<div class="sub-head"><p class="label">%s</p><h1>%s</h1></div>' % (label, heading)
    body = ('<section><div class="wrap legal"><nav class="toc" aria-label="Innehåll"><span class="label">Innehåll</span>%s</nav>'
            '<article class="prose">%s</article></div></section>') % ("".join('<a href="#%s">%s</a>' % t for t in toc), text)
    return hero, body


def strip(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html)).replace("&amp;", "&").strip()


def jsonld(name, url, title, desc, page_html):
    """Structured data so search engines and AI assistants can read the page as facts."""
    import json
    org = {"@type": "Organization", "@id": BASE + "/#org", "name": "Rytm", "url": BASE + "/", "email": "rytmstudio@hotmail.com"}
    graph = [org, {"@type": "WebPage", "@id": url, "url": url, "name": title, "description": desc, "inLanguage": "sv-SE", "isPartOf": {"@id": BASE + "/#site"}}]
    if name == "index":
        graph += [
            {"@type": "WebSite", "@id": BASE + "/#site", "url": BASE + "/", "name": "Rytm", "inLanguage": "sv-SE", "publisher": {"@id": BASE + "/#org"}},
            {"@type": "WebApplication", "@id": BASE + "/#app", "name": "Rytm", "url": APP, "applicationCategory": "HealthApplication",
             "operatingSystem": "Webbläsare (iOS, Android, dator)", "inLanguage": "sv-SE", "publisher": {"@id": BASE + "/#org"},
             "description": "Träningsapp som anpassar veckans pass efter menscykelns faser och räknar kalorier, makron och vatten efter ditt mål.",
             "offers": {"@type": "Offer", "price": "0", "priceCurrency": "SEK"},
             "featureList": ["Veckoplan efter menscykelns fyra faser", "269 övningar med steg-för-steg-guide", "11 färdiga träningsprogram", "Egna pass och program",
                             "Kalorier och makron efter mål", "Matloggning med sökning bland livsmedel", "355 recept med uträknade makron", "Veckomeny med inköpslista", "Restaurang- och hämtmatsrätter med näringsvärden",
                             "Statistik och personbästa per övning", "Bildbibliotek", "Vattenlogg"]},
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
UPDATED = ("2026-11-29", "29 november 2026")
# slug, phase colour, kicker, h1, lede, meta description, search title, minutes
ARTICLES = [
    ("trana-under-mens", "var(--mens)", "Menstruation", "Träna under mens: <em>går det, och hur hårt?</em>",
     "Vad forskningen säger om att träna när du har mens, om det hjälper mot mensvärk och hur du anpassar passet.",
     "Kan man träna när man har mens? Ja. Här är vad forskningen säger om prestation, mensvärk och järn, och hur du anpassar passet.",
     "Träna under mens: går det, och hur hårt? | Rytm", 4),
    ("trana-i-follikelfasen", "var(--sage)", "Follikelfas", "Träna i follikelfasen: <em>är du starkast då?</em>",
     "Dagarna efter mensen beskrivs ofta som cykelns starkaste. Här är vad som stämmer och hur du använder fasen.",
     "Är man starkast i follikelfasen? En svensk studie tyder på det, men forskningen är inte enig. Så använder du fasen i din träning.",
     "Träna i follikelfasen: är du starkast då? | Rytm", 3),
    ("trana-vid-agglossning", "var(--sand)", "Ägglossning", "Träna vid ägglossning: <em>toppform och knän.</em>",
     "Många känner sig starka runt ägglossningen. Här är vad forskningen säger om prestation och varför uppvärmningen spelar roll.",
     "Hur ska man träna vid ägglossning? Vad forskningen säger om styrka och knäleder, och varför du bör värma upp ordentligt.",
     "Träna vid ägglossning: toppform och knän | Rytm", 3),
    ("trana-i-lutealfasen", "var(--lav)", "Lutealfas", "Träna i lutealfasen: <em>PMS, hunger och jämn träning.</em>",
     "Tiden före mens kan kännas tung. Här är vad som faktiskt händer med styrka, hunger och ork, och hur du lägger upp träningen.",
     "Hur tränar man i lutealfasen och före mens? Om PMS, varför du är hungrigare och hur du anpassar träningen.",
     "Träna i lutealfasen: PMS, hunger och träning före mens | Rytm", 4),
    ("forskning-traning-menscykeln", "var(--accent)", "Forskningen", "Vad säger forskningen om <em>att träna efter menscykeln?</em>",
     "En genomgång av de största sammanställningarna, påstående för påstående, och vad det betyder för din träning.",
     "Fungerar det att träna efter menscykeln? En genomgång av forskningen, påstående för påstående, med källor.",
     "Träna efter menscykeln: vad säger forskningen? | Rytm", 4),
]
REVIEW = ('<p class="review">Texten är skriven av Rytm utifrån källorna ovan och uppdaterades %s. Den är inte granskad av läkare och ersätter inte vård. '
          'Har du besvär, kontakta vården eller läs mer på 1177.</p>') % UPDATED[1]


def article_list():
    rows = "".join('<a class="art-row rv" href="%s.html" style="--c:%s"><span class="label"><span class="dot"></span>%s · %d min</span>'
                   '<b>%s</b><span class="desc">%s</span><span class="go" aria-hidden="true">→</span></a>'
                   % (slug_, col, kick, mins, strip(h1), lede) for slug_, col, kick, h1, lede, _d, _t, mins in ARTICLES)
    return '<div class="art-list">%s</div>' % rows


BLOCKS["ARTICLE_LIST"] = article_list()


def render(name, title, desc, hero_cls, battr, active, hero, body, ld):
    url = BASE + "/" + ("" if name == "index" else name)
    page = (HEAD.format(title=title, desc=desc, battr=battr, url=url, jsonld=ld, en_url=BASE + "/en/" + ("" if name == "index" else name))
            + '<div class="progress" aria-hidden="true"><i></i></div>\n<main id="top">\n<div class="hero-pad"><div class="hero %s" id="hero">\n%s\n%s\n</div></div>\n%s\n</main>\n%s\n'
            % (hero_cls, nav(active, name), hero.strip(), body.strip(), FOOTER)
            + '<a class="float-cta" href="%s">Öppna appen <i aria-hidden="true">→</i></a>\n<script src="assets/site.js"></script>\n</body>\n</html>\n' % APP)
    for key, val in BLOCKS.items():
        page = page.replace("{{%s}}" % key, val)
    left = re.findall(r"\{\{\w+\}\}", page)
    assert not left, (name, left)
    (ROOT / (name + ".html")).write_text(page, encoding="utf8")
    print("built", name + ".html", len(page))


def build_article(idx):
    import json
    slug_, col, kick, h1, lede, desc, title, mins = ARTICLES[idx]
    url = BASE + "/" + slug_
    text = (ROOT / "src/kunskap" / (slug_ + ".html")).read_text(encoding="utf8")
    toc = []

    def anchor(m):
        toc.append((slug(m.group(1)), m.group(1)))
        return '<h2 id="%s">%s</h2>' % toc[-1]

    text = re.sub(r"<h2>(.*?)</h2>", anchor, text)
    toc.append(("kallor", "Källor"))
    prev_, next_ = ARTICLES[idx - 1], ARTICLES[(idx + 1) % len(ARTICLES)]
    hero = ('<div class="sub-head"><p class="label"><a href="kunskap.html">Kunskapsbank</a> · %s</p><h1>%s</h1><p class="lede">%s</p>'
            '<p class="meta"><time datetime="%s">Uppdaterad %s</time> · %d min läsning · Av Rytm</p></div>') % (kick, h1, lede, UPDATED[0], UPDATED[1], mins)
    body = ('<section><div class="wrap legal"><nav class="toc" aria-label="Innehåll"><span class="label">Innehåll</span>%s'
            '<a class="toc-app" href="%s">Prova i appen →</a></nav>'
            '<article class="prose" style="--c:%s">%s%s</article></div></section>'
            '<section class="pt0"><div class="wrap art-nav">'
            '<a href="%s.html"><span class="label">← Föregående</span><b>%s</b></a>'
            '<a href="%s.html"><span class="label">Nästa →</span><b>%s</b></a></div></section>{{CTA}}'
            ) % ("".join('<a href="#%s">%s</a>' % t for t in toc), APP, col, text, REVIEW,
                 prev_[0], strip(prev_[3]), next_[0], strip(next_[3]))
    org = {"@type": "Organization", "@id": BASE + "/#org", "name": "Rytm", "url": BASE + "/", "email": "rytmstudio@hotmail.com"}
    graph = [org,
             {"@type": "Article", "@id": url + "#article", "headline": strip(h1), "description": desc, "inLanguage": "sv-SE",
              "datePublished": UPDATED[0], "dateModified": UPDATED[0], "author": {"@id": BASE + "/#org"}, "publisher": {"@id": BASE + "/#org"},
              "mainEntityOfPage": url, "image": BASE + "/assets/og.png",
              "citation": re.findall(r'<li id="k\d+">.*?<a href="([^"]+)"', text)},
             {"@type": "BreadcrumbList", "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "Rytm", "item": BASE + "/"},
                 {"@type": "ListItem", "position": 2, "name": "Kunskapsbank", "item": BASE + "/kunskap"},
                 {"@type": "ListItem", "position": 3, "name": strip(h1), "item": url}]}]
    faqs = re.findall(r'<details[^>]*><summary>(.*?)</summary><div class="a">(.*?)</div></details>', text, re.S)
    if faqs:
        graph.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in faqs]})
    ld = '<script type="application/ld+json">%s</script>' % json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    render(slug_, title, desc, "sub", "", "kunskap", hero, body, ld)


def extras():
    urls = [BASE + "/"] + [BASE + "/" + n for n in PAGES if n != "index"] + [BASE + "/" + a[0] for a in ARTICLES]
    urls += [u.replace(BASE, BASE + "/en", 1) for u in urls]  # the English twins built by build_en.py
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n'
                                      % "\n".join("  <url><loc>%s</loc></url>" % u for u in urls), encoding="utf8")
    (ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % BASE, encoding="utf8")
    arts = "\n".join("- [%s](%s/%s): %s" % (strip(a[3]), BASE, a[0], a[5]) for a in ARTICLES)
    (ROOT / "llms.txt").write_text((ROOT / "src/llms.txt").read_text(encoding="utf8").replace("{{ARTICLES}}", arts), encoding="utf8")
    print("built sitemap.xml, robots.txt, llms.txt")


def build():
    for name, (title, desc, hero_cls, battr, active) in PAGES.items():
        if name == "integritet":
            hero, body = legal(name, "Integritet", "Integritets&shy;policy")
        elif name == "villkor":
            hero, body = legal(name, "Villkor", "Allmänna villkor")
        else:
            hero, body = (ROOT / "src/pages" / (name + ".html")).read_text(encoding="utf8").split("<!--BODY-->")
        title = SEO_TITLE[name]
        url = BASE + "/" + ("" if name == "index" else name)
        render(name, title, desc, hero_cls, battr, active, hero, body, jsonld(name, url, title, desc, body))
    for i in range(len(ARTICLES)):
        build_article(i)
    extras()


if __name__ == "__main__":
    build()
