"""Play the computer's players against each other on many lands, each side once.

    python3 tourney.py                 the three plans and the test players
    python3 tourney.py --plans         the three plans only (quicker)
    python3 tourney.py --games 50      on 50 lands (the default is 100)
    python3 tourney.py --levels        easy, normal and hard against each other
    python3 tourney.py --stubborn      players that never answer what is opposite them
    python3 tourney.py --set cool=5    change a rule for this run
    python3 tourney.py --set price.works=12
"""

import argparse
from multiprocessing import Pool

from game import EAST, HALL, HOUSE, NOBODY, RULES, SHOP, WEST, WORKS, play
from rivals import ALL, LEVELS, PLANS, make

KINDS = {"house": HOUSE, "shop": SHOP, "works": WORKS, "hall": HALL}


def one(job):
    """One game. Returns what happened, from a's side and from b's."""
    a, b, land, a_side, rules = job
    b_side = EAST if a_side == WEST else WEST
    pa, pb = make(a[1], land, *a[2:]), make(b[1], land + 5000, *b[2:])
    west, east = (pa, pb) if a_side == WEST else (pb, pa)
    g = play(land, west, east, rules)
    both = dict(drawn=g.winner == NOBODY, halls=g.how == "hall",
                months=g.month, flips=g.flips, late=g.late_flips,
                leads=g.lead_changes,
                # A drawn game counts half to each town, so 50 is a fair land.
                west=(g.winner == WEST) + 0.5 * (g.winner == NOBODY))
    return [dict(both, won=g.winner == s, money=g.money[s], lots=g.count(s), people=g.people(s),
                 unpaid=g.unpaid[s], cut=g.cut_months[s],
                 founded=g.halls_founded[s], lost=g.halls_lost[s],
                 held=g.held[s] / max(1, g.month), full=100 * g.full[s] / max(1, g.month),
                 spent=g.spent[s], improved=g.improved[s]) for s in (a_side, b_side)]


def league(players, games, rules):
    """players is a list of (label, plan, level, stubborn); the last may be
    left off. Every pair plays on every
    land, each side once. Returns {(label_a, label_b): averages}."""
    jobs = [(a, b, land, side, rules)
            for i, a in enumerate(players) for b in players[i + 1:]
            for land in range(1, games + 1) for side in (WEST, EAST)]
    with Pool() as pool:
        results = pool.map(one, jobs, chunksize=8)
    total = {}
    for (a, b, *_), (for_a, for_b) in zip(jobs, results):
        for key, got in (((a[0], b[0]), for_a), ((b[0], a[0]), for_b)):
            sums = total.setdefault(key, {})
            for k, v in got.items():
                sums[k] = sums.get(k, 0) + v
    res = {}
    for key, sums in total.items():
        res[key] = {k: v / (games * 2) for k, v in sums.items()}
        res[key]["founded100"] = res[key]["founded"] * 100
        res[key]["lost100"] = res[key]["lost"] * 100
        for k in ("won", "drawn", "halls", "west"):
            res[key][k] *= 100
    return res


def read_rules(items, error):
    rules = {}
    for item in items:
        key, value = item.split("=")
        if key.startswith("price.") and key[6:] in KINDS:
            rules.setdefault("price", dict(RULES["price"]))[KINDS[key[6:]]] = int(value)
        elif key in RULES and not isinstance(RULES[key], dict):
            rules[key] = int(value)
        else:
            error("no rule called " + key)
    return rules


def table(title, names, res, key):
    print("\n" + title)
    print("%-10s" % "" + "".join("%10s" % n for n in names))
    for a in names:
        print("%-10s" % a + "".join(
            "%10s" % ("%.0f" % res[a, b][key] if (a, b) in res else "") for b in names))


def ring(res, three):
    """Which of three each one beats and loses to, by more than 55 to 45."""
    out = {}
    for a in three:
        beats = [b for b in three if b != a and res[a, b]["won"] > 55]
        loses = [b for b in three if b != a and res[a, b]["won"] < 45]
        out[a] = (beats, loses)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--games", type=int, default=100)
    ap.add_argument("--plans", action="store_true")
    ap.add_argument("--levels", action="store_true")
    ap.add_argument("--stubborn", action="store_true")
    ap.add_argument("--plan", default=None, choices=list(PLANS))
    ap.add_argument("--set", action="append", default=[], metavar="RULE=N")
    args = ap.parse_args()

    rules = read_rules(args.set, ap.error)
    if rules:
        print("Rules changed:", args.set)

    stubborn = True if args.stubborn else None
    if args.levels:
        plan = args.plan or "spread"
        players = [(level, plan, level) for level in LEVELS]
        print("Every player follows the plan '%s'." % plan)
    else:
        players = [(name, name, "hard", stubborn)
                   for name in (PLANS if args.plans else ALL)]
    names = [p[0] for p in players]
    res = league(players, args.games, rules)

    table("Games won, %: the row beat the column", names, res, "won")
    table("Games drawn, %", names, res, "drawn")
    table("Games ended by a hall taken, %", names, res, "halls")
    table("Months a game lasted (the clock is %d)" % {**RULES, **rules}["months"],
          names, res, "months")
    table("Lots that changed hands in a game", names, res, "flips")
    table("Of those, in the second half of the game", names, res, "late")
    table("Times the lead changed hands", names, res, "leads")
    table("Lot-months the row spent cut off from its hall", names, res, "cut")
    table("Second halls the row founded in a game, x100", names, res, "founded100")
    table("Halls the row lost in a game, x100", names, res, "lost100")
    table("Games won by the western town, % (50 is a fair land)", names, res, "west")
    table("Lots the row held at the end", names, res, "lots")
    table("People the row had at the end", names, res, "people")
    table("Money the row had left at the end", names, res, "money")
    table("Money the row had in hand, on average through the game", names, res, "held")
    table("Months the row sat on the most money allowed, %", names, res, "full")
    table("Money the row spent in a game", names, res, "spent")
    table("Sizes the row paid for in a game", names, res, "improved")
    table("Months the row could not pay its works", names, res, "unpaid")

    if not args.levels:
        print("\nThe ring: each should beat one and lose to one.")
        for a, (beats, loses) in ring(res, names[:3]).items():
            print("  %-7s beats %-14s loses to %s"
                  % (a, ", ".join(beats) or "nobody", ", ".join(loses) or "nobody"))


if __name__ == "__main__":
    main()
