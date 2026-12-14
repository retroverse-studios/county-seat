"""The look test's pictures and its sample position, in one place.

    python3 tools/board.py build/gen      writes tiles.inc and sample.inc
    python3 tools/board.py --show         prints every lot's picture
    python3 tools/board.py --board        prints the sample board

Also the model the test compares the cartridge with: tile_rows() says what
a lot shows, and render() draws the whole board as a set of lit dots.

A lot is 8 dots across and 8 down: one byte of the kit's picture wide. The
land is 12 lots by 8: 96 dots by 64, which is all of the kit's picture
above its two lines of text.

A lot's byte, in the cartridge's RAM:
    bits 0-1  the size: 0 is marked and not yet built, then 1, 2, 3
    bits 2-3  the kind: house, shop, works, hall
    bits 4-5  the owner: nobody, the western town, the eastern town
    bit 6     cut off from its hall
The land under each lot (plain, wood, water, crossroads) does not change,
so it is a table in ROM.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "model"))
import game as G        # noqa: E402
import rivals           # noqa: E402

W, H = 12, 8
LOTS = W * H
PLAIN, WOOD, WATER, CROSS = 0, 1, 2, 3
HOUSE, SHOP, WORKS, HALL = 0, 1, 2, 3
CUT = 0x40

# The sample position: two of the model's players, a little under half way.
SAMPLE_SEED = 7
SAMPLE_MONTH = 70

# ---- a building, 5 dots by 5, at each size. Size 0 is a marked lot.

MARKED = """
.....
.....
..#..
.....
....."""

SHAPES = {
    HOUSE: ["""
.....
.....
..#..
.###.
.###.""", """
.....
..#..
.###.
#####
.###.""", """
..#..
.###.
#####
#####
#####"""],
    SHOP: ["""
.....
.....
.....
.###.
.#.#.""", """
.....
.....
#####
#...#
#.#.#""", """
#####
#####
#...#
#.#.#
#.#.#"""],
    WORKS: ["""
.....
.....
.#...
.###.
.###.""", """
.....
.#...
.#.#.
.###.
.###.""", """
#....
#.#.#
#####
#####
#####"""],
    HALL: ["""
.....
.....
.#.#.
.###.
.###.""", """
.....
#.#.#
#####
#####
##.##""", """
#.#.#
#####
#####
##.##
##.##"""],
}

LAND = {
    PLAIN: """
........
........
........
........
........
........
........
........""",
    WOOD: """
........
..#.....
.###..#.
..#..###
......#.
.#......
###.....
.#......""",
    WATER: """
........
.#...#..
#.#.#.#.
........
...#...#
..#.#.#.
........
........""",
    CROSS: """
...#....
...#....
...#....
#######.
...#....
...#....
...#....
........""",
}


def rows_of(drawing, width):
    rows = drawing.strip("\n").split("\n")
    assert all(len(r) == width for r in rows), drawing
    return [sum(1 << (width - 1 - i) for i, ch in enumerate(r) if ch == "#") for r in rows]


def shape(kind, size):
    """A building as five numbers of 5 bits, top row first."""
    return rows_of(MARKED if size == 0 else SHAPES[kind][size - 1], 5)


def tile_rows(lot, land):
    """What a lot shows: eight bytes, top row first. Bit 7 is the left dot.

    The western town's lots are light with the building dark. The eastern
    town's are dark with the building light. The right column and the bottom
    row of every lot are dark, so lots stand apart. A lot on a crossroads has
    a dot in each corner. A lot that is cut off shows every other dot only.
    """
    owner = (lot >> 4) & 3
    if owner == 0:
        return rows_of(LAND[land], 8)
    glyph = [0] + [g << 2 for g in shape((lot >> 2) & 3, lot & 3)] + [0]   # 7 rows, in columns 1 to 5
    if land == CROSS:
        glyph[0] |= 0x82
        glyph[6] |= 0x82
    rows = [g ^ 0xFE if owner == 1 else g for g in glyph] + [0]
    if lot & CUT:
        rows = [r & (0xAA if i % 2 == 0 else 0x54) for i, r in enumerate(rows)]
    return rows


# Tiles in the cartridge: 4 of land, then owner, kind and size, then the same
# on a crossroads. Being cut off is worked out as the lot is drawn.
def tile_index(lot, land):
    if not lot & 0x30:
        return land
    return (lot & 0x3F) - 12 + (32 if land == CROSS else 0)


def all_tiles():
    tiles = [tile_rows(0, land) for land in range(4)]
    for land in (PLAIN, CROSS):
        for owner in (1, 2):
            for kind in range(4):
                for size in range(4):
                    tiles.append(tile_rows((owner << 4) | (kind << 2) | size, land))
    return tiles


CURSOR = [0xFF] + [0x81] * 6 + [0xFF]       # a ring, turned over the lot's picture
CUT_MASK = [0xAA, 0x54] * 4


