#!/usr/bin/env python3
"""The tabletop game's own numbers, and a trial of them.

    python3 tabletop/table.py           plays trial games and prints what happened
    python3 tabletop/table.py 400       plays that many

The cartridge's rules are ../model/game.py. A table cannot do all of them by
hand every round, so a few are changed. Each change is one line of TABLE or
of TableGame.round below, and rules.pdf says each one in words.

The trial lets the model's computer players (../model/rivals.py) mark lots,
a fixed number a round, and passes the rounds by the tabletop rules. It is
there to show that a game of this length is long enough for the towns to
meet, and that the money fits the marks. It does not show the game is fair
or fun between two people.
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "colour-test", "tools"))
import colour                   # noqa: E402,F401  (puts ../model on the path, 10 lots wide)
import game as G                # noqa: E402

W, H, LOTS = G.W, G.H, G.LOTS

# Every number here is a first guess.
TABLE = {
    "rounds": 24,           # the cartridge: 150 months
    "marks": 2,             # lots a player may mark in a round
    "rally_rounds": 1,      # the cartridge: 3 months
    "cool_rounds": 1,       # the cartridge: 3 months
    "start_money": G.RULES["start_money"],
}
# What the cartridge's rules become for the table. All else is the cartridge's.
RULES = {"months": TABLE["rounds"], "rally_months": TABLE["rally_rounds"], "cool": TABLE["cool_rounds"],
         "start_money": TABLE["start_money"]}
BOOM = dict(RULES, **G.VARIATIONS["boom"])


def lot_number(i):
    """The number, 1 to 6, printed on lot i. One roll of a die then stands
    for a roll for every lot: each lot has one chance in six of its number
    coming up. Lots that touch side to side never share a number, and odd
    and even numbers make a chequerboard."""
    x, y = G.xy(i)
    return (x + 3 * y) % 6 + 1


class TableGame(G.Game):
    """The model's game, with the round passed as the table passes it."""

    def __init__(self, seed=1, rules=None):
        super().__init__(seed, dict(RULES, **(rules or {})))

    def round(self, grow, grow_fewer, build):
        """One round's end. The three numbers are the three rolls of the die."""
        r = self.rules
        self.month += 1
        a, b = self.people(G.WEST), self.people(G.EAST)
        self.fewer = G.WEST if a < b else G.EAST if b < a else G.NOBODY

        # 1. Supply, as the cartridge.
        self.trace_supply()

        # 2. Money, as the cartridge.
        for p in (G.WEST, G.EAST):
            money = self.money[p]
            for i in range(LOTS):
                if self.owner[i] == p and self.size[i] and not self.cut[i]:
                    if self.kind[i] == G.HALL:
                        money += r["hall_income"]
                    if self.land[i] == G.PRIZE:
                        money += r["prize_money"]
            money += self.shop_pay(p) - self.town_upkeep(p)
            self.short[p] = money < 0
            if money < 0:
                money = 0
                for i in range(LOTS):
                    if self.owner[i] == p and self.kind[i] == G.WORKS and self.size[i]:
                        self.size[i] -= 1
            self.money[p] = min(r["max_money"], money)

        # 3. Growth, then building. Changed: three rolls for the whole table,
        #    read against the number printed on each lot, where the cartridge
        #    rolls for every lot. A lot built this round does not also grow.
        for i in range(LOTS):
            p = self.owner[i]
            if p == G.NOBODY or self.cut[i] or self.short[p]:
                continue
            n = lot_number(i)
            if 0 < self.size[i] < 3:
                if n == grow or (p == self.fewer and n == grow_fewer):
                    self.size[i] += 1
            elif self.size[i] == 0:
                if p == self.fewer or n % 2 == build % 2:
                    self.size[i] = 1

        # 4. The border, as the cartridge.
        taken = [i for i in range(LOTS) if self.owner[i] != G.NOBODY and not self.cool[i]
                 and (lambda d, a: a > d)(*self.strengths(i))]
        for i in range(LOTS):
            self.cool[i] = max(0, self.cool[i] - 1)
            self.rallied[i] = max(0, self.rallied[i] - 1)
        for i in taken:
            self.rallied[i] = 0
            self.owner[i] = G.other(self.owner[i])
            self.cool[i] = r["cool"]
            self.flips += 1
            if self.kind[i] == G.HALL:
                self.halls_lost[G.other(self.owner[i])] += 1
                self.kind[i], self.size[i] = G.HOUSE, 0
            else:
                self.size[i] = 0

        # 5. The clock.
        west, east = self.people(G.WEST), self.people(G.EAST)
        gone = [p for p in (G.WEST, G.EAST) if not self.halls(p)]
        if gone:
            self.winner = G.other(gone[0]) if len(gone) == 1 else \
                G.WEST if west > east else G.EAST if east > west else G.NOBODY
            self.how = "hall"
        elif self.month >= r["months"]:
            self.winner = G.WEST if west > east else G.EAST if east > west else G.NOBODY
            self.how = "count"
        return len(taken)


