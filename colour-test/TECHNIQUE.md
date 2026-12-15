# How the colour board is drawn

This page is for someone who wants to use the same screen in another game, such as a turn-based one. It says what the method is, what it costs, what was tried and dropped, and how to change it for a board of another size. [`README.md`](README.md) says what the test shows and how to play it.

Everything here was worked out on this test, County Seat's colour look test: a land of 10 lots by 8, two towns, no text. The sources are short and are the real reference:

| File | What to read it for |
| --- | --- |
| [`src/cart_fixed.inc`](src/cart_fixed.inc) | `ColKernel`, the display routine, and `PutLot`, which writes a lot into the table it reads |
| [`src/rooms/board.inc`](src/rooms/board.inc) | `BoardDraw` and `BoardPlace`: turning a lot into its bits. `BoardSwitches`: the colours |
| [`tools/colour.py`](tools/colour.py) | The pictures as text, the model of the screen, and the bars |
| [`tools/shot_check.py`](tools/shot_check.py) | Comparing a real picture with the model |
| [`tests/test_colour.py`](tests/test_colour.py) | The checks |

## The screen in one paragraph

The whole screen is drawn with the playfield: 40 blocks across, each 4 colour clocks wide. No sprites are used. A lot is 4 blocks wide (3 of picture and 1 dark) and 16 TV lines tall. The playfield has one colour on a TV line, so the lines take turns: one line draws the first player's lots in the first colour, the next line draws the second player's lots in the second colour. The bars above and below the board use the playfield's score mode, which colours the left half of a line with one player's colour and the right half with the other's.

## The limits that shaped it

These are the console's, and any game using this screen has the same ones.

1. **One playfield colour on a line.** The colour can be changed part-way along a line, but a store takes time. Stake & Claim's own colour test changed the background 8 times a line for 8 squares of 20 colour clocks. At 10 lots of 16 colour clocks there is not time for that and the rest of the line's work. Taking turns by line avoids the problem.
2. **A playfield block is 4 colour clocks wide and can be any height.** That is wide and short next to a TV line, so pictures made of blocks 2 lines tall look squat.
3. **The playfield is 3 bytes shown twice.** To show 40 different blocks, the routine stores PF0, PF1 and PF2 for the left half, then stores them again for the right half after the beam has passed each one's left showing and before its right. The stores must end inside these windows (cycles of the line, from this routine): PF0 before 22, PF1 before 28, PF2 before 38; then PF0 between 28 and 49, PF1 between 39 and 54, PF2 between 50 and 65. `DLINE` ends its stores at 13, 20, 27, 34, 41 and 52.
4. **The bit order differs.** PF0 shows bits 4 to 7, left to right. PF1 shows bits 7 down to 0. PF2 shows bits 0 to 7. So a lot's 4 blocks are stored forwards in some columns and backwards in others, in the high or the low half of a byte. `COL_REG`, `COL_REV` and `COL_HIGH` in `tools/colour.py` are the table for 10 columns.
5. **Sprites cannot give a letter to every lot.** Each of the two players can be shown at most three times on a line. Ten different letters on a line would need the two sets to take turns frame by frame, which flickers. That is why the pictures are playfield blocks.

## What a line reads

`ColKernel` has no time to work anything out. Every line it reads six bytes from a table in cartridge RAM and stores them. The table is 768 bytes: 2 players, 6 playfield bytes, 64 rows (8 rows for each of 8 rows of lots). One row of lots is 16 TV lines:

| Lines | What | Colour |
| --- | --- | --- |
| 1 | The cursor's bar | White |
| 10 | The picture: 5 rows of blocks, each a first-player line and a second-player line | The two players' |
| 1 | A mark under a special lot (here, a crossroads) | White |
| 2 | Spare (it was a size bar; dark now) | |
| 1 | The cursor's bar again | White |
| 1 | Dark | |

Land nobody owns is written into both players' rows, so it shows in both colours at once. This is the weakest part of the picture.

When a lot changes, `BoardDraw` builds its 16 bytes and `PutLot` writes them into the table, keeping the other lot that shares each byte. That takes under 46 timer ticks (of 64 cycles) for both copies of the table. The work is done while the picture is off, one or two lots a frame, so drawing the whole board of 80 lots takes a second or two. A turn-based game has that time; a real-time one must only redraw what changed.

The table has to be in RAM the routine can read while it runs. Here that is a RAM bank of the 3E cartridge, with the routine in the fixed slice of the ROM. The console's own 128 bytes are far too few.

## Striped or filled

Because the lines take turns, a picture is lit on every other line. Two choices, on a switch in the test:

- **Striped.** Steady. Dark lines between the lit ones.
- **Filled.** Every other frame the two players change lines, so each picture is lit on every line, half the time. It shimmers. It needs a second copy of the table with the players' rows changed over (`RAM_DL2`), and the two colour variables changed over on those frames.

