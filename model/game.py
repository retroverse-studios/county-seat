"""County Seat: the rules, in Python.

Two towns on one land of 12 lots by 8. Time passes in ticks; a tick is the
time a stick takes to move a cursor one lot. Every TICKS_A_MONTH ticks a
month passes: supply is traced, money comes in, lots grow, and the border
is worked out.

Everything is small whole numbers, and a lot fits in a byte with two spare
bits kept apart, so the same rules can be written for the 6507 and held to
this file month by month.
"""

import os

# The land is 10 lots wide, which is what fills the screen (colour-test/).
# It was 12 until 2026-12-15. COUNTY_SEAT_W tries another width.
W, H = int(os.environ.get("COUNTY_SEAT_W", 10)), 8
LOTS = W * H

# Game variations: sets of rules a player may choose between. Standard is
# the tuned game: it usually runs to the clock. In boom, a town pays for its
# size from 16 lots, not 12, so there is more money about and a hall falls
# in about one game in six, not one in 25. Both were bred for on the land
# 10 lots wide; in both, a comeback goes mostly to the better player.
VARIATIONS = {"standard": {}, "boom": {"town_free": 16}}

NOBODY, WEST, EAST = 0, 1, 2
HOUSE, SHOP, WORKS, HALL = 0, 1, 2, 3
PLAIN, WOOD, WATER, PRIZE = 0, 1, 2, 3     # a prize lot is a crossroads

KIND_NAMES = ["HOUSE", "SHOP", "WORKS", "HALL"]
TOOLS = [HOUSE, SHOP, WORKS, HALL]

# The ring: each kind counts double when it attacks the kind it beats.
BEATS = {WORKS: HOUSE, HOUSE: SHOP, SHOP: WORKS}
BEATS_OTHER_WAY = {HOUSE: WORKS, WORKS: SHOP, SHOP: HOUSE}


def beats(rules):
    return BEATS_OTHER_WAY if rules["ring_way"] else BEATS

CORNERS = {WEST: (0, H - 1), EAST: (W - 1, 0)}

