#!/usr/bin/env python3
"""Makes the tabletop set: County Seat as a board game for two.

    python3 tabletop/make.py            writes tabletop/set/ and its zip
    python3 tabletop/make.py --check    also saves pictures of the STLs and
                                        PDF pages in tabletop/build/, to look at
    python3 tabletop/make.py --out DIR  writes to DIR instead of tabletop/set/

Everything is drawn from the game's own tables: the pieces are the
cartridge's pictures (colour-test/tools/colour.py, SHAPES), the ten lands
are the model's under the cartridge's names (game/tools/gen.py, NAMED), the
prices are the model's rules (model/game.py, RULES), and the tabletop's own
numbers are table.py's.

For a 3D printer (millimetres, print flat, no supports):
    house.stl shop.stl works.stl hall.stl       the four pieces
    storey.stl                                  goes under a piece to show its size
    marker.stl                                  for a rally, a lot just taken, money and the round
    tile.stl                                    wood, water or a crossroads, for the 3D board
    board.stl board-half.stl board-quarter.stl  the board, whole, in two or in four
For paper or card (A4):
    lands.pdf     the ten lands, a board each
    board.pdf     an empty board, for a land of your own or the 3D tiles
    pieces.pdf    counters for both towns, and a sheet for money and rounds
    rules.pdf     the rule book

Needs fpdf2 and, for --check, matplotlib and pdftoppm.
"""
import os
import struct
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import table as T               # noqa: E402  (puts the model on the path)
import colour                   # noqa: E402
import game as G                # noqa: E402
sys.path.insert(0, os.path.join(T.ROOT, "game", "tools"))
import gen                      # noqa: E402
from fpdf import FPDF           # noqa: E402
from fpdf.fonts import FontFace     # noqa: E402

OUT = os.path.join(HERE, "set")
if "--out" in sys.argv:
    OUT = os.path.abspath(sys.argv[sys.argv.index("--out") + 1])
R = G.RULES
TB = T.TABLE
W, H = G.W, G.H
PRICE = R["price"]
BOOM_FREE = G.VARIATIONS["boom"]["town_free"]
REPO = "github.com/retroverse-studios/county-seat"

# ---- the pieces, as blocks ----

KINDS = [("house", G.HOUSE), ("shop", G.SHOP), ("works", G.WORKS), ("hall", G.HALL)]
BLOCK = 3.5             # a block of a picture, in millimetres
DEEP = 7.0              # how thick a piece is, lying flat as it prints
POCKET = 24.0           # a lot of the board, inside its walls
WALL = 2.0              # how wide a wall is
FLOOR = 2.0
RIM = 4.0               # how far a wall stands above the floor
TILE = 23.5
STOREY = (22.0, 22.0, 3.0)


def picture(kind):
    """The cartridge's picture of a full-size building: rows of three blocks."""
    return colour.SHAPES[kind][2].split()


def piece_rows(kind):
    """The picture without its empty top rows, on a foot five blocks wide."""
    rows = [row for row in picture(kind)]
    while rows[0] == "...":
        rows.pop(0)
    return ["." + row + "." for row in rows] + ["#####"]


def faces(xs, ys, zs, full):
    """The outside of a solid made of boxes on a grid. xs, ys and zs are the
    grid's lines; full(i, j, k) says whether a box is solid. Triangles, each
    wound so its normal points out."""
    nx, ny, nz = len(xs) - 1, len(ys) - 1, len(zs) - 1

    def at(i, j, k):
        return 0 <= i < nx and 0 <= j < ny and 0 <= k < nz and full(i, j, k)
    tris = []

    def quad(a, b, c, d):
        tris.extend([(a, b, c), (a, c, d)])
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                if not at(i, j, k):
                    continue
                x0, x1, y0, y1, z0, z1 = xs[i], xs[i + 1], ys[j], ys[j + 1], zs[k], zs[k + 1]
                if not at(i - 1, j, k):
                    quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0))
                if not at(i + 1, j, k):
                    quad((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1))
                if not at(i, j - 1, k):
                    quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))
                if not at(i, j + 1, k):
                    quad((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0))
                if not at(i, j, k - 1):
                    quad((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0))
                if not at(i, j, k + 1):
                    quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))
    return tris


def sound(tris):
    """Is the surface closed? Every edge must be used once each way, so every
    edge is shared by exactly two triangles."""
    edges = {}
    for t in tris:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            edges[(a, b)] = edges.get((a, b), 0) + 1
    return all(n == 1 and edges.get((b, a)) == 1 for (a, b), n in edges.items())


def volume(tris):
    v = 0.0
    for a, b, c in tris:
        v += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
              + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
    return v


