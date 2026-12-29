# How County Seat is being made

*County Seat* is a real-time strategy game for the Atari 2600. Two rival towns grow towards each other on one screen, and where they meet the stronger takes lots from the weaker. It is not finished. There is no cartridge yet: so far there is a brief, the rules in Python with computer players that test them, and a web page. This page tells the story as far as 14 December 2026, and it gets a new entry each time the game changes.

Generative AI models wrote the brief, the Python code and the checks under my direction. The game did not come from one request. So far it has been a conversation about whether the idea could work on this console at all, three sets of rules, a wrong turn that was built and then removed, a second opinion, and more than 100,000 games played between computer players to find rules that hold together.

The models make this possible because I cannot write 6507 assembly, the language the Atari 2600 runs, and I am still learning how games are designed. I still have to decide what the game is, choose between the options, and say when something feels wrong.

The plan for every game here has the same steps, and they go round more than once:

1. A brief: what the game is, and what it is not.
2. The rules in Python, which is quick to change, with computer players.
3. Trials between those players, and changes to the rules, until the numbers hold.
4. A cartridge build, checked against the Python version.
5. I play it, on an emulator and then on a real console.
6. Back to the Python version when playing shows something the numbers did not.

County Seat is at step 3, with two look tests for step 4 made early: ROMs that only draw the board, to find out what can be read on this console. The second one settled the screen, and sent the rules back for more trials.

## What this page was written from

I did not put the folder under git until the end of the first day, so the first commit holds everything on this page and the history shows none of the steps. That was poor practice, and I have done the same with other games.

What does exist is the record of the working session, which keeps every request I sent and every reply. This page was written from that. In the session I sent about 27 requests. The longest was some 2,300 characters and asked about a dozen things at once, and another carried the second model's advice, about 29,000 characters of it.

The session was long enough that the model's working memory was cut down to a summary part way through, which the tools call compaction. The record on disk is whole. But the model wrote this page from that summary and from the later half of the session, and checked details of the first half against the record where it could, not all of them. The numbers on this page come from the model's own trial results. The earlier trials, before the mistake in the computer players was found, were not run again.

So the order of events and the decisions are right as far as I can tell, and my own words are in the record. Small details of the first half may be off.

[`AI-USE.md`](AI-USE.md) says who did which part.

## Could this work at all?

The first thing I asked was a question, not for a game. I have a city builder, *Lot & Block*. Could its land hold two rivals, first me against the computer and then two people, with strategies to choose between, and still be quick to play?

A strategy game in real time usually has soldiers to pick and send. The 2600 has one stick and one button for each player, and can draw two detailed figures on a line. So the answer we reached was a game with no soldiers. The lots are the army. You choose what to build and where, the town builds by itself, and the border does the fighting.

The name came from a list of six. In the American West, rival towns fought to be named the seat of their county, and the town with more people had the stronger claim. That gave the game its way of winning as well as its name.

## Decisions, and what was turned down

| Question | Turned down | Chosen | Why |
| --- | --- | --- | --- |
| Who do you command? | Soldiers you pick and send | Nobody. You mark lots and the border fights | One stick and one button |
| How big is the land? | A scrolling map, or rooms | One screen, 12 lots by 8 | Two players share one television and must both see everything |
| Who wins? | The town with more lots | The town with more people, or the one that takes the rival's last hall | With "most lots" every plan grew the same town |
| Where do the towns start? | Opposite corners, every game | Places drawn by chance, apart, on land that is fair to both | I did not want the same opening each time. Across a river is far enough |
| What breaks a line? | Works as the one strong kind | Kinds that beat each other: works beat houses, houses beat shops, shops beat works | My idea, after watching a line of houses that could not be broken |
| One hall or two? | One hall, lose it and lose | A second hall you may found where you choose, weaker at first | A way back for a town that is losing |
| A way to play, chosen before the game? | Town charters: farm, mill, market | None | See "A wrong turn" below |
| What does money buy late on? | A bigger lot, for good | A rally: a lot is stronger for six seconds, then it fades | Buying size fed the town that was already ahead |
| How many shops? | As many as you like, all paying | Any number, but four at most pay, and each needs three houses | See "Shops" below |
| How even should a game be? | A lead that means nothing until the end | A lead at one third is worth having; a lead at two thirds usually holds | I did not want a game that flips all the time |
| An ARM chip? | Yes | No | The console's own processor does all the work, as in every cartridge here |

