"""Check the look test in the kit's cycle-exact 6507, beside the model in
tools/board.py.

    python3 tests/test_look.py        (from look-test/, after make)

The board in RAM must be the sample position. The picture must be the
model's, dot for dot. The cursor must be the model's ring, blink, and stop
at the edges. Fire and SELECT must change the lot as the model says. Every
frame must be 262 lines.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(os.path.dirname(ROOT), "kit")
sys.path.insert(0, os.path.join(KIT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import board                        # noqa: E402

RAM_BOARD = 1
W, H, N = board.W, board.H, board.LOTS


def main():
    lab = Lab(os.path.join(ROOT, "build", "lookboard.bin"), os.path.join(ROOT, "build", "lookboard.sym"))
    r = []
    b, land = board.sample()

    def ram_board():
        return list(lab.m.e3ram[RAM_BOARD][:N])

    def cur():
        return lab.z("CY") * W + lab.z("CX")

    def box(i):
        x0, y0 = (i % W) * 8, (i // W) * 8
        return {(x, y) for x in range(x0, x0 + 8) for y in range(y0, y0 + 8)}

    def board_ok(what):
        """The picture's top 64 rows, less the cursor's lot."""
        want = board.render(b, land, skip={cur()})
        got = {p for p in lab.picture() if p[1] < 64} - box(cur())
        r.append((got == want, f"{what}: the board is the model's, dot for dot"
                  + ("" if got == want else f" ({len(got ^ want)} dots differ)")))

    def line_ok(what):
        want = board.lot_text(b[cur()], land[cur()], cur())
        got = lab.text(72, G)
        r.append((got == want, f"{what}: the lot's line is {got!r}"
                  + ("" if got == want else f", not {want!r}")))

    def cursor_ok(what):
        """Both of the cursor's faces: the lot, and the lot with the ring."""
        i = cur()
        plain, ring = board.lot_dots(b[i], land[i], i), board.lot_dots(b[i], land[i], i, cursor=True)
        seen = []
        for _ in range(40):
            lab.frame()
            got = lab.picture() & box(i)
            if got not in seen:
                seen.append(got)
        r.append((len(seen) == 2 and plain in seen and ring in seen,
                  f"{what}: the cursor is the model's ring, and blinks"))

    def move(stick, n=1):
        for _ in range(n):
            lab.press(stick)

    def frames_a(n):
        """Frames with the right difficulty switch at A."""
        for _ in range(n):
            lines = lab.run.frame(right_a=True)
            lab.n += 1
            if lines != 262:
                lab.bad_frames.append((lab.n, lines))

    def select_a():
        for held in (True, True, True, False, False, False):
            lines = lab.run.frame(select=held, right_a=True)
            lab.n += 1
            if lines != 262:
                lab.bad_frames.append((lab.n, lines))

    lab.frames(120)
    r.append((ram_board() == b, "the sample position is in RAM, all 96 lots"))
    r.append((cur() == 0, f"the cursor starts in the top left corner, A1: lot {cur()}"))
    board_ok("at the start")
    r.append((lab.text(64, G) == board.status_text(), f"the top line: {lab.text(64, G)!r}"))
    line_ok("at the start")
    cursor_ok("on a town's lot")

    move("R", 3)
    lab.frames(10)
    r.append((cur() == 3, f"three pushes right: lot {cur()}"))
    board_ok("after moving")
    line_ok("after moving")
    move("R", 12)
    move("D", 9)
    lab.frames(10)
    r.append((cur() == N - 1, f"the right and bottom edges stop the cursor: lot {cur()}"))
    cursor_ok("on water" if land[N - 1] == board.WATER and not b[N - 1] else "in the far corner")
    move("U", 9)
    move("L", 13)
    lab.frames(10)
    r.append((cur() == 0, f"and the left and top edges: lot {cur()}"))
    board_ok("back in the top left corner")

    # every lot's line of text
    bad = []
    for y in range(H):
        for x in range(W):
            lab.frames(8)
            if lab.text(72, G) != board.lot_text(b[cur()], land[cur()], cur()):
                bad.append(cur())
            if x < W - 1:
                move("R" if y % 2 == 0 else "L")
        if y < H - 1:
            move("D")
    r.append((not bad, "every lot's line of text is the model's" + (f"; not {bad}" if bad else "")))
    kinds = {board.lot_text(b[i], land[i], i)[3:9].strip() for i in range(N)}
    r.append((len(kinds) == 7, f"the sample shows seven things: {', '.join(sorted(kinds))}"))
    built = [i for i in range(N) if land[i] == board.CROSS and b[i] & 0x30]
    r.append((len(built) == 3, "all three crossroads are built on, so none shows bare"))
    r.append((any(v & board.CUT for v in b), "and a lot that is cut off"))
    board_ok("after walking every lot")

    # fire: the next owner. Tried on a lot of each town's and on bare land.
    lab.press(reset=True)
    lab.frames(120)
    r.append((ram_board() == b and cur() == 0, "RESET lays the sample position out again"))
    c = cur()
    for step in range(2):
        lab.press(fire=True)
        lab.frames(10)
        owner = ((b[c] >> 4) & 3) + 1
        b[c] = 0 if owner == 3 else (b[c] & 0x0F) | (owner << 4)
        r.append((ram_board() == b, f"fire, push {step + 1}: the lot's owner is {(b[c] >> 4) & 3}"))
        line_ok("then")
    lab.press(select=True)
    lab.frames(10)
    r.append((ram_board() == b, "SELECT does nothing to a lot nobody owns"))
    lab.press(fire=True)
    lab.frames(10)
    b[c] = 0x10
    r.append((ram_board() == b, "fire on bare land: a house, marked, of the western town"))

    # SELECT at B: marked, sizes 1 to 3, cut off, and round
    names = []
    for step in range(6):
        lab.press(select=True)
        lab.frames(10)
        v = b[c]
        if v & board.CUT:
            v &= 0xBC
        elif v & 3 == 3:
            v |= board.CUT
        else:
            v += 1
        b[c] = v
        names.append(board.lot_text(v, land[c], c)[10:].strip())
        if ram_board() != b:
            r.append((False, f"SELECT, push {step + 1}: the lot is ${lab.m.e3ram[RAM_BOARD][c]:02X}, not ${v:02X}"))
            break
        if lab.text(72, G) != board.lot_text(v, land[c], c):
            r.append((False, f"SELECT, push {step + 1}: the line is {lab.text(72, G)!r}"))
            break
        if step == 3:
            cursor_ok("on a lot cut off")
    else:
        r.append((len(set(names)) == 5 and b[c] == 0x11,
                  f"SELECT steps through five sizes: {', '.join(names[:5])}"))

    # SELECT with the right difficulty switch at A: the next kind
    names = []
    for step in range(4):
        select_a()
        frames_a(10)
        b[c] = (b[c] & 0xF3) | ((b[c] + 4) & 0x0C)
        names.append(board.lot_text(b[c], land[c], c)[3:9].strip())
        if ram_board() != b:
            r.append((False, f"SELECT at A, push {step + 1}: the lot is ${lab.m.e3ram[RAM_BOARD][c]:02X}, not ${b[c]:02X}"))
            break
    else:
        r.append((names == ["SHOP", "WORKS", "HALL", "HOUSE"], f"SELECT at A steps through the kinds: {', '.join(names)}"))
    lab.frames(10)
    move("R")
    lab.frames(10)
    board_ok("with the cursor moved off the changed lot")

    # every tile the cartridge can show, on one lot of plain and one crossroads
    plain = next(i for i in range(N) if land[i] == board.PLAIN and i % W < W - 1)
    cross = next(i for i in range(N) if land[i] == board.CROSS)
    wrong = []
    for spot in (plain, cross):
        for v in [0] + [(o << 4) | (k << 2) | s | cut for o in (1, 2) for k in range(4)
                        for s in range(4) for cut in (0, board.CUT)]:
            lab.m.e3ram[RAM_BOARD][spot] = v
            b[spot] = v
            lab.m.ram[(lab.sym["DP"] & 0x7F)] = spot        # ask for that lot to be drawn
            lab.frames(3)
            lab.m.ram[(lab.sym["DP"] & 0x7F)] = N
            if spot != cur() and (lab.picture() & box(spot)) != board.lot_dots(v, land[spot], spot):
                wrong.append((spot, v))
    r.append((not wrong, "all 65 pictures, on plain and on a crossroads, are the model's"
              + (f"; not {wrong[:4]}" if wrong else "")))

    lab.finish(r)
    report(r)


if __name__ == "__main__":
    main()
