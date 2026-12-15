"""Checks on the rules and the computer's players.

    python3 test_model.py
"""

from game import (BESIDE, CORNERS, EAST, H, HALL, HOUSE, LOTS, NOBODY, PLAIN, PRIZE,
                  RULES, SHOP, W, WATER, WEST, WOOD, WORKS, Game, at, make_world,
                  other, play, replay, turning_point, walk)
from rivals import ALL, PLANS, make


HOME = CORNERS

# The first model's strength rules: a house or shop 1, a full house 2, works
# 2 to 4, no ring, no supply. The older checks are written against these.
OLD = dict(starts=0, prizes=0, ring=0, supply=0, flat=0, works_defend=1,
           shop_flat=0, improve=0, works_upkeep=1, town_upkeep=0, rally=0, newcomers=0,
           shop_most=0, shop_houses=0, hall_guard=2)


def flat(rules=None):
    """A game on bare, flat land, halls in the corners, with money to spend."""
    g = Game(1, {**OLD, **(rules or {})})
    g.land = [PLAIN] * LOTS
    g.money = {WEST: 50, EAST: 50}
    return g


def put(g, side, x, y, kind, size=3):
    i = at(x, y)
    g.owner[i], g.kind[i], g.size[i] = side, kind, size
    return i


def mark(g, side, x, y, kind):
    g.cursor[side] = at(x, y)
    g.tool[side] = kind
    return g.act(side, "F")


def test_corner_land_is_the_same_for_both_and_joined():
    for seed in range(1, 201):
        land, home = make_world(seed, {**RULES, "starts": 0})
        assert home == {p: at(*CORNERS[p]) for p in (WEST, EAST)}
        for i in range(LOTS):
            if PRIZE not in (land[i], land[LOTS - 1 - i]):
                assert land[i] == land[LOTS - 1 - i], "land %d is not the same for both" % seed
        assert walk(land, home[WEST])[home[EAST]] is not None


def test_chance_starts_are_apart_and_the_land_is_shared_fairly():
    spots = set()
    for seed in range(1, 301):
        land, home = make_world(seed)
        far = {p: walk(land, home[p]) for p in (WEST, EAST)}
        apart = far[WEST][home[EAST]]
        assert apart is not None and apart >= RULES["min_walk"], "land %d: halls %s apart" % (seed, apart)
        nearer = {WEST: 0, EAST: 0}
        for i in range(LOTS):
            a, b = far[WEST][i], far[EAST][i]
            if land[i] != WATER and a is not None and b is not None and a != b:
                nearer[WEST if a < b else EAST] += 1
        assert abs(nearer[WEST] - nearer[EAST]) <= RULES["fair"], "land %d is lopsided" % seed
        prizes = [i for i in range(LOTS) if land[i] == PRIZE]
        assert len(prizes) == RULES["prizes"]
        for i in prizes:
            assert abs(far[WEST][i] - far[EAST][i]) <= 1, "a crossroads favours one town"
        for p in (WEST, EAST):
            assert land[home[p]] == PLAIN
        spots.add(home[WEST])
    assert len(spots) > 40, "the halls keep landing on the same few lots"


def new(rules=None):
    """Bare flat land under the rules as they now stand, without crossroads.
    A shop pays without houses here, so a check can use one shop alone;
    the check of that rule switches it back on."""
    g = Game(1, {**dict(starts=0, prizes=0, grow_chance=0, build_chance=0, shop_houses=0),
                 **(rules or {})})
    g.land = [PLAIN] * LOTS
    g.money = {WEST: 50, EAST: 50}
    return g


def test_a_lot_counts_its_size_and_works_count_more_in_attack():
    g = new()
    house = put(g, WEST, 4, 3, HOUSE, size=2)
    works = put(g, EAST, 5, 3, WORKS, size=2)
    assert g.strengths(house) == (2, (2 + 2) * 2)   # works beat houses: double
    assert g.strengths(works) == (2, 2)             # works defend as their size


