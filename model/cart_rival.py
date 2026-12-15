"""The computer rival as the cartridge will play it.

    python3 cart_rival.py            how it does against the three plans

The plans in rivals.py choose with Python's own random numbers and with
fractions, which a 2600 cannot copy. This is the same good sense in whole
numbers, with chance from the kind of shift register the cartridge has, so
that the cartridge's rival can be written to make exactly these choices and
be checked against this file.

What is different from a plan in rivals.py:
  - a score is capped at 55, times 4, plus a little chance: the shift
    register is turned once, and of its low byte the hard rival keeps 1
    bit, the normal 4 and the easy 5. The first best score wins.
  - it does not hold back from works when its town is losing money. Works
    cost nothing a month under the rules as they are.
  - it does not look a step ahead.
  - it keeps a target until the mark is made or cannot be made, where a
    plan chooses afresh every month. A slow hand gets there that way.
"""
from game import EAST, LOTS, TOOLS, WATER, WEST, Dice
from rivals import Bank, Hold, Plan, Spread

NUMBERS = {"spread": Spread, "hold": Hold, "bank": Bank}
# how slow the hand is, how many bits of chance, how much it answers your kinds
LEVELS = {"easy": (3, 0x1F, 0), "normal": (2, 0x0F, 4), "hard": (1, 0x01, 8)}
CAP = 55


class CartRival(Plan):
    name = "cart"

    def __init__(self, plan="spread", seed=1, level="hard"):
        every, self.mask, counter = LEVELS[level]
        super().__init__(seed, every=every, counter=counter)
        for k in ("house", "shop", "lots_a_shop", "works", "nerve", "rich"):
            setattr(self, k, getattr(NUMBERS[plan], k))
        self.dice = Dice(seed + 300)

    def turn(self):
        """One turn of the shift register, where the game's dice take eight:
        the cartridge has not the time for more. -> its low byte."""
        d = self.dice
        low = d.state & 1
        d.state >>= 1
        if low:
            d.state ^= 0xB400
        return d.state & 0xFF

    def choose(self, game, side):
        if self.target is not None:
            self.chosen = game.month        # kept from month to month
        return super().choose(game, side)

    def look(self, game, side):
        super().look(game, side)
        self.spare = 99

    def pick(self, game, side):
        self.look(game, side)
        best, choice = 0, None
        for lot in range(LOTS):
            if game.land[lot] == WATER:
                continue
            for kind in TOOLS:
                if game.price(side, lot, kind) is None:
                    continue
                score = self.score(game, side, lot, kind)
                if score <= 0:
                    continue
                value = min(score, CAP) * 4 + (self.turn() & self.mask)
                if value > best:
                    best, choice = value, (lot, kind)
        return choice


def games(job):
    """Two games on one land, a side each: how many the cartridge's rival won."""
    from game import play
    from rivals import make
    mine, theirs, level, land = job
    won = 0
    for side in (WEST, EAST):
        a, b = CartRival(mine, land, level), make(theirs, land + 5000)
        g = play(land, a, b) if side == WEST else play(land, b, a)
        won += g.winner == side
    return won


if __name__ == "__main__":
    from multiprocessing import Pool

    with Pool() as pool:
        for level in ("hard", "normal", "easy"):
            print("\nThe cartridge's rival, %s, against the three plans at their hardest: games won in 100" % level)
            for mine in NUMBERS:
                row = []
                for theirs in NUMBERS:
                    jobs = [(mine, theirs, level, land) for land in range(1, 51)]
                    row.append("%s %3d" % (theirs, sum(pool.map(games, jobs, chunksize=5))))
                print("  playing %-7s v %s" % (mine, "   ".join(row)))
