"""Tables the cartridge is built from, and the model its tests compare with.

    python3 tools/gen.py build/gen

The pictures and where a lot's blocks go in the playfield are the colour
look test's (../colour-test/tools/colour.py). The rules are ../model/game.py.

Lands. The model draws a land from a number, and throws it away and draws
again until the two towns have a fair share of it: 27 tries on average and
as many as 143. A 2600 has no time for that, so the cartridge carries 255
lands ready drawn: 24 bytes each, 85 to a slice of ROM. Land n here is the
land of the model's Game(n).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "colour-test", "tools"))
import colour                   # noqa: E402  (puts ../model on the path, 10 lots wide)
import game as G                # noqa: E402

W, H, LOTS = G.W, G.H, G.LOTS
assert (W, H) == (10, 8)
assert (G.PLAIN, G.WOOD, G.WATER, G.PRIZE) == (0, 1, 2, 3)
assert (G.HOUSE, G.SHOP, G.WORKS, G.HALL) == (0, 1, 2, 3)
LANDS = 255
CUT = 0x40
CAP1, CAP2 = 0b1111, 0b0101     # the cursors' bars: player 1 whole, player 2 broken


PER_SLICE = 85
PRICES = [G.RULES["price"][k] for k in (G.HOUSE, G.SHOP, G.WORKS, G.HALL)]
KINDS = {G.HOUSE: colour.HOUSE, G.SHOP: colour.SHOP, G.WORKS: colour.WORKS, G.HALL: colour.HALL}


def sides_of(homes):
    """(the cartridge's first town, its second), as the model's sides. The
    model puts its two halls down by chance, so its WEST may start to the
    right of its EAST. The cartridge's first town, yellow, with its bars on
    the left, is always the one whose hall is further left. The rules treat
    the two sides alike, so this only changes their names."""
    if homes[G.WEST] % W <= homes[G.EAST] % W:
        return G.WEST, G.EAST
    return G.EAST, G.WEST


def sides(g):
    return sides_of(g.home)


def land_bytes(n):
    """Land n as the cartridge keeps it: 20 bytes of four lots, two bits a
    lot, the first lot lowest; then the first town's hall's lot, the
    second's, and two spare."""
    land, homes = G.make_world(n, G.RULES)
    out = [sum(land[4 * j + k] << (2 * k) for k in range(4)) for j in range(20)]
    a, b = sides_of(homes)
    return out + [homes[a], homes[b], 0, 0]


def money_blocks(money):
    """How many of the 16 blocks under the pictures a town's money fills."""
    blocks, last = 0, 0
    for price in PRICES:
        blocks += max(0, min(4, 4 * (money - last) // (price - last)))
        last = price
    return blocks


def time_blocks(month, months):
    """Blocks of the time bar left, each way from the middle, of 20."""
    return round(20 * (1 - month / months))


def mid(k):
    """A bar of k blocks each way from the middle: the six playfield bytes."""
    return colour.pf_bytes("." * (20 - k) + "#" * (2 * k) + "." * (20 - k))


# ---- what the cartridge should hold, from a game of the model

def lot_bytes(g):
    """The cartridge's byte for each lot: size, kind, owner, cut off."""
    out = []
    first = sides(g)[0]
    for i in range(LOTS):
        if g.owner[i] == G.NOBODY:
            out.append(CUT if g.cut[i] else 0)
        else:
            owner = 1 if g.owner[i] == first else 2
            out.append((owner << 4) | (g.kind[i] << 2) | g.size[i] | (CUT if g.cut[i] else 0))
    return out


def ext_bytes(g):
    """And the second: months safe from being taken, months rallied. (Bit 7
    of it in the cartridge says the lot must be drawn again.)"""
    return [g.cool[i] | (g.rallied[i] << 2) for i in range(LOTS)]


def land_ram(land):
    """The land as the cartridge's RAM has it: bit 7 on a lot at the right
    edge and bit 6 on one at the left."""
    return [k | (0x80 if i % W == W - 1 else 0x40 if i % W == 0 else 0) for i, k in enumerate(land)]


def display_list(g, cursors=(), over=False):
    """The 768 bytes the display routine reads. cursors: (lot, bar) to show.
    over: the second copy, the two towns' pictures changed over."""
    lots = lot_bytes(g)
    dl = [0] * 768
    for i in range(LOTS):
        col, row = i % W, i // W
        west, east = colour.lot_rows(lots[i], g.land[i])
        for lot, bar in cursors:
            if lot == i:
                west[7] |= bar
        if over:
            west, east = ([east[k] if k < 5 else west[k] for k in range(8)],
                          [west[k] if k < 5 else 0 for k in range(8)])
        for s, rows in enumerate((west, east)):
            for k, n in enumerate(rows):
                dl[(s * 6 + colour.COL_REG[col]) * 64 + row * 8 + k] |= colour.place(n, col)
    return dl


POINTER_BAND = 5        # the pointer: a white line over the picture of what fire builds
POINTER_UNDER = 11      # and one under it, as the cursor on the board has
POINTER = ("###.", "#.#.")      # the first player's whole, the second's broken, as their cursors are

# The end of the game: two lines of words over the middle of the board, in
# the winner's colour, between two white lines. The letters are the kit's.
BANNERS = (("PLAYER 1", "WINS"), ("PLAYER 2", "WINS"), ("DRAW", ""))
WHOLE = (0xF0, 0xFF, 0xFF, 0xF0, 0xFF, 0xFF)    # every block of a line lit: PF0 shows four bits only
BANNER_ROW = 3          # the rows of lots the two lines take: this and the next


def banner_bytes(outcome, line, k):
    """Row k, 0 to 4, of a line of the words: the six playfield bytes."""
    sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
    import make_font
    text = BANNERS[outcome][line]
    blocks = "." * 40
    if text:
        row = ".".join(make_font.G[c][k] if c != " " else "..." for c in text)
        left = (40 - len(row)) // 2
        blocks = "." * left + row + "." * (40 - left - len(row))
    return colour.pf_bytes(blocks)


def banner_over(dl, outcome, over=False):
    """The picture's 768 bytes with the words put over them. outcome: 0 the
    first town won, 1 the second, 2 a draw."""
    dl = list(dl)
    for line in (0, 1):
        for j in range(6):
            for k in range(8):
                text = banner_bytes(outcome, line, k)[j] if k < 5 else 0
                towns = [text if outcome != 1 else 0, text if outcome != 0 else 0]
                if over:
                    towns.reverse()
                if k == 5 and line == 1:
                    towns[0] = WHOLE[j]         # the white line under the words
                y = (BANNER_ROW + line) * 8 + k
                dl[j * 64 + y] = towns[0]
                dl[(6 + j) * 64 + y] = towns[1]
    for j in range(6):                          # and the white line over them
        dl[j * 64 + (BANNER_ROW - 1) * 8 + 5] = WHOLE[j]
    return dl


def hud_of(money, tool, people, blocks_of_time, pointer=True):
    """The bars: 14 bands of six playfield bytes. money, tool and people
    are (west, east); the tools are the model's kinds. The pointer is two
    white lines the width of a picture, over and under what fire builds,
    and it comes and goes with the cursors."""
    n = {"money": money, "tool": (KINDS[tool[0]], KINDS[tool[1]]), "people": people,
         "time": blocks_of_time / 20}
    bands = [colour.pf_bytes(blocks) for _, blocks in colour.hud_bands(n)]
    half = ["".join((POINTER[s] if pointer and k == tool[s] else "....") for k in range(4)) + "...." for s in (0, 1)]
    bands[POINTER_BAND] = bands[POINTER_UNDER] = colour.pf_bytes(half[0] + half[1][::-1])
    return bands


def hud(g, blocks_of_time=20, pointer=True):
    a, b = sides(g)
    return hud_of((g.money[a], g.money[b]), (g.tool[a], g.tool[b]),
                  (g.people(a), g.people(b)), blocks_of_time, pointer)


def dotbytes(values):
    return ", ".join("$%02X" % v for v in values)


def rows(f, label, values, per=16):
    f.write("%s\n" % label)
    for i in range(0, len(values), per):
        f.write("        .byte %s\n" % dotbytes(values[i:i + per]))


def write(gen):
    os.makedirs(gen, exist_ok=True)
    colour.PICTURES = True
    with open(os.path.join(gen, "glyphs.inc"), "w") as f:
        f.write("; Made by tools/gen.py. Six bytes a tile: five rows of picture, and one spare.\n")
        f.write("; Bit 0 is the left block. Tiles 0-31: size, kind, cut off (16). 32-35: land.\n")
        rows(f, "Picture", [v for t in range(36) for v in colour.glyph(t)], 6)
        rows(f, "Rev4", colour.REV4)
        f.write("ColReg  .byte %s\n" % ", ".join(str(v) for v in colour.COL_REG))
        f.write("ColRev  .byte %s\n" % dotbytes([0x80 * v for v in colour.COL_REV]))
        f.write("ColHigh .byte %s\n" % dotbytes([0x80 * v for v in colour.COL_HIGH]))
        f.write("ColKeep .byte %s\n" % dotbytes([0x0F if v else 0xF0 for v in colour.COL_HIGH]))
    with open(os.path.join(gen, "grid6.inc"), "w") as f:
        f.write("; Made by tools/gen.py: a lot's column and row, again, for the rival's slice.\n")
        rows(f, "ColOf6", [i % W for i in range(LOTS)], 10)
        rows(f, "RowOf6", [i // W for i in range(LOTS)], 10)
    with open(os.path.join(gen, "grid.inc"), "w") as f:
        f.write("; Made by tools/gen.py: a lot's column and row.\n")
        rows(f, "ColOf", [i % W for i in range(LOTS)], 10)
        rows(f, "RowOf", [i // W for i in range(LOTS)], 10)
    for s in range(3):
        with open(os.path.join(gen, "lands%d.inc" % s), "w") as f:
            f.write("; Made by tools/gen.py: lands %d to %d, 24 bytes each.\n" % (s * PER_SLICE + 1, (s + 1) * PER_SLICE))
            for n in range(s * PER_SLICE + 1, (s + 1) * PER_SLICE + 1):
                f.write("        .byte %s\n" % dotbytes(land_bytes(n)))
    with open(os.path.join(gen, "prices.inc"), "w") as f:
        f.write("; Made by tools/gen.py: what a house, a shop, works and a hall cost.\n")
        f.write("PriceOf .byte %s\n" % ", ".join(str(p) for p in PRICES))
    with open(os.path.join(gen, "months.inc"), "w") as f:
        r = G.RULES
        f.write("; Made by tools/gen.py: numbers of the rules, and the time bar month by month.\n")
        f.write("MONTHS = %d\nTOWN_FREE = %d\nMONTH_FRAMES = %d\n" % (r["months"], r["town_free"], 15 * r["ticks_a_month"]))
        for name in ("hall_income", "prize_money", "shop_most", "shop_houses", "town_shift", "build_chance",
                     "grow_chance", "rally", "works_bonus", "hall_guard", "cool", "prize_people", "max_money"):
            f.write("R_%s = %d\n" % (name.upper(), r[name]))
        rows(f, "TimeBlocks", [time_blocks(m, r["months"]) for m in range(r["months"] + 1)])
    with open(os.path.join(gen, "banner.inc"), "w") as f:
        f.write("; Made by tools/gen.py: the words at the end of the game. For each of three\n")
        f.write("; endings, two lines; for each line five rows; for each row six playfield bytes.\n")
        f.write("BannerText\n")
        for outcome in range(3):
            for line in (0, 1):
                for k in range(5):
                    f.write("        .byte %s\n" % dotbytes(banner_bytes(outcome, line, k)))
    with open(os.path.join(gen, "bars.inc"), "w") as f:
        f.write("; Made by tools/gen.py: the bars under and over the board.\n")
        rows(f, "MoneyBlocks", [money_blocks(m) for m in range(31)])
        for j, name in enumerate(("MidWA", "MidWB", "MidWC", "MidEA", "MidEB", "MidEC")):
            rows(f, name, [mid(k)[j] for k in range(21)], 21)
        f.write("PriceHud .byte %s\n" % ", ".join(str(p) for p in PRICES))
        for kind in range(4):       # the pictures over the money bar are the full-size ones
            assert colour.glyph(kind * 4 + 3)[:5] == [colour.nib(r) for r in colour.SHAPES[kind][2].split()]
    with open(os.path.join(gen, "hud.inc"), "w") as f:
        bands = colour.hud_bands()
        f.write("; Made by tools/gen.py: the lines in each band of the bars.\n")
        f.write("HUD_BANDS = %d\nHUD_TOP = %d\n" % (len(bands), colour.HUD_TOP))
        lines = [n - (i == colour.HUD_TOP - 1) for i, (n, _) in enumerate(bands)]
        lines[POINTER_BAND - 1] += 1        # the pointer's line over the pictures is one line, as the
        lines[POINTER_BAND] -= 1            # cursor's bars on the board are, and so is the one under
        assert lines[POINTER_BAND] == 1 and lines[POINTER_UNDER] == 1
        f.write("HudLines .byte %s\n" % ", ".join(str(n) for n in lines))
        # what each band shows: 0 dark, 1 time, 2 who is ahead, 3 the pointer,
        # 4 to 8 the rows of the pictures, 9 money
        f.write("HudKind .byte 1, 0, 0, 2, 0, 3, 4, 5, 6, 7, 8, 3, 9, 0\n")
        # how the playfield is coloured in each: $12 the towns' two colours, $10 its own, white
        f.write("HudMode .byte $10, $10, $12, $12, $12, $10, $12, $12, $12, $12, $12, $10, $12, $12\n")


if __name__ == "__main__":
    write(sys.argv[1])
