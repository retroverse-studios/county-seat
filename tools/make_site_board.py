#!/usr/bin/env python3
"""Draws one moment of a game from the model as HTML, for the web page.

    python3 tools/make_site_board.py [--seed 7] [--month 70]

Prints a <div class="board"> of 96 cells to paste into site/index.html.
The picture on the page is from the Python model. No cartridge exists yet.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model"))
from game import EAST, HALL, HOUSE, LOTS, NOBODY, PRIZE, SHOP, WATER, WEST, WOOD, WORKS, Game  # noqa: E402
from rivals import make  # noqa: E402

LETTER = {HOUSE: "h", SHOP: "s", WORKS: "w", HALL: "#"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--month", type=int, default=70)
    args = ap.parse_args()
    g = Game(args.seed)
    west, east = make("spread", args.seed), make("bank", args.seed + 5000)
    while g.winner is None and g.month < args.month:
        g.step(west.choose(g, WEST), east.choose(g, EAST))
    cells = []
    for i in range(LOTS):
        if g.owner[i] == NOBODY:
            kind = {WATER: "water", WOOD: "wood", PRIZE: "cross"}.get(g.land[i], "open")
            cells.append('<span class="%s"></span>' % kind)
        else:
            side = "r" if g.owner[i] == WEST else "b"
            cells.append('<span class="%s z%d">%s</span>' % (side, g.size[i], LETTER[g.kind[i]]))
    print('<div class="board" role="img" aria-label="A game from the Python model at month %d of 150: '
          'the western town in red and the eastern town in blue have met across the middle of the land">'
          % g.month)
    for row in range(0, LOTS, 12):
        print("  " + "".join(cells[row:row + 12]))
    print("</div>")
    print("<!-- WEST $%d, %d people. EAST $%d, %d people. -->"
          % (g.money[WEST], g.people(WEST), g.money[EAST], g.people(EAST)), file=sys.stderr)


if __name__ == "__main__":
    main()