## The first rules, and watching them fail

The first Python version had halls in opposite corners and three computer players, each with a plan: spread (houses first), hold (works where the towns meet) and bank (shops first, then spend). A tournament played every pair.

I watched two of them play, and what I saw matched the numbers. The border stopped moving after about a minute and a half of five. Both towns ended with money they could not use. One plan beat another in 96 games in 100.

I answered with a long list of questions, because I did not understand the rule that decides when a lot changes hands. Could kinds of lot beat each other in a ring? Could a town be cut off from its supplies? Were there things on the land worth fighting for? Why always the same corners? Most of the second set of rules came out of that list.

## The second rules

| What I asked or saw | The rule that was added |
| --- | --- |
| A line of houses cannot be broken | A lot's strength is its size. Each kind counts double against the kind it beats |
| Is there a supply line to cut? | A lot with no chain of its town's lots back to a hall has no strength and earns nothing |
| Is there anything to hold? | Three crossroads, on ground as far from one hall as the other |
| Always the same corners | Halls put down by chance, on land checked to be fair |
| Can I found a new town hall? | A second hall, weak for half a minute |
| Money piles up | Counting showed a town earned four times what one cursor could spend. A shop now pays $1 whatever its size |
| Can I watch the battle again? | A game can be replayed exactly from its number and the lots marked, so R after a game shows the turning point |

The tournament then looked healthy: no plan beat another by more than 68 in 100, and half of all lot changes came in the second half of a game.

## A wrong turn: town charters

There was still no ring of strategies, where each way to play beats one and loses to one. To get one, each town was given a charter chosen before the game: farm, mill or market. The numbers looked good. Mill beat farm in 70 games in 100, farm beat market in 62, market beat mill in 56.

I was not happy with it, and said so before any number went against it. A choice made before the game locks you in. If you pick wrong, is the game decided at the start? I asked what we would do differently starting again, and how well-known strategy games keep their balance. The models read what designers have written about this, and the notes are in [`PRIOR-ART.md`](PRIOR-ART.md).

I then gave a summary of the game and its problems to a second AI model and asked what it thought. It said the same thing more bluntly: there were two rings stacked on each other, one on the board and one in a menu, and the one in the menu was the trouble.

Then a mistake turned up in the computer players. They had been counting shop income wrongly since shops went to a flat $1. With that put right, the charter ring was gone: the three charters were nearly level. So the result I had doubted for design reasons was also not real. Charters were taken out.

Another lesson from the same search: a set of numbers that looked like a ring on 20 lands was not one on 100. Nothing is trusted now on fewer than 100 lands.

## Does the simulation play like a person?

I said that my playing one or two games would not settle anything, and that the real question was how close the computer players are to a person, who reacts to what the rival does.

The hand-written players were guesses at good play. So a second kind was made. Sixteen players start with numbers drawn by chance, play each other, the better half are kept and varied, and this repeats for 25 rounds. What comes out is the best play that kind of player can find under the rules. They were also given one step of foresight: before a move, they ask what the next border step would bring.

These bred players were set against each other as equals, and asked the question I cared about: of games with a leader a third of the way through, how often does that leader win?

The answer was nearly nine in ten. I had the impression that a town which gets ahead early runs away with the game, and that the late game is dull. The lively late game in the earlier tournament had been partly weak play.

## Rules for the town behind

A run of trials followed, each a change to one rule and a fresh set of bred players.

| Tried | What happened |
| --- | --- |
| Simpler money: a town pays for its size, nothing buys size | Simpler, and the runaway stayed |
| A lot falls when attack only equals defence | Nothing useful |
| A taken lot is safe for two seconds, not six | Twice the lot changes, and the leader still won |
| Steeper cost for a big town | Worse: both towns went poor and the border died |
| One hall only | Much worse. The second hall is a comeback rule, and it stayed |
| More defence for the smaller town | A little better |
| A paid rally. I had asked whether money could buy strength on the border | Better, with more halls falling |
| The town with fewer people grows twice as fast | The lead changed often, and the early leader still won |
| Rally and faster growth together | The early leader wins about two games in three |
| Those two and the defence bonus | Too far: the leader at two thirds won only 64 in 100 |

