"""The cartridge against the Python version, in the kit's cycle-exact 6507.

    python3 tests/test_game.py        (or: make test)

The cartridge is driven with the stick and the button as a player would
drive it. The model (../model/game.py) is given the same moves, and the
cartridge's RAM is compared with it: the land, every lot, the money, the
picture's bytes and the bars' bytes.
"""
import copy
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
ROOT = os.path.dirname(GAME)
sys.path.insert(0, os.path.join(GAME, "tools"))
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
import gen                                  # noqa: E402
from labtest import Lab, report             # noqa: E402
import rivals                               # noqa: E402
import cart_rival                           # noqa: E402

G = gen.G
WEST, EAST = G.WEST, G.EAST
ROM = os.path.join(GAME, "build", "countyseat.bin")
SYM = os.path.join(GAME, "build", "countyseat.sym")
RAM_G = 3


class Cart(Lab):
    """The cartridge, and beside it the model, kept in step: when the
    cartridge marks a lot or finishes a month's sums, so does the model."""

    def __init__(self, rom, sym):
        super().__init__(rom, sym)
        self.model = None
        self.pending = [None, None]     # marks made while the sums were being done
        self.sums_began = 0
        self.sums_frames = []           # how many frames each month's sums took
        self.bad = 0                    # months after which the cartridge was not the model
        self.first_bad = ""
        self.months = 0
        self.marked = 0
        self.opt = gen.OPT_TWO          # the options a game is started with: two players
        self.sets = 0                   #   and the settings
        self.rival_marks = 0            # lots the cartridge's own rival marked
        self.rival_refused = 0          #   and marks of its that the model would not have

    @property
    def two(self):
        return bool(self.opt & gen.OPT_TWO)

    def follow(self, g):
        self.model = g
        self.pending = [None, None]
        self.taken = [0, 0]             # lots each town took from the other, for the report card
        self.boards = {}                # every fifth month: the model then, its lots, and its lots when
        self.copying = False            #   the cartridge had finished keeping its copy

    def zp(self, name, i=0):
        return (self.sym[name] & 0x7F) + i

    def poke(self, name, value, i=0):
        self.m.ram[self.zp(name, i)] = value

    def frame(self, stick="", fire=False, reset=False, select=False, stick1="", fire1=False, left_a=False):
        g = self.model
        playing = g is not None and self.z("GS") == 2
        if playing:
            sums = self.z("MS")
            let_go = [(k, self.z("CUR", k)) for k, now in ((0, fire), (1, fire1))
                      if self.z("PB", k) & 0xC0 == 0x80 and not now]
        lines = self.run.frame(stick=stick, fire=fire, reset=reset, select=select,
                               stick1=stick1, fire1=fire1, left_a=left_a)
        if lines != 262:
            self.bad_frames.append((self.n, lines))
        self.n += 1
        if not playing:
            return
        sides = gen.sides(g)
        for k, lot in let_go:
            if sums:
                self.pending[k] = lot
            else:
                self.marked += g.mark(sides[k], lot, g.tool[sides[k]])
        if not self.two:                        # the cartridge's rival marked a lot
            lot = self.rv("R_FIRED")
            if lot != 0xFF:
                self.rv("R_FIRED", 0xFF)
                it = sides[1]
                g.cursor[it], g.tool[it] = lot, self.z("TOOL", 1)
                ok = g.mark(it, lot, g.tool[it])
                self.marked += ok
                self.rival_marks += ok
                self.rival_refused += not ok
        kept = self.m.e3ram[gen.RAM_S]
        if self.copying and kept[self.sym["S_SNAP"]] >= 80:
            n = kept[self.sym["S_SNAPN"]]
            if n in self.boards:
                self.boards[n][2] = gen.lot_bytes(g)
        self.copying = kept[self.sym["S_SNAP"]] < 80
        if not sums and self.z("MS"):
            self.sums_began = self.n
        if sums and not self.z("MS"):           # the month's sums are done
            self.sums_frames.append(self.n - self.sums_began + 1)
            was = list(g.owner)
            gave = kept[self.sym["S_GAVE"]]
            if gave:
                g.concede(sides[gave - 1])
            g.pass_month()
            for o, n in zip(was, g.owner):
                if o != n and o in sides and n in sides:
                    self.taken[sides.index(n)] += 1
            for k in (0, 1):
                if self.pending[k] is not None:
                    self.marked += g.mark(sides[k], self.pending[k], g.tool[sides[k]])
                    self.pending[k] = None
            self.months += 1
            if g.month % 5 == 0:
                self.boards[g.month // 5] = [copy.deepcopy(g), gen.lot_bytes(g), None]
            cart, model = self.state(), model_state(g)
            for k in ("cursor", "tool"):        # a move may be half made when the month ends
                del cart[k], model[k]
            if cart != model:
                self.bad += 1
                self.first_bad = self.first_bad or "month %d: %s" % (g.month, differ(cart, model))

    def rv(self, name, value=None):
        """One of the computer rival's bytes in the game's RAM."""
        if value is None:
            return self.m.e3ram[RAM_G][self.sym[name]]
        self.m.e3ram[RAM_G][self.sym[name]] = value

    def settle_menu(self, most=200):
        """Run until the title and options show."""
        for _ in range(most):
            self.frame()
            if self.z("GS") == 6:
                self.frame()
                return True
        return False

    def menu_bad(self, opt, row, sets=0, page=0):
        """Lines of the options whose words are not the model's, and the line chosen."""
        want = [5 * n for n in gen.menu_lines(opt, sets, page)]
        return sum(self.z("Q", k) != want[k] for k in range(5)) + (self.z("CUR") != row)

    def calm(self):
        """Run until no month's sums are being done."""
        while self.z("GS") == 2 and self.z("MS"):
            self.frame()

    def settle(self, most=600):
        """Run until the game is on, no sums are being done and nothing waits to be drawn."""
        for _ in range(most):
            self.frame()
            if (self.z("GS") >= 2 and not self.z("MS") and self.z("DP") == 80 and self.z("HUDN") == 14
                    and not self.z("QN") and (self.z("GS") == 2 or self.z("MI") == 18)):
                return True
        return False

    def over_menu(self):
        """From the words that say who won to the menu after a game."""
        settle(self)
        self.press(fire=True)
        for _ in range(60):
            if self.z("GS") == 7 and self.z("PB") == 0:
                self.frames(2)
                return True
            self.frame()
        return False

    def choose(self, row):
        """The stick to a line of that menu, 4 to 8, and fire."""
        for _ in range(5):
            if self.z("CUR") == row:
                break
            self.press(stick="D")
            self.frames(2)
        self.press(fire=True)
        self.frames(3)

    def g(self, base, n=80):
        return list(self.m.e3ram[RAM_G][base:base + n])

    def start(self, land):
        """RESET on this land. -> the model of the same game."""
        self.model = None
        self.poke("LANDN", land)
        self.poke("OPT", self.opt)
        self.poke("SHORT", self.sets)
        self.press(reset=True)
        ok = self.settle()
        self.follow(G.Game(land, rules=G.VARIATIONS["boom"]) if self.opt & gen.OPT_B else G.Game(land))
        return self.model if ok else None

    def state(self):
        return {"lots": self.g(0), "ext": [e & 0x7F for e in self.g(80)],
                "cursor": (self.z("CUR"), self.z("CUR", 1)), "tool": (self.z("TOOL"), self.z("TOOL", 1)),
                "money": (self.z("MONEY"), self.z("MONEY", 1)),
                "halls": (self.z("HALLS"), self.z("HALLS", 1)),
                "people": (self.z("PEOPLE"), self.z("PEOPLE", 1)),
                "month": self.z("MONTH"), "over": self.z("GS") - 2}

    def redraw(self):
        """Mark every lot to be drawn again, and the bars."""
        self.calm()
        for i in range(80):
            self.m.e3ram[RAM_G][80 + i] |= 0x80
        self.poke("DP", 0)
        self.poke("HUDN", 0)
        if self.z("GS") > 2:
            self.poke("MI", 0)          # and the words over a finished game
        return self.settle()

    def give(self, g):
        """Put the model's position into the cartridge, and draw it."""
        self.calm()
        self.follow(g)
        self.m.e3ram[RAM_G][0:80] = bytes(gen.lot_bytes(g))
        self.m.e3ram[RAM_G][80:160] = bytes(gen.ext_bytes(g))
        for i, p in enumerate(gen.sides(g)):
            self.poke("MONEY", g.money[p], i)
            self.poke("HALLS", len(g.halls(p)), i)
            self.poke("CUR", g.cursor[p], i)
            self.poke("TOOL", g.tool[p], i)
            self.poke("PEOPLE", g.people(p), i)
        self.poke("DICE", g.dice.state & 0xFF)
        self.poke("DICE", g.dice.state >> 8, 1)
        self.poke("MONTH", g.month)
        self.poke("TBAR", gen.time_blocks(g.month, g.rules["months"]))
        self.poke("TICK", 0)
        return self.redraw()

    def picture_bad(self, g):
        """Bytes of the two copies of the picture that differ from the model's."""
        a, b = gen.sides(g)
        fog = bool(self.sets & gen.SET_FOG) and not self.two
        shown = [(g.cursor[a], gen.CAP1)] + ([] if fog else [(g.cursor[b], gen.CAP2)])
        if self.z("BLINK") & 0x10:
            shown = []
        bad = 0
        for bank, over in ((1, False), (2, True)):
            want = gen.display_list(g, shown, over, fog)
            if g.winner is not None:        # the words that say who won
                want = gen.banner_over(want, {a: 0, b: 1, G.NOBODY: 2}[g.winner], over)
            bad += sum(1 for x, y in zip(self.m.e3ram[bank][:768], want) if x != y)
        return bad

    def bars(self):
        return [[self.m.e3ram[1][0x300 + 16 * j + k] for j in range(6)] for k in range(14)]

    def bars_bad(self, g):
        return self.bars() != gen.hud(g, gen.time_blocks(g.month, g.rules["months"]) if g.winner is None else 20,
                                      not self.z("BLINK") & 0x10)

    def tool_step(self, way):
        """Fire held, the stick left or right, fire let go."""
        self.frame(fire=True)
        self.frame(fire=True)
        self.frame(stick=way, fire=True)
        self.frame(stick=way, fire=True)
        self.frame(fire=True)
        self.frames(3)

    def fire(self):
        self.frame(fire=True)
        self.frame(fire=True)
        self.frames(3)


def differ(a, b):
    """The first thing that differs between two states, as text."""
    for k in a:
        if a[k] != b[k]:
            if isinstance(a[k], list):
                i = next(i for i in range(len(a[k])) if a[k][i] != b[k][i])
                return "%s[%d]: cartridge $%02X, model $%02X" % (k, i, a[k][i], b[k][i])
            return "%s: cartridge %s, model %s" % (k, a[k], b[k])
    return ""


def model_state(g):
    a, b = gen.sides(g)
    over = 0 if g.winner is None else {a: 1, b: 2, G.NOBODY: 3}[g.winner]
    return {"lots": gen.lot_bytes(g), "ext": gen.ext_bytes(g),
            "cursor": (g.cursor[a], g.cursor[b]), "tool": (g.tool[a], g.tool[b]),
            "money": (g.money[a], g.money[b]),
            "halls": (len(g.halls(a)), len(g.halls(b))),
            "people": (g.people(a), g.people(b)),
            "month": g.month, "over": over}


SCRIPT = {"T": [("", True)] * 2 + [("R", True)] * 2 + [("", True)] + [("", False)] * 10,
          "F": [("", True)] * 2 + [("", False)] * 13, None: [("", False)] * 15}
for way in "UDLR":
    SCRIPT[way] = [(way, False)] * 3 + [("", False)] * 12


def play(lab, g, players, months, look_every=10):
    """Two of the model's players play the cartridge, with a stick each: one
    move a quarter of a second, as they play the model. -> bytes of picture
    and bars found wrong on the way."""
    sides = gen.sides(g)
    wrong, looked = 0, 0
    while g.winner is None and g.month < months:
        moves = []
        for side in sides:
            move = players[side].choose(g, side)
            if move not in (None, "F"):
                g.act(side, move)           # a fire is the model's when the cartridge makes the mark
            moves.append(SCRIPT[move])
        g.tick += 1
        for f in range(15):
            lab.frame(stick=moves[0][f][0], fire=moves[0][f][1], stick1=moves[1][f][0], fire1=moves[1][f][1])
        if g.winner is None and (lab.state()["cursor"], lab.state()["tool"]) != (model_state(g)["cursor"], model_state(g)["tool"]):
            lab.bad += 1
            lab.first_bad = lab.first_bad or "month %d: the cursors or tools differ" % g.month
        if g.month >= looked + look_every and not lab.z("MS"):
            looked = g.month
            lab.settle()
            wrong += lab.picture_bad(g) + lab.bars_bad(g)
    lab.settle()
    return wrong + lab.picture_bad(g) + lab.bars_bad(g)


PLANS = list(cart_rival.NUMBERS)
LEVELS = ["easy", "normal", "hard"]


def rival_choice(lab, g, plan, level, seed):
    """The cartridge's rival chooses on the position it has been given.
    -> (its target, the model rival's, the two shift registers the same, frames it took)."""
    it = gen.sides(g)[1]
    rv = cart_rival.CartRival(plan, seed, level)
    lab.rv("R_PLAN", PLANS.index(plan))
    lab.rv("R_LEVEL", LEVELS.index(level))
    lab.rv("R_DICE", rv.dice.state & 0xFF)
    lab.m.e3ram[RAM_G][lab.sym["R_DICE"] + 1] = rv.dice.state >> 8
    lab.poke("AS", 1)
    lab.poke("AI", 0)
    lab.poke("ATICK", 250)              # its hand keeps still
    lab.poke("TICK", 0)                 # and no month starts
    want = rv.pick(g, it)
    frames = 0
    while lab.z("AS") < 3 and frames < 110:
        lab.frame()
        frames += 1
    got = (lab.rv("R_TLOT"), lab.rv("R_TKIND")) if lab.z("AS") == 3 else None
    dice = lab.rv("R_DICE") | lab.m.e3ram[RAM_G][lab.sym["R_DICE"] + 1] << 8
    return got, want, dice == rv.dice.state, frames


def play_rival(lab, g, plan, months, look_every=10):
    """One of the model's players on the first stick against the cartridge's
    own rival. -> bytes of picture and bars found wrong on the way."""
    me, it = gen.sides(g)
    player = rivals.make(plan, 1)

    def look():
        lab.settle()
        g.cursor[it], g.tool[it] = lab.z("CUR", 1), lab.z("TOOL", 1)
        return lab.picture_bad(g) + lab.bars_bad(g)

    wrong, looked = 0, 0
    while g.winner is None and g.month < months:
        move = player.choose(g, me)
        if move not in (None, "F"):
            g.act(me, move)
        g.tick += 1
        for f in range(15):
            lab.frame(stick=SCRIPT[move][f][0], fire=SCRIPT[move][f][1])
        if g.winner is None and (lab.z("CUR"), lab.z("TOOL")) != (g.cursor[me], g.tool[me]):
            lab.bad += 1
            lab.first_bad = lab.first_bad or "month %d: the first cursor or tool differs" % g.month
        if g.month >= looked + look_every and not lab.z("MS"):
            looked = g.month
            wrong += look()
    return wrong + look()


def menu_checks(lab):
    """The title and options, from power on."""
    r = []
    ok = lab.settle_menu()
    r.append((ok and lab.z("OPT") == 1 and lab.z("LANDN") == 1 and lab.z("SHORT") & 0xE0 == 0,
              "power on: the title and options after %d frames; one player, a normal rival, the first land; "
              "no fog, sound on, a striped picture" % lab.n))
    r.append((lab.menu_bad(1, 4) == 0, "each line of the options has the model's words"))
    # A model of it: the stick up and down, left and right, SELECT, and fire on SETTINGS, BACK and the settings.
    opt, sets, page, row = 1, 0, 0, 4
    last = (8, 7)
    bits = (gen.SET_FOG, gen.SET_QUIET, gen.SET_FILLED)
    rnd = random.Random(11)
    bad, pic, seen, lands, seen_sets, turns = 0, 0, set(), set(), set(), 0
    for i in range(520):
        way = rnd.choice("UDLRRSF") if i >= 30 else "DRDRDRRRULLL"[i % 12]
        if way == "F" and not (page or row == 8):
            way = "D"                   # fire there would start the game
        if way == "S":
            lab.press(select=True)
        elif way == "F":
            lab.press(fire=True)
        else:
            lab.press(stick=way)
        if way in "UDS":
            step = -1 if way == "U" else 1
            n = last[page] - 3
            row = 4 + (row - 4 + step) % n
            if row == 5 and not page and opt & gen.OPT_TWO:
                row = 4 + (row - 4 + step) % n
        elif way == "F" and row == last[page]:
            page, row = 1 - page, 8 if page else 4
            turns += 1
        elif page:
            if row < 7:
                sets ^= bits[row - 4]
        elif row == 4:
            opt ^= gen.OPT_TWO
        elif row == 5:
            level = max(0, min(2, (opt & 3) + (1 if way == "R" else -1)))
            opt = opt & 0xFC | level
        elif row == 6:
            opt ^= gen.OPT_B
        elif row == 7:
            land = (gen.opt_land(opt) + (1 if way == "R" else -1)) % (len(gen.NAMED) + 1)
            opt = opt & 0xC3 | land << 2
        seen.add(opt)
        seen_sets.add(sets)
        lands.add(gen.opt_land(opt))
        named = gen.opt_land(opt) < len(gen.NAMED)
        bad += (lab.z("OPT"), lab.z("SHORT") & 0xE0, lab.z("TICK"), lab.z("CUR")) != (opt, sets, page, row)
        bad += named and lab.z("LANDN") != gen.NAMED[gen.opt_land(opt)][1]
        bad += lab.z("LANDN") == 0
        pic += lab.menu_bad(opt, row, sets, page)
    r.append((bad == 0 and len(seen) >= 20 and len(lands) == len(gen.NAMED) + 1 and len(seen_sets) == 8 and turns >= 8,
              "520 pushes of the stick, SELECT and fire: the page, the line, the players, the level, the game, the "
              "land and the three settings as the model's (%d wrong; %d mixes of options, all %d lands and RANDOM, "
              "all 8 mixes of settings, %d turns of the page)" % (bad, len(seen), len(gen.NAMED), turns)))
    r.append((pic == 0, "and the words of each line after every one (%d wrong)" % pic))
    while lab.z("TICK"):                # back to the title's page
        lab.press(fire=True) if lab.z("CUR") == 7 else lab.press(stick="D")
    lab.poke("SHORT", 0)
    # RANDOM: the land is whichever fire lands on.
    got = set()
    for wait in (3, 20, 41, 77):
        lab.poke("OPT", 1 | len(gen.NAMED) << 2)
        lab.poke("CUR", 4)
        lab.frames(wait)
        lab.press(fire=True)
        ok = lab.settle()
        got.add(lab.z("LANDN"))
        ok = ok and lab.g(160) == gen.land_ram(G.Game(lab.z("LANDN")).land)
        lab.press(select=True)
        lab.settle_menu()
    r.append((ok and len(got) == 4 and 0 not in got,
              "RANDOM, fire after four different waits: four different lands (%s), each loaded as the model's"
              % sorted(got)))
    # Fire starts the game with the options chosen.
    lab.poke("OPT", 2 | gen.OPT_B | 5 << 2)
    lab.frames(3)
    lab.press(fire=True)
    ok = lab.settle()
    lab.calm()
    land = gen.NAMED[5][1]
    r.append((ok and lab.z("GS") == 2 and lab.z("LANDN") == land and lab.g(160) == gen.land_ram(G.Game(land).land)
              and lab.rv("R_LEVEL") == 2 and lab.z("MONEY") == G.Game(land).money[WEST],
              "fire: the game, on %s, a hard rival, and nothing marked by that press" % gen.NAMED[5][0]))
    return r


AUDC0, AUDC1, AUDF0, AUDF1, AUDV0, AUDV1, COLUP0 = 0x15, 0x16, 0x17, 0x18, 0x19, 0x1A, 0x06


def tune():
    """The title's tune as src/sound.inc has it: (pitch or None) for each of its 64 steps, each channel."""
    rows = {}
    name = None
    for line in open(os.path.join(HERE, "..", "src", "sound.inc")):
        word = line.split()
        if len(word) > 1 and word[1] == ".byte" and not line.startswith(" "):
            name = word[0]
        if ".byte" in line and name:
            text = line.split(".byte")[1].split(";")[0].replace("HOLD|", "")
            rows.setdefault(name, []).extend(int(v.replace("$", "0x"), 0) for v in text.split(","))
        elif line.strip() and not line.startswith((" ", ";")):
            name = None
    f = rows["NoteF"]
    return [f[n] if n else None for n in rows["Melody"]], [f[n] if n else None for n in rows["Bass"]]


def sound_checks(lab):
    """The title's tune, each of the game's sounds, the clock's tick and the time bar's warning."""
    r = []
    tia = lab.m.tia
    melody, bass = tune()
    kept = lab.bad, lab.first_bad       # (the clock is set by hand below, so the model's months will not agree)
    lab.press(select=True)
    lab.settle_menu()
    lab.poke("SHORT", 0)
    lab.poke("MONTH", 63)               # the tune's step: the next is its first
    lab.poke("TBAR", 15)
    bad = loud = 0
    for step in range(64):
        for f in range(16):
            lab.frame()
            for want, reg_f, reg_v in ((melody[step], AUDF0, AUDV0), (bass[step], AUDF1, AUDV1)):
                if want is None:
                    bad += tia[reg_v] & 15 != 0
                elif tia[reg_v] & 15:
                    bad += tia[reg_f] != want
                    loud += 1
            bad += melody[step] is not None and tia[AUDV0] & 15 == 0
    r.append((bad == 0 and loud > 600 and len(melody) == 64,
              "the title's tune: 64 steps of 16 frames, each note the one in its table on both channels, "
              "and silence in the rests (%d wrong)" % bad))
    lab.poke("SHORT", gen.SET_QUIET)
    quiet = 0
    for f in range(40):
        lab.frame()
        quiet += (tia[AUDV0] | tia[AUDV1]) & 15
    lab.poke("SHORT", 0)
    lab.opt = 1
    lab.start(2)
    lab.calm()
    # each sound, set going as the game does: how long it is heard, and in which tone
    want = {"SND_TAP": (4, 8), "SND_NO": (10, 6), "SND_GAIN": (12, 4), "SND_LOSS": (12, 12),
            "SND_CLASH": (8, 8), "SND_HALL": (62, 8), "SND_WON": (96, 4), "SND_LOST": (96, 4)}
    wrong = []
    for name, (frames, tone) in want.items():
        lab.poke("SND", lab.sym[name])
        heard, tones = 0, set()
        for f in range(110):
            lab.frame()
            if tia[AUDV0] & 15:
                heard += 1
                tones.add(tia[AUDC0] & 15)
        if abs(heard - frames) > 8 or tones != {tone} or lab.z("SND"):
            wrong.append((name, heard, sorted(tones)))
    r.append((not wrong, "each of the game's eight sounds is heard for its time in its tone, and ends %s" % (wrong or "")))
    lab.poke("SHORT", gen.SET_QUIET)
    lab.poke("SND", lab.sym["SND_HALL"])
    for f in range(70):
        lab.frame()
        quiet += (tia[AUDV0] | tia[AUDV1]) & 15
    lab.poke("SHORT", 0)
    r.append((quiet == 0, "SOUND OFF: nothing is heard, on the title or in a game"))
    # the clock: frames of tick in a month, and the red in the time bar
    got = []
    for month in (20, 140, 147):
        lab.poke("MONTH", month)
        ticks = 0
        reds = []                       # (the bars under the board set the colour again later in the frame)
        lab.m.on_tia = lambda line, landing, reg, v, pc: reds.append(1) if reg == COLUP0 and v == 0x42 else None
        for f in range(120):
            lab.frame()
            ticks += tia[AUDV1] & 15 != 0
        lab.m.on_tia = None
        got.append((ticks, len(reds) > 20))
    r.append((got[0] == (2, False) and got[1][1] and got[2][1] and got[0][0] < got[1][0] < got[2][0],
              "the clock ticks once a month, more often in the last 30 seconds and more again in the last 10 "
              "(%d, %d and %d frames of it in a month), and the time bar flashes red in those 30 seconds only"
              % (got[0][0], got[1][0], got[2][0])))
    # fire is answered, and the end of the game is heard
    lab.start(2)
    lab.calm()
    before = tia[AUDV0] & 15
    lab.press(stick="R")
    lab.press(fire=True)
    tones = set()
    for f in range(6):
        lab.frame()
        if tia[AUDV0] & 15:
            tones.add(tia[AUDC0] & 15)
    r.append((before == 0 and len(tones) == 1 and tones <= {8, 6},
              "fire on a lot is answered: a tap for a mark, or the low note (tone %s)" % sorted(tones)))
    lab.poke("MONTH", gen.G.RULES["months"] - 1 if hasattr(gen.G, "RULES") else 149)
    heard = 0
    for f in range(400):
        lab.frame()
        heard += tia[AUDV0] & 15 != 0 and tia[AUDC0] & 15 == 4 and lab.z("GS") >= 3
    r.append((lab.z("GS") >= 3 and heard > 60, "when the clock runs out the end is heard: %d frames of notes" % heard))
    lab.unlike = lab.bad - kept[0]      # months that did not agree while the clock was set by hand
    lab.bad, lab.first_bad = kept
    lab.opt = gen.OPT_TWO
    return r


def kept_board(lab, n):
    """Board n as the cartridge kept it: 80 bytes."""
    at = 80 * (n % 3)
    return list(lab.m.e3ram[gen.SNAP_BANK + n // 3][at:at + 80])


def settle(lab, most=900):
    """Frames until nothing is being loaded or drawn."""
    for f in range(most):
        if not lab.z("COST") and not lab.z("QN") and lab.z("DP") >= 80 and lab.z("HUDN") >= 14 \
                and lab.z("LN") >= lab.sym["BANNER_STEPS"]:
            return True
        lab.frame()
    return False


def card_check(lab, g):
    """After a game: fire shows the report card, with the model's five lines and the lots each town took;
    fire again its second page, the turn, from the lead the cartridge kept month by month; fire twice
    more, past the report's QR code, the boards it kept, one a press, then the board as it ended. A message, or nothing if it is right,
    and the card's words."""
    taken = list(lab.taken)
    lines, won, who = gen.card(g, taken, lab.two)
    month, tlines, twho, boards = gen.turn(g)
    words = "; ".join(" ".join(gen.CARD_LINES[n].split()) for n in lines + tlines[1:4])
    over = lab.z("GS")
    kept = lab.m.e3ram[gen.RAM_S]
    came = lab.over_menu()
    if not came or [lab.z("Q", k) // 5 for k in range(5)] != [gen.LINE_OVER + k for k in range(5)] or lab.z("CUR") != 4:
        return "the menu did not come: %s" % [lab.z("Q", k) // 5 for k in range(5)], words
    lab.choose(4)
    got = [lab.z("Q", k) // 5 for k in range(5)]
    counted = list(kept[0:2])
    if lab.z("GS") != 7:
        return "no card", words
    if counted != taken:
        return "lots taken %s, the model's %s" % (counted, taken), words
    if got != lines or lab.z("PEND", 1) != who:
        return "lines %s for town %d, the model's %s for %d" % (got, lab.z("PEND", 1), lines, who), words
    # The second page.
    leads = [b - 256 if b > 127 else b for b in kept[gen.S_HIST:gen.S_HIST + g.month + 1]]
    if leads != gen.leads(g):
        at = next((m for m in range(min(len(leads), len(gen.leads(g)))) if leads[m] != gen.leads(g)[m]), -1)
        return "the leads kept are not the model's: month %d, %s for %s (%d months kept, %d in the model)" \
            % (at, leads[at], gen.leads(g)[at], len(leads), len(gen.leads(g))), words
    for n in range(1, g.month // 5 + 1):
        if n not in lab.boards:
            continue                    # (the game was put into the cartridge part-way)
        board, then, after = kept_board(lab, n), lab.boards[n][1], lab.boards[n][2]
        if any(x != y and x != z for x, y, z in zip(board, then, after or then)):
            return "the board kept at month %d is not the model's" % (5 * n), words
    lab.frames(15)                      # (the last board is kept in these)
    lab.press(fire=True)
    lab.frames(3)
    if lab.z("GS") != 7 or lab.z("PB") or lab.z("CUR") != 4:
        return "fire on the card did not bring the menu back", words
    lab.choose(5)
    got = [lab.z("Q", k) // 5 for k in range(5)]
    shown = list(range(lab.z("RPT"), lab.z("RPT", 1) + 1)) if lab.z("RPT") else []
    if lab.z("GS") != 7 or got != tlines or lab.z("PEND", 1) != twho or shown != boards:
        return "the turn: lines %s for town %d and boards %s, the model's %s for %d and %s (month %d)" \
            % (got, lab.z("PEND", 1), shown, tlines, twho, boards, month), words
    if kept_board(lab, gen.SNAP_LAST) != gen.lot_bytes(g):
        return "the last board was not kept", words
    # The report's QR code (test_report.py looks at that), and the game again.
    lab.press(stick="L")
    lab.frames(3)
    lab.choose(7)
    lab.frames(20)
    if lab.z("room") != 1:
        return "the QR code's screen did not come", words
    lab.press(fire=True)
    lab.frames(3)
    if lab.z("room") or lab.z("GS") != 7 or lab.z("PB") or lab.z("CUR") != 7:
        return "the menu did not come back from the QR code", words
    lab.choose(4)
    if [lab.z("Q", k) // 5 for k in range(5)] != lines or lab.z("PEND", 1) != who:
        return "the card is not the same a second time", words
    lab.press(fire=True)
    lab.frames(3)
    lab.choose(6)
    pictures, where = 0, []
    for n in boards:
        if not settle(lab) or lab.z("PJ1") != n:
            return "board %d did not come" % n, words
        lab.frames(2)
        then = lab.boards.get(n)
        if lab.g(0) != kept_board(lab, n):
            return "board %d is not as it was kept" % n, words
        lead = gen.leads(g)[5 * n]
        a, b = gen.sides(g)
        bars = gen.hud_of((0, 0), (g.tool[a], g.tool[b]), (max(lead, 0), max(-lead, 0)),
                          gen.time_blocks(5 * n, g.rules["months"]), not lab.z("BLINK") & 0x10)
        if lab.bars() != bars:
            return "board %d: the bars are not the time and the lead then" % n, words
        if then and kept_board(lab, n) == then[1]:
            # The picture is the model's at that month. (The cursors' bars are as they were when each
            # lot was last drawn, so a byte may be the picture with them or without.)
            bad = 0
            for bank, turned in ((1, False), (2, True)):
                plain = gen.display_list(then[0], [], turned)
                barred = gen.display_list(then[0], [(g.cursor[a], gen.CAP1), (g.cursor[b], gen.CAP2)], turned)
                bad += sum(1 for x, y, z in zip(lab.m.e3ram[bank][:768], plain, barred) if x != y and x != z)
                where = [(bank, i // 64, i % 64 // 8, i % 8, x, y, z, a, b, lab.z('CUR'), lab.z('CUR', 1), lab.z('BLINK')) for i, (x, y, z) in
                         enumerate(zip(lab.m.e3ram[bank][:768], plain, barred)) if x != y and x != z] or where
            if bad:
                return "board %d: %d bytes of the picture are not the model's then %s; cursors %s, lots there %s" \
                    % (n, bad, where, g.cursor, [(i, kept_board(lab, n)[i], kept_board(lab, n - 1)[i]) for i in
                                                 range(80) if i // 10 == where[0][2]]), words
            pictures += 1
        lab.press(fire=True)
    settle(lab)
    lab.frames(2)
    if lab.z("PJ1") or lab.z("GS") != over or lab.state() != model_state(g):
        return "the game did not come back as it ended: %s" % differ(lab.state(), model_state(g)), words
    if lab.picture_bad(g) or lab.bars_bad(g):
        return "the last board's picture or bars are not the model's", words
    return "", words + "; boards %s shown again, %d of their pictures compared" % (boards, pictures)


def room_checks():
    """The cartridge looks, in a game's first month, for the RAM its boards go in. On a cartridge with
    8 RAM banks, where a higher bank is a lower one again, it keeps none, and the game is not harmed."""
    r = []
    for banks in (32, 8):
        lab = Cart(ROM, SYM)
        if banks < 32:
            lab.m.e3ram = lab.m.e3ram[:banks] * (32 // banks)
        lab.settle_menu()
        lab.opt = gen.OPT_TWO
        g = lab.start(2)
        players = {G.WEST: rivals.make("spread", 1), G.EAST: rivals.make("hold", 5001)}
        wrong = play(lab, g, players, 12)
        first = lab.first_bad
        kept = lab.m.e3ram[gen.RAM_S]
        room = kept[lab.sym["S_ROOM"]]
        if banks == 32:
            r.append((room == 1 and lab.bad == 0 and kept_board(lab, 2) == lab.boards[2][1],
                      "with 32 RAM banks the cartridge finds room for its boards, and keeps them"))
            continue
        months = lab.months
        lab.poke("MONTH", g.rules["months"] - 1)
        for f in range(400):
            lab.frame()
        settle(lab)
        over, lots = lab.z("GS"), lab.g(0)
        lab.press(fire=True)
        lab.frames(60)
        card = lab.z("GS") == 7
        none = card and lab.z("RPT") == 0
        lab.choose(7)
        none = none and lab.z("room") == 1
        lab.press(fire=True)
        lab.frames(3)
        lab.choose(6)
        r.append((room == 2 and wrong == 0 and not first and months == 12 and over >= 3 and card and none
                  and lab.z("GS") == over and lab.z("PJ1") == 0 and lab.g(0) == lots,
                  "with 8 RAM banks it finds none (%d) and keeps no board: 12 months as the model's, then the menu, "
                  "the QR code, and for a replay the board as it ended. %s" % (room, first)))
    return r


def midgame(land, months):
    """The model, played by two of its own players for some months."""
    g = G.Game(land)
    west, east = rivals.make("spread", land), rivals.make("hold", land + 5000)
    while g.month < months and g.winner is None:
        g.step(west.choose(g, WEST), east.choose(g, EAST))
    return g


def main():
    r = []
    rom = open(ROM, "rb").read()

    # The lands in the ROM are the model's.
    bad = []
    for n in range(1, gen.LANDS + 1):
        at = (1 + (n - 1) // 85) * 2048 + ((n - 1) % 85) * 24
        if list(rom[at:at + 24]) != gen.land_bytes(n):
            bad.append(n)
    r.append((not bad, "the %d lands in the ROM are the model's (wrong: %s)" % (gen.LANDS, bad[:5])))

    lab = Cart(ROM, SYM)
    r += menu_checks(lab)
    r += sound_checks(lab)
    r += room_checks()
    lab.poke("OPT", gen.OPT_TWO)
    lab.poke("LANDN", 1)
    lab.press(reset=True)
    ok = lab.settle()
    g = G.Game(1)
    lab.follow(g)
    r.append((ok and lab.z("LANDN") == 1, "RESET there: the game, on land 1"))
    r.append((lab.g(160) == gen.land_ram(g.land), "the land in RAM is the model's"))
    r.append((lab.state() == model_state(g), "the towns start as the model's do: halls, cursors, money"))
    dice = G.Dice(1 + 77).state
    r.append((lab.z("DICE") + 256 * lab.z("DICE", 1) == dice, "the dice start where the model's do"))
    r.append((lab.picture_bad(g) == 0, "both copies of the picture are the model's"))
    r.append((not lab.bars_bad(g), "the bars are the model's"))
    seen, blink_bad = set(), 0
    for _ in range(4):
        lab.frames(9)
        lab.settle()
        seen.add(bool(lab.z("BLINK") & 0x10))
        blink_bad += lab.picture_bad(g)
    r.append((blink_bad == 0 and len(seen) == 2,
              "the cursors' bars come and go, and the picture is right both ways"))

    # Other lands: the ends of each slice of them, SELECT, and round to 1.
    bad = []
    for n in (2, 85, 86, 170, 171, 255, 137):
        g = lab.start(n)
        if g is None or lab.g(160) != gen.land_ram(g.land) or lab.state() != model_state(g) or lab.picture_bad(g):
            bad.append(n)
    r.append((not bad, "lands 2, 85, 86, 137, 170, 171 and 255 load as the model's (wrong: %s)" % bad))
    lab.start(254)
    lab.model = None
    lab.press(select=True)
    a = lab.settle_menu() and lab.menu_bad(gen.OPT_TWO, 4) == 0
    lab.press(reset=True)
    b = lab.settle() and lab.z("LANDN") == 1 and lab.g(160) == gen.land_ram(G.Game(1).land)
    r.append((a and b, "SELECT in a game: the title and options; RESET there: a game on the land "
              "the options name"))

    # The sticks: a walk all over the land, against the model's cursors.
    g = lab.start(3)
    a, b = gen.sides(g)
    rnd = random.Random(5)
    bad = 0
    for i in range(120):
        way = ("L" * 12 + "U" * 9 + "R" * 11 + "D" * 8)[i] if i < 40 else rnd.choice("UDLR")
        way1 = rnd.choice("UDLR")
        for f in range(6):
            lab.frame(stick=way if f < 3 else "", stick1=way1 if f < 3 else "")
        g.act(a, way)
        g.act(b, way1)
        bad += lab.state()["cursor"] != model_state(g)["cursor"]
    lab.settle()
    r.append((bad == 0 and lab.picture_bad(g) == 0,
              "120 pushes of each stick: both cursors are where the model's are, and stop at the edges"))
    for _ in range(9):
        lab.press(stick="L")
    row = lab.z("CUR") // 10
    for _ in range(20):
        lab.frame(stick="R")
    few = lab.z("CUR") - row * 10
    for _ in range(60):
        lab.frame(stick="R")
    lab.frames(3)
    r.append((few in (1, 2) and lab.z("CUR") == row * 10 + 9,
              "a held stick moves once, waits, then moves again and again to the edge"))

    # Marking in the middle of a game, the first player's stick: every rule
    # of what may be marked. The months go by meanwhile, in both.
    seen = {}
    bad = pic_bad = 0
    steps, first = 0, ""
    for land, months in ((2, 8), (7, 20), (31, 45), (12, 90)):
        g = midgame(land, months)
        assert g.winner is None
        lab.start(land)
        lab.give(g)
        a, b = gen.sides(g)
        rnd = random.Random(land)
        for i in range(200):
            if g.winner is not None:
                break
            lab.calm()
            if i % 4 == 0:                  # put the cursor somewhere likely
                mine = [j for j in range(80) if g.owner[j] == a]
                near = [j for j in range(80) if g.owner[j] == G.NOBODY and g.reaches(a, j)]
                k = rnd.random()
                spot = (rnd.choice(mine) if mine and k < 0.4 else rnd.choice(near) if near and k < 0.8
                        else rnd.randrange(80))
                g.cursor[a] = spot
                lab.poke("CUR", spot)
            if i % 9 == 0:                  # and give it money, or take it away
                g.money[a] = rnd.choice((0, 2, 4, 9, 30, 60, 99))
                lab.poke("MONEY", g.money[a])
            k = rnd.random()
            if k < 0.25:
                way = rnd.choice("UDLR")
                lab.press(stick=way)
                g.act(a, way)
            elif k < 0.5:
                way = rnd.choice("LR")
                lab.tool_step(way)
                g.tool[a] = (g.tool[a] + (1 if way == "R" else -1)) % 4
            else:
                i0, kind = g.cursor[a], g.tool[a]
                was = (g.owner[i0], g.kind[i0], g.size[i0])
                cost = g.price(a, i0, kind)
                what = ("refused: no such mark" if cost is None else "refused: no money" if cost > g.money[a]
                        else "a hall founded" if kind == G.HALL
                        else "a rally" if was[0] == a and was[1] == kind
                        else "a lot rebuilt as another kind" if was[0] == a
                        else "wood cleared" if g.land[i0] == G.WOOD else "new ground")
                if not lab.z("MS"):         # (one made during the sums may meet a changed land)
                    seen[what] = seen.get(what, 0) + 1
                lab.fire()
            steps += 1
            lab.calm()
            if lab.state() != model_state(g):
                bad += 1
                first = first or "land %d move %d: %s" % (land, i, differ(lab.state(), model_state(g)))
        lab.redraw()
        pic_bad += lab.picture_bad(g) + lab.bars_bad(g)
    kinds = ("new ground", "wood cleared", "a lot rebuilt as another kind", "a rally", "a hall founded",
             "refused: no money", "refused: no such mark")
    r.append((bad == 0 and all(seen.get(k) for k in kinds),
              "4 games part played, %d moves: every lot, the money, the halls and the people as the model "
              "after each. " % steps + first + " " + ", ".join("%s %d" % (k, seen.get(k, 0)) for k in kinds)))
    r.append((pic_bad == 0, "and the picture and the bars at the end of each"))

    # Whole games, a model player on each stick.
    for land, west, east in ((1, "spread", "hold"), (9, "bank", "spread"), (40, "hold", "bank")):
        g = lab.start(land)
        before = lab.months, lab.bad
        players = {G.WEST: rivals.make(west, land), G.EAST: rivals.make(east, land + 5000)}
        wrong = play(lab, g, players, g.rules["months"])
        same = lab.state() == model_state(g)
        r.append((lab.bad == before[1] and wrong == 0 and same and g.winner is not None,
                  "land %d, %s against %s, to the end: %d months, each as the model's; the picture and bars "
                  "every 10; ended by %s, the same winner. %s"
                  % (land, west, east, lab.months - before[0], g.how, lab.first_bad)))
        bad, words = card_check(lab, g)
        r.append((not bad, "  and its report card is the model's: %s. %s" % (words, bad)))
    # The computer rival. Its choice, on positions given to it, against the
    # model's rival (../model/cart_rival.py) with the same shift register.
    lab.opt = 1
    n, bad, first, took = 0, 0, "", []
    for k, (land, months) in enumerate(((1, 5), (1, 30), (9, 60), (40, 90), (3, 20), (7, 45), (12, 70),
                                        (20, 110), (33, 15), (50, 55), (77, 80), (101, 35))):
        g = midgame(land, months)
        if g.winner is not None:
            continue
        lab.start(land)
        lab.give(g)
        it = gen.sides(g)[1]
        for j, money in enumerate((g.money[it], 25, 70)):
            g.money[it] = money
            lab.poke("MONEY", money, 1)
            plan, level = PLANS[(k + j) % 3], LEVELS[(k // 3 + j) % 3]
            got, want, dice, frames = rival_choice(lab, g, plan, level, land)
            n += 1
            took.append(frames)
            if got != want or not dice:
                bad += 1
                first = first or "land %d month %d, %s %s, money %d: the cartridge %s, the model %s" \
                    % (land, g.month, plan, level, money, got, want)
    r.append((bad == 0 and n >= 30, "the computer rival, given %d positions, chose the lot and the kind the "
              "model's rival chose, with its shift register left the same. %s" % (n, first)))
    r.append((max(took) < 60, "it took %d to %d frames to choose" % (min(took), max(took))))

    # Whole games against it: a model player on the first stick.
    for land, plan, level in ((2, "spread", 1), (3, "bank", 2), (13, "hold", 0)):
        lab.opt = level                 # one player, and the rival's level
        g = lab.start(land)
        before = lab.months, lab.bad, lab.rival_marks
        wrong = play_rival(lab, g, plan, g.rules["months"])
        g.cursor[gen.sides(g)[1]], g.tool[gen.sides(g)[1]] = lab.z("CUR", 1), lab.z("TOOL", 1)
        same = lab.state() == model_state(g)
        marks = lab.rival_marks - before[2]
        won = "nobody" if g.winner == G.NOBODY else "the rival" if g.winner == gen.sides(g)[1] else "the model's player"
        r.append((lab.bad == before[1] and wrong == 0 and same and g.winner is not None and marks >= 20,
                  "land %d, the model's %s against the cartridge's rival (%s, playing %s), to the end: %d months, "
                  "each as the model's; the rival marked %d lots; ended by %s, %s won. %s"
                  % (land, plan, LEVELS[level], PLANS[land % 3], lab.months - before[0], marks, g.how, won,
                     lab.first_bad)))
        bad, words = card_check(lab, g)
        r.append((not bad, "  and its report card, for the first town: %s. %s" % (words, bad)))
    r.append((lab.rival_refused == 0, "every mark the rival made was one the model allows (%d were not)"
              % lab.rival_refused))
    r.append((lab.rv("R_LEVEL") == 0, "the rival's level is the one the options give"))

    # Fog: the rival's lots are plain squares, all but its halls, and its cursor is not shown. At
    # the end every lot is shown as it is. And no sound, and a filled picture, from the settings.
    lab.opt, lab.sets = 2, gen.SET_FOG | gen.SET_QUIET | gen.SET_FILLED
    g = lab.start(9)
    g2 = midgame(9, 138)
    lab.give(g2)
    hidden = sum(1 for b in gen.lot_bytes(g2) if b & 0x30 == 0x20 and b & 0x0C != 0x0C)
    lab.redraw()
    g2.cursor[gen.sides(g2)[1]], g2.tool[gen.sides(g2)[1]] = lab.z("CUR", 1), lab.z("TOOL", 1)
    fogged = lab.picture_bad(g2)
    lab.sets = 0
    plain = lab.picture_bad(g2)         # the same picture against the model with no fog: it must differ
    lab.sets = gen.SET_FOG | gen.SET_QUIET | gen.SET_FILLED
    banks = set()
    wrong = 0
    if g2.winner is None:
        before = lab.bad
        while g2.winner is None:            # the first stick is left alone; the rival plays on
            g2.tick += 1
            for f in range(15):
                lab.frame()
                banks.add(lab.z("dlbank"))
        lab.settle()
        g2.cursor[gen.sides(g2)[1]], g2.tool[gen.sides(g2)[1]] = lab.z("CUR", 1), lab.z("TOOL", 1)
        wrong = lab.picture_bad(g2) + (lab.bad != before)
    r.append((fogged == 0 and plain > 0 and hidden >= 10,
              "fog, land 9 in month 138: the rival's %d lots that are not halls are plain squares, its cursor "
              "is not shown, and the rest of the picture is the model's" % hidden))
    r.append((wrong == 0 and g2.winner is not None,
              "and when the game ends, every lot is shown as it is, under the words"))
    r.append((banks == {1, 2}, "a filled picture from the settings: the two copies take turns"))
    lab.opt, lab.sets = gen.OPT_TWO, 0

    # Game B: a town may be bigger before it pays for its size.
    lab.opt = gen.OPT_TWO | gen.OPT_B
    g = lab.start(5)
    before = lab.months, lab.bad
    players = {G.WEST: rivals.make("spread", 5), G.EAST: rivals.make("bank", 5005)}
    wrong = play(lab, g, players, 60)
    paid = sum(1 for p in (WEST, EAST) if g.count(p) > g.rules["town_free"])
    r.append((lab.bad == before[1] and wrong == 0 and lab.state() == model_state(g) and g.rules["town_free"] == 16,
              "game B, land 5: %d months, each as the model's with upkeep from 16 lots (towns over 16 at the end: %d). %s"
              % (lab.months - before[0], paid, lab.first_bad)))
    lab.opt = gen.OPT_TWO

    r.append((lab.bad == 0, "in all, %d months of sums compared, %d lots marked" % (lab.months, lab.marked)))
    r.append((True, "a month's sums took %d to %d frames" % (min(lab.sums_frames), max(lab.sums_frames))))

    # The bars, one at a time. No month is let start.
    lab.start(1)
    lab.model = None
    bad = 0
    for money in range(0, 100):
        lab.poke("TICK", 0)
        lab.poke("MONEY", money)
        lab.poke("MONEY", 99 - money, 1)
        lab.poke("TOOL", money % 4)
        lab.poke("TOOL", (money // 4) % 4, 1)
        people = ((money * 7) % 90, (money * 13) % 90)
        lab.poke("PEOPLE", people[0])
        lab.poke("PEOPLE", people[1], 1)
        lab.poke("TBAR", money % 21)
        lab.poke("HUDN", 0)
        lab.settle()
        want = gen.hud_of((money, 99 - money), (money % 4, (money // 4) % 4), people, money % 21,
                          not lab.z("BLINK") & 0x10)
        bad += lab.bars() != want
    r.append((bad == 0, "the bars for 100 mixes of money, tool, people and time are the model's"))

    # The filled picture: the two copies turn about, the bars keep their colours.
    banks, cols = set(), set()
    for _ in range(8):
        lab.poke("TICK", 0)
        lab.frame(left_a=True)
        banks.add(lab.z("dlbank"))
        cols.add((lab.z("colW"), lab.z("hudW")))
    r.append((banks == {1, 2} and len(cols) == 2 and len({c[1] for c in cols}) == 1,
              "left difficulty at A: the two copies of the picture take turns, the bars' colours stay"))

    r.append((not lab.m.timer_overruns, "no work ran past the end of its time (%d times) %s"
              % (len(lab.m.timer_overruns), sorted({"$%04X" % pc for pc, _ in lab.m.timer_overruns})[:6] or "")))
    lab.finish(r)
    report(r)


if __name__ == "__main__":
    main()
