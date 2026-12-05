#!/usr/bin/env python3
"""Builds the static TAIC site.

Texts live in content/ru.json and content/en.json. Edit them, then run:

    python3 build.py

It writes index.html (Russian), en/index.html (English) and the logo files
in assets/img/. Commit the results: GitHub Pages serves them as they are.
"""
import json
import math
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
SITE_URL = "https://taic.center"

# Brand colors (from the ICIE / MKPP palette)
NAVY = "#1D3176"
CYAN = "#00A3E2"
WHITE = "#FFFFFF"
SQUARE_COLORS = ["#00A3E2", "#99C2E9", "#5E388E", "#3560AA", "#1D3176", "#00A3E2"]


# --------------------------------------------------------------------------
# Logo: T A I + a heavy "C" with a globe inside and a person in its opening,
# pointing at the globe (as on the original badge slide).
# --------------------------------------------------------------------------
def _ring_c(cx, cy, r_out, r_in, gap_deg):
    a = math.radians(gap_deg)
    ox, oy = r_out * math.cos(a), r_out * math.sin(a)
    ix, iy = r_in * math.cos(a), r_in * math.sin(a)
    f = lambda v: f"{v:.2f}"
    return (
        f"M{f(cx + ox)} {f(cy - oy)} "
        f"A{r_out} {r_out} 0 1 0 {f(cx + ox)} {f(cy + oy)} "
        f"L{f(cx + ix)} {f(cy + iy)} "
        f"A{r_in} {r_in} 0 1 1 {f(cx + ix)} {f(cy - iy)} Z"
    )


def mark_parts(ink, accent):
    """The C-globe-person mark, drawn around centre (232, 50)."""
    cx, cy, rg = 232, 50, 21
    half = math.sqrt(rg * rg - (rg / 2) ** 2)
    globe = (
        f'<g fill="none" stroke="{ink}" stroke-width="3.4">'
        f'<circle cx="{cx}" cy="{cy}" r="{rg}"/>'
        f'<ellipse cx="{cx}" cy="{cy}" rx="9.5" ry="{rg}"/>'
        f'<path d="M{cx} {cy - rg}V{cy + rg}M{cx - rg} {cy}H{cx + rg}'
        f'M{cx - half:.2f} {cy - rg / 2}H{cx + half:.2f}M{cx - half:.2f} {cy + rg / 2}H{cx + half:.2f}"/>'
        f"</g>"
    )
    person = (
        f'<g fill="none" stroke="{accent}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round">'
        f'<ellipse cx="291" cy="31" rx="7" ry="8.5"/>'
        f'<path d="M302 100V60Q302 47 289 47H259Q255 47 255 51.5Q255 56 259.5 56H280V100"/>'
        f'<path d="M291 72V100"/>'
        f"</g>"
    )
    ring = f'<path fill="{ink}" d="{_ring_c(cx, cy, 50, 32, 38)}"/>'
    return ring + globe + person


def logo_svg(ink=NAVY, accent=CYAN, title="TAIC"):
    letters = (
        f'<g fill="{ink}">'
        '<path d="M0 0H66V18H42V100H24V18H0Z"/>'
        '<path fill-rule="evenodd" d="M72 100L98 0H120L146 100H127L121.5 79H96.5L91 100ZM101 62H117L109 30Z"/>'
        '<path d="M154 0H172V100H154Z"/>'
        "</g>"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 310 104" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title>{letters}{mark_parts(ink, accent)}</svg>"
    )


def mark_svg(ink=NAVY, accent=CYAN, bg=None):
    rect = f'<rect x="178" y="-6" width="132" height="112" rx="16" fill="{bg}"/>' if bg else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="178 -6 132 112">'
        f"{rect}{mark_parts(ink, accent)}</svg>"
    )


# --------------------------------------------------------------------------
# Small line icons for the sport & community cards
# --------------------------------------------------------------------------
ICONS = {
    "golf": '<path d="M14 42V6l16 7-16 7"/><ellipse cx="20" cy="42" rx="12" ry="3"/><circle cx="33" cy="36" r="2.5"/>',
    "basketball": '<circle cx="24" cy="24" r="17"/><path d="M7 24h34M24 7v34M12 12c6 5 6 19 0 24M36 12c-6 5-6 19 0 24"/>',
    "archery": '<circle cx="24" cy="24" r="17"/><circle cx="24" cy="24" r="10"/><circle cx="24" cy="24" r="3"/><path d="M24 24 42 6M36 6h6v6"/>',
    "jiujitsu": '<path d="M6 20h36v8H6z"/><path d="M20 28l-6 14M28 28l6 14"/><path d="M20 20v8h8v-8"/>',
    "community": '<circle cx="16" cy="15" r="5"/><circle cx="32" cy="15" r="5"/><path d="M6 38v-6a8 8 0 0 1 16 0v6M26 38v-6a8 8 0 0 1 16 0v6"/>',
}