Making the border busier did not help the town behind. A rule had to favour it. Two such rules together did what neither did alone, and a third was one too many.

That last row mattered to me. I do not want a game that flips all the time. If you are ahead two thirds of the way through and you win, that is how it should be. The fault was a game settled a third of the way in.

I also asked whether the rules of *Stake & Claim*, my turn-based strategy game, could help. All three of the rules its own trials had added were already here.

## Shops

Fixing the runaway showed the next fault. The shop-heavy plan now beat the other two, sat on the most money a town may hold for half the game, and every bred player built a shop for every two or three lots.

I asked what the goal would be before changing anything. It was this: no one way to play should be the answer every time.

Three fixes were tried. Two made shops stronger. The one that worked: only a town's first four shops pay. I asked whether that just meant "build four shops as fast as you can", and whether shops should need houses. With three houses needed for each paying shop, the three plans are level (every pairing between 47 and 52 in 100), the lead changes eight times a game, and the town ahead at two thirds wins about four in five.

A tournament table also seemed to show the western town losing more than its share. I asked if one side moved first. It did not. Each plan against itself on 600 lands gave 890 wins to the west and 871 to the east. The table had been counting a drawn game as a western loss.

## The screen

With the rules holding on paper, the next question was whether the land could be read on this console. A look test answers that: a ROM that only draws a board, with a cursor, and nothing of the game.

**One colour first.** The first test used the lab kit's fine picture: 12 lots by 8, each a small drawing 8 dots square, the western town light with dark buildings and the eastern town dark with light ones. It was the quickest to build. I asked whether we had wanted coloured squares, the whole screen and a single letter in each box, and whether that was too hard.

**Colour.** It was not too hard, but the console set the terms. Ten letters across fill the screen, not twelve, so the land became 10 lots by 8. The blocks the pictures are made of can have only one colour on a TV line, and two towns share a line, so the lines take turns: one draws the western town's lots in yellow, the next the eastern town's in blue. A coloured square behind each letter would have needed the letters to flicker, so the letters carry the colour themselves.

**How the colour works, in short.**

- The whole board is the playfield: 40 chunky blocks across, with no sprites. A lot is 4 blocks wide and 16 TV lines tall.
- The playfield can show one colour on a TV line. So the lines take turns: a yellow line that draws only the first town's lots, then a blue line that draws only the second's. That is why every building is striped.
- The console shows the same 20 blocks on the left half and the right half unless the program changes them while the line is being drawn. The display routine changes them on every line, at fixed moments, and that takes nearly all the time a line has.
- The bars under the board use a console mode that colours the left half of a line one way and the right half another, which gives each town its own bars.

Stake & Claim's own colour test did it another way: it changed the background colour eight times along a line, for 8 wide squares. County Seat has 10 narrower lots on a line and there is not the time for ten changes and the rest of the line's work, so it could not borrow that. The full account, with the timings, is in [`colour-test/TECHNIQUE.md`](colour-test/TECHNIQUE.md).

I looked at both in an emulator, and compared them over a night. The one-colour pictures are less abstract, and people read pictures faster than letters. But in the colour test I could see whose land was whose without looking for it, and that is what a game about a moving border needs. With the television set to black and white the colour test still read; the one-colour test looked washed out. I chose colour.

Then a run of small changes, each from looking at the screen:

