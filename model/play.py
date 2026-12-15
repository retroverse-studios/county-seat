"""Play County Seat at the keyboard.

    python3 play.py                    you against the computer
    python3 play.py --rival hold       spread, hold or bank (chosen by chance if you do not say)
    python3 play.py --stubborn         a rival that never answers what you build
    python3 play.py --level easy       easy, normal or hard (the default is normal)
    python3 play.py --hidden           you see where the rival's lots are, not what they are
    python3 play.py --two              two people, one keyboard
    python3 play.py --watch hold bank  two of the computer's players
    python3 play.py --game long        quick (3 minutes), standard (5) or long (10)
    python3 play.py --rules boom       the variation with more money and more halls taken
    python3 play.py --seed 7           the land numbered 7
    python3 play.py --set months=60    change a rule for this game
    python3 play.py --speed 0.4        seconds a tick; slower is easier to follow
    python3 play.py --watch hold bank --print     no screen: print the land every 15 months
"""

import argparse
import curses
import random
import time

from game import (EAST, H, KIND_NAMES, NOBODY, SHOP, VARIATIONS, W, WEST, Game, replay,
                  turning_point, xy)
from rivals import LEVELS, PLANS, make
from tourney import read_rules

ONE_KEYS = {curses.KEY_UP: "U", curses.KEY_DOWN: "D", curses.KEY_LEFT: "L",
            curses.KEY_RIGHT: "R", ord(" "): "F", ord("\n"): "F", ord("t"): "T",
            ord("\t"): "T"}
LEFT_KEYS = {ord("w"): "U", ord("s"): "D", ord("a"): "L", ord("d"): "R",
             ord("f"): "F", ord("e"): "T"}
RIGHT_KEYS = {curses.KEY_UP: "U", curses.KEY_DOWN: "D", curses.KEY_LEFT: "L",
              curses.KEY_RIGHT: "R", ord(" "): "F", ord("\n"): "F", ord("/"): "T"}
NAMES = {WEST: "WEST", EAST: "EAST"}
GAMES = {"quick": 90, "standard": 150, "long": 300}     # months


class Keys:
    """A person. Holds the last key pressed in the tick."""

    def __init__(self, keys):
        self.keys = keys
        self.action = None

    def press(self, key):
        if key in self.keys:
            self.action = self.keys[key]

    def choose(self, game, side):
        action, self.action = self.action, None
        return action


