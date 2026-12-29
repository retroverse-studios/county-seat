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


FOG_TILE = 36           # a plain square: a lot of the second town's, in fog
FOG_ROWS = [0b0111] * 5 + [0]


def display_list(g, cursors=(), over=False, fog=False):
    """The 768 bytes the display routine reads. cursors: (lot, bar) to show.
    over: the second copy, the two towns' pictures changed over. fog: the
    second town's lots are plain squares, all but its halls, until the game
    is over."""
    lots = lot_bytes(g)
    dl = [0] * 768
    for i in range(LOTS):
        col, row = i % W, i // W
        west, east = colour.lot_rows(lots[i], g.land[i])
        if fog and g.winner is None and lots[i] & 0x30 == 0x20 and lots[i] & 0x0C != 0x0C:
            east = FOG_ROWS[:5] + [0, 0, 0]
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

# The end of the game: two lines of words over the middle of the board, white,
# between two lines of the winner's colour. The letters are the kit's.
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


# The lands with names: ten of the 255 that differ most, and what sets each apart.
NAMED = (("OLD COUNTY", 1),     # the first land
         ("OPEN PLAIN", 100),   # the least wood and water
         ("DEEP WOODS", 192),   # the most wood
         ("WETLANDS", 41),      # the most water
         ("GREAT LAKE", 33),    # one lake of 13 lots between the towns
         ("LONG WATER", 75),    # a water seven lots wide
         ("THE PONDS", 48),     # many small waters
         ("FAR TOWNS", 176),    # the halls as far apart as they get
         ("NEIGHBOURS", 52),    # and as near
         ("CROSSROADS", 8))     # the three crossroads midway between the towns
MENU_LINES = ("1 PLAYER", "2 PLAYERS", "EASY", "NORMAL", "HARD", "LEAN YEARS", "BOOM YEARS") \
    + tuple(name for name, _ in NAMED) + ("RANDOM",) \
    + ("SETTINGS", "FOG OFF", "FOG ON", "SOUND ON", "SOUND OFF", "STRIPED", "FILLED", "BACK") \
    + ("CONCEDE?", "DOWN: YES", "FIRE: NO") \
    + ("REPORT CARD", "THE TURN", "REPLAY", "QR CODE", "NEW GAME")
LINE_SETTINGS = 7 + len(NAMED) + 1      # and after it the settings page's lines, in pairs
SET_FOG, SET_FILLED, SET_QUIET = 0x80, 0x40, 0x20   # the settings: bits of the byte the cartridge calls SHORT
LINE_ASK = LINE_SETTINGS + 8            # and what is asked of a player who would concede
LINE_OVER = LINE_ASK + 3                # and the menu after a game
LINE_LAND = 7           # the first of the lands' lines
OPT_TWO, OPT_B = 0x80, 0x40     # the options byte: two players, game B; bits 2 to 5 the land
                                # chosen, 0 to 9 a named one and 10 any; its low two bits the level


def opt_land(opt):
    return opt >> 2 & 15


LINE_NONE = len(MENU_LINES)     # a line with nothing on it
TEXT_X = 56                     # where the 48 dots of small letters start, in colour clocks
MENU_ROWS = 4                   # the options: the rows the stick chooses from are 4 to 7, as they were
                                # when the options were drawn in the board's blocks


def text_dots(text):
    """Five rows of 48 dots: the words in the kit's small letters, 3 dots
    wide, a dot between, in the middle of the line."""
    sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
    import make_font
    out = []
    for k in range(5):
        row = ".".join(make_font.G[c][k] if c != " " else "..." for c in text)
        assert len(row) <= 48, text
        left = (48 - len(row)) // 2
        out.append(("." * left + row).ljust(48, "."))
    return out


def text_bytes(line, lines=None):
    """A line of the options as the six players' bytes: [player][row]."""
    lines = MENU_LINES if lines is None else lines
    rows = text_dots(lines[line] if line < len(lines) else "")
    return [[sum(0x80 >> b for b in range(8) if rows[r][k * 8 + b] == "#") for r in range(5)] for k in range(6)]