| What I saw or asked | What changed |
| --- | --- |
| The line under each letter looked like the bottom of a box | It was a bar for the lot's size. Taken out |
| Could the dark lines between the stripes be filled? | A switch: every other frame the towns change lines, so a letter is lit on every line. It shimmers on some screens and is steady on mine |
| The chunky shapes: pictures in place of letters? | A house, a shop, works and a hall as pictures 3 blocks by 5 that grow through three sizes. Letters stay on a switch |
| The two lines of text under the board were the weak part. How little can a player know and still decide? | The text went. Bars took its place: time left, who is ahead, money |
| With filled letters the bars turned white | A fault: the bars used the two colours that were changing over every frame. They now have their own |
| The time bar should look different, and sit at the top | A thin white bar above the board that shrinks from both ends |
| A bar for each town's people could not show a close game | One bar from the middle towards whoever is ahead |
| Could the bumps on the money bar be letters, as on Last Spur's compass? | No: the console cannot repeat a letter closer than 16 dots and the bumps were 8 to 12 apart. The four buildings are drawn over the money bar, and the bar fills under each as the money reaches its price |
| The mark for what the button builds looked like a second money bar | A single block, pointing |
| What if I cannot pay for it? | Its picture is drawn broken, and the button will refuse with a low note |

Two frames one line too long came out of this, both caught by the check that counts the lines of every frame. Nothing here has run on a console.

The method is written up in [`colour-test/TECHNIQUE.md`](colour-test/TECHNIQUE.md), so that Stake & Claim can use it for its own board.

## A smaller land, and the rules again

All the tuning had been on a land 12 lots wide. I asked whether the new size changed the rules. It did. Bred again at 10 wide, the town ahead a third of the way in won about 75 games in 100, where it had been 62 to 66. A smaller land leaves less room to come back.

One run said a stronger hall cured it. Two more runs of the same rule did not agree, and its average was a small gain. I took it anyway. That was the second time one good run had misled us, and it showed how far runs of the same rules differ: about 10 games in 100.

I asked for a way to try a great many rule changes, a hundred games or so each, and wondered whether capping paying shops at three would suit the smaller land. The sweep tries about 40 changes with the same six players. It said three shops was no better than four, that the ring and the newcomers rule were both earning their place, and that removing the town's upkeep was the best change of all. Bred for, that last one was no better than before: players who had not been bred for the rule had not shown what happens when someone plays to it.

So I asked how to mimic a player adapting, without the quarter of an hour a breeding run takes. The answer being tried is a league: the 53 players bred in earlier runs, under about 30 different sets of rules, all play under a new rule, and the three who do best are taken as the players who suit it. On the upkeep changes it agreed with breeding, where the six fixed players had not.

I also asked for players that choose by chance, in case chance turned out to be the best plan. My gut said it would not. One mashes the stick and one makes any move the rules allow. Against the planned players they won at most 2 games in 100.

One rule change gave more late swings. I was torn: too many and the game feels random, but then there is always hope. I asked whether we could tell if the swings came from play. Two tests said they mostly do. A position at two thirds, finished 8 times with different dice, ended the same way every time in seven cases in ten. And a better player who was behind came back about three times as often as a weaker one. Since both sets of rules passed, I kept both: the steadier one as the standard game and the other as a variation to choose, as 2600 cartridges have always offered.

## The cartridge

With the rules and the screen settled I said "let's go". The game is being built in stages, each one checked against the Python version before the next.

| Stage | What it added | What went wrong on the way |
| --- | --- | --- |
| 1 | The land, the cursor, marking lots, the bars drawn from the game | The code was 138 bytes too big for its 2K slice of ROM and was split in two. The first screenshot showed the yellow town, whose bars are on the left, starting on the right of the land. The Python version puts the halls down by chance; the cartridge now calls the left-hand town yellow |
| 2 and 3 | The month: money, growth, the border, the end of the game; and a second stick | The sums for a month took half a second, and a lot marked in that time waits for them. Wasted time was cut and they now take 7 to 33 frames. The slowest part is the border |

Two shortcuts were taken. The Python version draws about 27 lands for each one that is fair enough to keep, so the cartridge carries 255 lands ready drawn. And the two-player game came before the computer rival, because the test needs two sticks to play a whole game.

When the test first played a whole game on the cartridge beside the Python version, all 150 months agreed.

Then I played it, and asked for three things. The pointer on the tools was a block in the player's colour; I wanted it white, the width of the picture and flashing, like the cursor on the board, and then a line over and under as the cursor has, broken for the second player as their cursor is. And I asked whether the end of a game could declare a winner over the middle of the board. It now says PLAYER 1 WINS, PLAYER 2 WINS or DRAW in the winner's colour. That change left four bits set that no television shows, and the test caught them: the picture's bytes no longer matched in the next game.