A mistake to avoid: anything else on the screen that uses the same two colour variables will change over too, and blend to white. The bars have their own (`hudW`, `hudE`).

## The bars

Above the board, a thin white bar for time left. Below it, with the playfield in score mode (`CTRLPF` bit 1), a bar from the middle towards the player who is ahead, and for each player four pictures of what can be bought, a money bar under them that fills the space under each picture as the money reaches its price, and a mark above the one the button builds. Each bar is one row of six bytes shown for a number of lines (`hud.inc`, made by `tools/colour.py`). In this test they are fixed numbers in ROM. A game would keep them in RAM and rewrite them when a number changes.

Score mode gives two colours on a line for nothing, but the colours belong to the halves of the screen: left is one player's, right is the other's. A bar cannot cross the middle and keep its colour. That is why the lead bar grows outwards from the middle.

## On the lab kit

The test is built on the lab kit in [`../kit/`](../kit/), which gives the frame, the controls and the timing. The kit lets a room draw the top 128 lines itself and then draws two lines of text. This test draws everything and uses none of the kit's text:

- The routine is in the **fixed slice** (`cart_fixed.inc`), not the room's slice, so that it can put a RAM bank in the window and read it. The kit's notes say a room's routine cannot read cartridge RAM; that is true only of one in the room's own slice.
- It is entered in the dark line before the picture, draws **159 lines**, and jumps to the kit's `HiEnd` in the 159th. `HiEnd` ends that line and the kit draws one more, dark. Jumping in the 160th gives frames of 263 lines.
- It uses no sprites, so it leaves the kit's players alone. Before `HiEnd` it puts back `CTRLPF`, `COLUPF`, `COLUP0` and `COLUP1`, and leaves the playfield dark.
- 4 lines above the board, 128 of board, 27 below.

One more mistake to avoid: a branch or jump between two sections of the routine can use up the end of a line, so the next `sta WSYNC` lands in the following line and the frame grows by one. Where that happened here (going from the top bar to the board) the routine now takes a dark line on purpose.

## Changing it for another board

The numbers that can move:

| Lots across | Blocks a lot | Picture | Note |
| --- | --- | --- | --- |
| 10 | 4 | 3 wide, 1 dark | This test |
| 8 | 5 | 4 wide, 1 dark | A wider picture. 4 blocks gives room for a clearer shape or letter |
| 13 | 3 | 2 wide, 1 dark | Too narrow for a picture |
| 20 | 2 | 1 wide, 1 dark | A coloured block only |

Down the screen, 128 lines hold 8 rows of 16 lines or 6 rows of 21. With 6 rows there is room for a sixth row of blocks in the picture, or for blocks 3 lines tall on some rows, or a spare line or two between rows. The total must stay 159 lines if the kit is used this way.

For a board of 8 by 6 (Stake & Claim's), a lot would be 5 blocks by about 21 lines. The column table changes (a lot no longer starts on a half-byte, so some lots span two playfield bytes, and `PutLot` must write two bytes for them). The table of rows grows or shrinks with the lines in a lot.

Things a turn-based game might want that this test does not have:

- **More than two owners, or land not yet seen.** Each extra colour needs its own turn of lines, so pictures get dimmer: lit one line in three with three colours. A third colour for land nobody owns was offered here and turned down for that reason. Land not yet seen could be a pattern in both colours, or simply dark.
- **Numbers.** There is no text on this screen. A number would be a bar, or a few sprite digits on a line of their own (two or three a line with no flicker), or the kit's two lines of text kept under a shorter board.
- **A black-and-white setting.** With the TV type switch at black and white the two colours become light and dim. That works, but land nobody owns then looks like the first player's.

## What was tried and dropped

| Tried | Why it was dropped |
| --- | --- |
| A coloured square behind each letter | Needs the letters to be sprites, ten on a line, which flicker |
| A bar under each picture for its size | Read as the bottom edge of a box. The pictures now grow instead |
| Letters H, S, W for the kinds | Still there on a switch. H and W are close at 3 blocks by 5 |
| Two lines of text under the board | Small beside the chunky board, and most of it repeated what the picture says |
| A money bar with bumps at the prices, and letters over the bumps | Sprites can be repeated on a line no closer than 16 colour clocks, and the bumps were 8 to 12 apart. The pictures over the bar now do the job |
| A bar for each player's total | Could not show a close game. A single bar for the lead can |

## What has been checked

The 29 checks in `tests/test_colour.py` run the ROM in the kit's cycle-exact 6507 and compare the table of 768 bytes, both copies, with the model for every picture in every column; every frame is 262 lines. The kit's 6507 draws no picture, so `make shot` plays the ROM in a second emulator and compares one frame with the model: all 160 lines match, block for block. The filled choice has not been compared as a picture. Michael has run the test in Stella and chose this screen over the one-colour one; it has not been on a console.