def test_each_kind_counts_double_against_the_kind_it_beats():
    for attacker, beaten in ((WORKS, HOUSE), (HOUSE, SHOP), (SHOP, WORKS)):
        g = new(dict(works_bonus=0, supply=0))      # the lots stand alone
        target = put(g, EAST, 5, 3, beaten, size=3)
        put(g, WEST, 4, 3, attacker, size=2)
        assert g.strengths(target) == (3, 4), (attacker, beaten)
        g.kind[at(4, 3)] = beaten                   # the same kind: no bonus
        assert g.strengths(target) == (3, 2)
        g.kind[at(4, 3)] = attacker
        g.pass_month()
        assert g.owner[target] == WEST


def test_a_lot_cut_off_from_its_hall_is_worth_nothing():
    g = new()
    for x in (1, 2, 3):
        put(g, WEST, x, H - 1, HOUSE)
    shop = put(g, WEST, 4, H - 1, SHOP)
    g.pass_month()
    assert not any(g.cut) and g.money[WEST] == 50 + 2 + 1
    g.owner[at(2, H - 1)] = EAST                    # the chain is broken
    g.pass_month()
    assert g.cut[shop] and g.cut[at(3, H - 1)] and not g.cut[at(1, H - 1)]
    assert g.weight(shop) == 0
    assert g.money[WEST] == 53 + 2, "a cut-off shop still paid"
    g.owner[at(2, H - 1)] = WEST                    # and mended
    g.pass_month()
    assert not g.cut[shop]


def test_a_crossroads_pays_and_counts_as_people():
    g = new()
    i = put(g, WEST, 1, H - 1, SHOP, size=1)
    g.land[i] = PRIZE
    assert g.people(WEST) == 4
    g.pass_month()
    assert g.money[WEST] == 50 + 2 + 1 + 2
    g.size[i] = 0                                   # marked, nothing built
    assert g.people(WEST) == 0


def test_a_town_reaches_from_its_hall_and_its_houses_only():
    g = flat()
    assert g.price(WEST, at(1, H - 1), HOUSE) == 3      # beside the hall
    assert g.price(WEST, at(2, H - 1), HOUSE) is None   # not beside anything
    put(g, WEST, 1, H - 1, HOUSE, size=0)
    assert g.price(WEST, at(2, H - 1), HOUSE) is None   # marked, not yet built
    g.size[at(1, H - 1)] = 1
    assert g.price(WEST, at(2, H - 1), HOUSE) == 3
    for kind in (SHOP, WORKS):
        g.kind[at(1, H - 1)] = kind
        assert g.price(WEST, at(2, H - 1), HOUSE) is None


def test_marking_costs_money_and_wood_costs_more():
    g = flat()
    g.land[at(1, H - 1)] = WOOD
    g.land[at(0, H - 2)] = WATER
    assert g.price(WEST, at(1, H - 1), WORKS) == 8 + 2
    assert g.price(WEST, at(0, H - 2), HOUSE) is None
    assert mark(g, WEST, 1, H - 1, WORKS)
    assert g.money[WEST] == 40
    g.money[EAST] = 2
    assert not mark(g, EAST, W - 2, 0, HOUSE), "marked a lot it could not pay for"
    assert g.owner[at(W - 2, 0)] == NOBODY


def test_a_lot_can_be_rebuilt_as_another_kind_and_not_a_hall():
    g = flat()
    i = put(g, WEST, 1, H - 1, HOUSE)
    assert g.price(WEST, i, HOUSE) is None
    assert g.price(WEST, i, WORKS) == 8
    assert g.price(EAST, i, WORKS) is None
    assert g.price(WEST, at(*HOME[WEST]), SHOP) is None
    assert mark(g, WEST, 1, H - 1, WORKS)
    assert g.kind[i] == WORKS and g.size[i] == 0