def menu_lines(opt, settings=0, page=0):
    """The line of words in each of the five rows: the title's page, or the settings'."""
    two, level = opt & OPT_TWO, opt & 3
    if page:
        s = LINE_SETTINGS + 1
        return [s + bool(settings & SET_FOG), s + 2 + bool(settings & SET_QUIET), s + 4 + bool(settings & SET_FILLED),
                s + 6, LINE_NONE]
    return [1 if two else 0, LINE_NONE if two else 2 + level, 6 if opt & OPT_B else 5, LINE_LAND + opt_land(opt),
            LINE_SETTINGS]


# The title: the name in big blocks, 5 wide and 5 tall, each block 4 TV lines.
BIG = {"C": (".####", "#....", "#....", "#....", ".####"), "O": (".###.", "#...#", "#...#", "#...#", ".###."),
       "U": ("#...#", "#...#", "#...#", "#...#", ".###."), "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#"),
       "T": ("#####", "..#..", "..#..", "..#..", "..#.."), "Y": ("#...#", ".#.#.", "..#..", "..#..", "..#.."),
       "S": (".####", "#....", ".###.", "....#", "####."), "E": ("#####", "#....", "####.", "#....", "#####"),
       "A": (".###.", "#...#", "#####", "#...#", "#...#"), "R": ("####.", "#...#", "####.", "#..#.", "#...#"),
       "P": ("####.", "#...#", "####.", "#....", "#...."), "D": ("####.", "#...#", "#...#", "#...#", "####.")}
TITLE_LINES = 68        # the lines the title takes: a block is 6 of them
TITLE_SHADES = (0xE, 0xC, 0xA, 0x8, 0x6)        # a word's five rows of blocks, light to dim


def title_lines(words=("COUNTY", "SEAT")):
    """The title's 68 TV lines: (40 blocks, colour, colour on a black and white set)."""
    out = [("." * 40, 0, 0)] * 2
    for word, hue in zip(words, (0x10, 0x90)):
        for k in range(5):
            row = ".".join(BIG[c][k] for c in word)
            at = (40 - len(row)) // 2
            out += [("." * at + row + "." * (40 - at - len(row)), hue | TITLE_SHADES[k], TITLE_SHADES[k])] * 6
        out += [("." * 40, 0, 0)] * (4 if word == words[0] else 2)
    assert len(out) == TITLE_LINES
    return out


# The report card, after a game: why it was won, and four marks for a town.
# In a one-player game the town is the player's; with two, the winner's.
CARD_REASONS = ("A DRAW", "WON BY HALL", "WON BY ROADS", "WON BY LAND", "WON BY HOMES", "CONCEDED")
CARD_SUBJECTS = ("HOMES", "TRADE", "FIGHT", "ROADS")
CARD_MARKS = ("STRONG", "GOOD", "FAIR", "WEAK")
CARD_TURN = ("THE TURN", "EARLY ON", "MIDWAY", "LATE ON", "PLAYER 1", "PLAYER 2", "WENT AHEAD", "PULLED AWAY",
             "PRESS FIRE")
CARD_LINES = CARD_REASONS + tuple(s + m.rjust(12 - len(s)) for s in CARD_SUBJECTS for m in CARD_MARKS) + CARD_TURN
LINE_TURN = len(CARD_LINES) - len(CARD_TURN)
# The turning point. The cartridge keeps who is ahead, and by how many people, for every month, in a
# byte, so a lead of more than 63 is kept as 63. Every fifth month it keeps the board as well.
RAM_S, SNAP_BANK = 4, 5         # RAM banks: what is kept through a game, and the boards, three to a bank
S_HIST = 30
SNAP_LAST = 31                  # the board as the game ended
LEAD_MOST = 63


def leads(g):
    """Who was ahead after each month, first town over second, as the cartridge keeps it."""
    a, b = sides(g)
    return [max(-LEAD_MOST, min(LEAD_MOST, (h[0] - h[1]) * (1 if a == G.WEST else -1))) for h in g.history]


