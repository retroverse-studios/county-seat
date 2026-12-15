"""The colour look test's pictures and its sample position, in one place.

    python3 tools/colour.py build/gen     writes glyphs.inc and sample.inc
    python3 tools/colour.py --show        prints every lot's picture
    python3 tools/colour.py --board       prints the sample board

Also the model the test compares the cartridge with.

The land is 10 lots by 8. A lot is 16 colour clocks wide, so ten fill the
screen, and 16 TV lines tall. It is drawn with the playfield, whose blocks
are 4 colour clocks wide: a lot is 4 blocks, 3 for a letter and 1 left dark.

The playfield has one colour on a TV line. So the lines take turns: one
line shows the western town's lots in its colour, the next the eastern
town's in its colour. Land nobody owns is drawn on both.

A lot's 16 lines, top to bottom:
    1   the cursor's bar, white
    10  the letter: 5 rows of blocks, each a western line and an eastern
    1   white under the letter, if the lot is a crossroads
    2   the size bar, 1 to 3 blocks long, if SIZE_BAR is on. It is off: dark
    1   the cursor's bar again
    1   dark

A lot's byte is the one-colour look test's: bits 0-1 the size, 2-3 the
kind, 4-5 the owner, bit 6 cut off.
"""
import os
import sys

os.environ["COUNTY_SEAT_W"] = "10"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "model"))
import game as G        # noqa: E402
import rivals           # noqa: E402

W, H = 10, 8
LOTS = W * H
assert G.W == W
PLAIN, WOOD, WATER, CROSS = 0, 1, 2, 3
HOUSE, SHOP, WORKS, HALL = 0, 1, 2, 3
CUT = 0x40

SAMPLE_SEED = 2
SAMPLE_MONTH = 70

LETTERS = {
    HOUSE: "#.# #.# ### #.# #.#",
    SHOP:  "### #.. ### ..# ###",
    WORKS: "#.# #.# #.# ### ###",
    HALL:  "#.# ### ### ### ###",      # battlements, not a letter: there is one hall, or two
}
# The same four as pictures, at sizes 1, 2 and 3: a house with a pointed
# roof and a door, a shop with a flat roof, works with a chimney, a hall
# with battlements.
PICTURES = True         # what glyph() draws: pictures, or the letters
SHAPES = {
    HOUSE: ["... ... .#. ### ###", "... .#. ### ### #.#", ".#. ### ### #.# #.#"],
    SHOP:  ["... ... ... ### #.#", "... ... ### ### #.#", "... ### #.# ### #.#"],
    WORKS: ["... ... #.. ### ###", "... #.. #.. ### ###", "#.. #.. #.# ### ###"],
    HALL:  ["... ... #.# ### ###", "... #.# ### ### ###", "#.# ### ### ### ###"],
}
MARKED = "... ... .#. ... ..."
GROUND = {
    PLAIN: "... ... ... ... ...",
    WOOD:  ".#. ### .#. ### .#.",
    WATER: "... #.# .#. ... ...",
    CROSS: ".#. .#. ### .#. .#.",
}
SIZE_BAR = False        # the bar under the letter read as the square's border, so it is off
UNDER = 0b0111          # white under a crossroads: 3 blocks
CAP = 0b1111            # the cursor's bar: all 4


def nib(row):
    """A row of blocks as a number: bit 0 is the left block."""
    return sum(1 << i for i, ch in enumerate(row) if ch == "#")


def glyph(tile):
    """Six numbers: five rows of letter, then the size bar. Tiles 0-31 are
    size, kind and cut off (16); 32-35 are the land nobody owns."""
    if tile >= 32:
        return [nib(r) for r in GROUND[tile - 32].split()] + [0]
    size, kind, cut = tile & 3, (tile >> 2) & 3, tile & 16
    drawing = MARKED if size == 0 else SHAPES[kind][size - 1] if PICTURES else LETTERS[kind]
    rows = [nib(r) for r in drawing.split()]
    if cut:
        rows = [r if i % 2 == 0 else 0 for i, r in enumerate(rows)]     # every other row of blocks
    return rows + [(1 << size) - 1 if SIZE_BAR else 0]


def tile_of(lot, land):
    if not lot & 0x30:
        return 32 + land
    return (lot & 0x0F) | (16 if lot & CUT else 0)


