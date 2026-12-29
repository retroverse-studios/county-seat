# County Seat

A real-time strategy game for the **Atari 2600**, in the making. Two rival towns grow towards each other on one screen. You command nobody: you mark lots for houses, shops and works, the town builds on them by itself, and where the towns meet the stronger takes lots from the weaker. The rival is the computer or a second player, and a game takes about five minutes. No ARM chip in the cartridge.

**The page:** https://county-seat.retroverse.studio/

![Two prairie towns either side of a river](site/assets/hero.jpg)

**Status, 2026-12-29:** a brief, the rules in Python, which can be played at the keyboard, two look tests (ROMs that only draw the board), and a build of the cartridge in [`game/`](game/): a title with options, and a whole game for one player against a computer rival or for two players. A player can concede. After a game there is a report card, the Turning Point Replay, and a QR code that opens [a report of the game](https://reports.retroverse.studio/county-seat/) on a phone. The rules are on their third set, tuned with computer players over more than 100,000 simulated games. I played the first two-player build and asked for the changes listed in [`MAKING-OF.md`](MAKING-OF.md). Every number in the rules is still a guess until the game has been played a good deal more.

## Read

| File | What |
| --- | --- |
| [`MAKING-OF.md`](MAKING-OF.md) | How the game is being made, in order: what was tried, what was turned down and why |
| [`BRIEF.md`](BRIEF.md) | The idea, what is settled and why, and the open questions |
| [`model/README.md`](model/README.md) | The rules in Python, every number, and what the trials between computer players found |
| [`MANUAL.md`](MANUAL.md) | The manual. [`COMIC.md`](COMIC.md) has the words of the pack-in comic |
| [*Eight Counties*](https://county-seat.retroverse.studio/eight-counties.html) | A book of tactics and strategy from eight simulated games. `site/eight-counties.*` are made by `tools/county_study.py` and `tools/eightcounties.py` in the [reports](https://github.com/retroverse-studios/reports) repo; do not edit them here |
| [`tabletop/`](tabletop/) | The game as a board game for two, to print on card or on a 3D printer |
| [`game/`](game/) | The cartridge, being built in stages. A title with options, then one player against a computer rival, or two players, for a whole game |
| [`look-test/`](look-test/) | A ROM that only draws the board, made to see whether the picture can be read. `make run` plays it in Stella |
| [`colour-test/`](colour-test/) | The same in colour: 10 lots by 8, the full width of the screen, a letter for each lot |
| [`colour-test/TECHNIQUE.md`](colour-test/TECHNIQUE.md) | How the colour screen is drawn, its limits, and how to change it for another board |
| [`kit/KIT.md`](kit/KIT.md) | The lab kit the look test is built on, copied in |
| [`PRIOR-ART.md`](PRIOR-ART.md) | The games this one learns from, their makers, and the writing on balance that was read |
| [`art/README.md`](art/README.md) | The painting and how it was made |
| [`site/`](site/) | The web page, published to GitHub Pages. `python3 tools/check_page.py` opens it in Chrome with no window and saves a picture |
| [`pages/`](pages/) | Which documents become pages of the site, and their template. `node ../landing-kit/pages.mjs` remakes them (the manual's PDF too) from the [landing kit](https://github.com/retroverse-studios/landing-kit) |
| [`AI-USE.md`](AI-USE.md) | Which parts generative AI models made, what Michael did, and how the work is checked |

## Try it

It needs Python 3 and a terminal window of at least 50 by 12 characters.

```
cd model
python3 play.py                      you against the computer
python3 play.py --watch spread bank  two computer players
python3 test_model.py                the checks
```

Arrow keys move the cursor, space marks a lot, T changes the tool, Q leaves. [`model/README.md`](model/README.md) has the rest.

## Related

- [Lot & Block](https://github.com/retroverse-studios/lot-and-block): the city builder whose lots this game borrows.
- [Stake & Claim](https://github.com/retroverse-studios/stake-and-claim): a turn-based strategy game for the same console, with a rival.

## Who made this, and how

I have followed the Atari 2600 scene for years, mostly from the edges, and I am not an expert on this machine or on game design. The people credited in [`PRIOR-ART.md`](PRIOR-ART.md) are.

Working with generative AI models lets me make things I could not make on my own. The brief, the other documents, the Python code and its checks, the look tests' assembly, the web page and the painting were made by generative AI models under my direction. I chose what the game is and which way to go at each turn, and I check the work by playing it. I do not review the code line by line; automated checks do that job. [`AI-USE.md`](AI-USE.md) says which parts the models made and how the work is checked. [`MAKING-OF.md`](MAKING-OF.md) tells the order it happened in.

## Licence

Code under the MIT licence ([`LICENSE`](LICENSE)). Documents and pictures under CC BY-NC-SA 4.0 ([`LICENSE-DOCS`](LICENSE-DOCS)).