# Every number here is a guess, there to be changed by the tournament.
RULES = {
    "ticks_a_month": 8,      # a month is about two seconds, a tick a quarter
    "months": 150,           # five minutes
    "start_money": 12,
    "max_money": 99,
    "hall_income": 2,
    "price": {HOUSE: 3, SHOP: 5, WORKS: 8, HALL: 30},
    "wood_extra": 2,         # clearing wood
    "build_chance": 128,     # out of 256, each month: a marked lot is built on
    "grow_chance": 40,       # out of 256, each month: a building grows a size
    "hall_guard": 3,         # added to a hall's defence, for each size it has.
                             #    It was 2 on the land 12 lots wide
    "shop_flat": 1,          # 1: a shop pays $1 a month whatever its size
    "town_upkeep": 1,        # 1: a town pays for its size each month: a quarter
                             #    of its built lots over town_free, rounded down
    "town_free": 12,         # lots a town may have before it pays for its size
    "town_shift": 2,         # 2: $1 for every four lots over that. 1: every two
    # Rules that favour the smaller town, to be tried one at a time.
    "underdog": 0,           # the town with fewer built lots has this much more
                             #    defence on every lot
    "newcomers": 1,          # 1: buildings in the town with fewer people grow
                             #    twice as fast (people move where there is room)
    "convert_keep": 0,       # 1: rebuilding a lot of yours as another kind costs
                             #    double and keeps its size (0: it starts again)
    "improve": 0,            # 1: marking a lot of yours for the kind it already is
                             #    buys it a size, at the price of the kind. Off:
                             #    it fed the town that was already ahead
    "rally": 2,              # with improve off: marking a built lot of yours for
                             #    the kind it is gives it this much more strength
    "rally_price": 1,        #    times this
    # Rules to keep shops from being the answer to everything.
    "shop_customers": 0,     # 1: a shop pays only with a built house of its
                             #    town on one of the eight lots round it
    "shop_most": 4,          # at most this many shops pay (0: no limit)
    "shop_houses": 3,        # a town needs this many built houses for each
                             #    shop that pays (0: none needed)
    "rally_months": 3,       #    for this many months, at the price of the kind
    "halls": 2,              # the most halls a town may have. 1: no second hall
    "margin": 0,             # attack must beat defence by more than this
    "cool": 3,               # months a taken lot cannot change hands again
    "works_upkeep": 0,       # what each built works costs its town a month.
                             #    0 since the town pays for its size instead
    "taken_size": 0,         # the size of a lot just taken: 0 is bare again
    "big_house": 1,          # 1: a full-size house counts double in strength
    "shop_weight": 1,        # what a shop adds to strength (a house adds 1)
    "works_bonus": 2,        # with flat=1, what works count over their size
    "works_defend": 0,       # 0: works have their extra strength only in attack
    # Added 2026-12-14, from Michael's questions after watching the first model.
    "ring": 1,               # 1: a kind counts double attacking the kind it beats
                             #    (2: three times). 0: kinds do not matter
    "ring_way": 0,           # 0: works beat houses beat shops beat works.
                             # 1: houses beat works beat shops beat houses
    "flat": 1,               # 1: a house, shop or works counts its size, 1 to 3,
                             #    so no kind is the strong one
    "supply": 1,             # 1: a lot cut off from its hall has no strength,
                             #    pays nothing and does not grow
    "prizes": 3,             # crossroads lots on the land
    "prize_money": 2,        # what a crossroads pays its owner a month
    "prize_people": 4,       # what it counts for at the end
    "starts": 1,             # 1: halls placed by chance, apart. 0: in the corners
    "min_walk": 8,           # lots between the halls at least, walking round water
    "fair": 4,               # the towns' shares of the land may differ by this
}


def other(p):
    return EAST if p == WEST else WEST


def at(x, y):
    return y * W + x


def xy(i):
    return i % W, i // W


def _ring(i, diagonal):
    x, y = xy(i)
    out = []
    for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)) + (
        ((1, -1), (1, 1), (-1, 1), (-1, -1)) if diagonal else ()
    ):
        nx, ny = x + dx, y + dy
        if 0 <= nx < W and 0 <= ny < H:
            out.append(at(nx, ny))
    return out


BESIDE = [_ring(i, False) for i in range(LOTS)]   # the four lots that touch
AROUND = [_ring(i, True) for i in range(LOTS)]    # those and the corners


class Dice:
    """A 16-bit shift register, the kind a 2600 game uses for chance."""

    def __init__(self, seed):
        self.state = (seed * 2 + 1) & 0xFFFF or 0xACE1

    def byte(self):
        for _ in range(8):
            low = self.state & 1
            self.state >>= 1
            if low:
                self.state ^= 0xB400
        return self.state & 0xFF


def walk(land, start):
    """How many lots from start to every lot, walking round water.
    None where there is no way."""
    far = [None] * LOTS
    far[start] = 0
    todo = [start]
    while todo:
        nxt = []
        for i in todo:
            for n in BESIDE[i]:
                if far[n] is None and land[n] != WATER:
                    far[n] = far[i] + 1
                    nxt.append(n)
        todo = nxt
    return far


def _clumps(land, dice, kind, clumps, rows):
    for _ in range(clumps):
        x, y = dice.byte() % W, dice.byte() % rows
        for _ in range(2 + dice.byte() % 4):
            land[at(x, y)] = kind
            step = dice.byte() % 4
            x = min(W - 1, max(0, x + (1, -1, 0, 0)[step]))
            y = min(rows - 1, max(0, y + (0, 0, 1, -1)[step]))


