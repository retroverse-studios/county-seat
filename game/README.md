# County Seat: the cartridge

The game itself, being built in stages. Each stage is checked against the Python version in [`../model/`](../model/) before the next is started.

```
make          build build/countyseat.bin (32K, 3E)
make run      play it in Stella
make test     play it against the Python version (several minutes)
make shot     a screenshot from a second emulator
```

In Stella, F2 is RESET (Fn+F2 on a Mac laptop) and F1 is SELECT.

## What it does so far

One player against the computer, or two players with a stick each.

![The title and options](shots/title.png)

**The title and options.** Stick up and down chooses a line, left and right changes it, fire or RESET starts the game. Fire on SETTINGS opens a second page.

| Line | Choices |
| --- | --- |
| Players | 1 PLAYER against the computer, or 2 PLAYERS |
| The computer rival | EASY, NORMAL or HARD |
| The years | LEAN YEARS, or BOOM YEARS, in which a town may be bigger before it pays for its size, so there is more money about and more halls fall |
| The land | Ten lands with names, or RANDOM, which is any of the 255 |
| SETTINGS | FOG OFF or ON, SOUND ON or OFF, the picture STRIPED or FILLED, and BACK |

![The settings](shots/settings.png)

**Fog.** In a one-player game, each of the rival's lots is drawn as a plain square, all but its halls, and its cursor is not shown. When the game ends every lot is shown as it is. Its money and its pointer under the board still show.

The ten lands were picked for what sets each apart: OLD COUNTY (the first land), OPEN PLAIN (the least wood and water), DEEP WOODS (the most wood), WETLANDS (the most water), GREAT LAKE (one lake between the towns), LONG WATER (a water seven lots wide), THE PONDS (many small waters), FAR TOWNS (the halls as far apart as they get), NEIGHBOURS (as near), and CROSSROADS (the three crossroads midway between the towns).

**Giving up.** Hold fire and pull the stick down for a second. The game stops and asks CONCEDE?, with the board hidden. Let go, and then down is yes and fire is no. With two players only the one who asked can answer, and the answers are in that town's colour. A game that was conceded goes to the other town, and has a report card, a replay and a QR code as any other has.

**After a game.** Fire brings a menu: REPORT CARD, THE TURN, REPLAY, QR CODE and NEW GAME. Up and down choose and fire takes it. Fire, or the stick to the left, comes back to the menu, and left from the menu is the board as it ended. NEW GAME is the title and options.

**The report card.** It says why the game was won (the hall, the crossroads, the land, houses, or the other town conceded) and four marks for a town: HOMES, TRADE, FIGHT and ROADS, each STRONG, GOOD, FAIR or WEAK. [The manual](../MANUAL.md) has what each counts.

**Turning Point Replay.** THE TURN says when the lead in people last changed hands and who took it or, if it never did, when the leading town pulled away most. REPLAY shows up to five of the boards the cartridge kept during the game, five months apart, round that month, one for each press of fire. Then the board as it ended.

![The report card](shots/card.png) ![The turn](shots/turn.png) ![A board shown again](shots/again.png)

