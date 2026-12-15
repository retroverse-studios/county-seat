# County Seat, a brief

A real-time strategy game for the Atari 2600. Two towns are founded in opposite corners of one small piece of land and grow towards each other. You do not command anyone. You mark lots, the town builds on them by itself, and where the two towns meet, the stronger one takes lots from the weaker. The rival is the computer or a second player. The whole land is on one screen, and a game takes about five minutes.

**Status, 2026-12-14:** this brief and the rules in Python (`model/`), which can be played at the keyboard against the computer or by two people, with three computer players, a tournament and checks. Michael watched the computer's players in the first model and found the late game dull and money of little use. Three sets of rules later the same day, the model has kinds of lot that beat each other, supply lines, crossroads, chance starts, a second hall, three game lengths and a replay of the turning point. Players bred by self-play showed the main fault, which Michael had suspected: between good players the town ahead a third of the way through won more than four games in five. Two rules for the town behind bring that to about two in three: money buys a lot a short rally, and the town with fewer people grows faster. Shops were then too good; now four at most pay, and each needs three houses, which leaves the three computer plans level. Town charters were tried and dropped. See "What the model found". Michael has not yet played these rules. A first look test, a ROM that only draws the board, is in `look-test/`; no game cartridge exists. How it got here, with what was tried and dropped, is in [`MAKING-OF.md`](MAKING-OF.md).

The name is County Seat, chosen 2026-12-14. In the American West, rival towns fought to be named the seat of their county, mostly at the ballot box, so the town with more people had the stronger claim. Kansas had many such fights in the 1880s. A web search on 2026-12-14 found no game called County Seat; see [`PRIOR-ART.md`](PRIOR-ART.md).

## Where it came from

Michael asked on 2026-12-14 whether Lot & Block could become a game of rivals: first one player against the computer, then two players, with strategies to choose between, simple enough to play quickly, perhaps on a small playfield.

## What is settled

| Choice | Reason |
| --- | --- |
| Rivals compete on a Lot & Block kind of land | His idea, 2026-12-14 |
| One player against the computer, and two players | The same day. He asked for the computer first |
| Simple, and quick to play | The same day |
| The name County Seat | He chose it the same day, from six |
| The rules are tried in Python before any cartridge code | The same day |
| Kinds of lot beat each other in a ring | His idea, the same day, after watching the first model: "could this be a mini ring". Built in the model as works beat houses, houses beat shops, shops beat works |
| Halls start in places drawn by chance, some distance apart. A river or lake between them is distance enough | The same day. He did not want mirrored corners every game |
| Supply lines and resource lots are tried in the model | The same day. Both are in the second rules |
| A town can found a second hall where it chooses. It starts weaker than the first. Losing one hall does not lose the game; losing both does | The same day. Built in the model: $30, on a full-size house |
| A long game is offered beside the standard one, with ready-made settings and a custom one that lets the player change some or all of them | The same day. The model has quick, standard and long (3, 5 and 10 minutes) and `--set` for any rule |
| The easy rival is stubborn: it does not answer what the player builds | 2026-12-14. He suggested stubborn players as a setting or as part of easy, normal and hard. In the model |
| No town charters. A town is not locked into one way of playing by a choice made before the game | The same day. He asked for charters to be tried, worried that they lock a player in, and agreed to drop them |
| The rules are tuned by simulation, with players bred by self-play, and the measure is whether the late game is still open | The same day: "me playing one or two games won't really cut it" |
| Against the computer, the rival's lots can be hidden: you see where they are and not what they are. It is an option, or part of a hard or extreme level | The same day. The model has it as `--hidden` |
| No ARM chip | The rule for every cartridge here |
| No credit or AI line inside the cartridge | The rule for every cartridge here |

Everything below this line is a proposal. Where the model has changed a proposal, "What the model found" says so; the rules as they now stand are in [`model/README.md`](model/README.md).

## Why there are no units

A strategy game in real time usually has soldiers to pick and send. The 2600 has one stick and one button for each player, so picking some of many figures and sending them somewhere is slow and awkward. The machine can also draw only two detailed sprites on a line without flicker.

