"""Try many changes to the rules, a few hundred games each, and rank them.

    python3 sweep.py                 every change in CHANGES, one at a time
    python3 sweep.py --pairs 5       then the best 5 two at a time
    python3 sweep.py --only shop     only changes whose name has "shop" in it
    python3 sweep.py --lands 20      more games a change (slower, steadier)
    python3 sweep.py --league        let the players suit the rules (below)

evolve.py breeds players under one set of rules, which takes a quarter of an
hour and gives one answer. This asks a rougher question of many sets: with
the same six players every time, what kind of game do these rules give?

The players are the three hand-written plans and three that evolve.py bred
on the land 10 lots wide (bred.json). They are not bred again for each
change. So a change that needs a new way of playing to show its worth, or
its fault, will be judged wrongly here. Take the best few to evolve.py.

--league is a cheap stand-in for breeding. league.json holds 53 players
bred in earlier runs under about 30 different sets of rules, so they play in
many different ways. For each change, every one of them plays 8 games under
the new rules against others drawn by chance; the best 6 play each other;
and the best 3 of those are taken as the players who suit these rules. The
measures are then taken from games among those 3. Nobody learns anything
new, but the rules get to pick who is good at them.

For each change:
  mirror games  each player against itself, both sides, on --lands lands.
                These say whether an early lead decides the game.
  cross games   every pair of the three hand-written plans, both sides.
                These say whether one plan is best. The bred players are
                left out: they beat the hand-written ones under any rules.

What is printed, and what we want:
  1/3    of games with a leader a third of the way in, the share that leader
         won. Wanted: about 60. 50 is a coin toss, 100 is over by then.
  2/3    the same at two thirds. Wanted: about 80.
  leads  times the lead changed hands in a game.
  hall   games in 100 that ended with a hall taken.
  gap    the most one plan beat another by, in games in 100 over 50.
         Wanted: small.
  off    how far the change is from what is wanted. Smaller is better.
"""
import argparse
import itertools
import json
import os
import random
from multiprocessing import Pool

from evolve import average, match
from game import EAST, WEST

HERE = os.path.dirname(os.path.abspath(__file__))
WANT_THIRD, WANT_TWO_THIRDS = 60, 80

# name: the rules it changes. One idea each; --pairs puts two together.
CHANGES = {
    "as it is": {},
    # shops
    "3 shops pay": dict(shop_most=3),
    "5 shops pay": dict(shop_most=5),
    "2 houses a shop": dict(shop_houses=2),
    "4 houses a shop": dict(shop_houses=4),
    "shops need a house beside": dict(shop_customers=1),
    # halls and the start
    "hall guard 2": dict(hall_guard=2),
    "hall guard 4": dict(hall_guard=4),
    "one hall each": dict(halls=1),
    "halls 10 apart": dict(min_walk=10),
    "start with $20": dict(start_money=20),
    "start with $6": dict(start_money=6),
    "hall pays $3": dict(hall_income=3),
    "hall pays $1": dict(hall_income=1),
    # catching up
    "no newcomers": dict(newcomers=0),
    "underdog 1": dict(underdog=1),
    "upkeep from 8 lots": dict(town_free=8),
    "upkeep from 16 lots": dict(town_free=16),
    "upkeep doubled": dict(town_shift=1),
    "no upkeep": dict(town_upkeep=0),
    # the border
    "rally 3": dict(rally=3),
    "rally 1": dict(rally=1),
    "rally lasts 5 months": dict(rally_months=5),
    "no rally": dict(rally=0),
    "taken lots safe 5 months": dict(cool=5),
    "taken lots safe 1 month": dict(cool=1),
    "attack must win by 2": dict(margin=1),
    "ring counts three times": dict(ring=2),
    "no ring": dict(ring=0),
    "works +3": dict(works_bonus=3),
    "works +1": dict(works_bonus=1),
    "a taken lot keeps size 1": dict(taken_size=1),
    # the land and the clock
    "5 crossroads": dict(prizes=5),
    "1 crossroads": dict(prizes=1),
    "crossroads pay $3": dict(prize_money=3),
    "crossroads count 8 people": dict(prize_people=8),
    "4 minutes": dict(months=120),
    "6 minutes": dict(months=180),
    "buildings grow faster": dict(grow_chance=64),
    "buildings grow slower": dict(grow_chance=24),
}

PLANS = ["spread", "hold", "bank"]


