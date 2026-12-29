#!/usr/bin/env python3
"""Make the extra things to print or keep: a quick-reference card, a poster
of the ten named lands, wallpapers and the pack-in comic.

    python3 tools/make_extras.py OUT_DIR

Writes, in OUT_DIR:
  county-seat-card-a4.pdf, -letter.pdf   one page to sit by the console
  county-seat-lands.pdf, lands.png       the ten named lands, A3 shape
  wallpaper-2560x1440.jpg                from art/wallpaper.png
  wallpaper-phone-1170x2532.jpg          from art/box.png
  county-seat-comic.pdf, comic-NN.jpg    from art/comic/NN.png and COMIC.md's words
  *-small.jpg                            small ones for the web page
The lands are read from the Python model through game/tools/gen.py, so they
are the cartridge's. All type is set here: the paintings have none. Uses
macOS's HelveticaNeue.ttc through Pillow, as compose_print.py does.
"""
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "game", "tools"))
import compose_print as C       # noqa: E402  (the fonts and colours)
import gen                      # noqa: E402  (the lands)
G = gen.G

INK, PAPER, DIM = C.INK, C.PAPER, C.DIM
YELLOW, RED, BLUE = C.GREEN, C.BRASS, C.RED
font, wrap = C.font, C.wrap
LAND_COL = {G.PLAIN: (196, 178, 120), G.WOOD: (70, 118, 62), G.WATER: (74, 128, 190), G.PRIZE: (196, 178, 120)}


def card(size):
    """The quick-reference card: a page."""
    w, h = size
    img = Image.new("RGB", size, (255, 255, 255))
    d = ImageDraw.Draw(img)
    m = 170
    d.rectangle([0, 0, w, 330], fill=INK)
    d.text((m, 70), "COUNTY SEAT", font=font(150, "Condensed", "Bold"), fill=PAPER)
    d.text((w - m, 150), "QUICK REFERENCE", font=font(44, "Medium"), fill=YELLOW, anchor="rm")
    C.rules(d, 0, w, 290, 10, 16)
    black, grey = (20, 20, 20), (90, 90, 90)
    y = [400]

    def head(t):
        y[0] += 26
        d.text((m, y[0]), t.upper(), font=font(46, "Condensed", "Bold"), fill=black)
        y[0] += 62
        d.line([(m, y[0]), (w - m, y[0])], fill=black, width=3)
        y[0] += 18

    def row(cells, widths, bold=False):
        x = m
        f = font(36, "Bold") if bold else font(36, "Medium")
        deep = 1
        for cell, wd in zip(cells, widths):
            lines = wrap(d, cell, f, wd - 30)
            for k, line in enumerate(lines):
                d.text((x, y[0] + 46 * k), line, font=f, fill=grey if bold else black)
            deep = max(deep, len(lines))
            x += wd
        y[0] += 46 * deep + 14

    def para(t):
        f = font(36, "Medium")
        for line in wrap(d, t, f, w - 2 * m):
            d.text((m, y[0]), line, font=f, fill=black)
            y[0] += 46
        y[0] += 10

    full = w - 2 * m
    head("How you win")
    para("More people than the rival when the white bar at the top runs out, or take the rival's last hall. "
         "Only houses hold people: one for each size. A crossroads you have built on counts as four more.")
    head("Controls")
    ws = [int(full * .36), int(full * .64)]
    row(["Stick", "Move your cursor a lot at a time"], ws)
    row(["Fire, pressed and let go", "Mark the lot for the tool your pointer is on"], ws)
    row(["Fire held, left or right", "Choose the tool: house, shop, works, hall"], ws)
    row(["Fire held, down for a second", "Asks whether you concede"], ws)
    row(["RESET  /  SELECT", "The same game again  /  back to the title"], ws)
    head("What you can build")
    ws = [int(full * .16), int(full * .12), int(full * .52), int(full * .20)]
    row(["Tool", "Price", "What it is for", "Beats"], ws, True)
    row(["House", "$3", "People. Only a house lets you mark the lots beside it", "Shops"], ws)
    row(["Shop", "$5", "$1 a month. Four at most pay, and each needs three houses", "Works"], ws)
    row(["Works", "$8", "Strength in attack. Holds nobody, earns nothing", "Houses"], ws)
    row(["Hall", "$30", "A second hall, on a full-size house of yours", ""], ws)
    para("Wood costs $2 more. You start with $12. A hall pays $2 a month, and so does a crossroads you have built on.")
    head("The border, every two seconds")
    para("For each lot: its strength and its own town's lots round it, against the rival's lots round it. "
         "If the rival's side is greater, the lot changes hands.")
    for t in ("A lot's strength is its size, 1 to 3. It counts double against the kind it beats.",
              "A lot with no chain of its town's lots back to a hall has no strength.",
              "A rally: mark a built lot for the kind it is, pay again, and it is stronger for six seconds.",
              "A taken lot cannot change hands again for six seconds. A taken hall is pulled down."):
        d.rectangle([m, y[0] + 14, m + 16, y[0] + 30], fill=black)
        f = font(36, "Medium")
        for line in wrap(d, t, f, full - 40):
            d.text((m + 40, y[0]), line, font=f, fill=black)
            y[0] += 46
        y[0] += 6
    head("The price of size")
    para("$1 a month for every four built lots over 12 (over 16 in BOOM YEARS). A town that cannot pay is left "
         "with nothing, and nothing in it grows that month. Buildings in the town with fewer people grow twice as fast.")
    head("Settings")
    para("FOG ON: in a one-player game the rival's lots are plain squares, all but its halls. "
         "FILLED lights every line of the picture; use STRIPED if your television flickers.")
    d.text((m, h - 150), "county-seat.retroverse.studio  ·  For the build of 2026-12-29; prices may change.",
           font=font(30, "Medium"), fill=grey)
    assert y[0] < h - 170, y[0]
    return img


