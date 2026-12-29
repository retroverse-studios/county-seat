"""The report of a finished game: what its link holds after the #.

    python3 tools/report.py LINK         read one back
    python3 tools/report.py check        have the lands or the rules changed since the edition they are known by?

The report page (site/county-seat in the reports repo) reads the same letters.

The first letter is the game: E is County Seat. Then a string of bits, high
bit first, five to a letter, 0s to the end of the last letter. The letters
are 0 to 9 and A to V, for 0 to 31: a QR code packs capitals and digits two
to eleven bits, so this wastes one bit in eleven where small letters would
waste two in eight. The code has room for MOST letters after the first.

"The first town" is the yellow one, whose hall is further left; the second
is blue. A SAMPLE is every fifth month, when the cartridge keeps a board,
and the last month of all if that is not one of them.

  3      the edition of the lands and the rules (EDITION)
  5      what was left out to make it fit (LEFT_OUT: a bit each)
  8      the land, 1 to 255
  1      two players?
  2      the computer rival, 0 easy, 1 normal, 2 hard
  1      boom years?
  1      fog?
  2      who conceded: 0 nobody, 1 the first town, 2 the second (edition 1 does not have this)
  8      how many months were played
  6      how many times the lead in people changed hands, 63 at most
  8      the month the game turned
  1      1 the lead changed hands then, 0 a town pulled away
  1      which town did
  8 x 2  for each town: months that ended with all the money it may have
  7 x 2    its lots cut off from a hall each month, added up, 127 at most
  8 x 2    the lots it marked, 255 at most
  1 x 2    whether its people at the end are an odd number
  then   people, in twos: for each sample, each town's change since the one before
           (delta()). For every other sample, and the last, if LEFT_OUT has TENS
         fights: the lots each town took from the other since the time before
           (tally()), for every other sample, and the last
         what changed: for each sample, 1 and what for each change, then a 0.
           What: 0 to 2 a crossroads, by its lot, and 1 bit for whose it is now,
           the first of the two it was not; 3 a hall, a bit for the town, and 1 for one more
         the last board, without sizes if LEFT_OUT has SIZES
         the board at the turn, the first kept from that month on, without
           sizes, and without kinds if LEFT_OUT has KINDS. Not there if LEFT_OUT has TURN
         and the lots on it that were the other town's ten months before:
           how many (4 bits, 15 at most), and the owned lots passed over before
           each, in threes of bits, 7 is seven and go on
  5      a check: from 0, for every five bits before it, five times what it was and
           those bits, the low 5. One wrong letter always shows

A board is a lot at a time, water left out. Whose: 0 as the lot to the left,
or if that is nobody's the one above; 1 and a bit for the other two. What: 0
as the last neighbour of the same town (left, then above; a house if there is
none), 10, 110 and 111 the other three in order. Size: 0 full, 1 and two bits
for less.

A game that needs too many letters is tried again with more LEFT_OUT, in the
order of LEAVE. The last of them, REST, has no people, no fights and no
changes, and always fits.
"""
import hashlib
import json
import sys

import gen
from gen import G, LOTS, W

GAME, MOST = "E", 183
LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV"
EDITION = 2             # 2 has the same lands and rules as 1, and says who conceded
EDITIONS = {1: "acdd91d4fc3981d6", 2: "acdd91d4fc3981d6"}
SIZES, KINDS, TENS, TURN, REST = 1, 2, 4, 8, 16
LEAVE = (0, SIZES, SIZES | KINDS, SIZES | KINDS | TENS, SIZES | KINDS | TENS | TURN, 31)


def edition_data():
    """What the page needs: the lands, and the numbers the cartridge's card goes by."""
    lands = []
    for n in range(1, gen.LANDS + 1):
        land, homes = G.make_world(n, G.RULES)
        a, b = gen.sides_of(homes)
        lands.append(["".join(str(k) for k in land), homes[a], homes[b]])
    return dict(months=G.RULES["months"], money=G.RULES["max_money"], homes=gen.CARD_HOMES, fight=gen.CARD_FIGHT,
                named={str(n): name for name, n in gen.NAMED}, lands=lands)


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:16]


# ---------------------------------------------------------------- what the cartridge keeps