def make_world(seed, rules=RULES):
    """The land and the two halls, drawn from a number. Returns
    (land, {WEST: lot, EAST: lot}).

    With starts=1 the land is any shape and the halls are put down by chance,
    at least min_walk lots apart on foot, so a river between them is enough.
    A world is thrown away and drawn again unless each town is nearer to
    about the same amount of land. With starts=0 the halls are in opposite
    corners and the top of the land is the bottom turned round."""
    while True:
        dice = Dice(seed)
        land = [PLAIN] * LOTS
        if rules["starts"]:
            _clumps(land, dice, WOOD, 6, H)
            _clumps(land, dice, WATER, 4, H)
            homes = {WEST: dice.byte() % LOTS, EAST: dice.byte() % LOTS}
        else:
            _clumps(land, dice, WOOD, 3, H // 2)
            _clumps(land, dice, WATER, 2, H // 2)
            for i in range(LOTS // 2):
                land[LOTS - 1 - i] = land[i]
            homes = {p: at(*CORNERS[p]) for p in (WEST, EAST)}
        for home in homes.values():         # clear ground at each hall
            for i in [home] + BESIDE[home]:
                land[i] = PLAIN
        far = {p: walk(land, homes[p]) for p in (WEST, EAST)}
        apart = far[WEST][homes[EAST]]
        seed += 1000                        # the number to try if this fails
        if apart is None or apart < (rules["min_walk"] if rules["starts"] else 1):
            continue
        share = {WEST: 0, EAST: 0}
        even = []                           # lots as far from one hall as the other
        for i in range(LOTS):
            a, b = far[WEST][i], far[EAST][i]
            if a is None or b is None or land[i] == WATER:
                continue
            if a < b:
                share[WEST] += 1
            elif b < a:
                share[EAST] += 1
            if abs(a - b) <= 1 and min(a, b) >= 3:
                even.append(i)
        if abs(share[WEST] - share[EAST]) > rules["fair"]:
            continue
        # Crossroads go on ground neither town is nearer to, apart from each other.
        prizes = []
        for _ in range(40):
            if len(prizes) == rules["prizes"] or not even:
                break
            i = even[dice.byte() % len(even)]
            fx, fy = xy(i)
            if all(max(abs(fx - xy(j)[0]), abs(fy - xy(j)[1])) >= 3 for j in prizes):
                prizes.append(i)
        if len(prizes) < rules["prizes"]:
            continue
        for i in prizes:
            land[i] = PRIZE
        return land, homes


class Game:
    def __init__(self, seed=1, rules=None):
        self.rules = dict(RULES)
        if rules:
            self.rules.update(rules)
        self.seed = seed
        self.dice = Dice(seed + 77)
        self.land, self.home = make_world(seed, self.rules)
        self.owner = [NOBODY] * LOTS
        self.kind = [HOUSE] * LOTS
        self.size = [0] * LOTS          # 0 is marked and not yet built on
        self.cool = [0] * LOTS
        self.cut = [False] * LOTS       # cut off from its hall
        self.rallied = [0] * LOTS       # months of extra strength left
        self.smaller = NOBODY           # the town with fewer built lots this month
        self.fewer = NOBODY             # the town with fewer people this month
        self.money = {WEST: self.rules["start_money"], EAST: self.rules["start_money"]}
        self.cursor = {}
        self.tool = {WEST: HOUSE, EAST: HOUSE}
        for p in (WEST, EAST):
            i = self.home[p]
            self.owner[i], self.kind[i], self.size[i] = p, HALL, 3
            self.cursor[p] = i
        self.tick = 0
        self.month = 0
        self.winner = None              # WEST, EAST, or NOBODY for a draw
        self.how = None                 # "hall", "count" or "conceded"
        self.gave = None                # the side that has conceded
        self.flips = 0                  # lots that have changed hands
        self.late_flips = 0             # of those, in the second half of the game
        self.lead_changes = 0           # times the town with more people changed
        self.leader = NOBODY
        self.marks = {WEST: 0, EAST: 0}
        self.spent = {WEST: 0, EAST: 0}
        self.unpaid = {WEST: 0, EAST: 0}   # months a town could not pay its works
        self.cut_months = {WEST: 0, EAST: 0}  # lot-months spent cut off
        self.halls_founded = {WEST: 0, EAST: 0}
        self.improved = {WEST: 0, EAST: 0}
        self.short = {WEST: False, EAST: False}   # could not pay this month
        self.held = {WEST: 0, EAST: 0}       # money in hand, summed month by month
        self.full = {WEST: 0, EAST: 0}       # months spent with the most money allowed
        self.halls_lost = {WEST: 0, EAST: 0}
        self.log = []                   # every lot marked: (tick, side, lot, kind)
        self.history = [(0, 0)]         # people, west and east, month by month

    # ---- what a player may do ----

    def reaches(self, p, i):
        """A town can mark a lot beside its hall or beside a built house."""
        for n in BESIDE[i]:
            if self.owner[n] == p and self.size[n] and self.kind[n] in (HOUSE, HALL):
                return True
        return False

    def price(self, p, i, kind):
        """What marking lot i for this kind costs player p, or None if it
        cannot be done. Whether p has the money is not looked at."""
        if self.winner is not None or self.land[i] == WATER:
            return None
        cost = self.rules["price"][kind]
        if kind == HALL:
            # A second hall goes where the town has earned it: on a house of
            # yours that has grown to full size.
            if self.owner[i] == p and self.kind[i] == HOUSE and self.size[i] == 3 \
                    and not self.cut[i] and len(self.halls(p)) < self.rules["halls"]:
                return cost
            return None
        if self.owner[i] == NOBODY:
            if not self.reaches(p, i):
                return None
            if self.land[i] == WOOD:
                cost += self.rules["wood_extra"]
            return cost
        if self.owner[i] == p and self.kind[i] != HALL:
            if self.kind[i] != kind:
                # Pull down and build another kind. With convert_keep, money
                # buys speed: double the price, and the lot keeps its size.
                return cost * 2 if self.rules["convert_keep"] else cost
            if self.rules["improve"] and self.size[i] < 3 and not self.cut[i]:
                return cost             # pay the builders: one size bigger now
            if self.rules["rally"] and not self.rules["improve"] and self.size[i] \
                    and not self.cut[i] and not self.rallied[i]:
                return cost * self.rules["rally_price"]   # rally: stronger for a while
        return None

    def act(self, p, action):
        """One tick's worth of stick. U D L R move, T is the next tool,
        F is fire. Returns True if a lot was marked."""
        if action is None or self.winner is not None:
            return False
        x, y = xy(self.cursor[p])
        if action == "U":
            y = max(0, y - 1)
        elif action == "D":
            y = min(H - 1, y + 1)
        elif action == "L":
            x = max(0, x - 1)
        elif action == "R":
            x = min(W - 1, x + 1)
        elif action == "T":
            self.tool[p] = TOOLS[(TOOLS.index(self.tool[p]) + 1) % len(TOOLS)]
        elif action == "F":
            return self.mark(p, self.cursor[p], self.tool[p])
        self.cursor[p] = at(x, y)
        return False

    def mark(self, p, i, kind):
        """Mark lot i for this kind, if it can be done and paid for."""
        cost = self.price(p, i, kind)
        if cost is None or cost > self.money[p]:
            return False
        self.money[p] -= cost
        self.spent[p] += cost
        self.marks[p] += 1
        if kind == HALL:
            self.halls_founded[p] += 1
        if self.owner[i] == p and self.kind[i] == kind:
            if self.rules["improve"]:
                self.size[i] += 1       # improved
            else:
                self.rallied[i] = self.rules["rally_months"]
            self.improved[p] += 1
        elif self.owner[i] == p and self.rules["convert_keep"] and kind != HALL:
            self.kind[i] = kind         # converted at once
        else:
            self.owner[i], self.kind[i], self.size[i] = p, kind, 0
        self.log.append((self.tick, p, i, kind))
        return True

    def concede(self, p):
        """This side gives the game up. The month under way is the last."""
        self.gave = p

    def shop_pay(self, p):
        """What a town's shops pay in a month."""
        r, total, paying = self.rules, 0, 0
        for i in range(LOTS):
            if self.owner[i] != p or self.kind[i] != SHOP or not self.size[i] or self.cut[i]:
                continue
            if r["shop_customers"] and not any(
                    self.owner[n] == p and self.kind[n] == HOUSE and self.size[n]
                    for n in AROUND[i]):
                continue
            paying += 1
            total += 1 if r["shop_flat"] else self.size[i]
        if r["shop_most"] and r["shop_flat"]:
            total = min(total, r["shop_most"])
        if r["shop_houses"] and r["shop_flat"]:
            houses = sum(1 for i in range(LOTS) if self.owner[i] == p
                         and self.kind[i] == HOUSE and self.size[i] and not self.cut[i])
            total = min(total, houses // r["shop_houses"])
        return total

    def town_upkeep(self, p):
        """What a town pays for its size: nothing up to town_free built lots,
        then $1 for every four more. A subtraction and two shifts on a 6507."""
        return max(0, self.count(p) - self.rules["town_free"]) >> self.rules["town_shift"]

    def halls(self, p):
        """The lots a town has a hall on, built or not."""
        return [i for i in range(LOTS) if self.owner[i] == p and self.kind[i] == HALL]

    def step(self, west_action, east_action):
        """One tick. The side that goes first swaps every tick, so neither
        always wins a race for the same lot."""
        if self.winner is not None:
            return
        order = (WEST, EAST) if self.tick % 2 == 0 else (EAST, WEST)
        actions = {WEST: west_action, EAST: east_action}
        for p in order:
            self.act(p, actions[p])
        self.tick += 1
        if self.tick % self.rules["ticks_a_month"] == 0:
            self.pass_month()

    # ---- the month ----

    def joined_to_a_hall(self, p, joined=None):
        """The lots of town p with a chain of its lots back to a built hall."""
        joined = joined if joined is not None else [False] * LOTS
        todo = [i for i in self.halls(p) if self.size[i]]
        for i in todo:
            joined[i] = True
        while todo:
            for n in BESIDE[todo.pop()]:
                if not joined[n] and self.owner[n] == p:
                    joined[n] = True
                    todo.append(n)
        return joined

    def trace_supply(self):
        """Mark every lot that has no chain of its own town's lots, touching
        side to side, back to its hall."""
        joined = [False] * LOTS
        for p in (WEST, EAST):
            self.joined_to_a_hall(p, joined)
        for i in range(LOTS):
            self.cut[i] = self.owner[i] != NOBODY and not joined[i]
            if self.cut[i]:
                self.cut_months[self.owner[i]] += 1

    def weight(self, i, defending=False):
        """What a lot adds to its town's strength round about it."""
        if not self.size[i] or self.cut[i]:
            return 0
        k = self.kind[i]
        if k != HALL and self.rules["flat"]:
            w = self.size[i]
            if self.rallied[i]:
                w += self.rules["rally"]
            if k == WORKS and not (defending and not self.rules["works_defend"]):
                w += self.rules["works_bonus"]
            return w
        if k == WORKS:
            if defending and not self.rules["works_defend"]:
                return 1
            return 1 + self.size[i]
        if k == HALL:
            return 1 + self.size[i]         # a new hall is weak: 2, then 3, then 4
        if k == SHOP:
            return self.rules["shop_weight"]
        if self.size[i] == 3 and self.rules["big_house"]:
            return 2
        return 1

    def strengths(self, i):
        """(defence, attack) for lot i, which has an owner."""
        p = self.owner[i]
        mine = self.kind[i]
        ring = self.rules["ring"] and self.size[i]
        table = beats(self.rules)
        defence = self.weight(i, True)
        attack = 0
        for n in AROUND[i]:
            if self.owner[n] == p:
                defence += self.weight(n, True)
            elif self.owner[n] != NOBODY:
                w = self.weight(n)
                if ring and table.get(self.kind[n]) == mine:
                    w *= 1 + self.rules["ring"]
                attack += w
        if mine == HALL:
            defence += self.rules["hall_guard"] * self.size[i]
        if p == self.smaller:
            defence += self.rules["underdog"]
        return defence, attack

    def pass_month(self):
        r = self.rules
        self.month += 1

        # Which town is the smaller, for the rules that favour it.
        if r["underdog"] or r["newcomers"]:
            a, b = self.count(WEST), self.count(EAST)
            self.smaller = WEST if a < b else EAST if b < a else NOBODY
            a, b = self.people(WEST), self.people(EAST)
            self.fewer = WEST if a < b else EAST if b < a else NOBODY

        # 0. Supply: which lots still join to their hall.
        if r["supply"]:
            self.trace_supply()

        # 1. Money: the hall, each shop (by its size) and each crossroads pay
        #    in, and each built works costs its upkeep. A town that cannot
        #    pay is left with nothing, and every one of its works drops a size.
        for p in (WEST, EAST):
            money = self.money[p]
            for i in range(LOTS):
                if self.owner[i] == p and self.size[i] and not self.cut[i]:
                    if self.kind[i] == HALL:
                        money += r["hall_income"]
                    elif self.kind[i] == WORKS:
                        money -= r["works_upkeep"]
                    if self.land[i] == PRIZE:
                        money += r["prize_money"]
            money += self.shop_pay(p)
            if r["town_upkeep"]:
                money -= self.town_upkeep(p)
            self.short[p] = money < 0
            if money < 0:
                money = 0
                self.unpaid[p] += 1
                for i in range(LOTS):
                    if self.owner[i] == p and self.kind[i] == WORKS and self.size[i]:
                        self.size[i] -= 1
            self.money[p] = min(r["max_money"], money)
            self.held[p] += self.money[p]
            self.full[p] += self.money[p] == r["max_money"]

        # 2. Lots are built on and grow, by chance, in order.
        for i in range(LOTS):
            if self.owner[i] != NOBODY and self.size[i] < 3 and not self.cut[i] \
                    and not self.short[self.owner[i]]:  # a town that cannot pay stops growing
                chance = r["grow_chance"] if self.size[i] else r["build_chance"]
                if r["newcomers"] and self.owner[i] == self.fewer:
                    chance *= 2
                if self.dice.byte() < chance:
                    self.size[i] += 1

        # 3. The border. Every lot is judged on the land as it stood at the
        #    start of the step, then all the changes are made together.
        taken = []
        for i in range(LOTS):
            if self.owner[i] != NOBODY and not self.cool[i]:
                defence, attack = self.strengths(i)
                if attack > defence + r["margin"]:
                    taken.append(i)
        for i in range(LOTS):
            if self.cool[i]:
                self.cool[i] -= 1
            if self.rallied[i]:
                self.rallied[i] -= 1
        for i in taken:
            self.rallied[i] = 0
            self.owner[i] = other(self.owner[i])
            self.cool[i] = r["cool"]
            self.flips += 1
            if self.month * 2 > r["months"]:
                self.late_flips += 1
            if self.kind[i] == HALL:
                # A taken hall is pulled down: the lot is the taker's, bare.
                self.halls_lost[other(self.owner[i])] += 1
                self.kind[i], self.size[i] = HOUSE, 0
            else:
                self.size[i] = min(self.size[i], r["taken_size"])

        west, east = self.people(WEST), self.people(EAST)
        self.history.append((west, east))
        if self.gave is not None:
            self.winner, self.how = other(self.gave), "conceded"
            return
        # A town with no hall left has lost. (Both at once: the people decide.)
        gone = [p for p in (WEST, EAST) if not self.halls(p)]
        if gone:
            if len(gone) == 1:
                self.winner = other(gone[0])
            else:
                self.winner = WEST if west > east else EAST if east > west else NOBODY
            self.how = "hall"
            return

        ahead = WEST if west > east else EAST if east > west else self.leader
        if ahead != self.leader:
            if self.leader != NOBODY:
                self.lead_changes += 1
            self.leader = ahead

        # 4. The clock.
        if self.month >= r["months"]:
            self.winner = WEST if west > east else EAST if east > west else NOBODY
            self.how = "count"

    # ---- looking at it ----

    def count(self, p):
        """Lots owned and built on."""
        return sum(1 for i in range(LOTS) if self.owner[i] == p and self.size[i])

    def people(self, p):
        """What counts at the end. People live in houses: a house holds as
        many as its size. A crossroads with anything built on it counts too."""
        total = 0
        for i in range(LOTS):
            if self.owner[i] == p and self.size[i]:
                if self.kind[i] == HOUSE:
                    total += self.size[i]
                if self.land[i] == PRIZE:
                    total += self.rules["prize_people"]
        return total

    def lots(self, p):
        return [i for i in range(LOTS) if self.owner[i] == p]

    def cell(self, i, hidden=False):
        """Four characters for a lot. WEST is [ ], EAST is : :. A capital
        letter is a lot on a crossroads; x is a lot cut off from its hall."""
        if self.owner[i] == NOBODY:
            return ("  . ", " ^^ ", "~~~~", " ** ")[self.land[i]]
        if self.kind[i] == HALL:
            inside = "##" if self.size[i] == 3 else "#" + ".12"[self.size[i]]
        elif hidden:
            inside = "??"
        else:
            letter = "hsw"[self.kind[i]]
            if self.land[i] == PRIZE:
                letter = letter.upper()
            inside = letter + ("x" if self.cut[i] else ".123"[self.size[i]])
        return ("[%s]" if self.owner[i] == WEST else ":%s:") % inside

    def text(self):
        rows = ["".join(self.cell(at(x, y)) for x in range(W)) for y in range(H)]
        left = self.rules["months"] - self.month
        rows.append(
            "WEST $%-2d %3d people   month %3d, %3d left   EAST $%-2d %3d people"
            % (self.money[WEST], self.people(WEST), self.month, left,
               self.money[EAST], self.people(EAST))
        )
        return "\n".join(rows)


def play(seed, west, east, rules=None):
    """Play a whole game between two players and return it. A player is
    something with choose(game, side) that returns an action."""
    game = Game(seed, rules)
    while game.winner is None:
        game.step(west.choose(game, WEST), east.choose(game, EAST))
    return game


def replay(game, upto=None):
    """Play a finished game again from its number and its list of marked lots,
    and return it. Nothing else is needed: the land, the chance and the border
    all follow from those. upto stops it at the start of that month."""
    again = Game(game.seed, game.rules)
    marks = list(game.log)
    while again.winner is None and (upto is None or again.month < upto):
        while marks and marks[0][0] == again.tick:
            _, p, i, kind = marks.pop(0)
            again.mark(p, i, kind)
        again.step(None, None)
    again.pending = marks       # what is still to come, for a viewer to carry on
    return again


def turning_point(game):
    """The month the game turned: the last time the lead changed hands, or,
    if it never did, the month the gap between the towns moved most."""
    h = game.history
    best, swing = None, 0
    for m in range(1, len(h)):
        before, now = h[m - 1][0] - h[m - 1][1], h[m][0] - h[m][1]
        if before * now < 0:
            best = m
    if best is None:
        for m in range(5, len(h)):
            move = abs((h[m][0] - h[m][1]) - (h[m - 5][0] - h[m - 5][1]))
            if move > swing:
                best, swing = m, move
    return best or 1