def turn(g):
    """The turning point: (month, the second page's five lines, who led last, boards shown again).
    The month is the last the lead in people changed hands or, if it never did, the month the town
    that led had gained most in five. game.turning_point() in the model is close to this; here a
    level month between two leads does not hide a change, and only the leader's gains count."""
    lead = leads(g)
    was, flip, up, down = 0, 0, (0, 0), (0, 0)
    for m in range(1, len(lead)):
        if lead[m]:
            if was and (was < 0) != (lead[m] < 0):
                flip = m
            was = lead[m]
        if m >= 5:
            move = lead[m] - lead[m - 5]
            if move > up[0]:
                up = (move, m)
            if -move > down[0]:
                down = (-move, m)
    who = 1 if was < 0 else 0
    month = flip or (down if who else up)[1] or 1
    months = g.rules["months"]
    when = 0 if month <= months // 3 else 1 if month <= 2 * months // 3 else 2
    lines = [LINE_TURN, LINE_TURN + 1 + when, LINE_TURN + 4 + who, LINE_TURN + (6 if flip else 7), LINE_TURN + 8]
    last = g.month // 5
    s = max(1, min(last, (month + 2) // 5))
    return month, lines, who, list(range(max(1, s - 2), min(last, s + 2) + 1)) if last else []
CARD_HOMES = (68, 50, 33)       # people for STRONG, GOOD and FAIR: the quarters of 40 games between computer players
CARD_FIGHT = 6                  # lots taken, more than lost, for STRONG; as many for GOOD; 5 fewer for FAIR


def card(g, taken, two):
    """The five lines of the card for a finished game: (lines, the winner
    0, 1 or 2 for a draw, whose card it is)."""
    a, b = sides(g)
    towns = (a, b)
    won = {a: 0, b: 1}.get(g.winner, 2)
    who = won if two and won < 2 else 0

    def built(p, kind=None, cut_counts=True):
        return [i for i in range(LOTS) if g.owner[i] == p and g.size[i] and (kind is None or g.kind[i] == kind)
                and (cut_counts or not g.cut[i])]
    roads = [sum(1 for i in built(p) if g.land[i] == G.PRIZE) for p in towns]
    people = [g.people(p) for p in towns]
    if won == 2:
        reason = 0
    else:
        lost = 1 - won
        if g.how == "conceded":
            reason = 5
        elif not g.halls(towns[lost]):
            reason = 1
        elif roads[won] > roads[lost] and 4 * (roads[won] - roads[lost]) >= people[won] - people[lost]:
            reason = 2
        elif taken[won] >= taken[lost] + CARD_FIGHT:
            reason = 3
        else:
            reason = 4
    p, other = towns[who], 1 - who
    homes = sum(people[who] < n for n in CARD_HOMES)
    pay = min(4, len(built(p, G.SHOP, False)), len(built(p, G.HOUSE)) // 3)
    trade = min(3, 4 - pay)
    fight = 0 if taken[who] >= taken[other] + CARD_FIGHT else 1 if taken[who] >= taken[other] else \
        2 if taken[who] + 5 >= taken[other] else 3
    road = 3 - roads[who]
    n = len(CARD_REASONS)
    return [reason, n + homes, n + 4 + trade, n + 8 + fight, n + 12 + road], won, who


def banner_over(dl, outcome, over=False):
    """The picture's 768 bytes with the words put over them. outcome: 0 the
    first town won, 1 the second, 2 a draw."""
    dl = list(dl)
    for line in (0, 1):
        for j in range(6):
            for k in range(8):
                text = banner_bytes(outcome, line, k)[j] if k < 5 else 0
                towns = [text, text]            # white: the display routine colours both towns' lines so
                if k == 5 and line == 1:
                    towns[0] = WHOLE[j]         # the line under the words
                y = (BANNER_ROW + line) * 8 + k
                dl[j * 64 + y] = towns[0]
                dl[(6 + j) * 64 + y] = towns[1]
    for j in range(6):                          # and the line over them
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
        rows(f, "Picture", [v for t in range(36) for v in colour.glyph(t)] + FOG_ROWS, 6)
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
        f.write("TOWN_FREE_B = %d\n" % G.VARIATIONS["boom"]["town_free"])
        for name in ("hall_income", "prize_money", "shop_most", "shop_houses", "town_shift", "build_chance",
                     "grow_chance", "rally", "works_bonus", "hall_guard", "cool", "prize_people", "max_money"):
            f.write("R_%s = %d\n" % (name.upper(), r[name]))
        rows(f, "TimeBlocks", [time_blocks(m, r["months"]) for m in range(r["months"] + 1)])
    with open(os.path.join(gen, "menutext.inc"), "w") as f:
        f.write("; Made by tools/gen.py: the options' small letters. Txt0 to Txt5 are the six\n")
        f.write("; players' bytes; in each, five rows for every line of words, and a line of\n")
        f.write("; nothing last. No table crosses a page: the display routine counts on it.\n")
        every = [text_bytes(n) for n in range(LINE_NONE + 1)]
        lines = title_lines()
        title = [[colour.pf_bytes(b)[j] for b, _, _ in lines] for j in range(6)]
        for k in range(6):          # a page each: a table of letters, and one of the title's
            f.write("        align 256\n")
            rows(f, "Txt%d" % k, [v for line in every for v in line[k]], 5)
            rows(f, "Title%d" % k, title[k])
        rows(f, "TitleCol", [c for _, c, _ in lines])
        rows(f, "TitleBW", [c for _, _, c in lines])
        f.write("TEXT_X = %d\n" % TEXT_X)
    with open(os.path.join(gen, "cardtext.inc"), "w") as f:
        f.write("; Made by tools/gen.py: the report card's letters, laid out as the title's are.\n")
        every = [text_bytes(n, CARD_LINES) for n in range(len(CARD_LINES) + 1)]
        lines = title_lines(("REPORT", "CARD"))
        title = [[colour.pf_bytes(b)[j] for b, _, _ in lines] for j in range(6)]
        for k in range(6):
            f.write("        align 256\n")
            rows(f, "Ctx%d" % k, [v for line in every for v in line[k]], 5)
            rows(f, "Card%d" % k, title[k])
        rows(f, "CardCol", [c for _, c, _ in lines])
        rows(f, "CardBW", [c for _, _, c in lines])

    with open(os.path.join(gen, "menunum.inc"), "w") as f:
        f.write("; Made by tools/gen.py: numbers the title and options go by.\n")
        f.write("LINE_ASK = %d\nLINE_OVER = %d\nLINE_LAND = %d\nLINE_NONE = %d\nLINE_SETTINGS = %d\nLANDS_NAMED = %d\nTITLE_LINES = %d\n"
                % (LINE_ASK, LINE_OVER, LINE_LAND, LINE_NONE, LINE_SETTINGS, len(NAMED), TITLE_LINES))
        f.write("FOG_TILE = %d\n" % FOG_TILE)
        f.write("CARD_REASONS = %d\nCARD_FIGHT = %d\nCARD_H0 = %d\nCARD_H1 = %d\nCARD_H2 = %d\n"
                % ((len(CARD_REASONS), CARD_FIGHT) + CARD_HOMES))
        f.write("LINE_TURN = %d\nRAM_S = %d\nSNAP_BANK = %d\nS_HIST = %d\nSNAP_LAST = %d\nLEAD_MOST = %d\n"
                % (LINE_TURN, RAM_S, SNAP_BANK, S_HIST, SNAP_LAST, LEAD_MOST))
        f.write("CARD_T1 = %d\nCARD_T2 = %d\n" % (r["months"] // 3, 2 * r["months"] // 3))
    with open(os.path.join(gen, "after.inc"), "w") as f:
        f.write("; Made by tools/gen.py. Five times a number, and the time bar at each kept board.\n")
        rows(f, "CTimes5", [5 * k for k in range(32)])
        rows(f, "SnapBlocks", [time_blocks(min(5 * k, r["months"]), r["months"]) for k in range(32)])
    with open(os.path.join(gen, "named.inc"), "w") as f:
        f.write("; Made by tools/gen.py: the lands with names.\n")
        f.write("NamedLand .byte %s\n" % ", ".join(str(n) for _, n in NAMED))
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
        f.write("HudMode .byte $12, $10, $12, $12, $12, $10, $12, $12, $12, $12, $12, $10, $12, $12\n")


if __name__ == "__main__":
    write(sys.argv[1])