class Log:
    """Follows a game of the model as the cartridge does: look() after every month."""

    def __init__(self, g):
        self.g, self.towns = g, gen.sides(g)
        self.month, self.was = 0, list(g.owner)
        self.taken = [0, 0]
        self.samples = [self.sample()]

    def sample(self):
        g, num = self.g, {self.towns[0]: 1, self.towns[1]: 2, G.NOBODY: 0}
        return dict(month=g.month, people=[g.people(t) for t in self.towns], taken=list(self.taken),
                    board=[(num[o], k, s) if o else (0, 0, 0) for o, k, s in zip(g.owner, g.kind, g.size)])

    def look(self, taken):
        """After a month's sums. taken: the lots each town took in them."""
        self.month = self.g.month
        self.taken = [t + n for t, n in zip(self.taken, taken)]
        if self.month % 5 == 0 or self.g.winner is not None:
            self.samples.append(self.sample())


def play(g, west, east, concedes=None):
    """A whole game between two players, followed. -> its Log. concedes: (a month, and the side that concedes in it)."""
    log = Log(g)
    while g.winner is None:
        if concedes and g.month == concedes[0]:
            g.concede(concedes[1])
        month, flips = g.month, g.flips
        # A lot marked in the same tick never changes towns, so the owners before the month's sums are those after the marks.
        moves = west.choose(g, G.WEST), east.choose(g, G.EAST)
        passed = g.pass_month
        before = []

        def pass_month():
            before.extend(g.owner)
            passed()
        g.pass_month = pass_month
        g.step(*moves)
        del g.pass_month
        if g.month != month:
            taken = [sum(1 for i in range(LOTS) if before[i] != g.owner[i] and g.owner[i] == t) for t in log.towns]
            assert sum(taken) == g.flips - flips
            log.look(taken)
    return log


def facts(log, two=False, level=1, fog=False):
    """Everything a link is made from."""
    g, (a, b) = log.g, log.towns
    lead = gen.leads(g)
    month, lines, who, _ = gen.turn(g)
    signs = [v > 0 for v in lead if v]
    both = lambda d: [d[a], d[b]]                                                       # noqa: E731
    return dict(land=g.seed, two=two, level=level, boom=g.rules["town_free"] != G.RULES["town_free"], fog=fog,
                gave={None: 0, a: 1, b: 2}[g.gave], month=g.month,
                leads=sum(x != y for x, y in zip(signs, signs[1:])), turn=month, went=lines[3] == gen.LINE_TURN + 6, who=who,
                full=both(g.full), cut=both(g.cut_months), marks=both(g.marks), samples=log.samples, terrain=g.land)


# ---------------------------------------------------------------- the bits

def delta(d):
    """A change in people."""
    if d == 0:
        return "0"
    if 1 <= d <= 4:
        return f"10{d - 1:02b}"
    if 5 <= d <= 8:
        return f"110{d - 5:02b}"
    if -8 <= d <= -1:
        return f"1110{-d - 1:03b}"
    if 9 <= d <= 16:
        return f"11110{d - 9:03b}"
    return f"11111{d & 255:08b}"


def tally(n):
    """A count of lots taken."""
    if n < 2:
        return "0" if n == 0 else "10"
    if n < 4:
        return f"110{n - 2}"
    if n < 8:
        return f"1110{n - 4:02b}"
    return f"1111{min(n - 8, 31):05b}"


def whole(terrain, board, kinds=True, sizes=True):
    out = ""
    for i, (o, k, s) in enumerate(board):
        if terrain[i] == G.WATER:
            continue
        left, up = board[i - 1] if i % W else (0, 0, 0), board[i - W] if i >= W else (0, 0, 0)
        like = left[0] or up[0]
        out += "0" if o == like else "1" + str([x for x in (0, 1, 2) if x != like].index(o))
        if o and kinds:
            near = left[1] if left[0] == o else up[1] if up[0] == o else G.HOUSE
            out += "0" if k == near else ("10", "110", "111")[[x for x in range(4) if x != near].index(k)]
        if o and sizes:
            out += "0" if s == 3 else f"1{s:02b}"
    return out