So this game has no figures. The lots are the army. What you choose is what to build and where, and the border does the fighting. Lot & Block already has lots that are built on by themselves, which is most of what this needs.

## The land

One screen, with no scrolling. Two players share one television, so both must see the whole land all the time. A world of many screens, as in Lot & Block, or of rooms, as in Dot & Dash, works for one player only.

The land is 10 lots across by 8 down, 80 lots, since 2026-12-15: that is what fills the screen in the colour look test. It was first proposed as Lot & Block's block, 12 by 8. Each town starts with a town hall. Some lots are water or wood.

The first proposal put the halls in opposite corners, on land laid out the same for both sides. The model now puts them down by chance, apart, on land that gives each a fair share.

A smaller land (8 by 6, as in Stake & Claim) is a shorter, sharper game. The model can try both.

## What you do

| Control | What it does |
| --- | --- |
| Stick | Moves your cursor a lot at a time |
| Fire | Marks the lot for the tool shown |
| Fire held, with left or right | Chooses the tool |

These are Lot & Block's controls. There are three tools:

| Tool | What the lot does once built |
| --- | --- |
| Houses | Cheap. Lets you mark the lots beside it, so houses are how a town spreads |
| Works | Dear. Makes your lots around it harder to take, and the rival's lots beside it easier |
| Shops | Earn money each month, so you can mark more lots |

You can mark only a lot that touches one of yours. Marking costs money. A marked lot is built on by itself after a short wait, and grows from small to large if left alone. There are no roads, no power and no tax rate: those belong to Lot & Block, and here they would slow the game down.

## The border

Time passes in months, each about two seconds. Each month the game looks at every lot that touches the other town. It adds up the strength of each side around that lot. If the rival's side is stronger by a set margin, the lot changes hands, and what stood on it drops to its smallest size.

Stake & Claim's model found two things that are likely to be true here as well, so they are proposed from the start:

- A lot that has just changed hands cannot change back for a few months. Without this rule, two rivals swap one lot for ever.
- A lot is harder to take for each lot beside it that its owner holds. Without this rule, every game is a dash for the town hall.

How fast the border moves is the main risk. Too fast and the players cannot follow it. Too slow and nothing they do matters. This is to be tuned in Python before any cartridge code is written.

## How it ends

Proposed: the game lasts five minutes on a clock both players can see. The town with more lots at the end wins. A town whose town hall is taken loses at once.

The model changed this: the town with more people wins.

## What the model found

All on 2026-12-14. The rules as they stand and the numbers are in [`model/README.md`](model/README.md).

**The first rules** had halls in opposite corners and strength by kind alone.

| Finding | What was done |
| --- | --- |
| With "most lots wins", every plan grew the same town, and houses were worth nothing once the land was full | The winner is now the town with more people, and people live in houses. So a house is people, a shop is money and works are strength |
| Works won every game, and both towns ended with money they could not use | Built works cost $1 a month. A town that cannot pay has its works shrink |
| The two rules from Stake & Claim were needed | Kept: a taken lot is safe for three months (six seconds), and neighbours defend each other |
| One plan beat another in 96 games in 100. The border stopped once the land was full, after about 100 seconds. Money had no late use | Michael saw the same watching it. It led to the second rules |

**The second rules** came from his questions.

| Rule | What it did |
| --- | --- |
| A lot's strength is its size, whatever its kind. Works count 2 more in attack only | No kind is the strong one, and a line can be broken |
| Each kind counts double against the kind it beats: works beat houses, houses beat shops, shops beat works | The ring is in the lots, where a player can see it. Without it the bank plan wins one game in four |
| A lot cut off from its hall has no strength, pays nothing and does not grow | One taken lot can cut off an arm of a town. Without it, spreading thin has no risk |
| Three crossroads on ground as far from one hall as the other. One pays $2 a month and counts as four people | Something to go out of your way for |
| Halls put down by chance, at least eight lots apart on foot, on land each town has a fair share of | The western town wins 46 to 56 games in 100, so the lands are fair. Halls are taken more often than from corners |

