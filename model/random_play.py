"""Do players that choose by chance beat players with a plan?

    python3 random_play.py

200 games a pairing. It should say no."""
import json, os, random, sys
from multiprocessing import Pool
sys.path.insert(0, os.getcwd())
from game import EAST, WEST, NOBODY, HALL, play
from rivals import Rival, make
from evolve import player

class Masher:
    """Mashes the stick: any of up, down, left, right, next tool, fire, every tick."""
    name = "masher"
    def __init__(self, seed): self.rnd = random.Random(seed)
    def choose(self, game, side): return self.rnd.choice("UDLRTF")

class Wild(Rival):
    """Any move the rules allow, on any lot, its own, the rival's or nobody's, with any tool."""
    name = "wild"
    def score(self, game, side, lot, kind):
        return 1 + self.rnd.random()

BRED = json.load(open("bred.json"))
def seat(who, seed):
    if who == "masher": return Masher(seed)
    if who == "wild": return Wild(seed)
    if who == "bred": return player(BRED[0], seed)
    return make(who, seed)

def one(job):
    a, b, land, a_side = job
    west, east = (a, b) if a_side == WEST else (b, a)
    g = play(land, seat(west, land), seat(east, land + 5000), {})
    return 0.5 if g.winner == NOBODY else float(g.winner == a_side)

if __name__ == "__main__":
    with Pool() as pool:
        for chance in ("masher", "wild", "careless"):
            for other in ("idle", "careless", "spread", "hold", "bank", "bred"):
                if chance == other: continue
                jobs = [(chance, other, land, side) for land in range(1, 101) for side in (WEST, EAST)]
                r = pool.map(one, jobs, chunksize=8)
                print("%-9s beats %-9s %5.1f in 100" % (chance, other, 100 * sum(r) / len(r)), flush=True)
