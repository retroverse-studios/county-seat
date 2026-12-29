"""The report's QR code on the cartridge, against tools/report.py and tools/send.py.

    python3 tests/test_report.py [PART...]      (after make; no PART: every part, side by side)

Whole games are played on both, as test_game.py plays them. What the
cartridge keeps for the report must be what the model says, its letters the
ones report.pack makes, and every square of the code the one send.squares
has. "made" is games put into the cartridge's RAM as they ended, long ones
and strange ones too, and only the report and the code are compared.
"ask" and "give" are a player giving up, and "white" the words over the last board.
"ways" is the screen itself: in, and out of it at every moment, and what
the beam draws. Every part measures the longest that each piece of the work
took, against the time it is given.
"""
import multiprocessing
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_game as T           # noqa: E402  (puts ../tools and the rest on the path)
import gen                      # noqa: E402
import report                   # noqa: E402
import rivals                   # noqa: E402
import cart_rival               # noqa: E402
import send                     # noqa: E402

G = gen.G
ROOM_CODE = 1
PIECES = {"CdWords": ("SL_CODE", "CdNeed", 0), "CdCopy": ("SL_CODE", "CdNeed", 1), "CdWalk": ("SL_CODE", "CdNeed", 5),
          "MsText": ("SL_MESS", "MsNeed", 0), "PkFix": ("SL_MESS", "MsNeed", 1), "Recorder": ("SL_OPTS", None, 26),
          **{n: ("SL_PACK", "PkNeed", i) for i, n in enumerate(("PkInit", "PkInit2", "PkSamp", "PkRoads", "PkHold", "PkTry", "PkHead",
                                                               "PkPeople", "PkFights", "PkChange", "PkWhole", None, "PkCount", "PkSpots", "PkEnd")) if n}}

LOOPS = ("PkRoads", "PkHold", "PkCount")


def timed(lab):
    """Measure every piece of work from now on. Returns {piece: the most cycles it took}."""
    m, longest, inside, many = lab.m, {}, [], {}
    for name, (slot, _, _) in PIECES.items():
        many.setdefault(lab.sym[name], {})[lab.sym[slot]] = name
    step = m.step

    def profiled():
        at = many.get(m.pc)
        if at and m.e3bank is None and m.e3slice in at and (at[m.e3slice] != "Recorder" or m.e3ram[gen.RAM_S][lab.sym["S_SNAP"]] >= 80):
            inside.append((at[m.e3slice], m.clk, m.sp))
        step()
        while inside and m.sp > inside[-1][2]:
            name, start, _ = inside.pop()
            longest[name] = max(longest.get(name, 0), m.clk - start)

    m.step = profiled
    return longest


def deepest(lab):
    """The stack's lowest place, from now on. (While the kit draws, the stack pointer is put to other use.)"""
    m, low = lab.m, [255]
    step = m.step

    def watched():
        step()
        if 0x80 < m.sp < low[0]:
            low[0] = m.sp
    m.step = watched
    return low


def rom_byte(lab, slot, name, i):
    return lab.rom[lab.sym[slot] * 2048 + (lab.sym[name] & 0x7FF) + i]


def new_lab():
    lab = T.Cart(T.ROM, T.SYM)
    lab.rom = open(T.ROM, "rb").read()
    lab.longest = timed(lab)
    lab.settle_menu()
    return lab


def to_menu(lab):
    """From the words that say who won to the menu after a game."""
    lab.frames(20)
    return lab.over_menu()


def to_code(lab, most=900):
    """From there to the code, until it is all there. -> the frames it took."""
    lab.choose(7)
    for n in range(most):
        lab.frame()
        if lab.z("room") == ROOM_CODE and lab.z("QST") == lab.sym["QS_DONE"]:
            return n
    return None


def unbyte(b):
    return (b >> 4 & 3, b >> 2 & 3, b & 3) if b >> 4 & 3 else (0, 0, 0)


def as_kept(lab, f):
    """The samples with the boards as the cartridge kept them: a lot marked while a month's sums were done is
    on them. test_game.py compares them with the model's."""
    ss = [dict(s) for s in f["samples"]]
    for n, s in enumerate(ss[1:-1], 1):
        s["board"] = [unbyte(b) for b in T.kept_board(lab, n)]
    ss[-1]["board"] = [unbyte(b) for b in lab.g(0)]
    return dict(f, samples=ss)