def lot_rows(lot, land, cursor=False):
    """(western lines, eastern lines): 8 numbers each, in the order the
    cartridge keeps them: letter rows 0-4, under 5, size 6, cursor 7."""
    g = glyph(tile_of(lot, land))
    owner = (lot >> 4) & 3
    west = g[:5] + [UNDER if land == CROSS else 0, g[5], CAP if cursor else 0]
    east = g[:5] + [0, g[5], 0]
    if owner == 2:
        west = [0] * 5 + [west[5], 0, west[7]]
    if owner == 1:
        east = [0] * 8
    return west, east


# Where a lot's 4 blocks are in the six playfield bytes of a line.
# PF0 shows bits 4 to 7, left to right. PF1 shows 7 down to 0. PF2 shows 0 to 7.
COL_REG = [0, 1, 1, 2, 2, 3, 4, 4, 5, 5]
COL_REV = [0, 1, 1, 0, 0, 0, 1, 1, 0, 0]
COL_HIGH = [1, 1, 0, 0, 1, 1, 1, 0, 0, 1]
REV4 = [int("{:04b}".format(n)[::-1], 2) for n in range(16)]


def place(n, col):
    if COL_REV[col]:
        n = REV4[n]
    return n << 4 if COL_HIGH[col] else n


def display_list(board, land, cursor=None, over=False):
    """The 768 bytes the display routine reads: 2 towns, 6 playfield bytes,
    64 rows (8 a row of lots). over: the second copy, with the two towns'
    lines changed over and the white lines where they were."""
    dl = [0] * 768
    for i, lot in enumerate(board):
        col, row = i % W, i // W
        west, east = lot_rows(lot, land[i], cursor == i)
        if over:
            west, east = ([east[k] if k not in (5, 7) else west[k] for k in range(8)],
                          [west[k] if k not in (5, 7) else 0 for k in range(8)])
        for s, rows in enumerate((west, east)):
            for k, n in enumerate(rows):
                dl[(s * 6 + COL_REG[col]) * 64 + row * 8 + k] |= place(n, col)
    return dl


# The lines of a row of lots: (town's lines, row of the eight, colour).
LINES = ([(0, 7, "N")] + [(s, k, "WE"[s]) for k in range(5) for s in (0, 1)]
         + [(0, 5, "N"), (0, 6, "W"), (1, 6, "E"), (0, 7, "N"), (None, 0, " ")])
assert len(LINES) == 16


def screen(board, land, cursor=None):
    """128 lines of 40 blocks: ' ' or the colour's letter, W, E or N."""
    out = []
    for row in range(H):
        for s, k, colour in LINES:
            line = ""
            for col in range(W):
                i = row * W + col
                n = 0 if s is None else lot_rows(board[i], land[i], cursor == i)[s][k]
                line += "".join(colour if n & (1 << b) else " " for b in range(4))
            out.append(line)
    return out


# ---- the sample position

def sample_game():
    g = G.Game(SAMPLE_SEED)
    west, east = rivals.make("spread", SAMPLE_SEED), rivals.make("spread", SAMPLE_SEED + 5000)
    while g.winner is None and g.month < SAMPLE_MONTH:
        g.step(west.choose(g, G.WEST), east.choose(g, G.EAST))
    return g


