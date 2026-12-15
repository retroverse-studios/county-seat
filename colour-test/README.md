# The colour look test

The second ROM. Like the [first](../look-test/), it is here to be looked at and is not the game. It tries a different picture: colour, the whole width of the screen, and one big letter for each lot.

The land here is **10 lots by 8**, where the rules so far use 12 by 8. Ten is what fills the screen: a lot is 16 colour clocks wide and the 2600's picture is 160.

![The board in colour](shots/board-colour.png)

How the screen is drawn, and how to change it for another game, is in [`TECHNIQUE.md`](TECHNIQUE.md).

## Play it

```
make          build build/colourboard.bin
make run      play it in Stella
make test     check it against the model
make shot     save a screenshot and compare it with the model
```

Needs `dasm`, Python 3 and, to play, Stella. `make shot` also needs Node and Python's Pillow. In Stella, F2 is RESET and F1 is SELECT (on a Mac laptop, hold Fn too). The arrow keys are the stick and the space bar is fire.

| Control | What it does |
| --- | --- |
| Stick | Moves the cursor a lot at a time. Hold it to keep moving |
| Fire | Gives the lot to the next owner: nobody, the western town, the eastern town |
| SELECT | The next size: marked, 1, 2, 3, then 3 and cut off. After that the next kind, marked: house, shop, works, hall |
| Right difficulty switch | B: pictures. A: letters. The board goes dark for a moment while it is drawn again |
| RESET | Puts the sample position back |
| TV type switch | Colour: yellow and blue. Black and white: light and dim |
| Left difficulty switch | B: striped letters, steady. A: filled letters, which shimmer |

## How to read a lot

- **Whose it is.** The western town is yellow and the eastern town is blue.
- **What kind, as pictures.** A house has a pointed roof and a door. A shop has a flat roof. Works have a chimney at the left. A hall has battlements. The building grows through three sizes.
- **What kind, as letters.** H is a house, S is a shop, W is works. A hall is a block with battlements. A letter does not show the size.
- **Marked.** A lot that is marked and not yet built is a single block. (An earlier version had a bar under the letter for the size; it read as the bottom edge of a box and was taken out.)
- **Cut off from its hall.** Only every other row of the letter is drawn, and it looks broken.
- **On a crossroads.** A white line under the letter.
- **Land nobody owns.** Plain is empty. Wood, water and a bare crossroads are small shapes in both colours at once.
- **The cursor.** A white bar above the lot and another below, blinking.

`python3 tools/colour.py --show` prints every picture as text.

## The bars

There is no text. The towns' bars are in their colours: the western town's on the left half of the screen and the eastern town's on the right.