### The computer rival

The rival in the Python version could not go into the cartridge as it was: it chooses with fractions and Python's random numbers. So it was written again in whole numbers, first in Python (`model/cart_rival.py`), then in the cartridge, and the test gives both the same positions and expects the same choice.

What went wrong:

- The first scoring code took longer than a frame allows and the picture stopped. I measured each part in the test's emulator and set its limits from the measurements. A lot on the border is now scored in two halves.
- There was no memory left. The rival uses the second stick's memory, which is idle when the computer plays.
- Rolling its chance as the game's dice do took too long. Its chance is one turn of the shift register, changed in the Python version too so the two still agree.
- In whole games the easy rival marked 10 lots in 150 months. It chose a new target every month and its slow hand never arrived. It now keeps a target until the mark is made, and marks 52 to 117 lots a game.
- That last change made the three levels too alike. Still to tune.

Until there is an options screen, the right difficulty switch chooses between the computer and a second player.

### The title and options

The first options screen reused the board: block letters on the board's own lines, and the land chosen by number. I played it and asked for three changes.

- **The name bigger, with a gradient, as on Stake & Claim.** It is now big playfield blocks with a colour to each TV line, yellow for COUNTY and blue for SEAT.
- **Names for lands.** Picking a number felt odd. I had all 255 lands measured and ten picked that differ most, named for what sets each apart, with RANDOM for any of the rest.
- **The sprite trick for the options**, as Last Spur and Stake & Claim use: the two sprites shown three times each make a line of small letters, twelve to a line. The block letters went.
- **Names for the two games.** GAME A and GAME B meant nothing. They are LEAN YEARS and BOOM YEARS.
- **A settings page**, since seven lines would not fit under the name: fog, sound, and a striped or filled picture. Fog is my idea of 2026-12-15: you see that the rival holds a lot, and not what is on it.

What went wrong:

- The title's display routine made every frame one TV line too long, first on the title and then in the game. There is almost no spare time at the top of the picture, so the setting up moved to the work done before it.
- That fix froze the picture at power on: the first frames are drawn before the game's own code has run. The display routine now resets its own flag.
- SELECT in a game opened the options and, with the same press, stepped down a line.
- At the start of a game the rival's level was written over part of its chance register, and its tests had not noticed because they set the level themselves.
- A fault that had been there since the bars were made: the widest bar could take a little longer to draw than the time kept for it. The test for work running late caught it in a game against the hard rival.

### Sound

I thought the game was finished, and the sound was still a tap and one low note. Added on 2026-12-15: a tune on the title, sounds for taking and losing a lot and for a hall falling, a few notes at the end, the clock's tick that I asked for on the first day, and a time bar that flashes red in the last 30 seconds.

- The memory was already full, so the sounds keep almost nothing. One byte holds which sound is playing and how much of it is left; the tick and the red flash are worked out from the clock the game already keeps.
- The 2600 cannot play every note. The tune uses only notes a table says are in tune, which is why it has no F or low G in the melody.
- The computer's own marks made the tap too. They are silent now: the tap is for your button, and in fog it would have told you when the rival built.
- A program checks which numbers reach the sound chip. Whether it sounds good is for my ears.

### The report card

I asked whether the end could say why a game was won, with a report card. It can: the cartridge now counts the lots each town takes from the other, and at the end counts houses, shops and crossroads. I chose words over letter grades, and said three felt almost too few, so there are four: STRONG, GOOD, FAIR, WEAK.

- Twelve letters fit on a line, so the subjects had to be five letters or fewer: HOMES, TRADE, FIGHT, ROADS.
- The first place the new counts were kept was already in use: the check of which lots are joined to a hall keeps its list there. The counts came out as 79 and 12, which are the two halls' lots. The test that compares the card with the Python version caught it.
- Calling the sound routine every frame broke the loading of the land, because both used the same pointer. Every cursor started in the wrong place. The same test caught that too.
- A "rival went broke" reason was dropped: in 40 games between computer players no town was short of money for more than four months.
- The bands for HOMES are the quarters of those 40 games, and are first guesses.