def letters(lab):
    n = lab.z("PKLEN")
    return report.GAME + "".join(report.LETTERS[v & 31] for v in lab.m.e3ram[gen.RAM_S][0x200:0x200 + n - 1])


def shown(lab):
    """The squares in the picture's RAM: six strips, from the bottom row up."""
    ram, starts = lab.m.e3ram[0], (0, 81, 162, 0x100, 0x100 + 81, 0x100 + 162)
    return [list(ram[at + 16:at + 16 + send.N]) for at in starts]


def compare(lab, want):
    got = letters(lab)
    if got != want:
        at = next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
        return f"letter {at} of {len(want)} ({len(got)} on the cartridge): {got[at - 3:at + 8]}, not {want[at - 3:at + 8]}"
    words = list(lab.m.e3ram[gen.RAM_S][0x300:0x300 + 156])
    if words != send.message(want):
        at = [i for i, (a, b) in enumerate(zip(words, send.message(want))) if a != b]
        return f"the message's bytes {at[:8]} are {[words[i] for i in at[:8]]}, not {[send.message(want)[i] for i in at[:8]]}"
    if shown(lab) != send.strips(send.squares(want)):
        return "the squares are not send.py's"
    return ""


def timing(lab):
    """Pieces that took longer than they were given, and the closest. (Those of LOOPS look at the timer
    themselves, and go on while there is time. The emulator says if any work runs past the end.)"""
    bad, close = [], (0, "")
    for name, took in sorted(lab.longest.items()):
        if name in LOOPS:
            continue
        slot, table, i = PIECES[name]
        ticks = i if table is None else rom_byte(lab, slot, table, i)
        # Each piece is begun with this many whole ticks left, and the loop round it needs some 60 cycles.
        if took > 64 * ticks - 60:
            bad.append(f"{name} {took} cycles of {64 * ticks}")
        close = max(close, (took / (64 * ticks), name))
    return bad, close


# ---------------------------------------------------------------- the parts