- **Time left.** The thin white bar above the board. It is the full width at the start and shrinks from both ends to the middle.
- **Who is ahead.** The thick bar under the board. It starts in the middle and grows towards the side of the town with more people, a block for every 2 people of lead. When time runs out the town with more people wins. (A version with a bar for each town's people, a block for 5, could not show a close game.)
- **What you can buy.** Four pictures for each town, from the screen's edge inwards: a house, a shop, works and a hall. The bar under them is the town's money. It fills the space under a picture as the money climbs to that picture's price ($3, $5, $8, $30), so when the bar has passed under a picture, the town can pay for it. A picture the town cannot pay for is drawn broken, every other row only, as a lot that is cut off is on the board. In the sample that is the eastern town's hall.
- **What fire builds.** A single block above one of the four pictures, pointing at it. (It was a bar 3 blocks wide, which looked like a second money bar.)

An earlier version had a plain money bar with bumps at the three prices and a separate picture for what fire builds. Small letters over the bumps were looked at: Last Spur's compass does that with sprites, four letters to a line and far apart, and the bumps here are too close together for the console to place letters on them.

In this test the bars do not change: they are the sample game's numbers. Earlier versions had two lines of text here, with the lot's grid name, kind, size and owner; the picture already says those.

## Why it looks striped

The 2600's playfield, the blocks the letters are made of, can have only one colour on a TV line. Two towns' lots sit side by side on the same line. So the lines take turns: one line draws the western town's lots in yellow, and the next draws the eastern town's in blue. Each letter is therefore lit on every other line. The picture is steady and does not flicker.

A coloured square with a letter inside it, for every lot, was the first idea. On this console it would need ten separate letters across one line, drawn with the two movable objects, and those would have to flicker. The striped letters need no flicker.

**Filled letters** are the other choice, on the left difficulty switch. Every other frame the two towns change lines, so each letter is lit on every line, but only half the time. The dark lines between the stripes go, and the picture shimmers instead. How strongly depends on the screen: Stella's phosphor setting (Options, Game Properties, Emulation) blends the two frames.

## What to look at

1. **Yellow against blue.** Can you see at a glance where each town's land ends?
2. **H, S and W.** The letters are 3 blocks by 5. H and W are close. Would another letter or a shape serve better for works?
3. **Pictures or letters.** Flip the right difficulty switch. A picture is 3 blocks by 5 and a block is wide and short, so the buildings are squat. Can you tell the four kinds apart, and the three sizes?
4. **Striped or filled.** Flip the left difficulty switch. Which reads better, on a television and in Stella?
5. **Cut off.** Does a broken letter say "something is wrong here"?
6. **Land nobody owns.** The two-colour shapes are the weakest part. Do they read as land, or as a third town?
7. **The crossroads line.** Is one white line enough to find the three crossroads?
8. **The cursor.** Two white bars. Easy to find?
8a. **The bars.** Can you read who is ahead, what you can afford, what fire builds and how long is left, without words? Is anything missing that you would need to decide a move?
9. **10 by 8.** Does a land of 80 lots look like enough?
10. **Against the one-colour test.** Which would you rather play on?

## How it is made

It is built on the lab kit in [`../kit/`](../kit/), which gives the frame and the controls. The board's 128 TV lines and the lines of bars above and under it are drawn by a routine of this cartridge's own, `ColKernel` in `src/cart_fixed.inc`.

The playfield is 40 blocks across, set by three bytes that the console shows twice on a line. The routine stores those three bytes for the left half, then stores three more for the right half after the beam has passed the left. All six come from a table in cartridge RAM: 768 bytes, for 2 towns, 6 bytes and 64 rows. When a lot changes, the room rewrites that lot's 4 bits in 16 of them. A second copy, in another bank, has the two towns' lines changed over, for the filled letters.

| File | What |
| --- | --- |
| `tools/colour.py` | The letters as text drawings, the sample position (played by `../model/` at 10 lots wide), and the model the test compares with |
| `src/cart_fixed.inc` | `ColKernel`, and the routines that write a lot into cartridge RAM |
| `src/rooms/board.inc` | The room: the cursor, fire and SELECT, placing a lot's blocks |
| `tests/test_colour.py` | Walks every lot, changes one, puts every picture in every column, and compares the 768 bytes with the model |
| `tools/shot_check.py` | Compares a screenshot with the model, block by block |

The model's land is 12 lots wide unless `COUNTY_SEAT_W` says otherwise; `tools/colour.py` sets it to 10. The rules have not been tuned at 10 wide. The sample is one game between two of the model's players, chosen because it was even.

## What has been checked

`make test` passes: 29 checks, 3,472 frames, every one 262 lines. The 768 bytes the display routine reads are the model's, and each of the 65 pictures a lot can have was put in each of the ten columns and on a crossroads. The filled choice is checked only as far as the two copies of the bytes and the two colours taking turns; no picture of it has been compared. The kit's 6507 draws no picture, so `make shot` plays the ROM in the atari-2600 checker's emulator and compares one frame with the model: all 160 lines, the board and the bars, match, block for block. The letters were compared the same way before the pictures were added. That emulator reports a single frame of the wrong length at start-up, which the kit's own does not. Nobody has looked at it in Stella, in the browser or on a console.