def icon(name):
    return (
        '<svg class="icon" viewBox="0 0 48 48" aria-hidden="true" fill="none" stroke="currentColor" '
        f'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'
    )


# --------------------------------------------------------------------------
# Page
# --------------------------------------------------------------------------
def e(s):
    return escape(s, quote=True)


def section_title(text, light=False):
    cls = "section-title section-title--light" if light else "section-title"
    return f'<h2 class="{cls}"><span class="section-title__line" aria-hidden="true"></span>{e(text)}</h2>'


def render(c, prefix, other_href, alt_paths):
    lang = c["lang"]
    path_self = alt_paths[lang]
    nav = "".join(f'<li><a href="{h}">{e(t)}</a></li>' for h, t in c["nav"])
    hero = c["hero"]
    about = c["about"]
    dirs = c["directions"]
    mission = c["mission"]
    aud = c["audience"]
    comm = c["community"]
    partners = c["partners"]
    contacts = c["contacts"]
    footer = c["footer"]
    mailto = f'mailto:{contacts["email"]}?subject={quote(contacts["email_subject"])}'

    about_cards = "".join(
        f'<article class="card"><span class="card__num" style="background:{SQUARE_COLORS[i]}">{i + 1}</span>'
        f'<h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></article>'
        for i, x in enumerate(about["cards"])
    )
    dir_cards = "".join(
        f'<article class="dir"><div class="dir__head"><span class="dir__num">{i + 1:02d}/</span>'
        f'<span class="dir__bar" style="background:{SQUARE_COLORS[i]}"></span></div>'
        f'<h3>{e(x["title"])}</h3><p>{e(x["text"])}</p>'
        f'<ul class="tags">{"".join(f"<li>{e(t)}</li>" for t in x["tags"])}</ul></article>'
        for i, x in enumerate(dirs["items"])
    )
    values = "".join(f"<li>{e(v)}</li>" for v in mission["values"])
    aud_points = "".join(f"<li>{e(p)}</li>" for p in aud["points"])
    comm_cards = "".join(
        f'<article class="sport">{icon(x["icon"])}<h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></article>'
        for x in comm["items"]
    )
    partner_items = "".join(
        f'<a class="partner" href="{e(p["url"])}" target="_blank" rel="noopener">'
        f'<img src="{prefix}assets/img/{e(p["logo"])}" alt="{e(p["name"])}" width="233" height="122">'
        f'<span>{e(p["name"])}</span></a>'
        for p in partners["items"]
    )
    hero_points = "".join(f"<li>{e(p)}</li>" for p in hero["points"])
    caption = "<br>".join(e(x) for x in c["logo_caption"])
    hreflang = "".join(
        f'<link rel="alternate" hreflang="{l}" href="{SITE_URL}{p}">' for l, p in alt_paths.items()
    ) + f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}{alt_paths["ru"]}">'

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(c["meta"]["title"])}</title>
<meta name="description" content="{e(c["meta"]["description"])}">
<link rel="canonical" href="{SITE_URL}{path_self}">
{hreflang}
<meta property="og:type" content="website">
<meta property="og:title" content="{e(c["meta"]["title"])}">
<meta property="og:description" content="{e(c["meta"]["description"])}">
<meta property="og:url" content="{SITE_URL}{path_self}">
<meta name="theme-color" content="{NAVY}">
<link rel="icon" href="{prefix}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Wix+Madefor+Display:wght@400..800&family=Wix+Madefor+Text:wght@400..800&display=swap">
<link rel="stylesheet" href="{prefix}assets/css/style.css">
</head>
<body>
<header class="header" id="top">
  <div class="container header__inner">
    <a class="brand" href="#top" aria-label="TAIC">
      <span class="brand__logo">{logo_svg()}</span>
      <span class="brand__caption">{caption}</span>
    </a>
    <nav class="nav" id="nav" aria-label="{e(c["menu_label"])}"><ul>{nav}</ul></nav>
    <a class="lang" href="{other_href}" hreflang="{"en" if lang == "ru" else "ru"}">{e(c["lang_switch"])}</a>
    <button class="burger" type="button" aria-controls="nav" aria-expanded="false" aria-label="{e(c["menu_label"])}"><span></span><span></span><span></span></button>
  </div>
</header>

