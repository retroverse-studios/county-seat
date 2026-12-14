"""Check the colour look test in the kit's cycle-exact 6507, beside the
model in tools/colour.py.

    python3 tests/test_colour.py      (from colour-test/, after make)

The kit's 6507 draws no picture. So this compares what the display routine
reads, 768 bytes of cartridge RAM, with the model's, and counts the lines of
every frame. `make shot` compares a real picture with the model.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(os.path.dirname(ROOT), "kit")
sys.path.insert(0, os.path.join(KIT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import colour                       # noqa: E402

BANK = 1
W, H, N = colour.W, colour.H, colour.LOTS
USED = [0xF0 if reg % 3 == 0 else 0xFF for reg in range(12) for _ in range(64)]   # PF0 shows 4 bits


def main():
    lab = Lab(os.path.join(ROOT, "build", "colourboard.bin"), os.path.join(ROOT, "build", "colourboard.sym"))
    r = []
    b, land = colour.sample()

    def ram_board():
        return list(lab.m.e3ram[BANK][0x300:0x300 + N])

    def lines():
        return [v & m for v, m in zip(lab.m.e3ram[BANK][:768], USED)]

    def cur():
        return lab.z("CY") * W + lab.z("CX")

    def board_ok(what):
        got = lines()
        ok = got in (colour.display_list(b, land, cur()), colour.display_list(b, land))
        over = [v & m for v, m in zip(lab.m.e3ram[2][:768], USED)]
        ok = ok and over in (colour.display_list(b, land, cur(), over=True), colour.display_list(b, land, over=True))
        r.append((ok, f"{what}: both copies of the lines are the model's, 768 bytes each"))

    def line_ok(what):
        want = colour.lot_text(b[cur()], land[cur()], cur())
        got = lab.text(72, G)
        r.append((got == want, f"{what}: the lot's line is {got!r}" + ("" if got == want else f", not {want!r}")))

    def cursor_ok(what):
        seen = set()
        for _ in range(40):
            lab.frame()
            got = lines()
            seen.add("on" if got == colour.display_list(b, land, cur()) else
                     "off" if got == colour.display_list(b, land) else "wrong")
        r.append((seen == {"on", "off"}, f"{what}: the cursor's bars are the model's, and blink"))

    def move(stick, n=1):
        for _ in range(n):
            lab.press(stick)

    def frame_a(**held):
        lines_ = lab.run.frame(right_a=True, **held)
        lab.n += 1
        if lines_ != 262:
            lab.bad_frames.append((lab.n, lines_))

    lab.frames(200)
    r.append((ram_board() == b, "the sample position is in RAM, all 80 lots"))
    r.append((cur() == 0, f"the cursor starts in the top left corner, A1: lot {cur()}"))
    r.append((lab.z("colW") != 0 and lab.z("colE") != 0, "the colours are on once the board is drawn"))
    board_ok("at the start")
    r.append((lab.text(64, G) == colour.status_text(), f"the top line: {lab.text(64, G)!r}"))
    line_ok("at the start")
    cursor_ok("at the start")

    move("R", 11)
    move("D", 9)
    lab.frames(10)
    r.append((cur() == N - 1, f"the right and bottom edges stop the cursor: lot {cur()}"))
    cursor_ok("in the far corner")
    move("U", 9)
    move("L", 11)
    lab.frames(10)
    r.append((cur() == 0, f"and the left and top edges: lot {cur()}"))

    bad = []
    for y in range(H):
        for x in range(W):
            lab.frames(8)
            if lab.text(72, G) != colour.lot_text(b[cur()], land[cur()], cur()):
                bad.append(cur())
            if x < W - 1:
                move("R" if y % 2 == 0 else "L")
        if y < H - 1:
            move("D")
    r.append((not bad, "every lot's line of text is the model's" + (f"; not {bad}" if bad else "")))
    kinds = {colour.lot_text(b[i], land[i], i)[3:9].strip() for i in range(N)}
    r.append((len(kinds) >= 7, f"the sample shows: {', '.join(sorted(kinds))}"))
    r.append((sum(1 for v in b if v & colour.CUT) >= 2, "and lots that are cut off"))
    board_ok("after walking every lot")

    lab.press(reset=True)
    lab.frames(200)
    r.append((ram_board() == b and cur() == 0, "RESET lays the sample position out again"))
    c = cur()
    while (b[c] >> 4) & 3:                      # fire until the lot is nobody's
        lab.press(fire=True)
        lab.frames(10)
        owner = ((b[c] >> 4) & 3) + 1
        b[c] = 0 if owner == 3 else (b[c] & 0x0F) | (owner << 4)
        r.append((ram_board() == b, f"fire: the lot's owner is {(b[c] >> 4) & 3}"))
        line_ok("then")
    lab.press(select=True)
    lab.frames(10)
    r.append((ram_board() == b, "SELECT does nothing to a lot nobody owns"))
    lab.press(fire=True)
    lab.frames(10)
    b[c] = 0x10
    r.append((ram_board() == b, "fire on bare land: a house, marked, of the western town"))
    board_ok("then")

    names = []
    for step in range(21):
        lab.press(select=True)
        lab.frames(10)
        v = b[c]
        if v & colour.CUT:
            v = (v & 0xB0) | ((v + 4) & 0x0C)       # the next kind, marked
        elif v & 3 == 3:
            v |= colour.CUT
        else:
            v += 1
        b[c] = v
        names.append(colour.lot_text(v, land[c], c)[3:].strip())
        if ram_board() != b:
            break
    r.append((ram_board() == b and len(set(names)) == 20 and names[20] == names[0],
              "SELECT steps through 5 sizes of each of 4 kinds, 20 in all, and round again"))
    line_ok("after them")
    board_ok("after them")

    # right difficulty at A: letters. The board is drawn again.
    for _ in range(200):
        frame_a()
    colour.PICTURES = False
    r.append((lab.z("MODE") == 0x80, "right difficulty at A: letters"))
    board_ok("as letters")
    lab.frames(200)
    colour.PICTURES = True
    board_ok("as pictures again")

    # every picture a lot can have, in each of the ten columns, plain and crossroads
    wrong = 0
    cross = next(i for i in range(N) if land[i] == colour.CROSS)
    for spot in list(range(W, 2 * W)) + [cross]:
        for v in [0] + [(o << 4) | (k << 2) | s | cut for o in (1, 2) for k in range(4)
                        for s in range(4) for cut in (0, colour.CUT)]:
            lab.m.e3ram[BANK][0x300 + spot] = v
            b[spot] = v
            lab.m.ram[lab.sym["Q"] & 0x7F] = spot       # ask for that lot to be drawn
            lab.m.ram[lab.sym["QN"] & 0x7F] = 1
            lab.frames(2)
            if lines() not in (colour.display_list(b, land, cur()), colour.display_list(b, land)):
                wrong += 1
    r.append((wrong == 0, "all 65 pictures, in each of the ten columns and on a crossroads, are the model's"
              + (f"; {wrong} are not" if wrong else "")))

    # left difficulty at A: the towns' lines change over every frame
    seen = set()
    for _ in range(8):
        lines_ = lab.run.frame(left_a=True)
        lab.n += 1
        if lines_ != 262:
            lab.bad_frames.append((lab.n, lines_))
        seen.add((lab.z("dlbank"), lab.z("colW"), lab.z("colE")))
    r.append((seen == {(1, 0x1C, 0x98), (2, 0x98, 0x1C)}, "left difficulty at A: the two copies and the two colours take turns"))
    lab.frames(4)
    r.append((lab.z("dlbank") == 1 and lab.z("colW") == 0x1C, "and at B the first copy is shown every frame"))

    lab.finish(r)
    report(r)


if __name__ == "__main__":
    main()