def trial(games=200, rules=None, marks=None, quiet=False):
    """Computer players at the table. Returns the sums it prints."""
    import rivals
    marks = marks or TABLE["marks"]
    plans = list(rivals.PLANS.values())
    rnd = random.Random(1)
    s = dict(games=0, hall=0, draw=0, first=0, lots=0, people=0, flips=0, met=0, met_round=0,
             left=0, wanted=0, short_marks=0, upkeep=0, second=0, gap=0)
    for n in range(games):
        g = TableGame(n + 1, rules)
        players = {p: rnd.choice(plans)(seed=rnd.random()) for p in (G.WEST, G.EAST)}
        met = None
        paying = 0
        while g.winner is None:
            order = (G.WEST, G.EAST) if g.month % 2 == 0 else (G.EAST, G.WEST)
            for _ in range(marks):
                for p in order:
                    move = players[p].pick(g, p)
                    s["wanted"] += 1
                    if move is None or not g.mark(p, *move):
                        s["short_marks"] += 1       # nothing it wanted, or no money for it
            took = g.round(rnd.randint(1, 6), rnd.randint(1, 6), rnd.randint(1, 6))
            if took and met is None:
                met = g.month
            paying += sum(1 for p in (G.WEST, G.EAST) if g.town_upkeep(p))
        s["games"] += 1
        s["hall"] += g.how == "hall"
        s["draw"] += g.winner == G.NOBODY
        s["first"] += g.winner == G.WEST
        s["lots"] += g.count(G.WEST) + g.count(G.EAST)
        s["people"] += g.people(G.WEST) + g.people(G.EAST)
        s["gap"] += abs(g.people(G.WEST) - g.people(G.EAST))
        s["flips"] += g.flips
        s["left"] += g.money[G.WEST] + g.money[G.EAST]
        s["upkeep"] += paying
        s["second"] += g.halls_founded[G.WEST] + g.halls_founded[G.EAST]
        if met is not None:
            s["met"] += 1
            s["met_round"] += met
    if not quiet:
        n = s["games"]
        print("%d games of %d rounds, %d marks a round each" % (n, g.rules["months"], marks))
        print("  ended by a hall falling     %d, level at the end %d" % (s["hall"], s["draw"]))
        print("  a town at the end           %.1f built lots, %.1f people; the towns %.1f people apart"
              % (s["lots"] / n / 2, s["people"] / n / 2, s["gap"] / n))
        print("  lots that changed hands     %.1f a game; some did in %d games, first in round %.1f"
              % (s["flips"] / n, s["met"], s["met_round"] / max(1, s["met"])))
        print("  marks not used              %d in 100 (no money, or nothing wanted)"
              % (100 * s["short_marks"] / s["wanted"]))
        print("  money left at the end       $%.1f a town" % (s["left"] / n / 2))
        print("  town-rounds paying for size %.1f a game; second halls %.2f a game"
              % (s["upkeep"] / n, s["second"] / n))
    return s


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    print("Lean years:")
    trial(count)
    print("Boom years:")
    trial(count, G.VARIATIONS["boom"])