def write_stl(name, tris):
    def normal(a, b, c):
        u = [b[i] - a[i] for i in range(3)]
        v = [c[i] - a[i] for i in range(3)]
        n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        size = sum(x * x for x in n) ** 0.5 or 1
        return [x / size for x in n]
    with open(os.path.join(OUT, name), "wb") as f:
        f.write(("County Seat: " + name).encode().ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        for a, b, c in tris:
            f.write(struct.pack("<12fH", *normal(a, b, c), *a, *b, *c, 0))


def piece_tris(kind):
    """A piece lying on its back: x across, y up the picture, z its thickness."""
    rows = piece_rows(kind)[::-1]            # the foot first
    xs = [i * BLOCK for i in range(6)]
    ys = [j * BLOCK for j in range(len(rows) + 1)]
    return faces(xs, ys, [0, DEEP], lambda i, j, k: rows[j][i] == "#")


def board_tris(cols, rows):
    """A tray of lots: a floor, and walls between the lots."""
    def lines(n):
        out = [0.0]
        for _ in range(n):
            out += [out[-1] + WALL, out[-1] + WALL + POCKET]
        return out + [out[-1] + WALL]
    xs, ys = lines(cols), lines(rows)
    return faces(xs, ys, [0, FLOOR, FLOOR + RIM],
                 lambda i, j, k: k == 0 or i % 2 == 0 or j % 2 == 0)


def marker_tris():
    """A chip 12 mm square with a knob to lift it by."""
    return faces([0, 3, 9, 12], [0, 3, 9, 12], [0, 3, 6], lambda i, j, k: k == 0 or (i == 1 and j == 1))


def make_stls():
    made = {}
    for name, kind in KINDS:
        made[name + ".stl"] = piece_tris(kind)
    made["storey.stl"] = faces([0, STOREY[0]], [0, STOREY[1]], [0, STOREY[2]], lambda i, j, k: True)
    made["marker.stl"] = marker_tris()
    made["tile.stl"] = faces([0, TILE], [0, TILE], [0, 2.0], lambda i, j, k: True)
    made["board.stl"] = board_tris(W, H)
    made["board-half.stl"] = board_tris(W // 2, H)
    made["board-quarter.stl"] = board_tris(W // 2, H // 2)
    for name, tris in made.items():
        assert sound(tris), name + " is not a closed surface"
        assert volume(tris) > 0, name + " is inside out"
        write_stl(name, tris)
    return made


def extent(tris):
    return [max(p[i] for t in tris for p in t) - min(p[i] for t in tris for p in t) for i in range(3)]


# ---- the lands ----

def lands():
    """The ten named lands: (name, number, land, yellow's hall lot, blue's)."""
    out = []
    for name, n in gen.NAMED:
        g = G.Game(n)
        first, second = gen.sides(g)        # yellow is the town whose hall is further left
        assert gen.land_bytes(n)[20:22] == [g.home[first], g.home[second]]
        packed = gen.land_bytes(n)          # the land as the cartridge keeps it, two bits a lot
        assert [packed[i // 4] >> (2 * (i % 4)) & 3 for i in range(G.LOTS)] == g.land
        out.append((name, n, g.land, g.home[first], g.home[second]))
    return out


# ---- paper ----

YELLOW, BLUE, INK, PALE = (238, 196, 40), (58, 84, 200), (30, 30, 30), (120, 120, 120)
TOWNS = (("Yellow", YELLOW, INK), ("Blue", BLUE, (255, 255, 255)))
LAND_NAME = {G.PLAIN: "", G.WOOD: "WOOD +$%d" % R["wood_extra"], G.WATER: "WATER", G.PRIZE: "CROSSROADS"}
LAND_INK = {G.PLAIN: (226, 238, 208), G.WOOD: (150, 190, 130), G.WATER: (150, 205, 238), G.PRIZE: (255, 255, 255)}
SQ = 23.0               # a lot on paper, in millimetres
CSIZE = 20.0            # a counter


class Doc(FPDF):
    def __init__(self, orientation="P"):
        super().__init__(orientation=orientation, unit="mm", format="A4")
        self.set_auto_page_break(True, 16)
        self.set_margins(18, 16, 18)
        self.set_title("County Seat: the tabletop set")
        self.set_author("RetroVerse Studios")

    def footer(self):
        self.set_y(-9)
        self.set_font("Helvetica", "", 7.5)
        self.set_text_color(*PALE)
        self.cell(0, 4, "County Seat, the tabletop set. county-seat.retroverse.studio. "
                        "Made with the help of generative AI models. CC BY-NC-SA 4.0.", align="C")

    def blocks(self, rows, x, y, size, ink):
        """A picture in blocks: rows of # and ., its top left at x, y."""
        self.set_fill_color(*ink)
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == "#":
                    self.rect(x + i * size, y + j * size, size + 0.05, size + 0.05, style="F")

    def head(self, text):
        if self.get_y() > 250:              # no heading alone at the foot of a page
            self.add_page()
        self.ln(2.5)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(*INK)
        self.multi_cell(0, 6.5, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(0.5)

    def para(self, text):
        self.set_font("Helvetica", "", 10.5)
        self.set_text_color(*INK)
        self.multi_cell(0, 5.3, text, markdown=True, align="L", new_x="LMARGIN", new_y="NEXT")
        self.ln(1.6)

    def steps(self, items):
        for n, text in enumerate(items, 1):
            self.set_font("Helvetica", "B", 10.5)
            self.set_text_color(*INK)
            self.cell(7, 5.3, "%d." % n)
            self.set_font("Helvetica", "", 10.5)
            self.multi_cell(0, 5.3, text, markdown=True, align="L", new_x="LMARGIN", new_y="NEXT")
            self.ln(0.8)
        self.ln(1)

    def table(self, rows, widths, head=True, size=10, width=None, align="CENTER"):
        self.set_draw_color(170, 170, 170)
        self.set_fill_color(255, 255, 255)
        self.set_text_color(*INK)
        self.set_font("Helvetica", "", size)
        with super().table(col_widths=widths, width=width, align=align, line_height=size * 0.52, text_align="LEFT", first_row_as_headings=head,
                           borders_layout="HORIZONTAL_LINES", padding=1, cell_fill_mode="NONE",
                           headings_style=FontFace(emphasis="BOLD", fill_color=(255, 255, 255))) as t:
            for r in rows:
                t.row([str(c) for c in r])
        self.ln(3)

    def counter(self, x, y, kind, ink, on, size=CSIZE, turned=0):
        """A building's counter: its picture, and on its four edges a stake
        and one, two and three dots. turned says which edge is at the top."""
        with self.rotation(-90 * turned, x + size / 2, y + size / 2):
            self.set_fill_color(*ink)
            self.set_draw_color(*INK)
            self.set_line_width(0.3)
            self.rect(x, y, size, size, style="DF")
            u = size / 20.0
            self.blocks(picture(kind), x + size / 2 - 3 * u, y + 5 * u, 2 * u, on)
        for edge in range(4):               # 0: marked. 1 to 3: the size
            with self.rotation(-90 * (turned - edge), x + size / 2, y + size / 2):
                self.set_fill_color(*on)
                self.set_draw_color(*on)
                u = size / 20.0
                if edge == 0:               # a stake: a hollow square
                    self.set_line_width(0.35 * u)
                    self.rect(x + size / 2 - 1.1 * u, y + 1.3 * u, 2.2 * u, 2.2 * u)
                else:
                    for d in range(edge):
                        self.rect(x + size / 2 + (d - edge / 2) * 3.2 * u + 0.5 * u, y + 1.3 * u, 2.2 * u, 2.2 * u,
                                  style="F")
        self.set_line_width(0.2)

    def chip(self, x, y, text, ink, on, size=CSIZE):
        self.set_draw_color(*INK)
        self.set_line_width(0.3)
        self.set_fill_color(*ink)
        self.rect(x, y, size, size, style="DF")
        self.set_text_color(*on)
        self.set_font("Helvetica", "B", 7)
        lines = text.split("\n")
        for n, line in enumerate(lines):
            self.set_xy(x, y + size / 2 - 1.7 * len(lines) + n * 3.4)
            self.cell(size, 3.4, line, align="C")
        self.set_line_width(0.2)


def draw_board(doc, x, y, land=None, halls=()):
    """A board of 10 lots by 8. With a land, each lot in its colour."""
    for i in range(G.LOTS):
        cx, cy = x + (i % W) * SQ, y + (i // W) * SQ
        kind = land[i] if land else G.PLAIN
        doc.set_fill_color(*LAND_INK[kind])
        doc.rect(cx, cy, SQ, SQ, style="F")
        if kind == G.WATER:
            doc.blocks(["#..#..#", ".##.##."], cx + 6.4, cy + 9.5, 1.5, (95, 160, 215))
        elif kind == G.WOOD:
            doc.blocks(colour.GROUND[colour.WOOD].split(), cx + SQ - 5.6, cy + 1.6, 1.3, (60, 120, 60))
        elif kind == G.PRIZE:
            doc.blocks(colour.GROUND[colour.CROSS].split(), cx + SQ - 5.6, cy + 1.6, 1.3, INK)
            doc.set_draw_color(*INK)
            doc.set_line_width(0.5)
            doc.rect(cx + 1.2, cy + 1.2, SQ - 2.4, SQ - 2.4)
        doc.set_text_color(*INK)
        doc.set_font("Helvetica", "", 5.5)
        doc.text(cx + 1.8, cy + SQ - 2, LAND_NAME[kind])
        if kind != G.WATER:                 # the lot's number, for the die
            doc.set_font("Helvetica", "B", 9)
            doc.set_text_color(70, 70, 70)
            doc.text(cx + 1.8, cy + 4.6, str(T.lot_number(i)))
    doc.set_draw_color(*INK)
    doc.set_line_width(0.3)
    for i in range(W + 1):
        doc.line(x + i * SQ, y, x + i * SQ, y + H * SQ)
    for j in range(H + 1):
        doc.line(x, y + j * SQ, x + W * SQ, y + j * SQ)
    for lot, (who, ink, _) in zip(halls, TOWNS):
        cx, cy = x + (lot % W) * SQ, y + (lot // W) * SQ
        doc.set_draw_color(*ink)
        doc.set_line_width(1.6)
        doc.rect(cx + 1.4, cy + 1.4, SQ - 2.8, SQ - 2.8)
        doc.blocks(picture(G.HALL), cx + SQ / 2 - 3, cy + 6.2, 2, ink)
        doc.set_text_color(*INK)
        doc.set_font("Helvetica", "B", 5.5)
        doc.text(cx + 3.2, cy + SQ - 3.2, who.upper() + " HALL")
    doc.set_line_width(0.2)
    doc.set_text_color(*PALE)
    doc.set_font("Helvetica", "", 9)
    for i in range(W):
        doc.text(x + i * SQ + SQ / 2 - 1, y - 1.2, "ABCDEFGHIJ"[i])
    for j in range(H):
        doc.text(x - 4, y + j * SQ + SQ / 2 + 1, str(j + 1))


BX, BY = (297 - W * SQ) / 2, 13.5


def board_pdf():
    doc = Doc("L")
    doc.set_auto_page_break(False)
    doc.add_page()
    doc.set_font("Helvetica", "B", 12)
    doc.set_text_color(*INK)
    doc.text(BX, 7.5, "County Seat: the board")
    doc.set_font("Helvetica", "", 8.5)
    doc.text(BX + 56, 7.5, "An empty board, for a land of your own. The number on a lot is for the die. "
                           "A page of lands.pdf is a board with a land on it.")
    draw_board(doc, BX, BY)
    doc.output(os.path.join(OUT, "board.pdf"))


def lands_pdf():
    doc = Doc("L")
    doc.set_auto_page_break(False)
    for n, (name, number, land, yellow, blue) in enumerate(lands()):
        doc.add_page()
        doc.set_font("Helvetica", "B", 12)
        doc.set_text_color(*INK)
        doc.text(BX, 7.5, "Land %d: %s" % (n + 1, name.title()))
        doc.set_font("Helvetica", "", 8.5)
        doc.text(BX + 56, 7.5, "Plain %d, wood %d, water %d, crossroads %d.   Water cannot be marked. "
                               "The number on a lot is for the die. The cartridge's land %d."
                 % (land.count(G.PLAIN), land.count(G.WOOD), land.count(G.WATER), land.count(G.PRIZE), number))
        draw_board(doc, BX, BY, land, (yellow, blue))
    doc.output(os.path.join(OUT, "lands.pdf"))
    return doc.pages_count


COUNTERS = [(G.HOUSE, 32), (G.SHOP, 10), (G.WORKS, 12), (G.HALL, 2)]
CHIPS = ["$ x10", "$ x1"] + ["RALLY\n+%d" % R["rally"]] * 4 + ["JUST\nTAKEN"] * 8 + ["ROUND", ""]


def strength_rows():
    return [("What", "Its strength"),
            ("House, shop or works", "Its size: 1, 2 or 3"),
            ("Rallied", "%d more" % R["rally"]),
            ("Works, when they attack", "%d more" % R["works_bonus"]),
            ("Hall", "Its size and 1 more: 4 when full"),
            ("Hall, defending its own lot", "%d more for each size: %d when full" % (R["hall_guard"], 3 * R["hall_guard"])),
            ("Marked and not built, or cut off", "None"),
            ("An attacker of the kind that beats the lot", "Counts double")]


def price_rows():
    return [("Kind", "Price", "What it is for", "Beats"),
            ("House", "$%d" % PRICE[G.HOUSE], "People: one for each size. Only a house lets you mark the lots beside it",
             "Shops"),
            ("Shop", "$%d" % PRICE[G.SHOP], "$1 a round. %d shops at most pay, and a town needs %d built houses for "
             "each shop that pays" % (R["shop_most"], R["shop_houses"]), "Works"),
            ("Works", "$%d" % PRICE[G.WORKS], "Strength in attack. It holds nobody and earns nothing", "Houses"),
            ("Hall", "$%d" % PRICE[G.HALL], "A second hall, on a full-size house of yours. Two halls at most", "")]


def pieces_pdf():
    doc = Doc("P")
    doc.set_auto_page_break(False)
    for who, ink, on in TOWNS:
        doc.add_page()
        doc.set_font("Helvetica", "B", 12)
        doc.set_text_color(*INK)
        doc.text(14, 9, "County Seat: %s's counters" % who.lower())
        doc.set_font("Helvetica", "", 6.8)
        doc.text(14, 13.5, "Print on card and cut along the lines. The edge of a counter that points to the top of "
                           "the board shows its state: a hollow square is marked, dots are its size.")
        kinds = [kind for kind, n in COUNTERS for _ in range(n)]
        for k, kind in enumerate(kinds):
            doc.counter(14 + (k % 8) * (CSIZE + 2), 17 + (k // 8) * (CSIZE + 2), kind, ink, on)
        for k, text in enumerate(CHIPS):
            k += len(kinds)
            grey = text.startswith("JUST")
            doc.chip(14 + (k % 8) * (CSIZE + 2), 17 + (k // 8) * (CSIZE + 2), text,
                     (90, 90, 90) if grey else ink, (255, 255, 255) if grey else on)
    # The sheet for money and rounds: one for the table.
    doc.add_page()
    doc.set_font("Helvetica", "B", 12)
    doc.set_text_color(*INK)
    doc.text(14, 9, "County Seat: money and rounds")
    doc.set_font("Helvetica", "", 8.5)
    doc.text(14, 13.5, "Each town puts its $ x10 and $ x1 markers on its own rows. Both start at $%d. "
                       "A town holds $%d at most." % (TB["start_money"], R["max_money"]))
    y = 17
    doc.set_line_width(0.3)
    for who, ink, on in TOWNS:
        for label in ("$ x10", "$ x1"):
            doc.set_text_color(*INK)
            doc.set_font("Helvetica", "B", 8)
            doc.text(14, y + 7.5, who.upper() + " " + label)
            doc.set_draw_color(*INK)
            for i in range(10):
                doc.set_fill_color(*ink)
                doc.rect(42 + i * 15.4, y, 15.4, 12, style="D")
                doc.rect(42 + i * 15.4, y, 15.4, 2, style="F")
                doc.set_font("Helvetica", "", 11)
                doc.text(42 + i * 15.4 + 6.4, y + 8.6, str(i))
            y += 12
        y += 3
    doc.set_text_color(*INK)
    doc.set_draw_color(*INK)
    doc.set_font("Helvetica", "B", 8)
    doc.text(14, y + 3.5, "ROUND. The colour on a round is the town that marks first in it. "
                          "Move the marker on when the month is done.")
    y += 6
    per = TB["rounds"] // 2
    for t in range(TB["rounds"]):
        x, yy = 14 + (t % per) * 15.2, y + (t // per) * 12
        doc.set_fill_color(*TOWNS[t % 2][1])
        doc.rect(x, yy, 15.2, 12)
        doc.rect(x, yy, 15.2, 2, style="F")
        doc.set_font("Helvetica", "", 11)
        doc.text(x + (6.4 if t < 9 else 5.3), yy + 8.6, str(t + 1))
    y += 28
    # The round in short, and the tables.
    doc.set_left_margin(14)
    doc.set_right_margin(14)
    doc.set_xy(14, y)
    doc.set_font("Helvetica", "B", 10)
    doc.cell(0, 5, "A round", new_x="LMARGIN", new_y="NEXT")
    doc.set_font("Helvetica", "", 8.8)
    for line in round_lines():
        doc.multi_cell(0, 4.3, line, markdown=True, new_x="LMARGIN", new_y="NEXT")
        doc.ln(0.5)
    doc.ln(1.5)
    top = doc.get_y()
    doc.set_right_margin(210 - 14 - 104)
    doc.set_font("Helvetica", "B", 10)
    doc.cell(0, 5, "Strength on the border", new_x="LMARGIN", new_y="NEXT")
    doc.table(strength_rows(), (62, 42), size=8.5, width=104, align="LEFT")
    doc.set_font("Helvetica", "", 8.8)
    doc.multi_cell(0, 4.3, "**Prices.** House $%d, shop $%d, works $%d, second hall $%d. Wood $%d more. A rally costs "
                           "the price of the kind. **The ring.** Houses beat shops, shops beat works, works beat houses."
                   % (PRICE[G.HOUSE], PRICE[G.SHOP], PRICE[G.WORKS], PRICE[G.HALL], R["wood_extra"]),
                   markdown=True, new_x="LMARGIN", new_y="NEXT")
    # The key: every lot's number, for a board that has none printed on it.
    kx, ky, ks = 128, top + 6, 6.6
    doc.set_font("Helvetica", "B", 10)
    doc.set_text_color(*INK)
    doc.text(kx, top + 3.8, "The numbers on the lots")
    doc.set_draw_color(150, 150, 150)
    doc.set_font("Helvetica", "", 9)
    for i in range(G.LOTS):
        cx, cy = kx + (i % W) * ks, ky + (i // W) * ks
        doc.rect(cx, cy, ks, ks)
        doc.text(cx + 2.3, cy + 4.6, str(T.lot_number(i)))
    doc.set_font("Helvetica", "", 8)
    doc.set_xy(kx, ky + H * ks + 1)
    doc.set_right_margin(14)
    doc.set_left_margin(kx)
    doc.multi_cell(0, 3.8, "For the 3D board, which has no numbers on it. The top left lot here is lot A1.",
                   new_x="LMARGIN", new_y="NEXT")
    doc.set_left_margin(18)
    doc.set_right_margin(18)
    doc.output(os.path.join(OUT, "pieces.pdf"))
    return doc.pages_count


def round_lines():
    return [
        "**Marking.** Take turns to mark one lot, pay for it, or pass, until each has had %d turns. The town whose "
        "colour is on the round goes first." % TB["marks"],
        "**1. Supply.** A lot with no chain of its town's lots, side to side, back to a built hall of its town is "
        "cut off until the chain is mended.",
        "**2. Money.** Each built hall $%d. Each paying shop $1. Each crossroads you have built on $%d. Then pay $1 "
        "for every four built lots over %d (over %d in boom years). A town that cannot pay is left with $0: nothing "
        "of its grows or is built this round, and each of its works drops a size."
        % (R["hall_income"], R["prize_money"], R["town_free"], BOOM_FREE),
        "**3. Growth and building.** Roll: every building on a lot with that number grows a size. The town with "
        "fewer people rolls again, for its own buildings. Roll once more: odd, the marked lots on odd numbers are "
        "built; even, those on even numbers. The town with fewer people builds all its marked lots.",
        "**4. The border.** Take off last round's JUST TAKEN markers, and leave those lots out this round. Add up "
        "every other lot that has a rival's building round it. If the attack is greater than the defence, the lot "
        "changes hands. Work them all out first, then change them. Take off the rally markers.",
        "**5. The clock.** A town with no hall has lost. After round %d, the town with more people wins."
        % TB["rounds"],
    ]


def example():
    """The worked example in the rule book, held to the model so the sums in
    the text are the game's. Returns (defence, attack, defence if rallied)."""
    g = T.TableGame(1)
    for i in range(G.LOTS):
        g.owner[i], g.size[i], g.land[i] = G.NOBODY, 0, G.PLAIN
    lot = G.at(4, 4)
    for x, y, who, kind, size in ((4, 4, G.WEST, G.HOUSE, 2), (3, 4, G.WEST, G.HOUSE, 1), (3, 5, G.WEST, G.SHOP, 3),
                                  (5, 4, G.EAST, G.WORKS, 1), (5, 3, G.EAST, G.HOUSE, 2)):
        i = G.at(x, y)
        g.owner[i], g.kind[i], g.size[i] = who, kind, size
    defence, attack = g.strengths(lot)
    g.rallied[lot] = 1
    return defence, attack, g.strengths(lot)[0]


EXAMPLE = [(0, 1, 0, G.HOUSE, 1), (1, 1, 0, G.HOUSE, 2), (0, 2, 0, G.SHOP, 3), (2, 1, 1, G.WORKS, 1),
           (2, 0, 1, G.HOUSE, 2)]


def rules_pdf():
    doc = Doc("P")
    doc.add_page()
    for n, (name, kind) in enumerate(KINDS * 2):         # the eight pieces across the top
        ink = TOWNS[n // 4][1]
        doc.blocks(picture(kind), 33 + n * 19, 18, 3.2, ink)
    doc.set_y(40)
    doc.set_font("Helvetica", "B", 26)
    doc.set_text_color(*INK)
    doc.cell(0, 12, "COUNTY SEAT", align="C", new_x="LMARGIN", new_y="NEXT")
    doc.set_font("Helvetica", "B", 15)
    doc.cell(0, 8, "The tabletop set: rules for two players", align="C", new_x="LMARGIN", new_y="NEXT")
    doc.ln(3)
    doc.para("County Seat is a strategy game for the Atari 2600. Two towns start with one hall each on the same "
             "land, and each wants to be named the seat of the county. The town with more people has the "
             "stronger claim. This is the same game for a table: the cartridge's prices, its rules for the "
             "border and its ten named lands, with pieces you print on card or on a 3D printer.")
    doc.para("The cartridge runs in real time: a month passes every two seconds and the game does the sums. On a "
             "table the players take turns and do the sums themselves, so some rules are made simpler. The "
             "section \"What is changed from the cartridge\" lists each change and the reason for it. The "
             "cartridge can also play the rival. On a table you need a second person.")

    doc.head("What you need")
    doc.steps([
        "**A board.** Print one page of lands.pdf: that page is the board, with a land on it. The 3D board is "
        "the other way.",
        "**Pieces.** Print both pages of counters from pieces.pdf on card and cut them out. Or print the 3D "
        "pieces in yellow and in blue. Each town has 32 houses, 10 shops, 12 works and 2 halls. You will "
        "seldom need them all.",
        "**The sheet for money and rounds,** the third page of pieces.pdf, with its markers.",
        "**One six-sided die.**",
    ])
    doc.head("Set up")
    doc.steps([
        "Choose a land. Yellow's hall goes on the lot with the yellow ring and blue's on the lot with the blue "
        "ring. Both halls start at full size. Each player sits where they like, but agree which edge of the "
        "board is the top: the edge with the letters.",
        "Each town starts with **$%d**. Put its $ x10 marker on 1 and its $ x1 marker on 2." % TB["start_money"],
        "Choose **lean years** or **boom years**. In boom years a town can be bigger before it pays for its "
        "size, so there is more money about. Lean years is the usual game.",
        "Put the round marker on round 1.",
    ])
    doc.head("How you win")
    doc.steps([
        "**Take the rival's last hall** and you win at once.",
        "Otherwise, after **%d rounds**, the town with more people wins. If they are level, it is a draw."
        % TB["rounds"],
    ])
    doc.para("Only houses hold people: one for each size, so a full-size house holds three. A crossroads with "
             "anything of yours built on it counts as %d more. Shops, works and halls hold nobody."
             % R["prize_people"])

    doc.head("A round")
    doc.para("A round is one month. It has two parts. First the players **mark lots**. Then **the month "
             "passes**, in five steps: supply, money, growth and building, the border, the clock.")
    doc.head("Marking")
    doc.para("The players take turns. In your turn you mark one lot and pay for it, or you pass. Each player "
             "has **%d turns in a round**. Yellow goes first in the odd rounds and blue in the even ones, so "
             "neither always wins a race for the same lot. The round track shows whose round it is."
             % TB["marks"])
    doc.para("You do not build. You mark a lot, and the town builds on it by itself when the month passes. "
             "There are four things a mark can do.")
    doc.steps([
        "**Mark an empty lot.** It must touch, side to side, your built hall or one of your built houses. "
        "Shops and works do not extend your reach: only people settle new ground. Water cannot be marked. "
        "Pay the price of the kind you choose, and $%d more on wood, for clearing it. Put the piece down as "
        "marked, not built." % R["wood_extra"],
        "**Rebuild a lot of yours as another kind.** Pay the price of the new kind. What stood there is "
        "pulled down, and the lot is marked, not built, again. This is how you answer what the rival has put "
        "opposite. A hall cannot be rebuilt.",
        "**Rally a built lot of yours.** Pay the price of the kind it already is, and put a rally marker on "
        "it. It is %d stronger at this round's border. Then the marker comes off. The lot must be in supply. "
        "A hall cannot be rallied. A rally is what money buys on the border: a push, or a held line, that "
        "has to be paid for again." % R["rally"],
        "**Found a second hall.** Pay $%d and swap a full-size house of yours, in supply, for a hall, marked "
        "and not built. A town has two halls at most. You choose the place, so it can be somewhere better "
        "than where your first hall stands." % PRICE[G.HALL],
    ])
    doc.table(price_rows(), (20, 16, 112, 26))
    doc.para("You cannot spend money you do not have, and nothing is bought on credit.")

    doc.head("The month, step 1: supply")
    doc.para("A lot is **in supply** if a chain of its own town's lots, touching side to side, joins it to a "
             "built hall of its town. Marked lots count as links in the chain. A lot that is **cut off** has no "
             "strength, earns nothing and does not grow. It is still yours, and it comes back when the chain is "
             "mended. So take one lot in a thin arm of the rival's town and the rest of the arm is helpless. "
             "Lay a cut-off piece at an angle, so both players can see it.")
    doc.head("Step 2: money")
    doc.steps([
        "Each built hall pays **$%d**." % R["hall_income"],
        "Each shop that pays gives **$1**, whatever its size. A town needs %d built houses, in supply, for "
        "each shop that pays, and %d shops at most pay. So six houses keep two shops in business. A shop "
        "needs customers." % (R["shop_houses"], R["shop_most"]),
        "Each crossroads you have built on pays **$%d**." % R["prize_money"],
        "Then the town pays for its size: nothing up to %d built lots, and **$1 for every four more**. "
        "So 16 built lots cost $1 a round and 20 cost $2. In boom years it is nothing up to %d. "
        "This is the price of size: it slows the town that is ahead." % (R["town_free"], BOOM_FREE),
    ])
    doc.para("A town that cannot pay is left with $0. This round nothing of its grows or is built, and each of "
             "its built works drops a size. A town holds $%d at most." % R["max_money"])
    doc.head("Step 3: growth and building")
    doc.para("Every lot on the board has a number from 1 to 6. The die is rolled for the whole table, and the "
             "numbers on the lots say which lots it is for. Count the people first: the town with fewer people "
             "gets help in this step, because people move to where there is room. If they are level, neither does.")
    doc.steps([
        "**Growth.** Roll the die. Every building on a lot with that number grows one size, up to size 3. "
        "Both towns grow on the same roll.",
        "**The town with fewer people** rolls again. Its buildings on a lot with the new number grow too. "
        "A building grows one size a round at most.",
        "**Building.** Roll the die. If it is odd, every marked lot with an odd number is built on: it is "
        "now size 1. If it is even, the marked lots with even numbers are. The rest wait for another round.",
        "**The town with fewer people** does not wait: all its marked lots are built on, whatever the roll.",
    ])
    doc.para("A lot that is cut off does not grow and is not built on. A second hall is built and grows as "
             "any building does. A lot built on in this round does not also grow in it.")

    doc.head("Step 4: the border")
    doc.para("There are no soldiers. A lot changes hands when the rival's buildings round it are stronger than "
             "the lot and its friends. Look at the **eight lots round** a lot: the four that touch it and the "
             "four at its corners.")
    doc.table(strength_rows(), (100, 74))
    doc.steps([
        "**Defence** is the lot's own strength and the strength of its own town's lots on the eight lots "
        "round it.",
        "**Attack** is the strength of the rival's lots on those eight lots.",
        "**The ring.** Houses beat shops, shops beat works, and works beat houses. An attacking lot of the "
        "kind that beats the lot under attack counts double, with everything added to it. The ring does "
        "nothing against a lot that is marked and not built, and halls are not in it.",
        "If the attack is **greater** than the defence, the lot changes hands. Level is not enough.",
    ])
    doc.para("Every lot is judged as the board stood at the start of the step. Work out all the lots first "
             "and lay the pieces that fall on their sides. Then change them all together. So the order you "
             "look at them in does not matter. Only a lot with a rival's building on one of the eight lots "
             "round it can fall, so those are the only sums to do.")
    defence, attack, rallied = example()
    assert (defence, attack, rallied) == (6, 8, 8)
    if doc.get_y() > 222:
        doc.add_page()
    top = doc.get_y()
    ex = 18
    for x, y, who, kind, size in EXAMPLE:
        doc.counter(ex + x * 16, top + y * 16, kind, TOWNS[who][1], TOWNS[who][2], size=15, turned=size)
    doc.set_draw_color(*PALE)
    doc.rect(ex - 1, top - 1, 50, 50)
    doc.set_left_margin(74)
    doc.set_xy(74, top)
    doc.para("**An example.** The yellow house in the middle is size 2. Beside it yellow has a house of size "
             "1 and a shop of size 3. Its defence is 2 + 1 + 3 = **%d**. Blue has works of size 1 and a house "
             "of size 2 round it. The works count 1, and %d more because they attack: 3. Works beat houses, so "
             "that is doubled: 6. The blue house counts 2. The attack is 6 + 2 = **%d**. %d is greater than "
             "%d, so the lot goes to blue. If yellow had rallied the house, its defence would be %d, and it "
             "would hold." % (defence, R["works_bonus"], attack, attack, defence, rallied))
    doc.set_left_margin(18)
    doc.set_y(max(doc.get_y(), top + 52))
    doc.para("**A taken lot** keeps its kind and goes to the taker, marked and not built: swap the piece for "
             "one of the taker's. Put a JUST TAKEN marker on it. It cannot change hands at the next round's "
             "border; then the marker comes off. Without this rule a lot could swing back and forth every "
             "round.")
    doc.para("**A taken hall** is pulled down. The lot goes to the taker as a marked house. Lose one of two "
             "halls and you play on, and may found another. Lose your last and you lose the game. A new hall "
             "is weak until it grows. A full hall is strong: it counts 4, and %d more in its own defence."
             % (3 * R["hall_guard"]))
    doc.para("So a line of houses facing a line of houses does not move. To move it you put works against "
             "houses, shops against works or houses against shops, or you go for a lot that sticks out and has "
             "few friends round it, or you cut the chain behind it.")
    doc.head("Step 5: the clock")
    doc.para("If a town has no hall left, the other town wins. If both lost their last hall in the same round, "
             "the town with more people wins. Otherwise move the round marker on. After round %d the game is "
             "over and the people are counted." % TB["rounds"])

    doc.head("Showing it on the table")
    doc.table([("", "Card counters", "3D pieces"),
               ("Marked, not built", "The edge with the hollow square points to the top of the board",
                "The piece lies on its back"),
               ("Size 1", "Turn the counter: the edge with one dot points to the top", "The piece stands"),
               ("Size 2 and 3", "The edge with two dots, then three", "The piece stands on one storey, then on two"),
               ("Rallied", "A RALLY marker on the counter", "A marker beside the piece"),
               ("Just taken", "A JUST TAKEN marker on the counter", "A marker of another colour beside the piece")],
              (34, 76, 64))
    doc.para("The top of the board is the edge with the letters A to J.")

    doc.head("A way to start")
    doc.para("These are the cartridge manual's, and a place to begin.")
    doc.steps([
        "Build houses out from your hall, towards the nearest crossroads.",
        "After three houses, mark a shop. Money comes from shops.",
        "Where your town meets the rival's houses, mark works.",
        "Keep a chain of lots back to your hall, and look for a gap in the rival's chain.",
    ])

    doc.head("What is changed from the cartridge")
    doc.para("The prices, what each kind is for, the ring, supply, the rally, the second hall, the price of "
             "size, the help for the town with fewer people, the strengths on the border and how you win are "
             "the cartridge's. These things are not. The new numbers are first guesses.")
    doc.table([
        ("The cartridge", "The table", "Why"),
        ("Real time. You mark as fast as you can move a cursor",
         "Turns. %d marks each in a round" % TB["marks"],
         "A table has no clock. %d fits the money: a town earns a few dollars a round and a house costs $%d"
         % (TB["marks"], PRICE[G.HOUSE])),
        ("%d months in the usual game" % R["months"], "%d rounds" % TB["rounds"],
         "Each round is done by hand. %d is two years, and a guess" % TB["rounds"]),
        ("Chance for every lot, every month: 1 in 2 to be built on, about 1 in 6 to grow",
         "Three rolls a round for the whole table, read against the number on each lot",
         "One roll for every lot is too many. A lot's chances are the same: 1 in 2 and 1 in 6. But lots "
         "with the same number now grow together"),
        ("The town with fewer people: both chances doubled",
         "A second growth roll, and all its marked lots are built",
         "A second roll gives 11 chances in 36, close to double. Double of 1 in 2 is certain"),
        ("A rally lasts %d months" % R["rally_months"], "It lasts for this round's border",
         "No counting down on each lot"),
        ("A taken lot cannot change hands for %d months" % R["cool"], "Not at the next round's border",
         "The same"),
        ("One player against the computer, or two players", "Two players", "Nobody to play the rival"),
        ("Fog, with one player", "Both see everything", "It is one table"),
    ], (56, 52, 66), size=9)
    doc.para("One more thing follows from the short game. On the cartridge most buildings reach full size "
             "long before the end. In %d rounds many will not, so towns are smaller and weaker than on the "
             "screen." % TB["rounds"])

    doc.head("Printing in 3D")
    doc.para("The STL files are in millimetres and need no supports. Print the pieces lying flat, as they are "
             "in the file; they stand on their foot. Each is the cartridge's own picture of a full-size "
             "building, %g mm a block and %g mm thick. Print a set in yellow and a set in blue. A piece lying "
             "on its back is a marked lot. storey.stl is a slab that goes under a standing piece: none for "
             "size 1, one for size 2, two for size 3. Print about 40 for each town. marker.stl is a small chip "
             "with a knob: print some in one colour for rallies and some in another for lots just taken, and "
             "use it on the money and round tracks." % (BLOCK, DEEP))
    doc.para("The 3D pieces also stand on a printed page of lands.pdf, whose lots are %g mm. Or print the 3D "
             "board, a tray of %g mm lots. board.stl is the whole board, %g by %g mm, which is too big for "
             "many printers. board-half.stl is half of it, %g by %g mm: print two. board-quarter.stl is a "
             "quarter, %g by %g mm: print four. On the tray, bare floor is plain. tile.stl is a tile to lay in "
             "a lot: print it in green for wood, blue for water and white for a crossroads, in the numbers the "
             "land's page gives. The tray has no numbers on its lots, so use the key on the money sheet."
             % ((SQ, POCKET) + board_size(W, H) + board_size(W // 2, H) + board_size(W // 2, H // 2)))

    doc.head("About this set")
    doc.para("County Seat is a RetroVerse Studios game. This tabletop version was made with the help of "
             "generative AI models, under the direction of Michael Borck. The models wrote these rules and "
             "the program that drew the boards, the counters and the 3D files from the game's own tables. "
             "The full account of how the game is made is AI-USE.md at %s." % REPO)
    doc.para("The lands, prices and strengths here are read from the same Python model the cartridge is "
             "tested against. The tabletop's own numbers, %d rounds and %d marks a round, are first guesses "
             "and may change. A program checked that each 3D file is a closed shape of the stated size. How "
             "well the pieces fit off a printer is not yet known, so print one piece and one storey before a "
             "whole set. Mistakes may remain. If you find one, please open an issue or send a pull request: "
             "%s/issues" % (TB["rounds"], TB["marks"], REPO))
    doc.para("The game learns from the strategy games that came before it and takes no code, names, maps or "
             "art from them; PRIOR-ART.md in the same place names them. These rules are County Seat's own. "
             "More 2600 games: 2600.retroverse.studio. The rule book, boards and counters are under "
             "CC BY-NC-SA 4.0. Atari and Atari 2600 are trademarks of their owner, which has no part in this.")
    doc.output(os.path.join(OUT, "rules.pdf"))
    return doc.pages_count


def board_size(cols, rows):
    return (cols * (POCKET + WALL) + WALL, rows * (POCKET + WALL) + WALL)


# ---- pictures to look at ----

def look(made):
    import subprocess
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    build = os.path.join(HERE, "build")
    os.makedirs(build, exist_ok=True)
    names = [n + ".stl" for n, _ in KINDS] + ["storey.stl", "marker.stl", "board-quarter.stl"]
    fig = plt.figure(figsize=(17, 4))
    for k, name in enumerate(names):
        ax = fig.add_subplot(1, len(names), k + 1, projection="3d")
        tris = made[name]
        ax.add_collection3d(Poly3DCollection(tris, facecolor=(0.9, 0.75, 0.2), edgecolor=(0.3, 0.2, 0.05),
                                             linewidth=0.2))
        top = max(extent(tris))
        ax.set_xlim(0, top), ax.set_ylim(0, top), ax.set_zlim(0, top)
        ax.view_init(elev=55, azim=-70)
        ax.set_title(name)
        ax.set_axis_off()
    fig.savefig(os.path.join(build, "stl.png"), dpi=80)
    for pdf in ("rules", "pieces", "lands", "board"):
        subprocess.run(["pdftoppm", "-r", "60", "-png", os.path.join(OUT, pdf + ".pdf"),
                        os.path.join(build, pdf)], check=True)
    print("pictures are in " + build)


def main():
    os.makedirs(OUT, exist_ok=True)
    made = make_stls()
    board_pdf()
    pages = {"board.pdf": 1, "lands.pdf": lands_pdf(), "pieces.pdf": pieces_pdf(), "rules.pdf": rules_pdf()}
    names = sorted(n for n in os.listdir(OUT) if n.endswith((".stl", ".pdf")) and not n.startswith("."))
    with zipfile.ZipFile(os.path.join(OUT, "county-seat-tabletop.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            z.write(os.path.join(OUT, n), "county-seat-tabletop/" + n)
    for name, tris in made.items():
        print("%-18s %5d triangles, closed, %g x %g x %g mm" % (name, len(tris), *extent(tris)))
    for name, n in sorted(pages.items()):
        print("%-18s %d page%s" % (name, n, "" if n == 1 else "s"))
    print("%d files in the zip, in %s" % (len(names), OUT))
    if "--check" in sys.argv:
        look(made)


if __name__ == "__main__":
    main()
