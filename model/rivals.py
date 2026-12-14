"""The computer's players.

Each one moves a cursor as a person does: one lot a tick, a tick to change
tool, a tick to press fire. None looks ahead. Each gives every lot it could
mark a score, walks to the best and marks it.
"""

import random

from game import (AROUND, HALL, HOUSE, LOTS, NOBODY, PRIZE, SHOP, TOOLS,
                  WATER, WORKS, W, beats, other, xy)


def gap(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return max(abs(ax - bx), abs(ay - by))


class Rival:
    """Shared by every player. A plan gives score(game, side, lot, kind)."""

    name = "rival"

    def __init__(self, seed=0, every=1, noise=0, counter=None):
        if counter is not None:
            self.counter = counter  # 0 is a stubborn player: it never answers
                                    # what the rival has put opposite
        self.rnd = random.Random(seed)
        self.every = every          # acts one tick in this many: a slow hand
        self.noise = noise          # chance added to each score: mistakes
        self.target = None          # (lot, kind)
        self.chosen = -1            # the month the target was chosen in

    def choose(self, game, side):
        if game.tick % self.every:
            return None
        if self.target is None or self.chosen != game.month or \
                game.price(side, *self.target) is None:
            self.target = self.pick(game, side)
            self.chosen = game.month
        if self.target is None:
            return None
        lot, kind = self.target
        here = game.cursor[side]
        if here != lot:
            hx, hy = xy(here)
            lx, ly = xy(lot)
            if hx != lx:
                return "R" if lx > hx else "L"
            return "D" if ly > hy else "U"
        if game.tool[side] != kind:
            return "T"
        if game.price(side, lot, kind) > game.money[side]:
            return None             # wait for the money
        self.target = None
        return "F"

    foresight = 0   # how much it cares what a move would do at the next
                    # border step: lots won, lots saved, rival lots cut off

    def pick(self, game, side):
        self.look(game, side)
        moves = []
        for lot in range(LOTS):
            if game.land[lot] == WATER:
                continue
            for kind in TOOLS:
                if game.price(side, lot, kind) is None:
                    continue
                score = self.score(game, side, lot, kind)
                if score <= 0:
                    continue
                moves.append((score + self.rnd.random() * (self.noise + 0.5), lot, kind))
        if not moves:
            return None
        moves.sort(reverse=True)
        if self.foresight:
            # One step ahead, for the six most promising moves only.
            moves = sorted(((score + self.foresight * self.foresee(game, side, lot, kind),
                             lot, kind) for score, lot, kind in moves[:6]), reverse=True)
        return moves[0][1:]

    def foresee(self, game, side, lot, kind):
        """Suppose this lot stood built as this kind when the border is next
        worked out. Returns 3 for each rival lot that would then fall and
        each lot of mine that would be saved, and 1 for each rival lot that
        would be cut off from its hall."""
        if kind == HALL:
            return 0
        near = [lot] + AROUND[lot]
        margin = game.rules["margin"]

        def due():
            mine, theirs = 0, []
            for i in near:
                if game.owner[i] == NOBODY or game.cool[i]:
                    continue
                defence, attack = game.strengths(i)
                if attack > defence + margin:
                    if game.owner[i] == side:
                        mine += 1
                    else:
                        theirs.append(i)
            return mine, theirs

        was = game.owner[lot], game.kind[lot], game.size[lot]
        mine_before, theirs_before = due()
        same = was[0] == side and (was[1] == kind or game.rules["convert_keep"])
        game.owner[lot], game.kind[lot], game.size[lot] = side, kind, max(1, was[2] if same else 1)
        mine_after, theirs_after = due()
        cut = 0
        if game.rules["supply"] and theirs_after:
            foe = other(side)
            for i in theirs_after:
                game.owner[i] = side
            joined = game.joined_to_a_hall(foe)
            cut = sum(1 for i in range(LOTS)
                      if game.owner[i] == foe and not joined[i] and not game.cut[i])
            for i in theirs_after:
                game.owner[i] = foe
        game.owner[lot], game.kind[lot], game.size[lot] = was
        return 3 * (len(theirs_after) - len(theirs_before)) + 3 * (mine_before - mine_after) + cut

    # What every plan wants to know about the land, worked out once a pick.
    def look(self, game, side):
        foe = other(side)
        foe_halls = game.halls(foe)
        self.foe_home = foe_halls[0] if foe_halls else game.home[foe]
        self.mine = game.lots(side)
        self.n_shops = sum(1 for i in self.mine if game.kind[i] == SHOP)
        self.n_works = sum(1 for i in self.mine if game.kind[i] == WORKS)
        # Money in each month, less the upkeep of every works built or marked.
        self.spare = game.rules["hall_income"] - self.n_works * game.rules["works_upkeep"] \
            + game.shop_pay(side) \
            - (game.town_upkeep(side) if game.rules["town_upkeep"] else 0)
        self.foe = foe
        self.front = set()          # lots with a rival lot touching or cornering
        for i in range(LOTS):
            if any(game.owner[n] == foe for n in AROUND[i]):
                self.front.add(i)

    def advance(self, lot):
        """Bigger the nearer the lot is to the rival's hall."""
        return W - gap(lot, self.foe_home)

    def room(self, game, lot):
        """Empty lots round this one: land a house here would open up."""
        return sum(1 for n in AROUND[lot]
                   if game.owner[n] == NOBODY and game.land[n] != WATER)

    def edge(self, game, lot, kind):
        """With the ring on: rival lots round this one that this kind beats,
        less those that beat it."""
        total = 0
        table = beats(game.rules)
        for n in AROUND[lot]:
            if game.owner[n] == self.foe and game.size[n]:
                if table.get(kind) == game.kind[n]:
                    total += 1
                elif table.get(game.kind[n]) == kind:
                    total -= 1
        return total

    def weak(self, game, side, lot):
        """How close a lot of mine is to being taken. 0 or less is lost."""
        defence, attack = game.strengths(lot)
        return defence - attack


class Plan(Rival):
    """A plan is five numbers. Every plan has the same good sense: build
    houses on open land, keep some shops behind the lines, put works where
    the towns meet, and never build works it cannot pay the upkeep on.
    The numbers say which of those it cares about most."""

    house = 10      # how much it wants a new house. The nearer the rival's
                    # hall and the more open land round it, the more: up to 20
    shop = 10       # how much it wants a new shop. 40 puts shops first
    lots_a_shop = 8  # it wants one shop for every so many lots
    works = 10      # how much it wants works on the border
    nerve = 0       # it turns a border lot into works when the lot is within
                    # this much of being taken
    rich = 99       # with this much money it turns border houses into works
                    # to push, threatened or not

    drive = 1       # how hard it heads for the rival's hall with its houses
    improve = 6     # how much it wants to pay for a lot of its own to grow
    keep = 5        # money it keeps back when it does
    hall_spare = 30  # it founds a second hall with this much over the price
    counter = 8     # with the ring on, how much it cares to face each rival
                    # lot with the kind that beats it
    rebuild = 2     # it rebuilds a border lot of its own as another kind when
                    # that kind beats this many more of the rival lots round it
    purse = 20      # and only with this much money in hand

    def score(self, game, side, lot, kind):
        fresh = game.owner[lot] == NOBODY
        front = lot in self.front
        if kind == HALL:
            # A second hall: away from the border, away from the first hall,
            # with its own town round it. It waits until it has the money.
            if front or game.money[side] < game.rules["price"][HALL] + self.hall_spare:
                return 0
            friends = sum(1 for n in AROUND[lot] if game.owner[n] == side)
            return 30 + min(6, min(gap(lot, h) for h in game.halls(side))) + friends
        if not fresh and game.kind[lot] == kind:
            # Pay to make a lot of mine a size bigger: the border first, then
            # houses, which hold people. Keep a little money back.
            if game.money[side] < game.rules["price"][kind] + self.keep:
                return 0
            if not front and (kind == WORKS or not game.rules["improve"]):
                return 0            # a rally is for the border only
            return self.improve + (6 if front else 0) + (4 if kind == HOUSE else 0) \
                + (3 - game.size[lot])
        base = self.wants(game, side, lot, kind, fresh, front)
        if kind == WORKS and self.spare < 1:
            return 0                # never works it cannot pay for
        if front and game.rules["ring"] and self.counter:
            edge = self.edge(game, lot, kind)
            if fresh:
                if base or edge > 0:
                    base += self.counter * edge
            elif edge >= self.rebuild and game.money[side] >= self.purse \
                    and edge > self.edge(game, lot, game.kind[lot]):
                base = max(base, 8 + self.counter * edge)   # rebuild to counter
        if base > 0 and fresh and game.land[lot] == PRIZE:
            base += 10              # a crossroads is worth having
        return base

    def wants(self, game, side, lot, kind, fresh, front):
        if kind == HOUSE:
            if fresh:
                return self.house + self.drive * self.advance(lot) + self.room(game, lot)
            return 0
        if kind == SHOP:
            if fresh and not front and self.n_shops * self.lots_a_shop < len(self.mine):
                return self.shop
            return 0
        # Works.
        if not front or self.spare < 1:
            return 0
        if fresh:
            return self.works
        if self.weak(game, side, lot) <= self.nerve:
            return self.works - 2
        if game.money[side] >= self.rich and game.kind[lot] == HOUSE:
            return self.works - 4
        return 0


class Spread(Plan):
    """Houses, as far and as fast as they will go."""

    name = "spread"
    house, shop, lots_a_shop, works, nerve = 12, 40, 8, 6, 0


class Hold(Plan):
    """A strong border: works wherever the towns meet."""

    name = "hold"
    house, shop, lots_a_shop, works, nerve, rich = 10, 40, 5, 40, 1, 40


class Bank(Plan):
    """Shops first, behind the lines, then spend the money. One shop in four
    lots: with a town paying for its size, one in three left it too few houses."""

    name = "bank"
    house, shop, lots_a_shop, works, nerve, rich = 9, 40, 4, 16, 1, 30


class Careless(Rival):
    """Any lot, any tool. A test player."""

    name = "careless"

    def score(self, game, side, lot, kind):
        return 1 + self.rnd.random() * 20 if game.owner[lot] == NOBODY and kind != HALL else 0


class Idle:
    """Never touches the stick. A test player."""

    name = "idle"

    def choose(self, game, side):
        return None


PLANS = {"spread": Spread, "hold": Hold, "bank": Bank}
TESTERS = {"careless": Careless, "idle": Idle}
ALL = {**PLANS, **TESTERS}

# The three levels: how slow the hand is, and how much chance is in its choices.
# The three levels: how slow the hand is, how much chance is in its choices,
# and how much it answers what you put opposite it. The easy rival is stubborn:
# it builds to its plan whatever you do, so it can be read and countered.
LEVELS = {"easy": dict(every=3, noise=8, counter=0),
          "normal": dict(every=2, noise=3, counter=4),
          "hard": dict(every=1, noise=0, counter=8)}

def make(name, seed=0, level="hard", stubborn=None):
    """A player. name is a plan or a test player. stubborn overrides the
    level: True never answers what the rival builds."""
    if name == "idle":
        return Idle()
    settings = dict(LEVELS[level])
    if stubborn is not None:
        settings["counter"] = 0 if stubborn else 8
    return ALL[name](seed, **settings)