def holders(terrain, board):
    """Whose each crossroads is, 0 till something stands on it, and how many halls each town has."""
    return ([board[i][0] if board[i][2] else 0 for i in range(LOTS) if terrain[i] == G.PRIZE],
            [sum(1 for o, k, _ in board if o == t and k == G.HALL) for t in (1, 2)])


def changes(terrain, samples):
    out, (roads, halls) = "", holders(terrain, samples[0]["board"])
    for s in samples[1:]:
        r, h = holders(terrain, s["board"])
        for j in range(3):
            if r[j] != roads[j]:
                out += f"1{j:02b}" + str([x for x in (0, 1, 2) if x != roads[j]].index(r[j]))
        for t in (0, 1):
            out += f"111{t}{int(h[t] > halls[t])}" * abs(h[t] - halls[t])
        roads, halls = r, h
        out += "0"
    return out


def at_turn(f):
    """The samples of the board at the turn, and of the one ten months before it."""
    n = min(len(f["samples"]) - 1, (f["turn"] + 4) // 5)
    return n, max(0, n - 2)


def check(fives):
    c = 0
    for v in fives:
        c = (5 * c + v) & 31
    return c


def tens(samples):
    """Every other sample, and the last."""
    return samples[0::2] + ([] if len(samples) % 2 else [samples[-1]])


def write(f, left_out):
    ss, land = f["samples"], f["terrain"]
    out = f"{EDITION:03b}{left_out:05b}{f['land']:08b}{int(f['two'])}{f['level']:02b}{int(f['boom'])}{int(f['fog'])}{f['gave']:02b}{f['month']:08b}"
    out += f"{min(63, f['leads']):06b}{f['turn']:08b}{int(f['went'])}{f['who']}"
    for name, bits in (("full", 8), ("cut", 7), ("marks", 8)):
        out += "".join(f"{min(2 ** bits - 1, v):0{bits}b}" for v in f[name])
    out += "".join(str(p & 1) for p in ss[-1]["people"])
    if not left_out & REST:
        times = tens(ss) if left_out & TENS else ss
        out += "".join(delta((s["people"][t] >> 1) - (p["people"][t] >> 1)) for p, s in zip(times, times[1:]) for t in (0, 1))
        times = tens(ss)
        out += "".join(tally(s["taken"][t] - p["taken"][t]) for p, s in zip(times, times[1:]) for t in (0, 1))
        out += changes(land, ss)
    out += whole(land, ss[-1]["board"], True, not left_out & SIZES)
    if not left_out & TURN:
        n, before = at_turn(f)
        now, was = ss[n]["board"], ss[before]["board"]
        out += whole(land, now, not left_out & KINDS, False)
        mine = [i for i in range(LOTS) if now[i][0]]
        spots = [j for j, i in enumerate(mine) if was[i][0] not in (0, now[i][0])][:15]
        out += f"{len(spots):04b}"
        for j, last in zip(spots, [-1] + spots):
            out += "111" * ((j - last - 1) // 7) + f"{(j - last - 1) % 7:03b}"
    out += "0" * (-len(out) % 5)
    fives = [int(out[i:i + 5], 2) for i in range(0, len(out), 5)]
    return fives + [check(fives)]


def pack(f):
    """The link's letters, and what was left out."""
    for left_out in LEAVE:
        fives = write(f, left_out)
        if len(fives) <= MOST:
            break
    return GAME + "".join(LETTERS[v] for v in fives), left_out


def main():
    if sys.argv[1:] == ["check"]:
        now = fingerprint(edition_data())
        if now != EDITIONS[EDITION]:
            sys.exit(f"The lands or the rules are not those of edition {EDITION} ({now}). See the top of this file.")
        print(f"the lands and the rules are those of edition {EDITION}")
    elif len(sys.argv) == 2 and sys.argv[1][:1] == GAME:
        v = [LETTERS.index(c) for c in sys.argv[1][1:]]
        b = "".join(f"{n:05b}" for n in v)
        print(f"edition {int(b[:3], 2)}, left out {int(b[3:8], 2)}, land {int(b[8:16], 2)}, {int(b[21:29], 2)} months, {len(v)} letters of {MOST}, "
              f"check {'right' if check(v[:-1]) == v[-1] else 'wrong'}")
    else:
        sys.exit(__doc__.split("\n\n")[1])


if __name__ == "__main__":
    main()