def border(rules=None):
    """A lone eastern house at (5,3) with western works on three sides."""
    g = flat(dict(grow_chance=0, build_chance=0, **(rules or {})))
    target = put(g, EAST, 5, 3, HOUSE, size=1)
    for x, y in ((4, 2), (4, 3), (4, 4)):
        put(g, WEST, x, y, WORKS)
    return g, target


def test_the_stronger_side_takes_a_lot():
    g, target = border()
    assert g.strengths(target) == (1, 12)
    g.pass_month()
    assert g.owner[target] == WEST and g.size[target] == 0
    assert g.cool[target] == 3 and g.flips == 1


def test_an_even_border_does_not_move():
    g = flat(dict(grow_chance=0, build_chance=0))
    for y in range(H):
        put(g, WEST, 4, y, HOUSE)
        put(g, EAST, 5, y, HOUSE)
    for _ in range(10):
        g.pass_month()
    assert g.flips == 0


def test_a_taken_lot_cannot_be_taken_straight_back():
    g, target = border()
    g.pass_month()
    for x, y in ((6, 2), (6, 3), (6, 4)):       # eastern works arrive behind it
        put(g, EAST, x, y, WORKS)
    for x, y in ((4, 2), (4, 3), (4, 4)):       # and the western works are gone
        g.owner[at(x, y)] = NOBODY
    for month in range(3):
        assert g.owner[target] == WEST, "taken back in month %d" % month
        g.pass_month()
    assert g.owner[target] == WEST
    g.pass_month()                              # three months have gone by
    assert g.owner[target] == EAST


def test_a_hall_taken_ends_the_game():
    g = flat(dict(grow_chance=0, build_chance=0))
    hx, hy = HOME[EAST]
    for x, y in ((hx - 1, hy), (hx - 1, hy + 1), (hx, hy + 1)):
        put(g, WEST, x, y, WORKS)
    g.pass_month()
    assert g.winner == WEST and g.how == "hall"
    before = g.tick
    g.step("U", "U")
    assert g.tick == before, "the game went on after it ended"


def test_works_that_cannot_be_paid_shrink():
    g = flat(dict(grow_chance=0, build_chance=0))
    works = [put(g, WEST, x, 4, WORKS) for x in range(4)]
    g.money[WEST] = 0                           # the hall pays 2, four works cost 4
    g.pass_month()
    assert g.money[WEST] == 0 and g.unpaid[WEST] == 1
    assert all(g.size[i] == 2 for i in works)
    shop = put(g, WEST, 0, 3, SHOP)             # a shop of size 3 covers it
    g.pass_month()
    assert g.money[WEST] == 1 and all(g.size[i] == 2 for i in works)


def test_the_clock_ends_the_game_and_people_decide_it():
    g = flat(dict(months=2, grow_chance=0, build_chance=0))
    put(g, WEST, 1, H - 1, HOUSE, size=2)
    put(g, EAST, W - 2, 0, HOUSE, size=3)
    put(g, WEST, 2, H - 1, SHOP)                # shops and works hold nobody
    put(g, WEST, 3, H - 1, WORKS)
    assert (g.people(WEST), g.people(EAST)) == (2, 3)
    for _ in range(2 * g.rules["ticks_a_month"]):
        g.step(None, None)
    assert g.winner == EAST and g.how == "count" and g.month == 2


def test_the_same_number_gives_the_same_game():
    a = play(11, make("hold", 1), make("bank", 2))
    b = play(11, make("hold", 1), make("bank", 2))
    assert a.text() == b.text() and a.flips == b.flips