**Town charters** (farm, mill, market, chosen before the game) came from the search for a ring. They seemed to give one, until a wrong sum in the computer's players was put right; then the three were near level. Michael's worry was that a charter locks a town in, so they were taken out.

**The third rules** came from bred players and a second opinion.

`model/evolve.py` breeds players by self-play and sets two of equal strength against each other. Under the second rules the town ahead a third of the way through won 80 to 90 games in 100, and little moved in the second half. The lively late game in the tournament had been partly weak play.

| Rule | What it did |
| --- | --- |
| A town pays for its size: $1 a month for every four built lots over twelve. Works have no upkeep of their own, and money no longer buys a lot a size | Simpler. Paying for size had fed the town already ahead. Alone, this did not stop the runaway |
| A rally: for a lot's price, a built lot of yours is 2 stronger for three months | Michael asked for money to buy strength. It fades, so it has to be paid for again. Alone: the early leader wins 75 to 79, and a hall falls in one game in four |
| Newcomers: buildings in the town with fewer people grow twice as fast | Alone: the lead changes nine times a game and the early leader still wins 82 to 87 |
| Rally and newcomers together | The early leader wins 52 to 75 over three breedings, about two games in three. The lead changes 7 to 13 times. A hall falls in fewer than one game in ten. The leader at two thirds still wins about four in five |

Also tried, and left out: ties that fall, a shorter safe time, steeper upkeep, more defence for the smaller town (with the other two it makes the game a coin toss), one hall only (much worse: the second hall is a comeback rule), and a rebuilt lot that keeps its size. Stake & Claim's three rules were checked against this game on Michael's question: all three are already here. Bred players can look one step ahead, at what the next border step would bring.

**Shops.** With those rules shops were too good: the bank plan beat spread in 64 games in 100 and hold in 60, and sat on the $99 limit for half the game. Now four shops at most pay, and a town needs three built houses for each. The house rule was Michael's: he did not want the opening to be four shops as fast as possible. On 100 lands every pairing of the three plans is between 47 and 52. Between bred equals the early leader wins 62 to 66, the leader at two thirds 77 to 85, and the lead changes eight times. A town may build more shops, as spares or for the border. The numbers and their limits are in `model/README.md`.

A lead at two thirds that usually holds is meant. Michael, the same day: a game should not flip all the time, and a town that is ahead late and wins is how it should be. The fault was a game settled a third of the way through.

What the tournament said of the second rules, kept as a record:

| Finding | Standing |
| --- | --- |
| No plan beats another by more than 68 games in 100 | Fair. It is not a ring of plans. Before the money rules spread was ahead and bank won one game in three; after them, see below |
| About 100 lots change hands in a game, half of them in the second half. The lead changes three times | Good on paper. One lot every three seconds may be too fast to follow; a person has to play it |
| With a second hall, a game ends by a last hall taken in 4 to 8 games in 100, down from 12 to 16 | A town that loses one hall plays on. The computer's players always found the second in a safe place, so a bold one is untried |
| A ten-minute game keeps moving to the end. A three-minute game is mostly a race for land | Five minutes holds up as the standard. Long is worth offering |
| A game can be played again exactly from its number and the lots marked, about 1.5K | So a replay is possible on a 3E cartridge |
| Money piled up because a town earned about four times what one cursor could spend, not because there was nothing to buy | Fixed: a shop pays $1 a month whatever its size, and marking a lot of yours for the kind it is buys it a size. Towns now sit at the $99 limit in 2 to 28 months in 100, down from 42 to 80, and the bank plan went from weakest to level with spread |
| With the money rules, a game ends by a last hall taken in 22 to 32 games in 100 | Open. It may be too many. Stronger halls bring it down a little |
| Hold is now the weak plan: it loses to spread in 68 games in 100 | Open |
| A ring of plans was tried three more ways and not found | Open. The plans are mixes of the same three lots and differ in amount, not in kind |
| Easy, normal and hard rank in order | Kept |

## What other games do about balance and comebacks

Read on 2026-12-14, after Michael asked whether locking a town into a charter decides the game at the start, and how well-known games keep their balance. The links are in [`PRIOR-ART.md`](PRIOR-ART.md). Most of these are essays and forum posts by players and designers, not studies.