### The Turning Point Replay

I asked for the turning point of a game with commentary, and then a slideshow. The cartridge now keeps the lead in people every month and the whole board every fifth month, in RAM the 3E board has spare. After the card comes a page that says when the game turned and who took the lead, and then up to five kept boards round that month, one for each press of fire.

- There are no numbers in the cartridge's small letters, and the player never sees a month number anyway. So the page says EARLY ON, MIDWAY or LATE ON, and the time bar on each old board shows when.
- The Python version's rule for the turning point missed a change of lead when the towns were level for a month in between. The cartridge's rule, and the Python copy of it the tests use, look back to the last month that was not level.
- When the lead never changes hands the page says PULLED AWAY, and gives the month the leader gained most in five. An earlier wording, NEVER BEHIND, read oddly beside a month.
- Keeping the lead took too long at first and three frames ran a line over. It now waits its turn with the other work that is given what time a frame has left.
- The lead was first read a moment too late, after the marks that had waited for the month's end were built. It is now kept at the moment the sums end.
- Two variable bytes the build reported as free were the bottom of the stack. Using them gave leads of 63 from nowhere. What is kept went into the cartridge's RAM.
- The report card as first published moved the first player's cursor: the line lit on the card is kept in the same byte. The new check that the game comes back as it ended caught it.
- Money is not kept, so the money bars are empty on an old board.
- On 2026-12-15 I named the pair, the turn and the game again, the Turning Point Replay, and asked for it to have its own place on the page. The cartridge's screen still says THE TURN: twelve letters fit on a line.
- Keeping the boards took the RAM used from 4K to 16K. I asked whether there should be two cartridges, one without the replay. Instead the one cartridge looks for the RAM in a game's first month and keeps no boards if it is missing. It has to look before keeping anything: on a board with fewer banks a kept board would be written over the game.

### The things round the cartridge

On 2026-12-15 I asked for a manual, a box and label, a board-game version like Stake & Claim's, and four extras: a reference card, a poster of the lands, wallpapers and a pack-in comic.

- The box picture took three tries. One had a motor car in it and one showed a single town.
- The comic's pictures took sixteen paintings for twelve places. The first "surveyor's instrument" was a saxophone on a tripod, one prairie was a canyon, and the image model writes nonsense on any shop sign it paints. One sign still shows a little. No face is close, because the model cannot keep a face the same from picture to picture. The words are a draft.
- The board game cannot run in real time, so it takes turns. Its numbers are first guesses from 200 games between computer players, in which no hall ever fell.
- Making the board game showed that the model's own page gave a hall's defence wrongly: 2 for each size where the rules and the cartridge have 3.

## How the work is checked

I check the work by playing it. I do not review the code line by line; the automated checks below do that job.

So far I have watched the computer players in the first rules, and that is what started the second. I have looked at both look tests in an emulator, and the changes to the screen above came from that. I played the first two-player build of the cartridge on 2026-12-15, and the changes to the tools' pointer, the end of the game and the title came from that. The build is in [`game/`](game/).

<!-- TODO Michael: what you noticed when you first played the current rules at the keyboard. Could you follow the border? Did the last minute matter? -->

What programs check:

- 33 checks of the rules, run with one command. They cover each rule on its own, that a game replays exactly, and that the computer players beat a careless one.
- Tournaments between the three hand-written players on 100 lands.
- More than 30 breeding runs, each about 5,000 games, and a sweep of about 40 rule changes at 600 games each.
- The cartridge: scripts at both joysticks play it in a cycle-exact model of the console's processor while the Python version is given the same moves. Three whole games, 404 months, agreed lot for lot: two to the clock and one that ended when a hall fell.
- The colour look test: 29 checks in a cycle-exact model of the console's processor, every frame counted, and one frame from a second emulator compared with the Python model block for block.

What the numbers cannot say is whether the game is fun, whether a person can follow a border where a lot changes hands every two seconds, or what a person will find that a player looking one step ahead does not.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/county-seat/issues) or send a pull request.

## What is still open