def test_a_lot_fits_in_a_byte_and_money_stays_in_bounds():
    for seed, (a, b) in enumerate([("spread", "hold"), ("bank", "careless"), ("hold", "bank")], 1):
        g = Game(seed)
        west, east = make(a, seed), make(b, seed + 1)
        while g.winner is None:
            g.step(west.choose(g, WEST), east.choose(g, EAST))
            if g.tick % 40 == 0:
                for i in range(LOTS):
                    assert g.owner[i] < 4 and g.kind[i] < 4 and g.size[i] < 4 and g.cool[i] < 4
                    assert g.land[i] != WATER or g.owner[i] == NOBODY
                for p in (WEST, EAST):
                    assert 0 <= g.money[p] <= 99


def test_the_plans_beat_the_test_players():
    for name in PLANS:
        for seed in (1, 2, 3):
            g = play(seed, make(name, seed), make("careless", seed))
            assert g.winner == WEST, "%s lost to careless on land %d" % (name, seed)
            g = play(seed, make("idle"), make(name, seed))
            assert g.winner == EAST, "%s did not beat idle on land %d" % (name, seed)


def test_hard_beats_easy():
    won = 0
    for seed in range(1, 21):
        won += play(seed, make("spread", seed, "hard"), make("spread", seed + 99, "easy")).winner == WEST
        won += play(seed, make("spread", seed + 99, "easy"), make("spread", seed, "hard")).winner == EAST
    # On 60 lands hard wins 92 in 100 on the spread plan.
    assert won >= 30, "hard won only %d of 40 against easy" % won


def test_a_shop_pays_a_dollar_whatever_its_size():
    g = new()
    put(g, WEST, 1, H - 1, SHOP, size=1)
    put(g, WEST, 0, H - 2, SHOP, size=3)
    g.pass_month()
    assert g.money[WEST] == 50 + 2 + 1 + 1


def test_money_buys_a_lot_a_size_when_that_rule_is_on():
    g = new(dict(improve=1))
    house = put(g, WEST, 1, H - 1, HOUSE, size=1)
    assert g.price(WEST, house, HOUSE) == 3
    assert mark(g, WEST, 1, H - 1, HOUSE)
    assert g.size[house] == 2 and g.money[WEST] == 47 and g.kind[house] == HOUSE
    assert mark(g, WEST, 1, H - 1, HOUSE)
    assert g.size[house] == 3
    assert not mark(g, WEST, 1, H - 1, HOUSE), "grew past full size"
    assert g.price(EAST, house, HOUSE) is None
    assert g.price(WEST, at(*CORNERS[WEST]), HALL) is None, "a hall cannot be paid to grow"


def test_a_town_pays_for_its_size_when_that_rule_is_on():
    g = new(dict(town_upkeep=1, works_upkeep=0))
    assert g.town_upkeep(WEST) == 0                 # the hall alone
    spots = [(x, y) for y in range(H - 1, 2, -1) for x in range(W) if (x, y) != CORNERS[WEST]]
    for x, y in spots[:11]:
        put(g, WEST, x, y, HOUSE)
    assert g.count(WEST) == 12 and g.town_upkeep(WEST) == 0
    for x, y in spots[11:19]:
        put(g, WEST, x, y, HOUSE)
    assert g.count(WEST) == 20 and g.town_upkeep(WEST) == 2
    g.pass_month()
    assert g.money[WEST] == 50 + 2 - 2
    g.money[WEST] = 0
    for x, y in spots[19:31]:
        put(g, WEST, x, y, HOUSE, size=1)
    g.rules["grow_chance"] = 256
    g.pass_month()                                  # hall 2, size costs 5: cannot pay
    assert g.money[WEST] == 0 and g.unpaid[WEST] == 1
    assert g.size[at(*spots[19])] == 1, "a town that could not pay still grew"


def test_with_convert_keep_a_rebuilt_lot_keeps_its_size_at_double_the_price():
    g = new(dict(convert_keep=1))
    house = put(g, WEST, 1, H - 1, HOUSE, size=3)
    assert g.price(WEST, house, SHOP) == 10
    assert mark(g, WEST, 1, H - 1, SHOP)
    assert g.kind[house] == SHOP and g.size[house] == 3 and g.money[WEST] == 40
    g = new()
    house = put(g, WEST, 1, H - 1, HOUSE, size=3)
    assert g.price(WEST, house, SHOP) == 5
    mark(g, WEST, 1, H - 1, SHOP)
    assert g.size[house] == 0


