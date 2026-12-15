#!/usr/bin/env python3
"""Makes site/manual.html from MANUAL.md, so the two cannot drift apart.

    python3 tools/make_manual_page.py

Needs the Python package `markdown`.
"""
import os
import re

import markdown

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GITHUB = "https://github.com/retroverse-studios/county-seat/blob/main/"

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>County Seat: the manual</title>
<meta name="description" content="The manual for County Seat, a real-time strategy game for the Atari 2600: how you win, the title and settings, the controls, what each building costs and how the border moves.">
<link rel="canonical" href="https://county-seat.retroverse.studio/manual.html">
<meta name="theme-color" content="#1d1a12">
<link rel="icon" href="assets/icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rye&family=Spectral:ital,wght@0,400;0,700;1,400&display=swap">
<style>
:root { --dusk:#1d1a12; --card:#2a2518; --line:#54482c; --ink:#f3e6c4; --soft:#c4b48c; --gold:#e8c35a;
        --disp:'Rye', Georgia, serif; --body:'Spectral', Georgia, serif; }
* { box-sizing:border-box; }
body { margin:0; background:var(--dusk); color:var(--ink); font:400 1.1rem/1.65 var(--body); }
a { color:var(--gold); }
.wrap { max-width:46rem; margin:0 auto; padding:0 1.25rem; }
.bar { position:sticky; top:0; background:rgba(29,26,18,.94); border-bottom:1px solid var(--line); }
.bar .wrap { display:flex; justify-content:space-between; gap:1rem; padding-top:.55rem; padding-bottom:.55rem; flex-wrap:wrap; }
.bar a { text-decoration:none; }
.brand { font:400 1.3rem var(--disp); }
h1 { font:400 2.3rem/1.15 var(--disp); color:var(--gold); margin:2.2rem 0 .6rem; }
h2 { font:400 1.6rem/1.2 var(--disp); color:var(--gold); margin:2.4rem 0 .5rem; }
table { border-collapse:collapse; width:100%; font-size:1rem; margin:1rem 0; }
th, td { text-align:left; padding:.4rem .8rem .4rem 0; border-bottom:1px solid var(--line); vertical-align:top; }
th { color:var(--soft); }
img { max-width:100%; image-rendering:pixelated; border:3px solid var(--line); }
.shots { display:grid; grid-template-columns:1fr 1fr; gap:1rem; margin:1rem 0; }
footer { margin-top:3rem; border-top:1px solid var(--line); padding:1.4rem 0 2.5rem; color:var(--soft); font-size:.95rem; }
</style>
</head>
<body>
<header class="bar"><div class="wrap">
  <a class="brand" href="./">County Seat</a>
  <a href="./#play">Play it</a>
</div></header>
<div class="wrap">
"""

SHOTS = """<div class="shots">
<img src="assets/title.png" alt="The title: COUNTY in yellow and SEAT in blue, and five lines of options in small letters">
<img src="assets/settings.png" alt="The settings page: FOG ON, SOUND ON, STRIPED and BACK">
</div>
"""

FOOT = """</div>
<footer><div class="wrap">
  County Seat is a <a href="https://2600.retroverse.studio/">RetroVerse Studios</a> game for the Atari 2600, made with the help of generative AI models: <a href="%sAI-USE.md">how</a>.
  Atari and Atari 2600 are trademarks of their owner, which has no part in this.
</div></footer>
</body>
</html>
""" % GITHUB


def main():
    text = open(os.path.join(REPO, "MANUAL.md")).read()
    body = markdown.markdown(text, extensions=["tables"])
    body = re.sub(r'href="([A-Z-]+\.md)"', lambda m: 'href="%s%s"' % (GITHUB, m.group(1)), body)
    body = re.sub(r"(?<![\">])(https://[a-z0-9.]+retroverse\.studio/)(?![\"<])", r'<a href="\1">\1</a>', body)
    body = body.replace("<h2>The controls</h2>", SHOTS + "<h2>The controls</h2>")
    with open(os.path.join(REPO, "site", "manual.html"), "w") as f:
        f.write(HEAD + body + "\n" + FOOT)
    print("site/manual.html")


if __name__ == "__main__":
    main()
