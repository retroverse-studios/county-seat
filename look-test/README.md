# The look test

The first ROM. It is here to be looked at, and it answers one question from the brief: can the two towns, the three kinds of lot, their sizes and the land be told apart at a glance on a 2600?

It draws the whole land, 12 lots across and 8 down, each lot a picture of 8 dots by 8, in one colour. The position is from a game the Python model played, a little under half way through, with two lots marked as cut off so that one of each town's can be seen. There is a cursor and two lines of text. Nothing here is the game: no clock, no money, no border, no rival.

![The board, with scanlines](shots/board-scanlines.png)

## Play it

```
make          build build/lookboard.bin
make run      play it in Stella
make test     check it against the model
make shot     save a screenshot beside the ROM
```

Needs `dasm`, Python 3 and, to play, Stella. In Stella, F2 is RESET and F1 is SELECT (on a Mac laptop, hold Fn too). The arrow keys are the stick and the space bar is fire. The difficulty switches are in Stella's menu (Tab, then Options, Game Properties, Console).

| Control | What it does |
| --- | --- |
| Stick | Moves the cursor a lot at a time. Hold it to keep moving |
| Fire | Gives the lot to the next owner: nobody, the western town, the eastern town |
| SELECT, right difficulty at B | The next size: marked, 1, 2, 3, then 3 and cut off |
| SELECT, right difficulty at A | The next kind: house, shop, works, hall |
| RESET | Puts the sample position back |
| TV type switch | Colour: yellow on black. Black and white: ink on paper |
| Left difficulty switch | B: scanlines. A: flicker |

Fire and SELECT are only here so every picture can be tried on any lot. SELECT does nothing to a lot nobody owns.

The top line is the sample game's numbers: the western town's money and people, the month, then the eastern town's people and money. The bottom line says what is under the cursor.

## How to read a lot

- **Whose it is.** The western town's lots are light, with the building dark. The eastern town's are dark, with the building light. So one town reads as a light mass and the other as buildings on bare ground.
- **What kind.** A house has a pointed roof. A shop is a box with a flat top. Works have a chimney at the left. A hall has battlements.
- **How big.** The building grows from a single dot (marked, not yet built) through three sizes.
- **Cut off from its hall.** Every other dot is missing, so the lot looks grey.
- **On a crossroads.** A dot in each corner of the lot.
- **Land nobody owns.** Plain is empty. Wood is trees. Water is ripples. A crossroads is a cross.

`python3 tools/board.py --show` prints every picture as text.

## What to look at

1. **Whose lot is it?** Light against dark is a strong difference on paper. Does it hold from across the room, and does it still read with the TV type switch at black and white, where the two are turned over?
2. **The kinds.** Can you tell a house, a shop, works and a hall apart without the table? Each is 5 dots by 5, which is very small. The small sizes of works and a hall are close.
3. **The sizes.** Three sizes in 5 dots by 5. Can you tell 2 from 3?
4. **Cut off.** Does grey read as "something is wrong here"?
5. **Crossroads.** The sample has all three built on, so none shows as a bare cross. Give one back to nobody with fire to see it. Are four corner dots enough to find one under a building?
6. **The cursor.** A ring round the lot, blinking. Is it easy to find on a light lot and on a dark one?
7. **Scanlines or flicker.** As in Lot & Block: scanlines is steady with a dark line under every row of dots, and flicker is solid and flickers.
8. **The size of the land.** 96 lots fill the picture. In the game a lot may change hands every two seconds. Can the eye follow that at this size?
9. **What is missing.** A lot just taken, a lot that is rallied, and a lot about to fall are not shown. Each would need a blink or a mark of its own.
10. **One colour.** The two towns could instead be two colours, with a display routine of its own, as Stake & Claim's second and third look tests tried. That is a second test, if this one does not read.

## How it is made

It is built on the lab kit, copied into [`../kit/`](../kit/). The kit gives the picture of 96 by 80 dots, the text, the frame and the 3E cartridge. This folder adds:

| File | What |
| --- | --- |
| `tools/board.py` | The lots' pictures as text drawings, the sample position (played by `../model/`), and the model the test compares with. `--show` prints every picture, `--board` the board |
| `src/rooms/board.inc` | The room: the cursor, fire and SELECT, drawing lots, the text |
| `src/cart_fixed.inc` | Three small routines that read and write the board and the picture in cartridge RAM |
| `tests/test_look.py` | Walks every lot, changes one, shows every picture, and compares the picture and the text with the model |

A lot is 8 dots wide, which is one byte of the picture, and 8 rows: eight bytes. So a lot is drawn by copying eight bytes, and the 12 by 8 land fills the kit's picture above its two lines of text exactly.

A lot is one byte: the size, the kind, the owner, and whether it is cut off. The board is 96 bytes in a RAM bank of the cartridge. The land under each lot does not change, so it is a table in ROM.

The cartridge is 32K of ROM in the 3E format, with 2K of its RAM in use: 1K for the picture and 96 bytes of another for the board.

## What has been checked

`make test` passes: 33 checks, 2,650 frames, every one 262 lines. Among them, the board is the model's dot for dot, and each of the 65 pictures a lot can show was put on a plain lot and on a crossroads and compared with the model. One screenshot was taken in the atari-2600 checker's emulator, with scanlines; that emulator reports a single frame of the wrong length at start-up, which the kit's own emulator does not. Nobody has looked at it in Stella, in the browser or on a console.
