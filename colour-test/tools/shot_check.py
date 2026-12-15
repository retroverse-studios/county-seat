"""Compare a screenshot from the atari-2600 checker with the model.

    python3 tools/shot_check.py build/colourboard.png [cursor lot, or -1]

The screenshot is 160 colour clocks by 212 lines, drawn 4 by 2. The board
is the first 128 lines that have anything on them, and the bars the 32 after. Every block of every
line must be the model's colour, all 4 colour clocks of it.
"""
import sys
from PIL import Image
import colour

im = Image.open(sys.argv[1]).convert("RGB")
cursor = int(sys.argv[2]) if len(sys.argv) > 2 else 0
cursor = None if cursor < 0 else cursor
sx, sy = im.width // 160, im.height // 212
lots, land = colour.sample()
above, below = colour.hud_screen()
want = above + colour.screen(lots, land, cursor) + below


def kind(rgb):
    r, g, b = rgb
    if r + g + b < 60:
        return " "
    if abs(r - g) < 30 and abs(g - b) < 30:
        return "N"
    return "W" if r > b else "E"


rows = [[kind(im.getpixel((x * sx, y * sy))) for x in range(160)] for y in range(212)]
top = next(y for y in range(212) if any(c != " " for c in rows[y]))
first = next(i for i, line in enumerate(want) if line.strip())
top -= first
bad = 0
for i in range(160):
    got = "".join(rows[top + i])
    exp = "".join(c * 4 for c in want[i])
    if got != exp:
        bad += 1
        if bad <= 6:
            print("line %3d\n  got  %s\n  want %s" % (i, got.replace(" ", "."), exp.replace(" ", ".")))
print("the board starts at line %d; %d of 160 lines differ from the model" % (top, bad))
sys.exit(1 if bad else 0)