| What was read | What it says | What it means here |
| --- | --- | --- |
| David Sirlin, "Slippery Slope and Perpetual Comeback" | A slippery slope is when falling behind makes you fall further behind. Chess and StarCraft have it and are good games all the same. The advice is to limit it: put a cap on how far a player can slip, and make the loss fade | County Seat has it: a lot lost is strength, money and people lost at once. Two rules already limit it: a taken lot goes back to bare, so the taker gains nothing at first, and it is safe for three months |
| Wayward Strategy, "Anti-Snowball Design" | The ways strategy games stop an early lead from deciding the game: an advantage for the defender early on, which fades; upkeep that grows with size; an economy that can be taken back; a way to win that a smaller side can still reach. It warns that these should be gentle, so the leader does not feel punished, and must not stop a player who has clearly won from ending the game | Here already: neighbours defend each other, works have upkeep, and the count is of people, so a smaller town of full houses can win. Not here: upkeep that grows with the town, and a defender's advantage that fades. Paying for size goes the other way: it helps the richer town, and halls fell far more often once it was in |
| Blizzard on StarCraft II | Each pairing of sides is aimed at 45 to 55 games in 100. One map can swing a pairing to 70, and a week's numbers can move by 8 | Mill over farm at 70 to 30 is outside what that game would accept between sides. And a result on 20 lands means little, as the model found |
| Players on the rush, boom and turtle triangle | An early attack beats a greedy economy, a greedy economy beats sitting tight, sitting tight beats an early attack. It is about timing, any side can do any of the three, and players say it is a simplification | The ring in those games is in what a player does and when, and can be changed mid-game. It is not chosen from a menu |
| Players on Age of Empires II | A civilisation's bonuses favour a way of playing and do not lock the player into it. Extreme bonuses are the hardest to balance | Charters should lean a town, not decide for it |

**A second opinion** (another AI model, given a summary of the game and its problems, 2026-12-14) said much the same and added: the game has two rings stacked, one on the board and one in a menu, and the menu one causes the lock-in; rebuilding a lot is already the price of changing course; replace works upkeep and paying for size with upkeep on the size of the town; money might buy a quicker change of kind and not strength; and tune for games still open at four minutes, not for even wins between fixed players. It named Galcon, Mushroom Wars, Eufloria, Creeper World and Splatoon's Turf War as games to study; none has been looked at yet.

**What it points to.** Keep the ring in the lots, where a player can change course every few seconds. Make charters mild or drop them. Treat paying for size with care, since it is the one rule that feeds the leader. Consider upkeep that grows with the size of the town. The third rules did all of these: charters and paying for size are gone, and a town pays for its size.

## Where the three plans came from

Spread, hold and bank were proposed in the first draft of this brief, on 2026-12-14, when Michael asked for strategies: one plan for each kind of lot. Houses spread, works hold the border, shops bank money. They were a hope that each would beat one other, and then they became the computer's test players. Michael did not choose them, and a player never picks one. The model never found a ring between them. What it found instead is in "What the model found".

## Three ways to play

The aim is three plans, each of which beats one of the others and loses to the third:

| Plan | Builds mostly | Should beat | Because |
| --- | --- | --- | --- |
| Spread | Houses | Bank | It holds the land before the money counts |
| Hold | Works | Spread | A thin line of houses falls to a strong border |
| Bank | Shops | Hold | It can afford to out-build a slow, dear town |

This was the hope. The model has not shown it for plans. The ring it has is between kinds of lot: see above. "Bank" here means banking money, and has nothing to do with a river bank; it may be better called Trade.

## The rival

The computer plays with a cursor, as a person does. It moves it at the speed of a stick, pays what you pay and sees what you see. It does not cheat.

It does not look ahead. It follows one of the three plans above as a list of rules of thumb: where is my border weakest, what can I afford, which lot beside mine is worth most. Because there are no figures to steer and no routes to find, this is a small sum, and the same code places lots for the computer and for a person.

Proposed levels: easy, normal and hard change how quickly the rival's cursor moves and how often it picks the best lot. Which plan it follows is chosen by chance, so a player has to work out what they are facing.