def test_a_rally_is_strength_that_fades():
    g = new(dict(rally=2, supply=0))
    house = put(g, WEST, 5, 4, HOUSE, size=2)
    bare = put(g, WEST, 6, 4, HOUSE, size=0)
    assert g.price(WEST, bare, HOUSE) is None, "a rally on a lot with nothing built"
    assert g.price(WEST, house, HOUSE) == 3 and g.weight(house) == 2
    assert mark(g, WEST, 5, 4, HOUSE)
    assert g.weight(house) == 4 and g.size[house] == 2 and g.money[WEST] == 47
    assert g.price(WEST, house, HOUSE) is None, "a rally on top of a rally"
    for _ in range(3):
        assert g.weight(house) == 4
        g.pass_month()
    assert g.weight(house) == 2 and g.price(WEST, house, HOUSE) == 3
    off = new(dict(rally=0))
    assert off.price(WEST, put(off, WEST, 5, 4, HOUSE, size=2), HOUSE) is None


def test_the_town_with_fewer_people_grows_faster():
    def grown(rules):
        total = 0
        for seed in range(1, 41):
            g = Game(seed, {**OLD, "supply": 0, **rules})
            small = [put(g, WEST, x, H - 2, HOUSE, size=1) for x in range(2, 6)]
            for x in range(2, 10):
                put(g, EAST, x, 1, HOUSE, size=3)
            g.pass_month()
            total += sum(g.size[i] - 1 for i in small)
        return total
    slow, fast = grown(dict(newcomers=0)), grown(dict(newcomers=1))
    assert fast > slow * 1.5, "%d against %d" % (fast, slow)


def test_foresight_sees_a_lot_that_one_more_house_would_take():
    from rivals import Spread
    g = new()
    shop = put(g, EAST, 5, 3, SHOP, size=3)
    put(g, EAST, 6, 3, HOUSE, size=2)               # defence 3 + 2 = 5
    put(g, WEST, 4, 2, HOUSE, size=2)               # attack 2, doubled: 4. It holds
    assert g.strengths(shop) == (5, 4)
    bot = Spread(1)
    bot.look(g, WEST)
    spot = at(4, 3)
    assert bot.foresee(g, WEST, spot, HOUSE) >= 3   # one more house: 6 beats 5
    # Works there take the shop too, but fall to it themselves: worth less.
    assert bot.foresee(g, WEST, spot, WORKS) < bot.foresee(g, WEST, spot, HOUSE)
    assert bot.foresee(g, WEST, at(1, 1), HOUSE) == 0
    assert g.owner[spot] == NOBODY and g.owner[shop] == EAST, "foresee changed the land"


def test_four_shops_pay_at_most_and_each_needs_three_houses():
    g = new(dict(supply=0, shop_houses=3))
    for x in range(1, 7):
        put(g, WEST, x, H - 1, SHOP, size=2)
    assert g.shop_pay(WEST) == 0, "shops paid with no houses in the town"
    for x in range(0, 7):
        put(g, WEST, x, H - 3, HOUSE, size=1)
    assert g.shop_pay(WEST) == 2                    # seven houses: two shops
    for x in range(7, 12):
        put(g, WEST, x, H - 3, HOUSE, size=1)
    assert g.shop_pay(WEST) == 4                    # twelve houses, six shops: four pay
    for x in range(0, 12):
        put(g, WEST, x, H - 4, HOUSE, size=1)
    assert g.shop_pay(WEST) == 4
    put(g, WEST, 0, H - 5, HOUSE, size=0)           # a marked lot is not a house yet
    free = new(dict(supply=0, shop_most=0, shop_houses=0))
    for x in range(1, 7):
        put(free, WEST, x, H - 1, SHOP, size=2)
    assert free.shop_pay(WEST) == 6