<main>
<section class="hero">
  <canvas class="hero__globe" aria-hidden="true"></canvas>
  <div class="container hero__inner">
    <p class="hero__eyebrow">{e(hero["eyebrow"])}</p>
    <h1 class="hero__title">{e(hero["title"])}</h1>
    <ul class="hero__points">{hero_points}</ul>
    <div class="hero__actions">
      <a class="btn btn--light" href="#directions">{e(hero["cta_primary"])}</a>
      <a class="btn btn--ghost" href="#contacts">{e(hero["cta_secondary"])}</a>
    </div>
  </div>
</section>

<section class="section" id="about">
  <div class="container">
    {section_title(about["title"])}
    <div class="about">
      <p class="about__slogan">{e(about["slogan"])}</p>
      <div class="about__text">{"".join(f"<p>{e(p)}</p>" for p in about["text"])}<p class="about__note">{e(about["partner_note"])}</p></div>
    </div>
    <div class="cards">{about_cards}</div>
  </div>
</section>

<section class="section section--grey" id="directions">
  <div class="container">
    {section_title(dirs["title"])}
    <p class="section-lead">{e(dirs["lead"])}</p>
    <div class="dirs">{dir_cards}</div>
  </div>
</section>

<section class="section section--dark" id="mission">
  <div class="container mission">
    {section_title(mission["title"], light=True)}
    <div class="mission__body">
      <h3 class="mission__label">{e(mission["mission_label"])}</h3>
      <p class="mission__text">{e(mission["mission"])}</p>
      <h3 class="mission__label">{e(mission["values_label"])}</h3>
      <ul class="mission__values">{values}</ul>
    </div>
  </div>
</section>

<section class="section" id="audience">
  <div class="container">
    {section_title(aud["title"])}
    <div class="audience">
      <p class="audience__text">{e(aud["text"])}</p>
      <ul class="audience__points">{aud_points}</ul>
    </div>
    <div class="callout"><p>{e(aud["callout"])}</p><div class="callout__mark" aria-hidden="true">{mark_svg(WHITE, CYAN)}</div></div>
  </div>
</section>

<section class="section section--grey" id="community">
  <div class="container">
    {section_title(comm["title"])}
    <p class="section-lead">{e(comm["lead"])}</p>
    <div class="sports">{comm_cards}</div>
  </div>
</section>

<section class="section" id="partners">
  <div class="container">
    {section_title(partners["title"])}
    <div class="partners">{partner_items}</div>
  </div>
</section>

<section class="section section--tight" id="contacts">
  <div class="container">
    <div class="contact">
      <div class="contact__art" aria-hidden="true">{mark_svg(WHITE, CYAN)}</div>
      <div class="contact__body">
        <h2 class="contact__title">{e(contacts["title"])}</h2>
        <p>{e(contacts["text"])}</p>
        <a class="btn btn--primary" href="{e(mailto)}">{e(contacts["button"])}</a>
        <a class="contact__email" href="mailto:{e(contacts["email"])}">{e(contacts["email"])}</a>
      </div>
    </div>
  </div>
</section>
</main>

<footer class="footer">
  <div class="container footer__inner">
    <div class="footer__brand">
      <span class="footer__logo">{logo_svg(WHITE, CYAN)}</span>
      <p>{e(footer["org"])}</p>
    </div>
    <div class="footer__contacts">
      <a href="mailto:{e(contacts["email"])}">{e(contacts["email"])}</a>
    </div>
    <p class="footer__copy">© {date.today().year} TAIC. {e(footer["rights"])}</p>
  </div>
</footer>
<script src="{prefix}assets/js/main.js" defer></script>
</body>
</html>
"""


def main():
    img = ROOT / "assets" / "img"
    img.mkdir(parents=True, exist_ok=True)
    (img / "logo.svg").write_text(logo_svg(), encoding="utf-8")
    (img / "logo-white.svg").write_text(logo_svg(WHITE, CYAN), encoding="utf-8")
    (img / "favicon.svg").write_text(mark_svg(WHITE, CYAN, bg=NAVY), encoding="utf-8")

    ru = json.loads((ROOT / "content" / "ru.json").read_text(encoding="utf-8"))
    en = json.loads((ROOT / "content" / "en.json").read_text(encoding="utf-8"))
    alt = {"ru": "/", "en": "/en/"}
    (ROOT / "index.html").write_text(render(ru, "", "en/", alt), encoding="utf-8")
    (ROOT / "en").mkdir(exist_ok=True)
    (ROOT / "en" / "index.html").write_text(render(en, "../", "../", alt), encoding="utf-8")
    print("Built index.html, en/index.html and logos.")


if __name__ == "__main__":
    main()