## Two players

Each player has a stick and a cursor. Nothing else changes, and no rival code is needed. This is the cheapest thing in the brief, and the quickest way to find out whether the game is fun, so it may be built before the computer rival even though the computer rival was asked for first.

## How it looks

The two towns must be told apart at a glance, while the picture is changing. That is a harder test than Lot & Block's, where every lot is yours.

Michael said on 2026-12-14 that he is tiring of one colour. He has also said that bands of colour were too abstract in Stake & Claim, and that he does not want flicker. So the first ROM is a look test that draws the same land two ways for him to choose from:

1. **The lab kit's picture**, fine detail in one colour, as in Lot & Block. Your lots have a solid edge and the rival's a broken one, as in Stake & Claim.
2. **A colour for each town**, with coarser pictures of the lots. This needs a display routine of its own.

The look test must also answer how two cursors are drawn. The 2600's two sprites could be the two cursors, one each. Whether the kit leaves the sprites free is to be found out.

Shape must carry the meaning in both looks, for black-and-white sets and for players who cannot tell the colours apart.

## Machine

- No ARM chip. The 6507 does all the work.
- The land is 96 bytes at a byte a lot. That is small enough to leave the choice of cartridge open: the lab kit's 3E cartridge if the kit's picture is chosen, or a plain or Superchip cartridge if the colour picture is.
- Time should not be a problem. Lot & Block's grow test works through 864 lots in 35 frames. This land is 96 lots, so a pass should take about four frames, and a month is two seconds.
- Nothing needs saving. A game is five minutes.

## How it differs from the games already here

| Game | What it shares | What is different |
| --- | --- | --- |
| Lot & Block | Lots that are built on by themselves, a cursor, tools | No rival and no end. A town of 64 screens |
| Stake & Claim | Two realms on one screen, lots that are taken | Turns, hidden land and 20 minutes. Here both sides move at once and it is over in five |
| Dot & Dash, the arcade game | Quick play against a clock | One courier in four rooms. Nothing is owned |

## It is not someone else's game

This game takes a kind of game, the real-time strategy game, and nothing from any one published game: no name, map, picture, sound, text or rule table. [`PRIOR-ART.md`](PRIOR-ART.md) names the games it learns from and their makers. [`AI-USE.md`](AI-USE.md) says which parts generative AI models made.

## Ideas

From Michael's questions on 2026-12-14, with where each stands.