The cartridge has a title and options and plays a whole game for two players or against a computer rival; a choice of game length is not built, and the rival's three levels are too alike. The look is chosen: the colour screen in [`colour-test/`](colour-test/). On the land 10 lots wide the early leader still wins about 7 games in 10 between equal players, more than I wanted. Sound, music, a warning in the last 30 seconds and fog against the computer are ideas, not built. How the cartridge shows which shops are paying is not decided. Whether five minutes is the right length, and whether the easy, normal and hard rivals are right for a person, need playing. The open questions are listed in [`BRIEF.md`](BRIEF.md), and the rules and every number are in [`model/README.md`](model/README.md).

## Log

New entries go here, newest last. Each says what changed and why.

| Date | What happened |
| --- | --- |
| 14 Dec 2026 | Asked whether *Lot & Block* could become a game of rivals. Chose no soldiers, one screen. Brief written. Named County Seat |
| 14 Dec 2026 | First Python version and tournament. I watched it: dull late game, money of no use |
| 14 Dec 2026 | Second rules, from my questions: kinds that beat each other, supply, crossroads, chance starts. Then a second hall, three game lengths and a replay |
| 14 Dec 2026 | Money: a town earned four times what it could spend. Flat pay for shops |
| 14 Dec 2026 | Town charters tried. I worried they lock a player in. Read how other strategy games keep balance |
| 14 Dec 2026 | A second AI model gave its opinion on a summary. Simpler rules suggested |
| 14 Dec 2026 | Players bred by self-play. The early leader won nearly nine games in ten. A mistake found in the computer players; the charter ring was not real. Charters removed |
| 14 Dec 2026 | Ten rule changes tried for the town behind. A paid rally and faster growth for the smaller town kept |
| 14 Dec 2026 | Shops too strong. Four at most pay, three houses each. The three plans level |
| 14 Dec 2026 | This page started, and the folder put under git |
| 14 Dec 2026 | A first look test: a ROM that draws the board in one colour, 96 lots of 8 dots by 8, checked dot for dot against the model. I have not yet looked at it |
| 14 Dec 2026 | I asked for colour, the whole screen and a single letter in each box. A second look test: 10 lots by 8, yellow and blue, the lines taking turns between the towns. A coloured square behind each letter would have needed flicker, so the letters themselves carry the colour. Then, the same day: the size bar out, filled letters on a switch, and chunky pictures beside the letters on another. Next day I chose colour, and asked for the text under the board to go: bars for who is ahead, money and time, and a picture for what fire builds |
| 15 Dec 2026 | The land became 10 lots wide to fit the colour screen. Bred again at that width, the early leader won about 75 games in 100, not 62 to 66. One run said a stronger hall fixed it (58 to 64); two repeats said 66 to 77. Adopted anyway as a small gain, and a tool written to try many rule changes quickly (`model/sweep.py`) |
| 15 Dec 2026 | Two game variations kept, not one set of rules: the steadier as standard |
| 15 Dec 2026 | The cartridge begun. Stage 1: lands, cursor, marks, bars. Stages 2 and 3: the month and a second stick. A whole game agrees with the Python version month by month |
| 14 Dec 2026 | A web page, with a painting. Three paintings were made and one kept. The page says there is no cartridge yet |
| 29 Dec 2026 | A report of each game, to analyse afterwards, on the studio's reports page. Simulated games first. The cartridge does not make the code yet. That story is in the [`reports` journal](https://github.com/retroverse-studios/reports/blob/main/JOURNAL.md) |
| 29 Dec 2026 | *Eight Counties*, a book of tactics and strategy from eight simulated games, published on the game's page |
| 29 Dec 2026 | The cartridge makes the report's code. I found that in a game I could not win I was stuck until the clock ran out. So a player can now concede, and still gets the report. I wanted that never to happen by accident: a second's hold stops the game and asks, and another push answers |
| 29 Dec 2026 | A menu after the game, for the card, the turn, the replay and the code, where there had been one screen after another. The words that say who won are white, because the towns' colours were hard to read. I scanned a code with my phone, and this build went on the page |

The people who worked out how to make this console do these things are the experts here. I am a long-time watcher who makes things with AI. More of that work is at [2600.retroverse.studio](https://2600.retroverse.studio/), and the method is the subject of the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).