**The report's QR code.** A phone pointed at it opens the game's [report page](https://reports.retroverse.studio/county-seat/): the game as the county paper, with who was ahead month by month, who held the crossroads, and the county at the turn and at the end. The code is 45 squares across and steady. The report is made on the console, from what the cartridge kept, and is all in the link: nothing is sent anywhere until the phone opens it, and then the part after the # stays in the browser. A long game does not all fit. The cartridge leaves out the sizes of the buildings first, then their kinds at the turn, then every other sample of the people, then the board at the turn, and the report says what is missing. The code takes about five seconds to settle.

**Sound.** The title has a tune. In a game: a tap when you mark a lot, a low note when you cannot, a rising note when you take a lot and a falling one when you lose one (with two players, one sound for either), a rumble when a hall falls, and a few notes at the end, which go down if the computer won. The clock ticks as each month starts. In the last 30 seconds it ticks twice a month and the time bar flashes red; in the last 10 it ticks four times. The computer's own marks make no sound.

**In the game.**

| Control | What it does |
| --- | --- |
| Stick | Moves your cursor a lot at a time |
| Fire, pressed and let go | Marks the lot for the tool the pointer is on |
| Fire held, with left or right | Chooses the tool: house, shop, works, hall |
| Fire held and the stick down, for a second | Asks whether you concede |
| RESET | The same game again, on the same land |
| SELECT | Back to the title and options |
| TV type switch | Colour, or black and white |
| Left difficulty | A: a filled picture, as the setting does (see the colour look test) |

The first player is yellow, with bars at the bottom left and a whole white cursor. The second is blue, with bars at the bottom right and a broken white cursor. Each player's pointer on the tools is drawn as their cursor is: a white line over the picture and one under it, whole or broken, flashing with the cursor. Yellow's hall is always the one further left.

A month is two seconds. Each month the towns are paid, marked lots are built on and buildings grow, and lots change hands along the border. The game ends after 150 months, or when a town loses its last hall. Words then come up over the middle of the board, PLAYER 1 WINS, PLAYER 2 WINS or DRAW, in white, and the time bar and the lines round the words turn the winner's colour.

![A frame of the game](shots/game.png)

![The end of a game](shots/end.png)

The second picture is from a build that ends after four months, made to look at the words.

## How it is built

| Part | Where |
| --- | --- |
| The frame and the sticks | The lab kit, [`../kit/`](../kit/) |
| The picture | A display routine of its own, from the colour look test: [`../colour-test/TECHNIQUE.md`](../colour-test/TECHNIQUE.md) |
| The title | Its own display routine: the name in playfield blocks with a colour to each TV line, and the options in small letters made of the two sprites, each shown three times, as Stake & Claim's title does it |
| The lands | 255 of them ready drawn in ROM, 24 bytes each. Land n is the Python version's land n. The Python version draws about 27 lands for each one it keeps, which a 2600 has no time for |
| The game's memory | 1K of the cartridge's RAM: a byte for each lot, three times over |
| What is kept for after the game | 12K more of the cartridge's RAM: the lead in people each month, each town's people and the lots it had taken every fifth month, and the board then, three boards to a 1K bank |
| The report | `src/pack.inc` packs it, five bits to a letter, and begins again with more left out if it is too long. `src/message.inc` makes it a QR code's message and works out the correction. `src/code.inc` lays the squares and shows them. [`tools/report.py`](tools/report.py) says what a report holds; it and `tools/send.py` make the same report and code in Python |
| A month's sums | `src/month.inc`, done a piece at a time over 7 to 33 frames. A lot marked while they run is marked when they end |

## What was checked, and what was not

`make test` drives the cartridge with the sticks and buttons in a cycle-exact model of the console's processor, gives the Python version the same moves, and compares the cartridge's memory with it.

- The 255 lands in the ROM are the Python version's.
- The computer rival, given 36 positions, chose the lot and the kind that its Python version chose. Three whole games were played against it, one at each level, with a computer player from the Python version on the first stick: every month agreed, and every mark it made was one the rules allow.
- Three whole games, a computer player from the Python version on each stick: after every month, every lot, both towns' money, halls and people were the same, and the same town won. Two ran the 150 months to the clock and one ended in month 58 when a hall fell. 946 months and 1,274 marked lots in all, with the games against the rival.
- 665 moves in four part-played games covered each kind of mark and each kind of refusal.
- The picture's bytes and the bars' bytes were compared with the Python version at the start, every ten months, and at the end, with the words that say who won.
- All 137,940 frames were 262 lines, and no work ran past its time.

Not checked: a drawn game. The picture was compared as bytes in memory; two frames from a second emulator were looked at. The second emulator reports one frame of 260 lines at frame 51 of every ROM built on the kit, whatever the ROM is doing; the first reports none.

The title and options are checked by what the cartridge holds (the line chosen, the words each line is to show, the land a game starts on) over 520 pushes of the stick, SELECT and fire, on both pages. Fog's picture is compared with the Python version's, byte for byte. Its picture is not compared by a program; one frame from a second emulator was looked at.

The report card is checked after each of the six whole games: its five lines and the lots each town took are the Python version's. So are the lead kept for each month, the boards kept every fifth month, the second page's lines and the boards chosen to show again. Each board shown again is compared with the Python version's picture of that month, and the last with the game as it ended.

The boards go in the 3E board's 1K RAM banks up to the sixteenth. In a game's first month the cartridge looks for them. If they are not there it keeps no boards, and the card and the turn still show. A test gives it a pretend cartridge with 8 banks to check that.

The report is checked by `tests/test_report.py`. After five whole games what the cartridge kept is the model's, and its report and every square of its code are the ones the Python makes. So are those of 60 more games put into the cartridge's memory as they ended, 12 of them made up by chance to be as untidy as a game can be. The code's screen is left by fire, by the stick, by SELECT and by RESET at different moments. A code drawn by a second emulator was read by a QR reader, and its link opened the right game on the report page.

Conceding is checked there too. Each player asks at nine moments of a month: it comes after a second and no sooner, waits, cannot be answered by the hold that asked or by the other player, and after "no" the game is as it was. Four conceded games, one of them against the rival, are followed through the card, the turn, the replay, the code and NEW GAME. The words over the last board are white on both kinds of picture, and the rest of the board keeps the towns' colours.

Still to build: a choice of game length, and closer levels for the rival.

The sounds are checked as numbers sent to the sound chip: each note of the title's tune, each sound's length and tone, the tick, and silence with SOUND OFF. A program cannot say how they sound.
