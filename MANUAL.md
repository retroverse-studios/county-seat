# County Seat: the manual

A real-time strategy game for the Atari 2600, for one player against the computer or for two players. This manual is for the build that is on [the game's page](https://county-seat.retroverse.studio/). The game is still being made, and its prices and rules may change.

## The story

In the American West, rival towns fought to be named the seat of their county. The town with more people had the stronger claim. Two towns start here with one hall each, on land drawn by chance. You have five minutes.

## How you win

- When the clock runs out, the town with more people wins.
- Take the rival's last hall and you win at once.

Only houses hold people: one for each size, up to three. A crossroads with anything built on it counts as four more.

## The title and the settings

Move the stick up and down to choose a line. Move it left and right to change the line. Press fire, or RESET, to start.

| Line | Choices |
| --- | --- |
| Players | 1 PLAYER against the computer, or 2 PLAYERS |
| The rival | EASY, NORMAL or HARD |
| The years | LEAN YEARS or BOOM YEARS. In boom years a town can be bigger before it pays for its size, so there is more money about |
| The land | One of ten lands with names, or RANDOM for any of 255 |
| SETTINGS | Press fire here for the second page |

The settings page:

| Line | Choices |
| --- | --- |
| Fog | FOG OFF or FOG ON. With fog on, in a one-player game, each of the rival's lots is a plain square. You see where it is and not what is on it. Its halls still show |
| Sound | SOUND ON or SOUND OFF |
| The picture | STRIPED or FILLED. Filled lights every line of the picture by drawing the two towns on alternate frames. Some televisions show that as a flicker; use striped on those |
| BACK | Press fire here for the first page |

The ten lands: OLD COUNTY, OPEN PLAIN, DEEP WOODS, WETLANDS, GREAT LAKE, LONG WATER, THE PONDS, FAR TOWNS, NEIGHBOURS and CROSSROADS.

## The controls

| Control | What it does |
| --- | --- |
| Stick | Moves your cursor one lot at a time |
| Fire, pressed and let go | Marks the lot for the tool your pointer is on |
| Fire held, with left or right | Moves your pointer along the tools: house, shop, works, hall |
| RESET | The same game again, on the same land |
| SELECT | Back to the title |
| TV type switch | Colour, or black and white |
| Left difficulty switch | A: a filled picture, as the setting does |

In a two-player game the second player uses the second joystick.

## The screen

- **The board** is 10 lots by 8. The first player's town is yellow and the second town is blue. Your cursor is a white line above and below a lot: whole for the first player, broken for the second.
- **The buildings.** A pointed roof is a house, a flat roof is a shop, a chimney is a works, and battlements are a hall. A building grows through three sizes.
- **The white bar at the top** is the time left.
- **Under the board** are bars for who is ahead and for each town's money, and the four tools. The white lines above and below a tool are your pointer.

## What you can build

You can mark an empty lot that touches your hall or one of your built houses. The town then builds on it by itself. Water cannot be marked. Wood costs $2 more.

| Tool | Price | What it is for | Beats |
| --- | --- | --- | --- |
| House | $3 | People. Only a house lets you mark the lots beside it | Shops |
| Shop | $5 | $1 a month. Four shops at most pay, and a town needs three houses for each one | Works |
| Works | $8 | Strength in attack. It holds nobody and earns nothing | Houses |
| Hall | $30 | A second hall, on a full-size house of yours. Two halls at most |  |

Each town starts with $12. A hall pays $2 a month, and so does a crossroads you have built on.

**A rally.** Mark a built lot of yours for the kind it already is. You pay its price again, and for six seconds it is stronger.

**The price of size.** A town pays $1 a month for every four built lots over 12 (over 16 in boom years). A town that cannot pay is left with nothing, and nothing in it grows that month.

## The border

There are no soldiers. Every two seconds the game looks at each lot. It adds up the strength of the lot and of its own town's lots round it, and the strength of the rival's lots round it. If the rival's side is greater, the lot changes hands.

- A lot's strength is its size.
- A lot counts double against the kind it beats: houses beat shops, shops beat works, works beat houses.
- A lot with no chain of its town's lots back to a hall has no strength. Take one lot and you can cut off many.
- A taken lot cannot change hands again for six seconds.
- A taken hall is pulled down. Lose your only hall and you lose the game.

Two rules help the town that is behind: the price of size, and that buildings in the town with fewer people grow twice as fast.

## A way to start

1. Build houses out from your hall, towards the nearest crossroads.
2. After three houses, build a shop. Money comes from shops.
3. Where your town meets the rival's houses, build works.
4. Keep a chain of lots back to your hall, and look for a gap in the rival's chain.

## About this cartridge

County Seat is a RetroVerse Studios game, made with the help of generative AI models under the direction of Michael Borck. The models wrote the rules, the code, the tests and this manual. Michael chose what the game is, plays each build, and asks for the changes. [`AI-USE.md`](AI-USE.md) has the full account, and [`MAKING-OF.md`](MAKING-OF.md) tells how the game came about and what went wrong on the way.

The game learns from the strategy games that came before it; [`PRIOR-ART.md`](PRIOR-ART.md) names them. The people of the Atari 2600 scene worked out the methods this cartridge uses.

More games are at https://2600.retroverse.studio/, with https://worlds.retroverse.studio/ and the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/county-seat/issues) or send a pull request.