def sample():
    """(lots, land): 80 bytes each. Two lots are marked cut off, one of each
    town's, so that the look of it can be seen."""
    g = sample_game()
    kind = {G.HOUSE: HOUSE, G.SHOP: SHOP, G.WORKS: WORKS, G.HALL: HALL}
    ground = {G.PLAIN: PLAIN, G.WOOD: WOOD, G.WATER: WATER, G.PRIZE: CROSS}
    lots, land = [], []
    for i in range(LOTS):
        land.append(ground[g.land[i]])
        if g.owner[i] == G.NOBODY:
            lots.append(0)
        else:
            owner = 1 if g.owner[i] == G.WEST else 2
            lots.append((owner << 4) | (kind[g.kind[i]] << 2) | g.size[i] | (CUT if g.cut[i] else 0))
    for owner in (1, 2):
        edge = [i for i in range(LOTS) if (lots[i] >> 4) & 3 == owner and lots[i] & 3 and (lots[i] >> 2) & 3 != HALL
                and i // W in (0, H - 1) and not lots[i] & CUT]
        assert edge, "no lot of town %d to mark cut off" % owner
        lots[edge[-1 if owner == 1 else 0]] |= CUT
    return lots, land


def status_text():
    g = sample_game()
    text = "W $%02d %03d M%03d %03d $%02d E" % (min(99, g.money[G.WEST]), g.people(G.WEST), g.month,
                                           g.people(G.EAST), min(99, g.money[G.EAST]))
    assert len(text) == 24, text
    return text


# ---- the bars under the board: 32 lines, in 11 bands

def hud_numbers():
    """What the bars show, from the sample game."""
    g = sample_game()
    kind = {G.HOUSE: HOUSE, G.SHOP: SHOP, G.WORKS: WORKS, G.HALL: HALL}
    left = 1 - g.month / g.rules["months"]
    return {"money": (g.money[G.WEST], g.money[G.EAST]),
            "tool": (kind[g.tool[G.WEST]], kind[g.tool[G.EAST]]),
            "people": (g.people(G.WEST), g.people(G.EAST)), "time": left}


HUD_TOP = 2             # the bands above the board: the time bar and a dark one
SHOWN = (HOUSE, SHOP, WORKS, HALL)      # the pictures over the money bar, from the edge inwards
PRICES = (3, 5, 8, 30)                  # and what each costs


def hud_bands(n=None):
    """[(lines, 40 blocks as a string of # and .)]. The left 20 blocks are
    the western town's colour, the right 20 the eastern's."""
    n = n or hud_numbers()
    dark = "." * 40

    def halves(west, east):         # each given from the screen's edge inwards
        return west + east[::-1]

    def bar(k, most=20):
        k = max(0, min(most, k))
        return "#" * k + "." * (20 - k)

    # who is ahead: a bar from the middle towards the side of the town with
    # more people, a block for 2 people of lead. People decide the game when
    # time runs out.
    d = n["people"][0] - n["people"][1]
    k = min(20, (abs(d) + 1) // 2)
    lead = bar(k)[::-1] + "." * 20 if d > 0 else "." * 20 + bar(k)
    # what each town can buy. Four pictures from the screen's edge inwards:
    # a house, a shop, works, a hall, 4 blocks each. The money bar under them
    # fills the 4 blocks under a picture as the town's money climbs from the
    # last price to that picture's, so a bar that has passed under a picture
    # can pay for it. A mark above a picture: that is what fire builds.
    def filled(money):
        blocks, last = 0, 0
        for price in PRICES:
            blocks += max(0, min(4, 4 * (money - last) // (price - last)))
            last = price
        return blocks

    def side(s, r):
        if r == "mark":
            out = "".join((".#.." if kind == n["tool"][s] else "....") for kind in SHOWN)    # a pointer, one block
        elif r == "money":
            out = "#" * filled(n["money"][s]) + "." * (16 - filled(n["money"][s]))
        else:
            # a picture the town cannot pay for is broken: every other row only
            out = "".join((SHAPES[kind][2].split()[r] if n["money"][s] >= price or r % 2 == 0 else "...") + "."
                          for kind, price in zip(SHOWN, PRICES))
        return out + "...."

    rows = [(2, halves(side(0, "mark"), side(1, "mark")))]
    rows += [(2, halves(side(0, r), side(1, r))) for r in range(5)]
    rows += [(1, dark), (3, halves(side(0, "money"), side(1, "money")))]
    # time left: a bar that shrinks to the middle
    t = round(20 * n["time"])
    clock = halves(bar(t)[::-1], bar(t)[::-1])
    return ([(2, clock), (2, dark)]                                 # above the board
            + [(2, dark), (6, lead), (2, dark)] + rows
            + [(1, dark)])                                          # 27 lines: the kit ends the 28th


def pf_bytes(blocks):
    """40 blocks to the six bytes: PF0, PF1, PF2 for the left, then the right."""
    out = []
    for half in (blocks[:20], blocks[20:]):
        out.append(sum(1 << (4 + j) for j in range(4) if half[j] == "#"))
        out.append(sum(1 << (7 - j) for j in range(8) if half[4 + j] == "#"))
        out.append(sum(1 << j for j in range(8) if half[12 + j] == "#"))
    return out


def hud_screen():
    """(4 lines above the board, 28 below): lines of 40, ' ', N, W or E."""
    out = []
    for i, (lines, blocks) in enumerate(hud_bands()):
        line = "".join(("N" if i < HUD_TOP else "W" if x < 20 else "E") if c == "#" else " "
                       for x, c in enumerate(blocks))
        out += [line] * lines
    out.append(" " * 40)
    assert len(out) == 32
    return out[:4], out[4:]


THING6 = ["HOUSE ", "SHOP  ", "WORKS ", "HALL  ", "PLAIN ", "WOOD  ", "WATER ", "CROSS "]
OWNER12 = ["NOBODY'S    ", "WEST        ", "EAST        ", "WEST CUT OFF", "EAST CUT OFF"]


def lot_text(lot, land, index):
    name = "ABCDEFGHIJ"[index % W] + str(index // W + 1) + " "
    owner = (lot >> 4) & 3
    if owner == 0:
        return name + THING6[4 + land] + "   " + OWNER12[0]
    return (name + THING6[(lot >> 2) & 3] + " " + str(lot & 3) + " "
            + OWNER12[owner + (2 if lot & CUT else 0)])


def dotbytes(values):
    return ", ".join("$%02X" % v for v in values)


def write(gen):
    os.makedirs(gen, exist_ok=True)
    with open(os.path.join(gen, "glyphs.inc"), "w") as f:
        f.write("; Made by tools/colour.py. Six bytes a tile: five rows of letter and the size bar.\n")
        f.write("; Bit 0 is the left block.\nGlyph\n")
        global PICTURES
        PICTURES = False
        for t in range(36):
            f.write("        .byte %s\n" % dotbytes(glyph(t)))
        PICTURES = True
        f.write("; The same as pictures.\nPicture\n")
        for t in range(36):
            f.write("        .byte %s\n" % dotbytes(glyph(t)))
        f.write("Rev4    .byte %s\n" % dotbytes(REV4))
        f.write("ColReg  .byte %s\n" % ", ".join(str(v) for v in COL_REG))
        f.write("ColRev  .byte %s\n" % dotbytes([0x80 * v for v in COL_REV]))
        f.write("ColHigh .byte %s\n" % dotbytes([0x80 * v for v in COL_HIGH]))
        f.write("ColKeep .byte %s\n" % dotbytes([0x0F if v else 0xF0 for v in COL_HIGH]))
    lots, land = sample()
    with open(os.path.join(gen, "sample.inc"), "w") as f:
        f.write("; Made by tools/colour.py: land %d of the model, 10 lots wide, at month %d.\n" % (SAMPLE_SEED, SAMPLE_MONTH))
        f.write("Sample\n")
        for y in range(H):
            f.write("        .byte %s\n" % dotbytes(lots[y * W:(y + 1) * W]))
        f.write("Land\n")
        for y in range(H):
            f.write("        .byte %s\n" % dotbytes(land[y * W:(y + 1) * W]))
    bands = hud_bands()
    with open(os.path.join(gen, "hud.inc"), "w") as f:
        f.write("; Made by tools/colour.py: the bars under the board, from the sample game.\n")
        f.write("HUD_BANDS = %d\n" % len(bands))
        f.write("HUD_TOP = %d                     ; the bands above the board\n" % HUD_TOP)
        # the cartridge draws the last dark line above the board itself
        f.write("HudLines .byte %s\n" % ", ".join(str(n - (i == HUD_TOP - 1)) for i, (n, _) in enumerate(bands)))
        data = [pf_bytes(b) for _, b in bands]
        for i, name in enumerate("ABCDEF"):
            f.write("Hud%s    .byte %s\n" % (name, dotbytes([d[i] for d in data])))


def show_board():
    lots, land = sample()
    for line in screen(lots, land, cursor=0):
        print(line.rstrip())
    for line in hud_screen()[1]:
        print(line.rstrip())
    print(hud_numbers())


def show():
    names = ["house", "shop", "works", "hall"]
    for kind in range(4):
        print("%s: marked, sizes 1 to 3, size 3 cut off" % names[kind])
        tiles = [glyph(kind << 2 | s) for s in range(4)] + [glyph(kind << 2 | 3 | 16)]
        for r in range(6):
            print("   " + "   ".join("".join("#" if t[r] & (1 << b) else "." for b in range(4)) for t in tiles))
            if r == 4:
                print()
    print("land nobody owns: plain, wood, water, crossroads")
    for r in range(5):
        print("   " + "   ".join("".join("#" if glyph(32 + t)[r] & (1 << b) else "." for b in range(4)) for t in range(4)))


if __name__ == "__main__":
    if "--show" in sys.argv:
        show()
    elif "--board" in sys.argv:
        show_board()
    else:
        write(sys.argv[1])
