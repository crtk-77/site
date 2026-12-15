#!/usr/bin/env python3
"""Builds the static TAIC Center (TAICC) site.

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
# Cache-busting version for CSS/JS: changes whenever their content changes
import hashlib
ASSET_V = hashlib.md5(b"".join((ROOT / f).read_bytes() for f in ("assets/css/style.css", "assets/js/main.js"))).hexdigest()[:8]

def favicon_v():
    return hashlib.md5(favicon_svg().encode()).hexdigest()[:8]


# Color themes. THEME picks one; the page, the logo and the favicon all follow it.
THEMES = {
    "navy":     {"primary": "#13294B", "deep": "#0B1A33", "accent": "#4F7CAC", "soft": "#E9EEF4"},
    "burgundy": {"primary": "#6B1A35", "deep": "#3B0D1D", "accent": "#A33A5C", "soft": "#F5ECEF"},
    "navy-burgundy": {"primary": "#13294B", "deep": "#0B1A33", "accent": "#8E2043", "soft": "#F3ECEF"},
}
import os
THEME = THEMES[os.environ.get("TAIC_THEME", "burgundy")]
NAVY = THEME["primary"]
CYAN = THEME["accent"]
WHITE = "#FFFFFF"


# --------------------------------------------------------------------------
# Logo "TAICC": heavy T A I C, and the last C is the mark:
# a C of two segments with an accent circle in its opening.
# --------------------------------------------------------------------------
def _ring(cx, cy, gap_center, gap_half, r_out=50, r_in=31):
    a1, a2 = math.radians(gap_center + gap_half), math.radians(gap_center - gap_half)
    p = lambda r, a: f"{cx + r * math.cos(a):.2f} {cy - r * math.sin(a):.2f}"
    return (f"M{p(r_out, a1)}A{r_out} {r_out} 0 1 0 {p(r_out, a2)}"
            f"L{p(r_in, a2)}A{r_in} {r_in} 0 1 1 {p(r_in, a1)}Z")


def _segment(cx, cy, a_from, a_to, r_out=50, r_in=31):
    """A piece of a thick ring between two angles (degrees, counter-clockwise)."""
    p = lambda r, a: f"{cx + r * math.cos(math.radians(a)):.2f} {cy - r * math.sin(math.radians(a)):.2f}"
    large = 1 if (a_to - a_from) % 360 > 180 else 0
    return (f"M{p(r_out, a_from)}A{r_out} {r_out} 0 {large} 0 {p(r_out, a_to)}"
            f"L{p(r_in, a_to)}A{r_in} {r_in} 0 {large} 1 {p(r_in, a_from)}Z")


def mark_parts(ink, accent, x=0):
    """The mark in a 100x100 box starting at x: a C of two segments
    (a short upper one in the accent color) with an accent circle in its opening."""
    cx, cy = x + 50, 50
    return (f'<path fill="{accent}" d="{_segment(cx, cy, 36, 104)}"/>'
            f'<path fill="{ink}" d="{_segment(cx, cy, 114, 324)}"/>'
            f'<circle cx="{cx + 42}" cy="{cy}" r="8.5" fill="{accent}"/>')


def favicon_svg():
    """Dark mark on a transparent background; turns white in dark browser themes so it stays visible."""
    style = (f'<style>@media (prefers-color-scheme: dark){{[fill="{NAVY}"]{{fill:#fff}}}}</style>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 104 104">{style}{mark_parts(NAVY, CYAN)}</svg>'


LETTERS = ('<path d="M0 0H66V18H42V100H24V18H0Z"/>'
           '<path fill-rule="evenodd" d="M72 100L98 0H120L146 100H127L121.5 79H96.5L91 100ZM101 62H117L109 30Z"/>'
           '<path d="M154 0H172V100H154Z"/>')


def logo_svg(ink=NAVY, accent=CYAN, title="TAIC Center"):
    plain_c = f'<path d="{_ring(232, 50, 0, 36)}"/>'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 386 104" role="img" aria-label="{escape(title)}">'
        f'<title>{escape(title)}</title><g fill="{ink}">{LETTERS}{plain_c}</g>{mark_parts(ink, accent, 282)}</svg>'
    )


def mark_svg(ink=NAVY, accent=CYAN, bg=None):
    rect = f'<rect x="-8" y="-8" width="116" height="116" rx="18" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-8 -8 116 116">{rect}{mark_parts(ink, accent)}</svg>'


# --------------------------------------------------------------------------
# Small line icons for the sport & community cards
# --------------------------------------------------------------------------
ICONS = {
    "golf": '<path d="M14 42V6l16 7-16 7"/><ellipse cx="20" cy="42" rx="12" ry="3"/><circle cx="33" cy="36" r="2.5"/>',
    "basketball": '<circle cx="24" cy="24" r="17"/><path d="M7 24h34M24 7v34M12 12c6 5 6 19 0 24M36 12c-6 5-6 19 0 24"/>',
    "archery": '<circle cx="24" cy="24" r="17"/><circle cx="24" cy="24" r="10"/><circle cx="24" cy="24" r="3"/><path d="M24 24 42 6M36 6h6v6"/>',
    "jiujitsu": '<path d="M6 20h36v8H6z"/><path d="M20 28l-6 14M28 28l6 14"/><path d="M20 20v8h8v-8"/>',
    "pin": '<path d="M24 43s13-12.5 13-23a13 13 0 0 0-26 0c0 10.5 13 23 13 23z"/><circle cx="24" cy="20" r="4.5"/>',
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


def hero_art():
    """Concentric arcs echoing the C of the logo, with the accent circle in the opening."""
    arcs = []
    for i, r in enumerate(range(90, 300, 30)):
        a1, a2 = math.radians(40), math.radians(-40)
        x1, y1 = 300 + r * math.cos(a1), 300 - r * math.sin(a1)
        x2, y2 = 300 + r * math.cos(a2), 300 - r * math.sin(a2)
        arcs.append(f'<path d="M{x1:.1f} {y1:.1f}A{r} {r} 0 1 0 {x2:.1f} {y2:.1f}" '
                    f'stroke="var(--primary)" stroke-opacity="{0.10 + 0.03 * i:.2f}" stroke-width="{1.5 if i % 2 else 3}"/>')
    return "".join(arcs) + '<circle cx="490" cy="300" r="26" fill="var(--accent)"/>'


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
        f'<article class="card"><span class="card__num">{i + 1:02d}</span>'
        f'<h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></article>'
        for i, x in enumerate(about["cards"])
    )
    dir_cards = "".join(
        f'<article class="dir"><span class="dir__num">{i + 1:02d}</span>'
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
        f'<img src="{prefix}assets/img/{e(p["logo"])}" alt="{e(p["name"])}">'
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
<link rel="icon" href="{prefix}assets/img/favicon.svg?v={favicon_v()}" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Wix+Madefor+Display:wght@400..800&family=Wix+Madefor+Text:wght@400..800&display=swap">
<link rel="stylesheet" href="{prefix}assets/css/style.css?v={ASSET_V}">
<style>:root{{--primary:{THEME["primary"]};--primary-deep:{THEME["deep"]};--accent:{THEME["accent"]};--soft:{THEME["soft"]}}}</style>
</head>
<body>
<header class="header" id="top">
  <div class="container header__inner">
    <a class="brand" href="#top" aria-label="TAIC Center">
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
  <svg class="hero__art" viewBox="0 0 600 600" aria-hidden="true" fill="none">{hero_art()}</svg>
  <div class="container hero__inner">
    <p class="hero__eyebrow">{e(hero["eyebrow"])}</p>
    <h1 class="hero__title">{e(hero["title"])}</h1>
    <ul class="hero__points">{hero_points}</ul>
    <div class="hero__actions">
      <a class="btn btn--primary" href="#directions">{e(hero["cta_primary"])}</a>
      <a class="btn btn--outline" href="#contacts">{e(hero["cta_secondary"])}</a>
    </div>
  </div>
</section>

<section class="section" id="about">
  <div class="container">
    {section_title(about["title"])}
    <div class="about">
      <div class="about__lead">
        <p class="about__slogan">{e(about["slogan"])}</p>
        <div class="about__office">{icon("pin")}<div><span>{e(about["office_label"])}</span><strong>{e(about["office"])}</strong></div></div>
      </div>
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
      <div class="contact__art" aria-hidden="true">{logo_svg(WHITE, CYAN)}</div>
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
    <p class="footer__copy">© {date.today().year} TAIC Center. {e(footer["rights"])}</p>
  </div>
</footer>
<script src="{prefix}assets/js/main.js?v={ASSET_V}" defer></script>
</body>
</html>
"""


def main():
    img = ROOT / "assets" / "img"
    img.mkdir(parents=True, exist_ok=True)
    (img / "logo.svg").write_text(logo_svg(), encoding="utf-8")
    (img / "logo-white.svg").write_text(logo_svg(WHITE, CYAN), encoding="utf-8")
    (img / "favicon.svg").write_text(favicon_svg(), encoding="utf-8")

    ru = json.loads((ROOT / "content" / "ru.json").read_text(encoding="utf-8"))
    en = json.loads((ROOT / "content" / "en.json").read_text(encoding="utf-8"))
    alt = {"ru": "/", "en": "/en/"}
    (ROOT / "index.html").write_text(render(ru, "", "en/", alt), encoding="utf-8")
    (ROOT / "en").mkdir(exist_ok=True)
    (ROOT / "en" / "index.html").write_text(render(en, "../", "../", alt), encoding="utf-8")
    print("Built index.html, en/index.html and logos.")


if __name__ == "__main__":
    main()