def clock(game):
    ticks = (game.rules["months"] - game.month) * game.rules["ticks_a_month"] \
        - game.tick % game.rules["ticks_a_month"]
    seconds = ticks // 4
    return "%d:%02d" % (seconds // 60, seconds % 60)


def result(game):
    if game.winner == NOBODY:
        return "A DRAW: %d people each" % game.people(WEST)
    if game.how == "hall":
        return "%s TOOK THE HALL AND IS THE COUNTY SEAT" % NAMES[game.winner]
    return "%s IS THE COUNTY SEAT, %d PEOPLE TO %d" % (
        NAMES[game.winner], game.people(game.winner),
        game.people(EAST if game.winner == WEST else WEST))


def draw(scr, game, colours, note, hidden=False):
    for i in range(W * H):
        x, y = xy(i)
        attr = colours.get(game.owner[i], 0)
        if game.cool[i]:
            attr |= curses.A_BOLD           # just taken
        scr.addstr(y, x * 4, game.cell(i, hidden and game.owner[i] == EAST), attr)
    for side in (WEST, EAST):
        x, y = xy(game.cursor[side])
        scr.chgat(y, x * 4, 4, colours.get(side, 0) | curses.A_REVERSE)
    for row, side in ((H, WEST), (H + 1, EAST)):
        shops = sum(1 for i in game.lots(side) if game.kind[i] == SHOP and game.size[i])
        scr.addstr(row, 0, "%s  $%-2d %3d people  tool %-5s  shops paying %d of %d  upkeep $%d" % (
            NAMES[side], game.money[side], game.people(side), KIND_NAMES[game.tool[side]],
            game.shop_pay(side), shops, game.town_upkeep(side)), colours.get(side, 0))
        scr.clrtoeol()
    scr.addstr(H + 2, 0, "Time left %s   %s" % (clock(game), note))
    scr.clrtoeol()
    scr.refresh()


def run(scr, game, players, speed, note, hidden):
    curses.curs_set(0)
    scr.nodelay(True)
    scr.keypad(True)
    colours = {}
    if curses.has_colors():
        curses.use_default_colors()
        curses.init_pair(1, curses.COLOR_CYAN, -1)
        curses.init_pair(2, curses.COLOR_YELLOW, -1)
        colours = {WEST: curses.color_pair(1), EAST: curses.color_pair(2)}
    people = [p for p in players.values() if isinstance(p, Keys)]
    while game.winner is None:
        draw(scr, game, colours, note, hidden)
        end = time.time() + speed
        while True:
            key = scr.getch()
            if key in (ord("q"), ord("Q")):
                return False
            for person in people:
                person.press(key)
            if time.time() >= end:
                break
            time.sleep(0.01)
        game.step(players[WEST].choose(game, WEST), players[EAST].choose(game, EAST))
    while True:
        draw(scr, game, colours, result(game) + "  (R: the turning point. Any other key leaves)")
        scr.nodelay(False)
        if scr.getch() not in (ord("r"), ord("R")):
            return True
        show_turning_point(scr, game, colours, speed)


def show_turning_point(scr, game, colours, speed):
    """Play again the months round the one where the game turned, at half
    speed, from nothing but the game's number and its list of marked lots."""
    month = turning_point(game)
    again = replay(game, upto=max(0, month - 8))
    marks = again.pending
    scr.nodelay(True)
    while again.winner is None and again.month < month + 8:
        while marks and marks[0][0] == again.tick:
            _, side, lot, kind = marks.pop(0)
            again.cursor[side] = lot
            again.mark(side, lot, kind)
        again.step(None, None)
        draw(scr, again, colours, "AGAIN: the game turned in month %d. This is month %d"
             % (month, again.month))
        if scr.getch() != -1:
            break
        time.sleep(speed / 2 if speed else 0)


def main():
    ap = argparse.ArgumentParser(description="County Seat at the keyboard")
    ap.add_argument("--rival", choices=list(PLANS))
    ap.add_argument("--stubborn", action="store_true")
    ap.add_argument("--level", choices=list(LEVELS), default="normal")
    ap.add_argument("--two", action="store_true")
    ap.add_argument("--hidden", action="store_true")
    ap.add_argument("--watch", nargs=2, choices=list(PLANS), metavar="PLAN")
    ap.add_argument("--game", choices=list(GAMES), default="standard")
    ap.add_argument("--rules", choices=list(VARIATIONS), default="standard")
    ap.add_argument("--seed", type=int, default=random.randrange(1, 1000))
    ap.add_argument("--speed", type=float, default=0.25)
    ap.add_argument("--print", action="store_true")
    ap.add_argument("--set", action="append", default=[], metavar="RULE=N")
    args = ap.parse_args()

    stubborn = True if args.stubborn else None
    if args.watch:
        west, east = args.watch
        players = {WEST: make(west, args.seed, args.level, stubborn),
                   EAST: make(east, args.seed + 5000, args.level, stubborn)}
        note = "%s against %s. Q leaves" % (west, east)
    elif args.two:
        players = {WEST: Keys(LEFT_KEYS), EAST: Keys(RIGHT_KEYS)}
        note = "WEST: WASD, F, E.  EAST: arrows, space, /.  Q leaves"
    else:
        east = args.rival or random.choice(list(PLANS))
        players = {WEST: Keys({**ONE_KEYS, **LEFT_KEYS}),
                   EAST: make(east, args.seed, args.level, stubborn)}
        note = "Arrows, space, T for tool.  Q leaves"
    game = Game(args.seed, {"months": GAMES[args.game], **VARIATIONS[args.rules],
                            **read_rules(args.set, ap.error)})

    if args.print:
        while game.winner is None:
            game.step(players[WEST].choose(game, WEST), players[EAST].choose(game, EAST))
            if game.tick % (game.rules["ticks_a_month"] * 15) == 0 or game.winner is not None:
                print(game.text() + "\n")
    elif not curses.wrapper(run, game, players, args.speed, note,
                            args.hidden and not args.watch and not args.two):
        return
    print(result(game))
    print("Land %d. Lots that changed hands: %d. The game turned in month %d."
          % (args.seed, game.flips, turning_point(game)))
    if not args.watch and not args.two:
        print("The rival's plan was '%s'." % east)


if __name__ == "__main__":
    main()