| Idea | Standing |
| --- | --- |
| Kinds of lot that beat each other | In the model |
| Supply lines: a lot cut off from its hall is weak | In the model |
| Resources to hold: crossroads | In the model. Trade routes, ports or a second kind of resource are not tried |
| Chance starts, apart, perhaps across water | In the model |
| The rival's lots hidden, against the computer | In the model as an option to look at. The computer still sees your town; a fair rival would have to guess as you do. Not possible with two players on one screen |
| A second hall, weaker at first, where the player chooses | In the model. Two halls at most is a guess |
| A town charter, chosen at the start | Tried and dropped: it locks a town in, and gave no ring |
| Money that buys strength on the border | In the model as the rally. His idea |
| Shops need houses, and only the first four pay | In the model. The house rule is his |
| Rules from Stake & Claim | Checked: a bigger realm pays more, a taken square is safe, neighbours defend. All three are here. Not tried: prices that rise with size, wood that is harder to take, a lot that only defends |
| Stubborn computer players, as a setting or a level | In the model: the easy rival is stubborn, and `--stubborn` makes any level so |
| A long game, and a custom game | In the model as three lengths and `--set`. On the cartridge: lines on the title screen, as Lot & Block has, with QUICK, STANDARD, LONG and CUSTOM. Which rules CUSTOM opens is to be chosen; too many and it is a page of numbers |
| A replay of the turning point after the game, in the game's own picture | In the model: R when a game ends. Michael's idea. It needs no new picture and no scene to draw |
| A choice of "epic" moments to watch after the game | Not tried. The model can find the month the lead last changed. It could as easily find the fall of a hall, the biggest month for lots taken, or the cutting-off of the most lots |
| A scene for the last fight | Not tried. Proposed: when a last hall is about to fall, the game slows for its final month and the picture closes in on the hall, then the result. A scene for every lot would stop a game that runs in real time |
| The time bar flashes red for the last 30 seconds | Not built. Michael's idea, 2026-12-15 |
| A slow tick that speeds up as time runs out | Not built. His idea, the same day |
| Theme music | Not built. His idea, the same day. The 2600 has two sound channels, so music during play would share them with the game's sounds; a tune on the title screen and at the end is the cheaper choice |
| A sound when a lot is placed | Not built. His idea, the same day. The look tests have a tap on fire already |
| Fog: the rival hidden in a one-player game | Not built in a cartridge. Michael's idea, 2026-12-15. The Python version can already hide the rival's kinds of lot. Choices, easiest first: hide the rival's money and pictures under the board; show the rival's lots as plain blocks with no kind; show the rival's lots only where they touch yours. It cannot work with two players at one screen. Decided 2026-12-15: it will be a choice on the settings menu, for games against the computer only, with these as its levels |
| Fire on a building the town cannot pay for | Agreed 2026-12-15: the pointer may rest on it, its picture is drawn broken, and fire refuses with a low note. The picture is in the colour look test; the rest is not built |
| Game variations | Decided 2026-12-15. Two to start with: the standard game, which usually runs to the clock, and one with upkeep from 16 lots, where there is more money and a hall falls in about one game in six. Chosen on the options menu. In the model as `--rules boom`; the name is a working one |
| A warning before a lot falls | Not tried. Proposed: a lot about to fall blinks for a month, with a sound, so the player can answer it |
| A last throw, once a game | Not tried. The risk Michael named: it becomes the whole plan |
| Disasters: flood, fire, famine | Not tried. Lot & Block has fire and flood. One that strikes both towns is fair, and should not be something to wait and hope for |
| A lot's safe time as a season | A month is two seconds and the game is 150 months, twelve and a half years. A year a minute would be twelve months of five seconds. Open |

## Parked ideas

- A longer game on a larger land for one player against the computer.
- A league: best of three, with the loser choosing the land.
- Two towns with names and characters drawn from the county seat fights of Kansas in the 1880s.

## Open questions

1. Settled: County Seat.
2. ~~Is the land 12 by 8, or smaller?~~ 10 by 8, settled 2026-12-15.
3. One colour on the lab kit, or a colour for each town? A first look test in one colour is in `look-test/`: the western town light with dark buildings, the eastern dark with light ones. A second, in colour, is in `colour-test/`: 10 lots by 8 across the whole screen, a letter for each lot. Michael chose the colour look on 2026-12-15, with bars in place of text: time above the board, who is ahead, money and what fire builds below. So the land is 10 by 8, and the rules, tuned at 12 by 8, are being tried again at that size. The second rules ask more of the picture: three kinds, three sizes, two owners, cut-off lots and crossroads must all be told apart.
4. Is five minutes right? A person has to play it to know.
5. Settled in the model: a taken lot keeps its kind and goes back to unbuilt.
6. Two players first, or the computer rival first?
7. Settled: no charters.
8. Settled in the model: four shops at most pay, three houses each. How does the cartridge show which shops are paying?
9. Is a lot every two seconds too fast to follow? Does the early leader winning two games in three feel right, or should the dial be turned?
10. Which years, and do the two towns have names?
11. Settled: a second hall, weaker at first; lose both to lose. Is two the most? Is $30 right?
12. Are hidden lots an option, or the hard level?
13. Is "bank" renamed Trade?
14. What does CUSTOM let the player change?
15. Which moments are offered for replay, and is there a scene for the last fight?

## Next step

Michael plays the third rules: `python3 play.py` in `model/`, then with `--hidden` and with `--game long`, and watches two of the computer's players with `--watch spread bank`. He rallies a lot on the border, founds a second hall somewhere bold, and presses R at the end to see the turning point. What matters is whether he can follow the border, whether the ring between kinds can be read and used at that speed, and whether the last minutes hold his interest. Then money, the second hall and the open questions above.