def land_picture(n, cell):
    """Land n as the board: plain, wood, water, crossroads and the two halls."""
    g = G.Game(n)
    a, b = gen.sides(g)
    img = Image.new("RGB", (gen.W * cell, gen.H * cell), INK)
    d = ImageDraw.Draw(img)
    for i in range(gen.LOTS):
        x, y = (i % gen.W) * cell, (i // gen.W) * cell
        box = [x + 3, y + 3, x + cell - 4, y + cell - 4]
        d.rectangle(box, fill=LAND_COL[g.land[i]])
        if g.land[i] == G.WOOD:
            for dx in (.3, .7):
                cx, cy = x + cell * dx, y + cell * .5
                d.polygon([(cx, cy - cell * .28), (cx - cell * .16, cy + cell * .2), (cx + cell * .16, cy + cell * .2)],
                          fill=(38, 78, 40))
        if g.land[i] == G.PRIZE:
            d.line([(x + cell * .2, y + cell * .5), (x + cell * .8, y + cell * .5)], fill=INK, width=max(3, cell // 10))
            d.line([(x + cell * .5, y + cell * .2), (x + cell * .5, y + cell * .8)], fill=INK, width=max(3, cell // 10))
        for p, col in ((a, YELLOW), (b, BLUE)):
            if i in g.halls(p):
                d.rectangle(box, fill=col)
                t = cell * .14                  # battlements
                for k in range(3):
                    d.rectangle([x + cell * (.22 + .22 * k), y + cell * .25, x + cell * (.22 + .22 * k) + t, y + cell * .4], fill=INK)
                d.rectangle([x + cell * .22, y + cell * .4, x + cell * .66 + t, y + cell * .75], fill=INK)
    return img


def lands():
    """The ten named lands on a sheet, A3 shape at 150 dots an inch."""
    w, h = 2480, 3508
    img = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(img)
    m = 130
    d.text((m, 90), "COUNTY SEAT", font=font(170, "Condensed", "Bold"), fill=PAPER)
    d.text((w - m, 190), "THE TEN NAMED LANDS", font=font(52, "Medium"), fill=YELLOW, anchor="rm")
    C.rules(d, m, w - m, 300, 12, 22)
    why = {"OLD COUNTY": "The first land", "OPEN PLAIN": "The least wood and water", "DEEP WOODS": "The most wood",
           "WETLANDS": "The most water", "GREAT LAKE": "One lake between the towns", "LONG WATER": "A water seven lots wide",
           "THE PONDS": "Many small waters", "FAR TOWNS": "The halls as far apart as they get",
           "NEIGHBOURS": "The halls as near as they get", "CROSSROADS": "The crossroads midway between the towns"}
    cell = 70
    gap = (w - 2 * m - 3 * gen.W * cell) // 2
    top = 420
    step = gen.H * cell + 140
    for k, (name, n) in enumerate(gen.NAMED):
        x = m + (k % 3) * (gen.W * cell + gap)
        y = top + (k // 3) * step
        img.paste(land_picture(n, cell), (x, y))
        d.text((x, y + gen.H * cell + 14), name, font=font(54, "Condensed", "Bold"), fill=PAPER)
        d.text((x, y + gen.H * cell + 78), "%s  ·  land %d" % (why[name], n), font=font(28, "Medium"), fill=DIM)
    y = top + 4 * step + 10
    x = m
    f = font(36, "Medium")
    for col, label in ((LAND_COL[G.PLAIN], "Plain"), (LAND_COL[G.WOOD], "Wood: $2 more to build on"),
                       (LAND_COL[G.WATER], "Water: cannot be built on"), (YELLOW, "The first town's hall"),
                       (BLUE, "The second town's hall")):
        d.rectangle([x, y, x + 40, y + 40], fill=col)
        d.text((x + 56, y), label, font=f, fill=PAPER)
        x += 56 + int(d.textlength(label, font=f)) + 60
    d.text((m, y + 70), "A cross marks a crossroads: $2 a month to the town that builds on it, and four people at the end. "
           "RANDOM on the title gives any of 255 lands.", font=font(32, "Medium"), fill=DIM)
    d.text((m, h - 110), "county-seat.retroverse.studio  ·  FOR THE ATARI 2600  ·  NOT MADE OR ENDORSED BY ATARI",
           font=font(30, "Medium"), fill=DIM)
    assert y + 120 < h - 120, y
    return img


def cover_fit(path, w, h, focus=.5, cut=0):
    art = Image.open(path).convert("RGB")
    art = art.crop((0, 0, art.width, art.height - cut))
    s = max(w / art.width, h / art.height)
    art = art.resize((round(art.width * s), round(art.height * s)), Image.LANCZOS)
    x = (art.width - w) // 2
    y = int((art.height - h) * focus)
    return art.crop((x, y, x + w, y + h))


def comic_words():
    """COMIC.md: a '## Page N' heading, then a paragraph for each of its two panels."""
    pages, cur = [], None
    for line in open(os.path.join(ROOT, "COMIC.md")).read().split("\n"):
        if line.startswith("## Page "):
            cur = []
            pages.append(cur)
        elif line.startswith("## "):
            cur = None
        elif cur is not None and line.strip() and not line.startswith(("#", "<!--")):
            cur.append(line.strip())
    return pages


def caption(d, x, y, w, text, f, at_bottom):
    lines = wrap(d, text, f, w - 60)
    hh = 44 * len(lines) + 32
    if at_bottom:
        y -= hh
    d.rectangle([x, y, x + w, y + hh], fill=PAPER, outline=INK, width=4)
    for k, line in enumerate(lines):
        d.text((x + 30, y + 16 + 44 * k), line, font=f, fill=INK)


TOP = (4,)          # panels whose words go at the top, over a shop sign the image model scribbled


def comic():
    """Pages 5.5 by 8.5 inches at 200 dots an inch: a cover, six pages of two panels, a back."""
    w, h = 1100, 1700
    words = comic_words()
    assert len(words) == 6 and all(len(p) == 2 for p in words), [len(p) for p in words]
    pages = []
    cov = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(cov)
    d.text((60, 50), "RETROVERSE STUDIOS  ·  A COUNTY SEAT COMIC", font=font(28, "Medium"), fill=DIM)
    tf = C.fit(d, "THE COUNT", 300, w - 120, "Condensed", "Bold")
    d.text((60, 100), "THE COUNT", font=tf, fill=PAPER)
    C.rules(d, 60, w - 60, 370, 10, 18)
    cov.paste(cover_fit(os.path.join(ROOT, "art", "box.png"), w - 120, 1090, .4, C.CUT), (60, 450))
    d.rectangle([60, 450, w - 60, 1540], outline=PAPER, width=4)
    d.text((60, 1580), "Yarrow and Bluestem, and one courthouse between them.", font=font(34, "Medium"), fill=YELLOW)
    pages.append(cov)
    f = font(31, "Medium")
    for p, pair in enumerate(words):
        page = Image.new("RGB", (w, h), PAPER)
        d = ImageDraw.Draw(page)
        m, ph = 50, 760
        for k, text in enumerate(pair):
            y = 50 + k * (ph + 40)
            art = cover_fit(os.path.join(ROOT, "art", "comic", "%02d.png" % (2 * p + k + 1)), w - 2 * m, ph)
            page.paste(art, (m, y))
            d.rectangle([m, y, w - m, y + ph], outline=INK, width=6)
            if k == 0 or 2 * p + k + 1 in TOP:
                caption(d, m + 20, y + 20, w - 2 * m - 140, text, f, False)
            else:
                caption(d, m + 120, y + ph - 20, w - 2 * m - 140, text, f, True)
        d.text((w / 2, h - 34), str(p + 1), font=font(26, "Medium"), fill=INK, anchor="mm")
        pages.append(page)
    back = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(back)
    d.text((60, 80), "COUNTY SEAT", font=font(120, "Condensed", "Bold"), fill=PAPER)
    C.rules(d, 60, w - 60, 230, 10, 18)
    y = 330
    f = font(34, "Medium")
    for para in ("In the American West, towns did fight to be the seat of their county. The seat had the courthouse, "
                 "the records and the trade that came with them, and the town with more people had the stronger claim.",
                 "Yarrow and Bluestem are made up, and so is this story. The game is the same fight: houses for "
                 "people, shops for money, works for strength, and a chain of lots back to your hall.",
                 "Play it at county-seat.retroverse.studio",
                 "The words and the pictures were made with the help of generative AI models, under the direction of "
                 "Michael Borck. The pictures are by an image model, which is why no face is close and no sign can be "
                 "read. The full account is AI-USE.md in the game's repository."):
        for line in wrap(d, para, f, w - 120):
            d.text((60, y), line, font=f, fill=PAPER)
            y += 48
        y += 30
    d.text((60, h - 110), "FOR THE ATARI 2600  ·  NOT MADE OR ENDORSED BY ATARI", font=font(26, "Medium"), fill=DIM)
    pages.append(back)
    return pages


def small(im, path, width=600):
    im.resize((width, round(width * im.height / im.width)), Image.LANCZOS).save(path, quality=85)


def main(out):
    os.makedirs(out, exist_ok=True)
    j = lambda n: os.path.join(out, n)      # noqa: E731
    for name, size in (("a4", (2480, 3508)), ("letter", (2550, 3300))):
        c = card(size)
        c.save(j("county-seat-card-%s.pdf" % name), resolution=300)
    small(c, j("card-small.jpg"))
    sheet = lands()
    sheet.save(j("county-seat-lands.pdf"), resolution=150)
    sheet.save(j("lands.png"))
    small(sheet, j("lands-small.jpg"))
    wall = os.path.join(ROOT, "art", "wallpaper.png")
    if os.path.exists(wall):
        wp = cover_fit(wall, 2560, 1440)
        wp.save(j("wallpaper-2560x1440.jpg"), quality=90)
        small(wp, j("wallpaper-small.jpg"))
        cover_fit(os.path.join(ROOT, "art", "box.png"), 1170, 2532, .3, C.CUT).save(
            j("wallpaper-phone-1170x2532.jpg"), quality=90)
    if os.path.exists(os.path.join(ROOT, "art", "comic", "12.png")) and os.path.exists(os.path.join(ROOT, "COMIC.md")):
        pages = comic()
        pages[0].save(j("county-seat-comic.pdf"), resolution=200, save_all=True, append_images=pages[1:])
        for k, p in enumerate(pages):
            p.save(j("comic-%02d.jpg" % k), quality=85)
        small(pages[0], j("comic-small.jpg"))
    print("extras in", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
