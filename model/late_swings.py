"""When the town behind at two thirds wins, is that play or chance?

    python3 late_swings.py                      the rules as they are
    python3 late_swings.py --set town_free=16   under a changed rule

Two tests.

The same position, other dice. Two bred players of equal strength play to
two thirds of the way through. The game is then finished 8 times over, each
with different dice (which decide when a lot is built on and when it grows)
and different small chances in the players. If the position decides the
game, all 8 end the same way. If the dice decide it, they do not.

The better player behind. A bred player meets a weaker, hand-written one.
Of the games where each was behind at two thirds, how many did it go on to
win? If coming back is play, the better player comes back far more often.
"""
import argparse
import copy
import json
import os
import random
from multiprocessing import Pool

from evolve import player
from game import EAST, NOBODY, WEST, Dice, Game
from rivals import make
from tourney import read_rules

HERE = os.path.dirname(os.path.abspath(__file__))
BRED = json.load(open(os.path.join(HERE, "bred.json")))
AGAIN = 8


def seat(who, seed):
    return make(who, seed) if isinstance(who, str) else player(who, seed)


def finish(game, west, east):
    while game.winner is None:
        game.step(west.choose(game, WEST), east.choose(game, EAST))
    return game.winner


def position(job):
    """Play to two thirds, then finish it AGAIN times with other dice.
    Returns (who led, how many of the endings each town won)."""
    a, b, land, rules = job
    game = Game(land, rules)
    west, east = seat(a, land), seat(b, land + 5000)
    stop = 2 * game.rules["months"] // 3
    while game.winner is None and game.month < stop:
        game.step(west.choose(game, WEST), east.choose(game, EAST))
    if game.winner is not None:
        return None                         # over before two thirds
    people = game.people(WEST), game.people(EAST)
    if people[0] == people[1]:
        return None
    led = WEST if people[0] > people[1] else EAST
    wins = {WEST: 0, EAST: 0, NOBODY: 0}
    for k in range(AGAIN):
        g, w, e = copy.deepcopy((game, west, east))
        g.dice = Dice(9000 + 31 * k + land)
        w.rnd, e.rnd = random.Random(k), random.Random(100 + k)
        wins[finish(g, w, e)] += 1
    return led, wins[led], wins[NOBODY]


def behind(job):
    """One whole game. Returns (was the strong player behind at two thirds,
    did the strong player win), or None if level or drawn."""
    strong, weak, land, side, rules = job
    west, east = (strong, weak) if side == WEST else (weak, strong)
    game = Game(land, rules)
    w, e = seat(west, land), seat(east, land + 5000)
    finish(game, w, e)
    h = game.history
    a, b = h[min(2 * len(h) // 3, len(h) - 1)]
    if a == b or game.winner == NOBODY:
        return None
    led = WEST if a > b else EAST
    return led != side, game.winner == side


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", action="append", default=[], metavar="RULE=N")
    ap.add_argument("--lands", type=int, default=100)
    args = ap.parse_args()
    rules = read_rules(args.set, ap.error)
    print("Rules changed:", args.set or "none")
    with Pool() as pool:
        jobs = [(BRED[i], BRED[j], land, rules) for land in range(1, args.lands + 1)
                for i, j in ((0, 1), (1, 0))]
        got = [r for r in pool.map(position, jobs, chunksize=4) if r]
        n = len(got)
        same = sum(1 for _, k, d in got if k in (0, AGAIN) and d == 0)
        leader = sum(k for _, k, _ in got) / (AGAIN * n)
        mixed = [min(k, AGAIN - k - d) for _, k, d in got]
        print("\nThe same position, other dice: %d positions at two thirds, each finished %d times" % (n, AGAIN))
        print("  the town ahead went on to win                      %3.0f in 100" % (100 * leader))
        print("  positions where all %d endings had the same winner  %3.0f in 100" % (AGAIN, 100 * same / n))
        print("  positions the town behind won every time           %3.0f in 100"
              % (100 * sum(1 for _, k, d in got if k == 0 and d == 0) / n))
        print("  positions the dice could turn (a mixed result)     %3.0f in 100" % (100 * (n - same) / n))
        print("  endings that went against the position's usual one %3.0f in 100" % (100 * sum(mixed) / (AGAIN * n)))

        print("\nThe better player behind: a bred player against each plan, %d games" % (2 * args.lands))
        for weak in ("spread", "hold", "bank"):
            jobs = [(BRED[0], weak, land, side, rules) for land in range(1, args.lands + 1) for side in (WEST, EAST)]
            got = [r for r in pool.map(behind, jobs, chunksize=8) if r]
            sb = [won for was_behind, won in got if was_behind]
            wb = [not won for was_behind, won in got if not was_behind]
            print("  v %-6s  bred behind at 2/3 in %3d games, came back in %3.0f in 100;"
                  "  %-6s behind in %3d, came back in %3.0f in 100" % (
                      weak, len(sb), 100 * sum(sb) / max(1, len(sb)), weak, len(wb), 100 * sum(wb) / max(1, len(wb))))


if __name__ == "__main__":
    main()
