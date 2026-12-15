"""The cartridge against the Python version, in the kit's cycle-exact 6507.

    python3 tests/test_game.py        (or: make test)

The cartridge is driven with the stick and the button as a player would
drive it. The model (../model/game.py) is given the same moves, and the
cartridge's RAM is compared with it: the land, every lot, the money, the
picture's bytes and the bars' bytes.
"""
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

G = gen.G
WEST, EAST = G.WEST, G.EAST
ROM = os.path.join(GAME, "build", "countyseat.bin")
SYM = os.path.join(GAME, "build", "countyseat.sym")
RAM_G = 3


class Cart(Lab):
    def zp(self, name, i=0):
        return (self.sym[name] & 0x7F) + i

    def poke(self, name, value, i=0):
        self.m.ram[self.zp(name, i)] = value

    def settle(self, most=600):
        """Run until the game is on and nothing waits to be drawn."""
        for _ in range(most):
            self.frame()
            if self.z("GS") == 2 and self.z("DP") == 80 and self.z("HUDN") == 14 and not self.z("QN"):
                return True
        return False

    def g(self, base, n=80):
        return list(self.m.e3ram[RAM_G][base:base + n])

    def start(self, land):
        """RESET on this land."""
        self.poke("LANDN", land)
        self.press(reset=True)
        return self.settle()

    def state(self):
        return {"lots": self.g(0), "ext": self.g(80),
                "cursor": self.z("CUR"), "tool": self.z("TOOL"),
                "money": (self.z("MONEY"), self.z("MONEY", 1)),
                "halls": (self.z("HALLS"), self.z("HALLS", 1))}

    def give(self, g):
        """Put the model's position into the cartridge, and draw it."""
        self.m.e3ram[RAM_G][0:80] = bytes(gen.lot_bytes(g))
        self.m.e3ram[RAM_G][80:160] = bytes(gen.ext_bytes(g))
        for i, p in enumerate(gen.sides(g)):
            self.poke("MONEY", g.money[p], i)
            self.poke("HALLS", len(g.halls(p)), i)
            self.poke("CUR", g.cursor[p], i)
            self.poke("TOOL", g.tool[p], i)
            self.poke("PEOPLE", g.people(p), i)
        self.poke("DP", 0)
        self.poke("HUDN", 0)
        return self.settle()

    def picture_bad(self, g):
        """Bytes of the two copies of the picture that differ from the model's."""
        shown = [(g.cursor[gen.sides(g)[0]], gen.CAP1)] if not self.z("BLINK") & 0x10 else []
        bad = 0
        for bank, over in ((1, False), (2, True)):
            want = gen.display_list(g, shown, over)
            bad += sum(1 for a, b in zip(self.m.e3ram[bank][:768], want) if a != b)
        return bad

    def bars(self):
        return [[self.m.e3ram[1][0x300 + 16 * j + k] for j in range(6)] for k in range(14)]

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
    return {"lots": gen.lot_bytes(g), "ext": gen.ext_bytes(g),
            "cursor": g.cursor[gen.sides(g)[0]], "tool": g.tool[gen.sides(g)[0]],
            "money": tuple(g.money[p] for p in gen.sides(g)),
            "halls": tuple(len(g.halls(p)) for p in gen.sides(g))}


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
    ok = lab.settle()
    g = G.Game(1)
    r.append((ok and lab.z("LANDN") == 1, "power on: land 1, drawn after %d frames" % lab.n))
    r.append((lab.g(160) == g.land, "the land in RAM is the model's"))
    r.append((lab.state() == model_state(g), "the towns start as the model's do: halls, cursor, money"))
    dice = G.Dice(1 + 77).state
    r.append((lab.z("DICE") + 256 * lab.z("DICE", 1) == dice, "the dice start where the model's do"))
    r.append((lab.picture_bad(g) == 0, "both copies of the picture are the model's"))
    r.append((lab.bars() == gen.hud(g), "the bars are the model's"))
    lab.frames(20)
    lab.settle()
    seen = {bool(lab.z("BLINK") & 0x10)}
    blink_ok = lab.picture_bad(g) == 0
    lab.frames(16)
    lab.settle()
    seen.add(bool(lab.z("BLINK") & 0x10))
    r.append((blink_ok and lab.picture_bad(g) == 0 and len(seen) == 2,
              "the cursor's bars come and go, and the picture is right both ways"))

    # Other lands: the ends of each slice of them, SELECT, and round to 1.
    bad = []
    for n in (2, 85, 86, 170, 171, 255, 137):
        ok = lab.start(n)
        g = G.Game(n)
        if not ok or lab.g(160) != g.land or lab.state() != model_state(g) or lab.picture_bad(g):
            bad.append(n)
    r.append((not bad, "lands 2, 85, 86, 137, 170, 171 and 255 load as the model's (wrong: %s)" % bad))
    lab.start(254)
    lab.press(select=True)
    a = lab.settle() and lab.z("LANDN") == 255
    lab.press(select=True)
    b = lab.settle() and lab.z("LANDN") == 1 and lab.g(160) == G.Game(1).land
    r.append((a and b, "SELECT is the next land, and after 255 comes 1"))

    # The stick: a walk all over the land, against the model's cursor.
    lab.start(3)
    g = G.Game(3)
    rnd = random.Random(5)
    bad = 0
    for i in range(160):
        way = rnd.choice("UDLR") if i >= 40 else "L" * 12 + "U" * 9 + "R" * 11 + "D" * 8
        way = way[i] if i < 40 else way
        lab.press(stick=way)
        g.act(gen.sides(g)[0], way)
        bad += lab.z("CUR") != g.cursor[gen.sides(g)[0]]
    lab.settle()
    r.append((bad == 0 and lab.picture_bad(g) == 0,
              "160 pushes of the stick: the cursor is where the model's is, and stops at the edges"))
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

    # Marking from the first position: only beside the hall, and money runs out.
    lab.start(1)
    g = G.Game(1)
    rnd = random.Random(11)
    bad, done, first = 0, 0, ""
    for i in range(120):
        k = rnd.random()
        if i % 6 == 0:                      # back to the hall, or beside it
            g.cursor[gen.sides(g)[0]] = rnd.choice([g.home[gen.sides(g)[0]]] + G.BESIDE[g.home[gen.sides(g)[0]]])
            lab.poke("CUR", g.cursor[gen.sides(g)[0]])
        if i % 40 == 39:                    # and its first money again
            g.money[gen.sides(g)[0]] = 12
            lab.poke("MONEY", 12)
        if k < 0.5:
            way = rnd.choice("UDLR")
            lab.press(stick=way)
            g.act(gen.sides(g)[0], way)
        elif k < 0.65:
            way = rnd.choice("LR")
            lab.tool_step(way)
            g.tool[gen.sides(g)[0]] = (g.tool[gen.sides(g)[0]] + (1 if way == "R" else -1)) % 4
        else:
            lab.fire()
            done += g.mark(gen.sides(g)[0], g.cursor[gen.sides(g)[0]], g.tool[gen.sides(g)[0]])
        if lab.state() != model_state(g):
            bad += 1
            first = first or "move %d: %s" % (i, differ(lab.state(), model_state(g)))
    lab.poke("DP", 0)
    lab.poke("HUDN", 0)
    lab.settle()
    r.append((bad == 0 and done >= 3, "a new game: 120 moves, tools and fires, %d lots marked, all as the model. %s"
              % (done, first)))
    r.append((lab.picture_bad(g) == 0 and lab.bars() == gen.hud(g), "and the picture and the bars after them"))

    # Marking in the middle of a game: every rule of what may be marked.
    seen = {}
    bad = pic_bad = 0
    steps, first = 0, ""
    for land, months in ((2, 8), (7, 20), (31, 45), (12, 90)):
        g = midgame(land, months)
        assert g.winner is None
        lab.start(land)
        lab.give(g)
        rnd = random.Random(land)
        for i in range(260):
            if i % 4 == 0:                  # put the cursor somewhere: half the time on a lot of the town's
                mine = [j for j in range(80) if g.owner[j] == gen.sides(g)[0]]
                near = [j for j in range(80) if g.owner[j] == G.NOBODY and g.reaches(gen.sides(g)[0], j)]
                k = rnd.random()
                spot = (rnd.choice(mine) if mine and k < 0.4 else rnd.choice(near) if near and k < 0.8
                        else rnd.randrange(80))
                g.cursor[gen.sides(g)[0]] = spot
                lab.poke("CUR", spot)
            if i % 9 == 0:                  # and give it money, or take it away
                g.money[gen.sides(g)[0]] = rnd.choice((0, 2, 4, 9, 30, 60, 99))
                lab.poke("MONEY", g.money[gen.sides(g)[0]])
            k = rnd.random()
            if k < 0.25:
                way = rnd.choice("UDLR")
                lab.press(stick=way)
                g.act(gen.sides(g)[0], way)
            elif k < 0.5:
                way = rnd.choice("LR")
                lab.tool_step(way)
                g.tool[gen.sides(g)[0]] = (g.tool[gen.sides(g)[0]] + (1 if way == "R" else -1)) % 4
            else:
                i0, kind = g.cursor[gen.sides(g)[0]], g.tool[gen.sides(g)[0]]
                was = (g.owner[i0], g.kind[i0], g.size[i0])
                cost = g.price(gen.sides(g)[0], i0, kind)
                did = g.mark(gen.sides(g)[0], i0, kind)
                what = ("refused: no such mark" if cost is None else "refused: no money" if not did
                        else "a hall founded" if kind == G.HALL
                        else "a rally" if was[0] == gen.sides(g)[0] and was[1] == kind
                        else "a lot rebuilt as another kind" if was[0] == gen.sides(g)[0]
                        else "wood cleared" if g.land[i0] == G.WOOD else "new ground")
                seen[what] = seen.get(what, 0) + 1
                lab.fire()
            steps += 1
            if lab.state() != model_state(g):
                bad += 1
                first = first or "land %d move %d: %s" % (land, i, differ(lab.state(), model_state(g)))
        for i, p in enumerate(gen.sides(g)):    # the cartridge counts people at the month's end,
            lab.poke("PEOPLE", g.people(p), i)  # and no month passes here
        lab.poke("DP", 0)
        lab.poke("HUDN", 0)
        lab.settle()
        pic_bad += lab.picture_bad(g) + (lab.bars() != gen.hud(g))
    kinds = ("new ground", "wood cleared", "a lot rebuilt as another kind", "a rally", "a hall founded",
             "refused: no money", "refused: no such mark")
    r.append((bad == 0 and all(seen.get(k) for k in kinds),
              "4 games part played, %d moves: every lot, the money and the halls as the model after each. " % steps
              + first + " " + ", ".join("%s %d" % (k, seen.get(k, 0)) for k in kinds)))
    r.append((pic_bad == 0, "and the picture and the bars at the end of each"))

    # The bars, one at a time.
    bad = 0
    for money in range(0, 100):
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
        want = gen.hud_of((money, 99 - money), (money % 4, (money // 4) % 4), people, money % 21)
        bad += lab.bars() != want
    r.append((bad == 0, "the bars for 100 mixes of money, tool, people and time are the model's"))

    # The filled picture: the two copies turn about, the bars keep their colours.
    banks, cols = set(), set()
    for _ in range(8):
        lab.run.frame(left_a=True)
        lab.n += 1
        banks.add(lab.z("dlbank"))
        cols.add((lab.z("colW"), lab.z("hudW")))
    r.append((banks == {1, 2} and len(cols) == 2 and len({c[1] for c in cols}) == 1,
              "left difficulty at A: the two copies of the picture take turns, the bars' colours stay"))

    lab.finish(r)
    report(r)


if __name__ == "__main__":
    main()