def test_a_second_hall_goes_on_a_full_house_and_starts_weak():
    g = new()
    small = put(g, WEST, 1, H - 1, HOUSE, size=2)
    full = put(g, WEST, 2, H - 1, HOUSE, size=3)
    shop = put(g, WEST, 3, H - 1, SHOP, size=3)
    for lot in (small, shop, at(4, H - 1)):
        assert g.price(WEST, lot, HALL) is None
    assert g.price(WEST, full, HALL) == 30
    g.money[WEST] = 29
    assert not mark(g, WEST, 2, H - 1, HALL)
    g.money[WEST] = 30
    assert mark(g, WEST, 2, H - 1, HALL)
    assert g.size[full] == 0 and g.weight(full) == 0     # marked: no strength yet
    g.size[full] = 1
    assert g.weight(full) == 2 and g.strengths(full)[0] == 2 + 2 + 2 + 3 + (g.rules["hall_guard"] - 2)
    first = at(*CORNERS[WEST])
    assert g.weight(first) == 4
    other_house = put(g, WEST, 0, H - 2, HOUSE, size=3)
    assert g.price(WEST, other_house, HALL) is None, "a third hall"


def test_a_town_must_lose_both_halls_to_lose():
    g = new()
    second = put(g, WEST, 5, 4, HALL, size=1)
    for x, y in ((4, 3), (5, 3), (6, 3), (4, 5), (5, 5), (6, 5)):
        put(g, EAST, x, y, HOUSE)
    g.supply_off = True
    g.rules["supply"] = 0
    g.pass_month()
    assert g.owner[second] == EAST and g.kind[second] == HOUSE and g.size[second] == 0
    assert g.winner is None and g.halls_lost[WEST] == 1
    assert g.price(WEST, put(g, WEST, 1, H - 1, HOUSE), HALL) == 30, "it may found another"
    hx, hy = CORNERS[WEST]
    for x, y in ((hx + 1, hy), (hx + 1, hy - 1), (hx, hy - 1)):
        put(g, EAST, x, y, WORKS)
    g.pass_month()
    assert g.winner == EAST and g.how == "hall"


def test_a_second_hall_keeps_a_cut_off_arm_in_supply():
    g = new()
    for x in (1, 2, 3, 4):
        put(g, WEST, x, H - 1, HOUSE)
    g.owner[at(2, H - 1)] = EAST
    g.pass_month()
    assert g.cut[at(4, H - 1)]
    g.kind[at(3, H - 1)] = HALL
    g.pass_month()
    assert not g.cut[at(4, H - 1)]


def test_a_game_can_be_played_again_from_its_marks():
    g = play(6, make("spread", 1), make("hold", 2))
    again = replay(g)
    assert again.text() == g.text() and again.flips == g.flips and again.winner == g.winner
    assert len(g.log) < 800, "%d marks: too many to keep on a cartridge" % len(g.log)
    part = replay(g, upto=40)
    assert part.month == 40 and part.winner is None
    assert 1 <= turning_point(g) <= g.month


def test_no_seat_is_the_better_one():
    """Each plan against itself on 30 lands: the west should win about half."""
    west = 0
    for seed in range(1, 31):
        west += play(seed, make("hold", seed), make("hold", seed + 99)).winner == WEST
    assert 8 <= west <= 22, "the western town won %d of 30" % west


def test_the_picture_is_eight_rows_and_a_line():
    g = play(4, make("spread", 1), make("hold", 2))
    rows = g.text().split("\n")
    assert len(rows) == H + 1 and all(len(r) == W * 4 for r in rows[:H])


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for name, test in tests:
        test()
        print("ok  ", name[5:].replace("_", " "))
    print("%d checks passed" % len(tests))