def render(board, land, skip=()):
    """The board as a set of lit (column, row). skip: lot numbers left out."""
    lit = set()
    for i, lot in enumerate(board):
        if i in skip:
            continue
        x0, y0 = (i % W) * 8, (i // W) * 8
        for r, bits in enumerate(tile_rows(lot, land[i])):
            for c in range(8):
                if bits & (0x80 >> c):
                    lit.add((x0 + c, y0 + r))
    return lit


def lot_dots(lot, land, index, cursor=False):
    x0, y0 = (index % W) * 8, (index // W) * 8
    rows = tile_rows(lot, land)
    if cursor:
        rows = [a ^ b for a, b in zip(rows, CURSOR)]
    return {(x0 + c, y0 + r) for r, bits in enumerate(rows) for c in range(8) if bits & (0x80 >> c)}


# ---- the sample position

def sample_game():
    g = G.Game(SAMPLE_SEED)
    west, east = rivals.make("spread", SAMPLE_SEED), rivals.make("bank", SAMPLE_SEED + 5000)
    while g.winner is None and g.month < SAMPLE_MONTH:
        g.step(west.choose(g, G.WEST), east.choose(g, G.EAST))
    return g


def sample():
    """(lots, land): 96 bytes each. A look test must show a cut-off lot, and
    the sample game has none at this month, so two lots are marked cut off."""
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
    shown = 0
    for i in (3 * W + 11, 7 * W + 3):           # one of each town's, at an edge
        if lots[i] & 0x30 and lots[i] & 3:
            lots[i] |= CUT
            shown += 1
    assert shown == 2, "the sample's cut-off lots have moved"
    return lots, land


def status_text():
    g = sample_game()
    text = "W $%02d %03d M%03d %03d $%02d E" % (g.money[G.WEST], g.people(G.WEST), g.month,
                                           g.people(G.EAST), g.money[G.EAST])
    assert len(text) == 24, text
    return text


THING6 = ["HOUSE ", "SHOP  ", "WORKS ", "HALL  ", "PLAIN ", "WOOD  ", "WATER ", "CROSS "]
OWNER12 = ["NOBODY'S    ", "WEST        ", "EAST        ", "WEST CUT OFF", "EAST CUT OFF"]


def lot_text(lot, land, index):
    """The 24 characters the line under the board shows for a lot."""
    name = "ABCDEFGHIJKL"[index % W] + str(index // W + 1) + " "
    owner = (lot >> 4) & 3
    if owner == 0:
        return name + THING6[4 + land] + "   " + OWNER12[0]
    return (name + THING6[(lot >> 2) & 3] + " " + str(lot & 3) + " "
            + OWNER12[owner + (2 if lot & CUT else 0)])


# ---- what the cartridge is built from

def dotbytes(values):
    return ", ".join("$%02X" % v for v in values)


def write(gen):
    os.makedirs(gen, exist_ok=True)
    tiles = all_tiles()
    with open(os.path.join(gen, "tiles.inc"), "w") as f:
        f.write("; Made by tools/board.py. Each tile is 8 bytes, top row first.\n")
        f.write("NTILES  = %d\n" % len(tiles))
        f.write("Tiles\n")
        for t in tiles:
            f.write("        .byte %s\n" % dotbytes(t))
        f.write("TileLo\n")
        for i in range(0, len(tiles), 8):
            f.write("        .byte %s\n" % ", ".join("<(Tiles+%d)" % (t * 8) for t in range(i, min(i + 8, len(tiles)))))
        f.write("TileHi\n")
        for i in range(0, len(tiles), 8):
            f.write("        .byte %s\n" % ", ".join(">(Tiles+%d)" % (t * 8) for t in range(i, min(i + 8, len(tiles)))))
        f.write("; The cursor's ring, and the dots a cut-off lot keeps.\n")
        f.write("CurRing .byte %s\n" % dotbytes(CURSOR))
        f.write("CutMask .byte %s\n" % dotbytes(CUT_MASK))
    lots, land = sample()
    with open(os.path.join(gen, "sample.inc"), "w") as f:
        f.write("; Made by tools/board.py: land %d of the model at month %d.\n" % (SAMPLE_SEED, SAMPLE_MONTH))
        f.write("Sample\n")
        for y in range(H):
            f.write("        .byte %s\n" % dotbytes(lots[y * W:(y + 1) * W]))
        f.write("Land\n")
        for y in range(H):
            f.write("        .byte %s\n" % dotbytes(land[y * W:(y + 1) * W]))
        f.write('Status  .byte "%s"\n' % status_text())
        for label, words in (("Thing6", THING6), ("Owner12", OWNER12)):
            f.write("%s\n" % label)
            for w in words:
                f.write('        .byte "%s"\n' % w)


def show():
    names = ["house", "shop", "works", "hall"]
    for land, name in enumerate(["plain", "wood", "water", "crossroads"]):
        print(name)
        for bits in tile_rows(0, land):
            print("   " + "".join("#" if bits & (0x80 >> c) else "." for c in range(8)))
    for kind in range(4):
        for owner, who in ((1, "west"), (2, "east")):
            print("%s, %s: marked, then sizes 1 to 3, then size 3 cut off, then size 3 on a crossroads" % (names[kind], who))
            sets = [tile_rows((owner << 4) | (kind << 2) | s, PLAIN) for s in range(4)]
            sets.append(tile_rows((owner << 4) | (kind << 2) | 3 | CUT, PLAIN))
            sets.append(tile_rows((owner << 4) | (kind << 2) | 3, CROSS))
            for r in range(8):
                print("   " + "  ".join("".join("#" if t[r] & (0x80 >> c) else "." for c in range(8)) for t in sets))


def show_board():
    lots, land = sample()
    lit = render(lots, land)
    for y in range(H * 8):
        print("".join("#" if (x, y) in lit else " " for x in range(W * 8)))


if __name__ == "__main__":
    if "--show" in sys.argv:
        show()
    elif "--board" in sys.argv:
        show_board()
        print(status_text())
    else:
        write(sys.argv[1])