def whole(land, west, east, opt, sets=0):
    """A game to its end, a player of the model on each stick, or on one against the cartridge's rival."""
    lab = new_lab()
    lab.opt, lab.sets = opt, sets
    g = lab.start(land)
    log = report.Log(g)
    look, passed = log.look, g.pass_month

    def pass_month():
        was, taken = list(g.owner), [0, 0]
        passed()
        for o, n in zip(was, g.owner):
            if o != n and G.NOBODY not in (o, n):
                taken[log.towns.index(n)] += 1
        look(taken)
    g.pass_month = pass_month
    # (the boards test_game.py puts by are copies of the game, and a copy must not follow it)
    deep = T.copy.deepcopy
    T.copy.deepcopy = lambda x: None if x is g else deep(x)
    if lab.two:
        T.play(lab, g, {G.WEST: rivals.make(west, land), G.EAST: rivals.make(east, land + 5000)}, g.rules["months"], 999)
    else:
        T.play_rival(lab, g, west, g.rules["months"], 999)
    T.copy.deepcopy = deep
    r = []
    name = f"land {land}, {west} against {east if lab.two else 'the rival'}, {g.month} months"
    kept = lab.m.e3ram[gen.RAM_S]
    fog = bool(sets & gen.SET_FOG) and not lab.two
    f = report.facts(log, lab.two, opt & 3, fog)
    ok = to_menu(lab)
    at = lab.sym
    got = dict(leads=kept[at["S_LEADS"]], full=list(kept[at["S_FULL"]:][:2]), cut=list(kept[at["S_CUT"]:][:2]),
               marks=list(kept[at["S_MARKS"]:][:2]), turn=kept[at["S_TMON"]])
    want = {k: [min(255, v) for v in f[k]] if isinstance(f[k], list) else f[k] for k in got}
    r.append((ok and lab.bad == 0 and got == want, f"{name}: what the cartridge kept is the model's: {got}"
              + ("" if got == want else f", not {want}") + f" {lab.first_bad}"))
    n = 0
    while n < g.month // 5 and list(kept[0x100 + 2 * n + 2:0x100 + 2 * n + 4]) == f["samples"][n + 1]["people"] \
            and list(kept[0x140 + 2 * n + 2:0x140 + 2 * n + 4]) == [t & 255 for t in f["samples"][n + 1]["taken"]]:
        n += 1
    r.append((n == g.month // 5, f"  the people and the lots taken every fifth month too ({n} of {g.month // 5})"))
    took = to_code(lab)
    link, left = report.pack(as_kept(lab, f))
    bad = "it was never finished" if took is None else compare(lab, link)
    r.append((not bad, f"  its report, {len(link)} letters with {left} left out, and every square of the code, in {took} frames. {bad}"))
    before = lab.g(0)
    lab.press(fire=True)
    lab.frames(3)
    lab.choose(6)
    T.settle(lab)
    first = lab.z("PJ1")
    for _ in range(9):
        if not lab.z("PJ1"):
            break
        lab.press(fire=True)
        T.settle(lab)
    lab.frames(3)
    r.append((first and lab.z("room") == 0 and lab.g(0) == before and not lab.bars_bad(g) and not lab.picture_bad(g),
              "  and from there the game shown again, and the board as it ended"))
    return finish(lab, r)


def finish(lab, r):
    bad, close = timing(lab)
    r.append((not bad, f"  every piece of the work in its time (the closest, {close[1]}, took {close[0]:.0%} of it) {bad or ''}"))
    r.append((not lab.m.timer_overruns and not lab.bad_frames, f"  {lab.n} frames of 262 lines {lab.bad_frames[:3] or ''}"))
    return r


def put(lab, f, opt, sets):
    """A finished game into the cartridge's RAM, with its facts."""
    ram, at = lab.m.e3ram, lab.sym
    byte = lambda o, k, s: o << 4 | k << 2 | s                                                              # noqa: E731
    ss, s = f["samples"], ram[gen.RAM_S]
    ram[T.RAM_G][0:80] = bytes(byte(*b) for b in ss[-1]["board"])
    ram[T.RAM_G][160:240] = bytes(gen.land_ram(f["terrain"]))
    for n, x in enumerate(ss[1:], 1):
        if n < len(ss) - 1 or f["month"] % 5 == 0:
            ram[gen.SNAP_BANK + n // 3][80 * (n % 3):80 * (n % 3) + 80] = bytes(byte(*b) for b in x["board"])
            s[0x100 + 2 * n:0x102 + 2 * n] = bytes(x["people"])
            s[0x140 + 2 * n:0x142 + 2 * n] = bytes(t & 255 for t in x["taken"])
    s[at["S_KEPT"]:at["S_KEPT"] + 2] = bytes(ss[-1]["people"])
    s[at["S_TAKEN"]:at["S_TAKEN"] + 2] = bytes(t & 255 for t in ss[-1]["taken"])
    s[at["S_LEADS"]], s[at["S_TMON"]], s[at["S_FLIP"]] = min(255, f["leads"]), f["turn"], f["turn"] if f["went"] else 0
    s[at["S_LAST"]], s[at["S_ROOM"]] = 200 if f["who"] else 9, 1
    for name, k in (("S_FULL", "full"), ("S_CUT", "cut"), ("S_MARKS", "marks")):
        s[at[name]:at[name] + 2] = bytes(min(255, v) for v in f[k])
    for name, v in (("LANDN", f["land"]), ("OPT", opt), ("SHORT", sets), ("MONTH", f["month"])):
        lab.poke(name, v)


def made(which):
    """Games of the model by themselves, put into the RAM as they ended."""
    lab = new_lab()
    lab.start(2)
    lab.poke("MONTH", 149)
    lab.frames(200)
    assert to_menu(lab)
    r, seen, longest, most, bads = [], {}, 0, 0, []
    rnd = random.Random(which)
    names = list(cart_rival.NUMBERS)
    for k in range(10):
        land = rnd.randrange(1, 256)
        boom, two, fog, level = rnd.random() < .4, rnd.random() < .5, rnd.random() < .5, rnd.randrange(3)
        g = G.Game(land, rules=G.VARIATIONS["boom"]) if boom else G.Game(land)
        f = report.facts(report.play(g, rivals.make(rnd.choice(names), rnd.randrange(9999)), rivals.make(rnd.choice(names), rnd.randrange(9999))),
                         two, level, fog and not two)
        if k % 5 == 4:                      # and strange ones: every sample a board of chance
            for s in f["samples"][1:]:
                s["board"] = [(0, 0, 0) if t == G.WATER else rnd.choice(((0, 0, 0), (1, rnd.randrange(3), rnd.randrange(4)),
                              (2, rnd.randrange(3), rnd.randrange(4)))) for t in f["terrain"]]
                s["people"] = [rnd.randrange(200), rnd.randrange(200)]
                s["taken"] = [rnd.randrange(256), rnd.randrange(256)]
            for x, y in zip(f["samples"], f["samples"][1:]):
                y["taken"] = [min(255, a + rnd.randrange(12)) for a in x["taken"]]
        opt = level | (gen.OPT_TWO if two else 0) | (gen.OPT_B if boom else 0)
        put(lab, f, opt, gen.SET_FOG if fog else 0)
        took = to_code(lab)
        link, left = report.pack(f)
        bad = "never finished" if took is None else compare(lab, link)
        if bad:
            bads.append(f"game {k}, land {land}, {f['month']} months, left out {left}: {bad}")
        seen[left] = seen.get(left, 0) + 1
        longest, most = max(longest, took or 9999), max(most, len(link))
        lab.press(fire=True)                # and back to the menu, for the next
        lab.frames(3)
    r.append((not bads, f"10 games made up here ({which}): each report and code is the one the Python makes; left out {dict(sorted(seen.items()))}, "
              f"{most} letters at most, {longest} frames at most. {bads[:3] or ''}"))
    return finish(lab, r)


def ways():
    """In, and out at every moment, by each way out; no RAM for the boards; and what the beam draws."""
    r = []
    lab = new_lab()
    lab.opt = gen.OPT_TWO
    lab.start(2)
    lab.poke("MONTH", 149)
    lab.frames(200)
    bad = []
    over = lab.z("GS")
    for wait in (0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144):
        for how in (dict(fire=True), dict(stick="L")):
            if not to_menu(lab):
                bad.append((wait, "the menu did not come"))
            lab.choose(7)
            lab.frames(wait)
            if lab.z("room") != ROOM_CODE:
                bad.append((wait, "not the code's screen"))
            lab.press(**how)
            lab.frames(4)
            if lab.z("room") or lab.z("GS") != 7 or lab.z("PB") or lab.z("CUR") != 7:
                bad.append((wait, how, "not back at the menu"))
            lab.press(stick="L")
            lab.frames(3)
            if lab.z("GS") != over:
                bad.append((wait, how, "and left was not the board"))
    r.append((not bad, f"fire, or the stick to the left, after twelve different waits: the menu each time, and left from there the board {bad[:3] or ''}"))
    for how, gs in ((dict(select=True), 6), (dict(reset=True), 2)):
        for wait in (1, 9, 200):
            if lab.z("GS") == 6:
                lab.press(fire=True)
                lab.settle()
            if lab.z("GS") == 2:
                lab.poke("MONTH", 149)
                lab.frames(250)
            ok = to_menu(lab)
            lab.choose(7)
            lab.frames(wait)
            lab.press(**how)
            lab.settle_menu() if gs == 6 else lab.settle()
            if not ok or lab.z("GS") != gs or lab.z("room"):
                bad.append((how, wait, lab.z("GS"), lab.z("room")))
    r.append((not bad, f"SELECT there: the title. RESET: the game again {bad[:3] or ''}"))
    # What the beam draws: the code's rows, two lines each, as send.py has them.
    lab.poke("MONTH", 149)
    lab.frames(250)
    to_menu(lab)
    low = deepest(lab)
    to_code(lab)
    lab.frames(2)
    end = lab.sym["PLAYZP_END"] & 0xFF
    r.append((low[0] + 1 >= end, f"the stack goes down to ${low[0] + 1:02X}, and the variables end before ${end:02X}"))
    link = letters(lab)
    writes = {}
    lab.m.on_tia = lambda line, landing, reg, v, pc: writes.setdefault(line, []).append((landing, reg, v)) if reg in (0x1B, 0x1C) else None
    lab.frame()
    lab.m.on_tia = None
    rows = [w for _, w in sorted(writes.items()) if len(w) == 7]        # (the seventh only lets the sixth show)
    want = send.strips(send.squares(link))
    drawn = [[v for _, _, v in w[:6]] for w in rows]
    code = [[s[y] for s in want] for y in reversed(range(send.N)) for _ in (0, 1)]
    at = next((i for i in range(len(drawn) - len(code) + 1) if drawn[i:i + len(code)] == code), None)
    lands = {tuple(x for x, _, _ in w) for w in rows[at:at + len(code)]} if at is not None else set()
    r.append((at is not None and len(lands) == 1, f"the beam is given the code's 45 rows, two lines each, every store at one time in its line {sorted(lands)[:2]}"))
    r += finish(lab, [])
    # A cartridge with 8 banks of RAM keeps no boards: the shortest report.
    lab = T.Cart(T.ROM, T.SYM)
    lab.m.e3ram = lab.m.e3ram[:8] * 4
    lab.settle_menu()
    lab.opt = gen.OPT_TWO
    g = lab.start(2)
    lab.poke("MONTH", 149)
    lab.frames(250)
    to_menu(lab)
    took = to_code(lab)
    link = letters(lab)
    r.append((took is not None and not compare(lab, link) and int(report.LETTERS.index(link[1]) & 3) << 3 | report.LETTERS.index(link[2]) >> 2 == 31
              and lab.m.e3ram[T.RAM_G][0:80] == bytes(gen.lot_bytes(g)) if g else False,
              "with 8 banks of RAM, where no boards are kept: the shortest report, and its code"))
    return r


def both(k):
    return dict(stick="D", fire=True) if k == 0 else dict(stick1="D", fire1=True)


def ask(lab, k):
    """Player k holds fire and pulls down until it is asked. -> the frames that took."""
    for n in range(200):
        if lab.z("GS") == 8:
            return n
        lab.frame(**both(k))
    return None


def twelve(lab, land):
    """Twelve months of a game of two players."""
    g = lab.start(land)
    T.play(lab, g, {G.WEST: rivals.make("spread", land), G.EAST: rivals.make("hold", land + 5000)}, 12, 999)
    lab.frames(3)
    return g


def asked(k):
    """Asking to concede: by mistake, and no, at many moments of a month."""
    bad, lab = [], new_lab()
    low = deepest(lab)
    twelve(lab, 2)
    if lab.z("GS") == 2:
        # Held for less than a second, or fire alone, or down alone: nothing.
        for _ in range(45):
            lab.frame(**both(k))
        lab.frames(3)
        for _ in range(150):
            lab.frame(**({"fire": True} if k == 0 else {"fire1": True}))
        if lab.z("GS") != 2:
            bad.append((k, "it asked too soon"))
        lab.frames(3)
        for wait in (0, 1, 2, 5, 9, 17, 40, 77, 111):        # no, at many moments of a month
            lab.frames(wait)
            took = ask(lab, k)
            if took is None or took < 45:
                bad.append((k, wait, "asked after", took))
                continue
            before, month, tick = lab.state(), lab.z("MONTH"), lab.z("TICK")
            before["cursor"] = (lab.m.e3ram[gen.RAM_S][lab.sym["S_CUR"]], before["cursor"][1])      # (its place is the menu's line)
            for _ in range(150):
                lab.frame(**both(k))
            other = both(1 - k)
            lab.frames(2)
            for _ in range(20):
                lab.frame(**other)
            lab.frames(30)
            words = [lab.z("Q", n) // 5 for n in range(5)]
            if lab.z("GS") != 8 or (lab.z("MONTH"), lab.z("TICK")) != (month, tick) \
                    or words != [gen.LINE_ASK, gen.LINE_NONE, gen.LINE_ASK + 1, gen.LINE_ASK + 2, gen.LINE_NONE]:
                bad.append((k, wait, "it did not wait for the answer", lab.z("GS"), words))
            marks = lab.g(0)
            lab.frame(**({"fire": True} if k == 0 else {"fire1": True}))
            if lab.z("GS") != 2:
                bad.append((k, wait, "fire was not no"))
            now = lab.state()
            now["month"], before["month"] = 0, 0
            for part in ("lots", "cursor", "tool", "money"):
                if now[part] != before[part]:
                    bad.append((k, wait, "not as it was:", part, before[part], now[part]))
            lab.frame()
            lab.frame()
            if lab.g(0) != marks and not lab.z("MS") and lab.z("MONTH") == month:       # (a month's sums change lots)
                bad.append((k, wait, "saying no marked a lot"))
    r = [(not bad, f"player {k + 1} asks to concede after a second and no sooner; it waits, and the other cannot answer; fire is no, and the game is as it was {bad[:3] or ''}")]
    return finish(lab, r + [depth(lab, low)])


def depth(lab, low):
    end = lab.sym["PLAYZP_END"] & 0xFF
    return low[0] + 1 >= end, f"  the stack goes down to ${low[0] + 1:02X}, and the variables end before ${end:02X}"


def conceded(k, land, two):
    """Yes, and what comes of it: the ending, the card, the turn, the replay, the report, and a new game."""
    bad, lab = [], new_lab()
    low = deepest(lab)
    lab.opt = gen.OPT_TWO if two else 1
    if lab.two:
        g = twelve(lab, land)
    else:
        lab.model = None
        g = lab.start(land)
        T.play_rival(lab, g, "spread", 12, 999)
    lab.bad = 0
    if ask(lab, k) is None:
        bad.append((k, land, "it did not ask"))
    lab.frames(3)
    month = g.month
    for _ in range(25):                 # (and held on, which must not move the cursor)
        lab.frame(**({"stick": "D"} if k == 0 else {"stick1": "D"}))
    lab.settle()
    a, b = gen.sides(g)
    if g.month != month + 1 or g.how != "conceded" or g.winner != (b if k == 0 else a) or lab.z("GS") != (4 if k == 0 else 3) or lab.bad:
        bad.append((k, land, "the game did not end so", g.month - month, g.how, lab.z("GS"), lab.first_bad))
        return [(False, f"{bad}")]
    lab.frames(3)
    if lab.picture_bad(g):
        bad.append((k, land, "the words are not the model's", lab.picture_bad(g)))
    wrong, _ = T.card_check(lab, g)
    if wrong:
        bad.append((k, land, wrong))
    T.settle(lab)
    lab.over_menu()
    took = to_code(lab)
    code = letters(lab)
    head = "".join(f"{report.LETTERS.index(c):05b}" for c in code[1:12])
    if took is None or int(head[:3], 2) != 2 or int(head[21:23], 2) != k + 1 or int(head[8:16], 2) != land:
        bad.append((k, land, "the report does not say so", code[:12], head))
    elif shown(lab) != send.strips(send.squares(code)):
        bad.append((k, land, "the squares are not send.py's"))
    lab.press(fire=True)
    lab.frames(3)
    lab.choose(8)
    lab.frames(3)
    if lab.z("GS") != 6:
        bad.append((k, land, "NEW GAME was not the title"))
    r = [(not bad, f"player {k + 1} concedes on land {land}{'' if two else ', against the rival'}: the month ends, the other town has won, and the card, the turn, the replay and the report say so {bad[:3] or ''}")]
    return finish(lab, r + [depth(lab, low)])


def white():
    """The words that say who won are white, on the two rows of lots they take and nowhere else."""
    bad, lab = [], new_lab()
    lab.opt = gen.OPT_TWO
    lab.start(2)
    ask(lab, 0)
    lab.frames(3)
    lab.frame(stick="D")
    lab.settle()
    for sets in (0, gen.SET_FILLED):
        lab.poke("SHORT", sets)
        lab.frames(3)
        for _ in range(2):
            hues = []
            lab.m.on_tia = lambda line, landing, reg, v, pc: hues.append((line, v)) if reg == 8 else None
            lab.frame()
            lab.m.on_tia = None
            top = hues[-2][0] - 126     # (the last is put back as the kit has it; before it the board's last line)
            each = [{v for line, v in hues if top + 16 * n < line < top + 16 * n + 11} for n in range(8)]
            want = [{0x0E} if n in (3, 4) else {0x1C, 0x98} for n in range(8)]
            if each != want:
                bad.append((sets, each))
    r = [(not bad, f"the words that say who won are white, and the rest of the board in the towns' colours {bad[:2] or ''}")]
    return finish(lab, r)


PARTS = {"ask1": (asked, 0), "ask2": (asked, 1), "give1": (conceded, 0, 2, True), "give2": (conceded, 1, 9, True),
         "give3": (conceded, 0, 40, False), "give4": (conceded, 1, 33, True), "white": (white,), "one": (whole, 1, "spread", "hold", gen.OPT_TWO), "two": (whole, 9, "bank", "spread", gen.OPT_TWO | gen.OPT_B),
         "three": (whole, 40, "hold", "bank", gen.OPT_TWO | 1), "rival": (whole, 9, "spread", "", 2, gen.SET_FOG),
         "easy": (whole, 5, "bank", "", 0), **{f"made{n}": (made, n) for n in range(1, 7)}, "ways": (ways,)}


def part(name):
    os.nice(10)
    return PARTS[name][0](*PARTS[name][1:])


def main():
    names = sys.argv[1:] or list(PARTS)
    r = []
    with multiprocessing.Pool(min(len(names), int(os.environ.get("WORKERS", 5)))) as pool:
        for x in pool.imap(part, names, 1):
            r += x
            for ok, words in x:
                print("ok  " if ok else "FAIL", words, flush=True)
    bad = sum(not ok for ok, _ in r)
    print(f"{len(r) - bad} of {len(r)} right")
    sys.exit(bad > 0)


if __name__ == "__main__":
    main()