def trial(pool, rules, bred, lands):
    """Play one set of rules. Returns the numbers printed for it."""
    everyone = PLANS + bred
    mirror = [(p, p, land, side, rules) for p in everyone
              for land in range(1, lands + 1) for side in (WEST, EAST)]
    four = PLANS
    pairs = list(itertools.combinations(range(len(four)), 2))
    cross = [(four[a], four[b], land, side, rules) for a, b in pairs
             for land in range(101, 101 + 2 * lands) for side in (WEST, EAST)]
    results = pool.map(match, mirror + cross, chunksize=8)
    m = average(results[:len(mirror)])
    per = 4 * lands
    gaps = []
    for i in range(len(pairs)):
        won = 100 * sum(s for s, _ in results[len(mirror) + i * per:len(mirror) + (i + 1) * per]) / per
        gaps.append(abs(won - 50))
    out = dict(third=m.get("held_third", 0), two_thirds=m.get("held_two_thirds", 0),
               leads=m["leads"], hall=m["halls"], gap=max(gaps), games=len(results))
    out["off"] = (abs(out["third"] - WANT_THIRD) + abs(out["two_thirds"] - WANT_TWO_THIRDS) / 2
                  + out["gap"] / 2)
    return out


def suited(pool, rules, league, rnd):
    """The 3 players of the league who do best under these rules."""
    jobs, who = [], []
    for i, p in enumerate(league):
        for k in range(4):
            j = rnd.randrange(len(league) - 1)
            j += j >= i
            land = rnd.randrange(1000, 2000)
            for side in (WEST, EAST):
                jobs.append((p, league[j], land, side, rules))
                who.append((i, j))
    score = [0.0] * len(league)
    for (i, j), (s, _) in zip(who, pool.map(match, jobs, chunksize=8)):
        score[i] += s
        score[j] += 1 - s
    six = sorted(range(len(league)), key=lambda i: -score[i])[:6]
    jobs, who = [], []
    for a, b in itertools.combinations(six, 2):
        for land in (2001, 2002):
            for side in (WEST, EAST):
                jobs.append((league[a], league[b], land, side, rules))
                who.append((a, b))
    final = {i: 0.0 for i in six}
    for (a, b), (s, _) in zip(who, pool.map(match, jobs, chunksize=8)):
        final[a] += s
        final[b] += 1 - s
    return [league[i] for i in sorted(six, key=lambda i: -final[i])[:3]]


def league_trial(pool, rules, league, lands, rnd):
    """The measures, from games among the 3 players who suit the rules."""
    top = suited(pool, rules, league, rnd)
    mirror = [(p, p, land, side, rules) for p in top
              for land in range(1, lands + 1) for side in (WEST, EAST)]
    pairs = list(itertools.combinations(range(3), 2))
    cross = [(top[a], top[b], land, side, rules) for a, b in pairs
             for land in range(101, 101 + lands) for side in (WEST, EAST)]
    results = pool.map(match, mirror + cross, chunksize=8)
    m = average(results)                # an even match is an even match: all of them count
    out = dict(third=m.get("held_third", 0), two_thirds=m.get("held_two_thirds", 0),
               leads=m["leads"], hall=m["halls"], gap=0, games=len(results) + 53 * 8 + 60)
    out["off"] = abs(out["third"] - WANT_THIRD) + abs(out["two_thirds"] - WANT_TWO_THIRDS) / 2
    return out


def show(rows):
    print("%-36s %5s %5s %6s %5s %5s %5s" % ("change", "1/3", "2/3", "leads", "hall", "gap", "off"))
    for name, r in sorted(rows, key=lambda row: row[1]["off"]):
        print("%-36s %5.0f %5.0f %6.1f %5.0f %5.0f %5.1f" % (
            name, r["third"], r["two_thirds"], r["leads"], r["hall"], r["gap"], r["off"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lands", type=int, default=10)
    ap.add_argument("--pairs", type=int, default=0, metavar="N")
    ap.add_argument("--only", default="")
    ap.add_argument("--league", action="store_true")
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    bred = json.load(open(os.path.join(HERE, "bred.json")))
    todo = {n: r for n, r in CHANGES.items() if args.only in n or n == "as it is"}
    rows = []
    league = json.load(open(os.path.join(HERE, "league.json")))
    with Pool() as pool:
        for name, rules in todo.items():
            if args.league:
                rows.append((name, league_trial(pool, rules, league, args.lands, random.Random(args.seed))))
            else:
                rows.append((name, trial(pool, rules, bred, args.lands)))
            print("  %-36s off by %.1f" % (name, rows[-1][1]["off"]), flush=True)
        print("\n%d games a change. Wanted: 1/3 about %d, 2/3 about %d, gap small.\n"
              % (rows[0][1]["games"], WANT_THIRD, WANT_TWO_THIRDS))
        show(rows)
        if args.pairs:
            best = [n for n, _ in sorted(rows, key=lambda row: row[1]["off"]) if n != "as it is"][:args.pairs]
            both = []
            for a, b in itertools.combinations(best, 2):
                rules = {**CHANGES[a], **CHANGES[b]}
                if len(rules) < len(CHANGES[a]) + len(CHANGES[b]):
                    continue                    # the two change the same rule
                both.append((a + " + " + b, trial(pool, rules, bred, args.lands)))
            print("\nThe best %d, two at a time:\n" % args.pairs)
            show(both + [row for row in rows if row[0] == "as it is"])


if __name__ == "__main__":
    main()
