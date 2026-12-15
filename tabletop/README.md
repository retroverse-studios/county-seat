# The tabletop set

County Seat as a board game for two: the cartridge's prices, its rules for the border and its ten named lands, with pieces to print on card or on a 3D printer. The cartridge runs in real time and does the sums. On a table the players take turns and do the sums themselves, so some rules are made simpler. `rules.pdf` lists each change and the reason for it.

The files are in [`set/`](set/), and `set/county-seat-tabletop.zip` holds all of them.

| File | What |
| --- | --- |
| `rules.pdf` | The rule book, 6 pages: what you need, set up, a round, every price, the border with an example, what is changed from the cartridge, printing in 3D, and who made this and how |
| `lands.pdf` | The ten named lands, one A4 page each. A page is a board with the land on it: plain, wood, water, the three crossroads and where each hall starts |
| `board.pdf` | An empty board, for a land of your own |
| `pieces.pdf` | Counters for yellow and for blue, and a sheet for money and rounds with the round in short on it |
| `house.stl` `shop.stl` `works.stl` `hall.stl` | The four pieces. 17.5 mm wide, 21 mm tall (the shop 17.5), 7 mm thick |
| `storey.stl` | A slab, 22 mm square and 3 mm thick, that goes under a piece to show its size |
| `marker.stl` | A chip, 12 mm square, with a knob: for a rally, a lot just taken, money and the round |
| `tile.stl` | A tile, 23.5 mm square and 2 mm thick: wood, water or a crossroads on the 3D board |
| `board.stl` `board-half.stl` `board-quarter.stl` | The board, a tray of 24 mm lots: whole, 262 by 210 mm; half, 132 by 210 mm, to print twice; a quarter, 132 by 106 mm, to print four times |

## The game in short

A round is a month. Each player marks up to 2 lots, taking turns. Then the month passes in the cartridge's order: supply, money, growth and building, the border, the clock. A game is 24 rounds. Both numbers are first guesses.

The cartridge rolls for every lot every month. Here each lot has a number from 1 to 6 printed on it, and three rolls of one die do for the whole table: one for growth, one more for the town with fewer people, and one for building (odd or even). A lot's chances stay the cartridge's, 1 in 6 to grow and 1 in 2 to be built on.

## How to print

- **Paper.** Print `rules.pdf`, one page of `lands.pdf` and all of `pieces.pdf` on A4 at full size, with no "fit to page". Card is better for the counters. A lot is 23 mm and a counter is 20 mm.
- **A counter shows its own state.** Its four edges carry a hollow square and one, two and three dots. The edge that points to the top of the board says whether the lot is marked or how big the building is, so a town needs one counter for each lot and nothing else.
- **3D.** The files are in millimetres and need no supports. Print the pieces lying flat, a set in yellow and a set in blue. A piece lying on its back is a marked lot; a standing piece is size 1; one storey under it is size 2 and two is size 3. The pieces also stand on a printed land, so the tray is not needed.
- **The tray.** The whole board is wider than a 220 mm printer bed, so print two halves or four quarters. The tray has no numbers on its lots. The money sheet has a key to them.

## How it is made

`python3 tabletop/make.py` writes all of it, and the zip. `--out DIR` writes somewhere else. Nothing is drawn by hand:

- **The pieces** are the cartridge's pictures of full-size buildings, `SHAPES` in [`../colour-test/tools/colour.py`](../colour-test/tools/colour.py): 3 blocks by 5, each block 3.5 mm, on a foot 5 blocks wide.
- **The lands** are the model's, under the cartridge's ten names: `NAMED` in [`../game/tools/gen.py`](../game/tools/gen.py). The yellow hall is the one further left, as on the cartridge.
- **The prices and strengths** in the rule book and on the sheet are read from the model's rules, [`../model/game.py`](../model/game.py), so they cannot drift from the game.
- **The tabletop's own numbers** are in [`table.py`](table.py), which also holds the round as the table plays it.

`python3 tabletop/make.py --check` also saves pictures of the 3D files and of every PDF page in `tabletop/build/`. It needs `fpdf2`, `matplotlib` and `pdftoppm`.

`python3 tabletop/table.py` plays trial games: the model's computer players mark 2 lots a round each, and the rounds pass by the tabletop rules.

## What has been checked

- **The lands.** The program stops unless each of the ten lands, and both its halls' lots, are the same as the bytes the cartridge is built from.
- **The example in the rule book.** Its sums (defence 6, attack 8, and 8 when rallied) are worked out by the model when the book is made, and the program stops if they differ from the text.
- **The 3D files.** The program refuses to write one that is not a closed surface, the right way out. A second check read each written file back and found every edge shared by exactly two triangles. The sizes in the table above are the sizes the program printed.
- **The PDFs.** Each opens, as A4, with the pages the table above gives. The pictures of the pages and of the 3D files were looked at by the generative AI model that wrote the program.
- **The length and the money.** In 200 trial games of lean years the towns first took a lot from each other in round 11 or 12 on average, a town ended with about 21 built lots, and about half the marks went unused for want of money. That is the reason for 24 rounds and 2 marks. In those games no hall fell and no second hall was founded, so the trial says nothing about those rules at this length.

What the trial does not show: whether the game is fair or good between two people, and how long a round takes by hand. How the pieces and storeys fit off a printer is not yet known. Print one piece and one storey before a whole set.

Two things found on the way. The model's README says a hall has 2 more in its own defence for each size; the model's rules and the cartridge have 3, and this set uses 3. And the trial's computer players were made for the real-time game, so they are a rough guide here.

Mistakes may remain. If you find one, please open an issue or send a pull request: https://github.com/retroverse-studios/county-seat/issues

## Who made this, and how

The tabletop version was made with the help of generative AI models, under the direction of Michael Borck. The models wrote the tabletop rules and the programs here. [`../AI-USE.md`](../AI-USE.md), at the top of the repository https://github.com/retroverse-studios/county-seat, has the full account.
