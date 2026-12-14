"""Breed stronger computer players, then use them to judge the rules.

The hand-written players (spread, hold, bank) are guesses. This starts from
a crowd of players with weights drawn by chance, plays them against each
other, keeps the winners, changes them a little and goes round again. What
comes out is the best play this kind of player can find under the rules, so
a finding made with it says more about the rules and less about our guesses.

    python3 evolve.py                    breed, then report
    python3 evolve.py --rounds 60        more rounds (the default is 40)
    python3 evolve.py --set improve=0    breed under a changed rule
    python3 evolve.py --report           report on the players already bred

The best players are kept in evolved.json.
"""

import argparse
import json
import os
import random
from multiprocessing import Pool

from game import EAST, NOBODY, RULES, WEST, play
from rivals import Plan, make
from tourney import read_rules

HERE = os.path.dirname(os.path.abspath(__file__))
SAVED = os.path.join(HERE, "evolved.json")

# Each weight a player has, with the least and most it may be.
GENES = {
    "house": (0, 30), "drive": (0, 4), "shop": (0, 50), "lots_a_shop": (2, 20),
    "works": (0, 50), "nerve": (-2, 6), "rich": (10, 99), "counter": (0, 14),
    "rebuild": (1, 4), "purse": (5, 90), "improve": (0, 30), "keep": (0, 40),
    "hall_spare": (0, 69), "foresight": (0, 12),
}


class Bred(Plan):
    name = "bred"


def player(genes, seed):
    p = Bred(seed)
    for gene, value in genes.items():
        setattr(p, gene, value)
    return p


def by_chance(rnd):
    return {g: rnd.randint(lo, hi) for g, (lo, hi) in GENES.items()}


def child(rnd, mother, father):
    genes = {}
    for g, (lo, hi) in GENES.items():
        value = (mother if rnd.random() < 0.5 else father)[g]
        if rnd.random() < 0.25:                     # a small change
            value += round(rnd.gauss(0, (hi - lo) / 8))
        genes[g] = min(hi, max(lo, value))
    return genes


def match(job):
    """One game. Returns 1 if a won, 0.5 for a draw, 0 if b won, and the game's
    measures."""
    a, b, land, a_side, rules = job
    west, east = (a, b) if a_side == WEST else (b, a)
    seat = lambda who, seed: make(who, seed) if isinstance(who, str) else player(who, seed)
    g = play(land, seat(west, land), seat(east, land + 5000), rules)
    score = 0.5 if g.winner == NOBODY else float(g.winner == a_side)
    return score, measures(g)


def measures(g):
    """What a finished game tells about the rules."""
    h = g.history
    out = dict(halls=g.how == "hall", months=g.month, flips=g.flips,
               late=g.late_flips, leads=g.lead_changes)
    for third, name in ((len(h) // 3, "third"), (2 * len(h) // 3, "two_thirds")):
        west, east = h[min(third, len(h) - 1)]
        if west != east and g.winner != NOBODY:
            out["led_" + name] = 1
            out["held_" + name] = (WEST if west > east else EAST) == g.winner
    return out


def average(results):
    total, n = {}, {}
    for _, m in results:
        for k, v in m.items():
            total[k] = total.get(k, 0) + v
            n[k] = n.get(k, 0) + 1
    out = {k: total[k] / n[k] for k in total}
    for name in ("third", "two_thirds"):
        if total.get("led_" + name):
            out["held_" + name] = 100 * total.get("held_" + name, 0) / total["led_" + name]
    out["halls"] *= 100
    return out


def breed(pool, rules, rounds, crowd, rivals_each, rnd):
    people = [by_chance(rnd) for _ in range(crowd)]
    for r in range(1, rounds + 1):
        jobs, who = [], []
        for i, a in enumerate(people):
            for _ in range(rivals_each):
                j = rnd.randrange(crowd - 1)
                j += j >= i
                land = rnd.randrange(1, 100000)
                for side in (WEST, EAST):
                    jobs.append((a, people[j], land, side, rules))
                    who.append((i, j))
        wins = [0.0] * crowd
        for (i, j), (score, _) in zip(who, pool.map(match, jobs, chunksize=8)):
            wins[i] += score
            wins[j] += 1 - score
        order = sorted(range(crowd), key=lambda i: -wins[i])
        best = [people[i] for i in order[:crowd // 2]]
        if r % 5 == 0 or r == rounds:
            print("round %3d  best won %2.0f of %d  %s" % (
                r, wins[order[0]], 4 * rivals_each, best[0]), flush=True)
        people = best + [child(rnd, rnd.choice(best), rnd.choice(best))
                         for _ in range(crowd - len(best))]
    return best


def versus(pool, a, b, rules, lands):
    jobs = [(a, b, land, side, rules) for land in range(1, lands + 1) for side in (WEST, EAST)]
    results = pool.map(match, jobs, chunksize=8)
    return 100 * sum(s for s, _ in results) / len(results), average(results)


def report(pool, best, rules, lands):
    top = best[0]
    print("\nThe best player bred:", top)
    print("\nAgainst the hand-written players, games won in 100 (%d lands, each side once):" % lands)
    for name in ("spread", "hold", "bank"):
        won, _ = versus(pool, top, name, rules, lands)
        print("  bred beats %-7s %3.0f" % (name, won))

    print("\nDoes an early lead decide the game? Two players of the same strength.")
    print("%-22s %8s %8s %7s %7s %7s %7s" % (
        "", "ahead at", "ahead at", "lead", "lots", "in 2nd", "hall"))
    print("%-22s %8s %8s %7s %7s %7s %7s" % (
        "", "1/3 wins", "2/3 wins", "changes", "taken", "half", "taken %"))
    blind = dict(top, foresight=0)
    won, _ = versus(pool, top, blind, rules, lands)
    print("\nThe bred player against itself with no foresight: it wins %.0f in 100." % won)
    pairs = [("bred v second bred", top, best[1] if len(best) > 1 else top),
             ("bred v itself", top, top), ("spread v spread", "spread", "spread"),
             ("hold v hold", "hold", "hold"), ("bank v bank", "bank", "bank")]
    for label, a, b in pairs:
        _, m = versus(pool, a, b, rules, lands)
        print("%-22s %7.0f%% %7.0f%% %7.1f %7.0f %7.0f %7.0f" % (
            label, m.get("held_third", 0), m.get("held_two_thirds", 0),
            m["leads"], m["flips"], m["late"], m["halls"]))
    print("\n'Ahead at 1/3 wins': of games with a leader a third of the way through,"
          "\nthe share that leader went on to win. 50 would mean the lead told nothing;"
          "\n100 would mean the game was over by then.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=40)
    ap.add_argument("--crowd", type=int, default=16)
    ap.add_argument("--rivals", type=int, default=5)
    ap.add_argument("--lands", type=int, default=60)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--save", default=SAVED)
    ap.add_argument("--set", action="append", default=[], metavar="RULE=N")
    args = ap.parse_args()
    rules = read_rules(args.set, ap.error)
    if rules:
        print("Rules changed:", args.set)
    rnd = random.Random(args.seed)
    with Pool() as pool:
        if args.report:
            best = json.load(open(args.save))
        else:
            best = breed(pool, rules, args.rounds, args.crowd, args.rivals, rnd)
            json.dump(best, open(args.save, "w"), indent=1)
        report(pool, best, rules, args.lands)


if __name__ == "__main__":
    main()
