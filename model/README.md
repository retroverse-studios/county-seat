# The model

County Seat's rules in Python, with the computer's players, so the game can be played and its numbers tried before any cartridge exists. Every number here is a guess.

This is the third set of rules, from 2026-12-14. It is the second set made simpler, with two rules added for the town that is behind: a town pays for its size, money buys a rally and no longer buys a lot a size, the town with fewer people grows faster, works have no upkeep of their own, at most four shops pay and each needs three houses, and town charters are gone. The earlier sets and what was wrong with them are further down.

## Play it

```
python3 play.py                    you against the computer
python3 play.py --rival hold       the rival's plan: spread, hold or bank (by chance if you do not say)
python3 play.py --level easy       easy, normal or hard (normal if you do not say)
python3 play.py --stubborn         a rival that never answers what you build
python3 play.py --hidden           you see where the rival's lots are, not what they are
python3 play.py --two              two people, one keyboard
python3 play.py --watch spread bank  two of the computer's players
python3 play.py --game long        quick (3 minutes), standard (5) or long (10)
python3 play.py --rules boom       the variation with more money and more halls taken
python3 play.py --seed 7           the land numbered 7
python3 play.py --speed 0.4        slower: seconds a tick (0.25 if you do not say)
python3 play.py --set rally=2      change a rule for one game
python3 test_model.py              the checks
python3 tourney.py                 the three plans against each other
python3 evolve.py                  breed stronger players and ask whether a lead decides the game
```

Run it in a terminal window of at least 50 by 12 characters. It needs Python 3 and nothing else.

| | One player | Two players: WEST | Two players: EAST |
| --- | --- | --- | --- |
| Move the cursor | Arrow keys | W A S D | Arrow keys |
| Fire: mark the lot | Space | F | Space |
| Next tool | T | E | / |

Q leaves. When a game ends, R plays the turning point again. A keyboard is a poor stand-in for two sticks: it passes on one held key at a time, so two people have to tap.

| On the screen | What it is |
| --- | --- |
| `[h2]` | A lot of yours (WEST): a house of size 2 |
| `:w3:` | A lot of the rival's (EAST): works of size 3 |
| `h` `s` `w` | House, shop, works |
| `[s.]` | Marked, and not yet built on |
| `[hx]` | Cut off from its hall |
| `[H2]` | A capital letter: the lot is on a crossroads |
| `##` | A hall. `#.` `#1` `#2` is a second hall, marked or still growing |
| ` ** ` | A crossroads nobody holds |
| ` ^^ ` `~~~~` | Wood, water |
| `:??:` | With `--hidden`: a rival lot |

A lot just taken shows bold.

## The rules as they stand

**The land.** 10 lots by 8 (12 by 8 until 2026-12-15; `COUNTY_SEAT_W=12` plays the old width): plain, wood, water and three crossroads, drawn from a number. The two halls are put down by chance. They are at least eight lots apart on foot, going round water, so two towns can face each other across a river. A land is thrown away and drawn again unless each town is nearer to about the same amount of ground (within four lots). The crossroads go on ground that is as far from one hall as from the other. Each town starts with its hall and $12.

**Time.** A tick is a quarter of a second, the time a cursor takes to move one lot. Moving, changing tool and pressing fire each take a tick. Eight ticks are a month, two seconds. The standard game lasts 150 months: five minutes. Quick is 90 months and long is 300.

**Marking a lot.** You can mark an empty lot that touches your hall or one of your built houses. Shops and works do not extend your reach. Water cannot be marked. You can also mark one of your own lots for a different kind, which pulls down what is there.

| Kind | Price | What it is for | Beats |
| --- | --- | --- | --- |
| House | $3 | People: one for each size. Lets you mark the lots beside it | Shops |
| Shop | $5 | Money: $1 a month, whatever its size, for up to four shops | Works |
| Works | $8 | Strength in attack | Houses |

Wood costs $2 more, for clearing it.

**Shops need customers.** A town needs three built houses for each shop that pays, and four shops at most pay. So twelve houses keep four shops in business. You may build more shops: a fifth is a spare if one is taken or cut off, and a shop on the border beats works. It earns nothing, holds no people and adds to the size the town pays for. `play.py` shows "shops paying 3 of 5".

**A rally.** Mark a built lot of yours for the kind it already is, and for the price of the kind it is 2 stronger for three months, which is six seconds. Then it fades. A lot cannot be rallied again until it has. This is what money buys on the border: a push, or a held line, that lasts a moment and has to be paid for again.

**A second hall.** The fourth tool is HALL, at $30. It goes on a house of yours that has grown to full size and is in supply, so you choose the place: somewhere better than where chance put your first. A town has two halls at most.

- It starts as a marked lot with no strength, and grows as buildings do. A hall's strength is its size and one more (2, 3, then 4), and it has 2 more in its own defence for each size. So a new hall is weak for about half a minute, and the first hall is at full strength from the start.
- A hall, once built, pays $2 a month, lets you mark the lots beside it, and is a place supply can be traced from. An arm of town with its own hall cannot be cut off.
- A taken hall is pulled down: the lot goes to the taker, bare. Lose one of two and you play on, and may found another. Lose your last and you lose the game.

**Each month, in this order:**

1. **Supply.** A lot is in supply if a chain of its own town's lots, touching side to side, joins it to one of its halls. A lot that is cut off has no strength, pays nothing, costs nothing and does not grow. It is still yours, and comes back when the chain is mended.
2. **Money.** Each built hall pays $2, each paying shop pays $1, and each crossroads you have built on pays $2. Then the town pays for its size: nothing up to 12 built lots, and $1 for every four more. So a town of 40 lots pays $7 a month and a town of 20 pays $2. A town that cannot pay is left with nothing; that month nothing in it grows, and each of its works drops a size. A town holds at most $99.
3. **Building.** A marked lot is built on with one chance in two. A building grows a size with about one chance in six, up to size 3. In the town with fewer people both chances are doubled: people move to where there is room.
4. **The border.** See below.
5. **The clock.**

**The border.** Every built lot has a strength, which is its size: 1, 2 or 3. A marked lot with nothing built, or a lot cut off, has none. A full hall has 4.

For each lot, the game adds up two numbers:

A rallied lot has 2 more.

- **Defence:** the lot's own strength, and the strength of its own town's lots on the eight lots round it. A full hall has 6 more.
- **Attack:** the strength of the other town's lots on those eight lots. Works count 2 more than their size when they attack. A lot counts double if it is the kind that beats the lot under attack.

If the attack is greater, the lot changes hands. Every lot is judged before any changes, so the order they are looked at in does not matter.

So a line of houses facing a line of houses does not move. To move it you put works against houses, shops against works or houses against shops, or you go for a lot that sticks out and has few friends round it, or you cut the chain behind it.

**A taken lot** keeps its kind and goes back to a marked lot with nothing built. It cannot change hands again for three months, which is six seconds.

**The end.** Take the rival's last hall and you win at once. Otherwise, when the clock runs out, the town with more people wins. A house holds as many people as its size. A crossroads with anything built on it counts as four more. Shops and works hold nobody.

## The computer's players

Each moves a cursor as a person does and pays what a person pays. Each gives every lot it could mark a score, walks to the best and marks it. All three share the same good sense: houses on open land, shops behind the lines, a crossroads when one is in reach, the kind that beats what the rival has put opposite, and nothing it cannot pay for. They rally a border lot when they have money to spare. With $20 in hand they rebuild a border lot as the kind that beats its neighbours. With $60 they found a second hall, away from the border and from the first. A plan is the set of numbers that says what it cares about most.

| Player | What it is |
| --- | --- |
| spread | Houses first. One shop for every eight lots |
| hold | One shop for every five lots, and works on every open lot where the towns meet |
| bank | One shop for every four lots, then spends. Named for banking money, not for a river bank |
| careless | Any lot, any tool. A test player |
| idle | Never touches the stick. A test player |

**Looking one step ahead.** A player can be given foresight. For its six best moves it then asks what the next border step would bring if that lot stood built: rival lots that would fall, lots of its own that would be saved, and rival lots that would be cut off from their hall. The three hand-written players have none. Bred players (below) are given as much as breeding finds useful. It is one step only: such a player sees a supply cut one lot away and cannot plan a feint.

The three levels are a slower hand, more chance in the choices, and how much the rival answers what you build:

| Level | Acts | Answers what is opposite it |
| --- | --- | --- |
| Easy | One tick in three | Never. It is stubborn: it builds to its plan whatever you do, so you can read it and beat it with the right kind of lot |
| Normal | One tick in two | Somewhat |
| Hard | Every tick | Fully |

`--stubborn` makes any level stubborn.

The computer sees all of your town, with or without `--hidden`. If hidden lots become part of the game, a fair rival would have to guess as you do.

## What bred players say

All from 2026-12-14. `python3 evolve.py` starts from a crowd of 16 players whose numbers are drawn by chance, plays them against each other, keeps the better half, makes children from them with small changes, and repeats for 25 rounds. It then sets two bred players of equal strength against each other and asks the question that matters: **does an early lead decide the game?**

"Ahead at 1/3 wins" is, of games with a leader a third of the way through, the share that leader went on to win. 50 would mean the lead told nothing; 100 would mean the game was over by then. Each figure is from 120 games, so a gap of less than about eight between two rows may be chance. Where there is a range, it is two pairings.

| Rules | Ahead at 1/3 wins | Ahead at 2/3 wins | Times the lead changes | Hall taken, in 100 |
| --- | --- | --- | --- | --- |
| The second rules: paying for size, works upkeep | 80 to 90 | 96 to 98 | 2.6 to 4.2 | 10 to 17 |
| Made simpler: a town pays for its size, nothing else new | 84 to 92 | 92 to 98 | 2.6 to 3.4 | 13 |
| That, and a lot falls when attack equals defence (`margin=-1`) | 88 to 91 | 98 to 99 | 2.6 | 5 to 7 |
| That, and a taken lot is safe one month, not three (`cool=1`) | 83 to 89 | 98 | 2.6 to 3.4 | 9 to 10 |
| That, and upkeep twice as steep (`town_shift=1`) | 89 to 95 | 95 to 100 | 2.9 to 3.0 | 0 to 3 |
| That, and the smaller town has 1 more defence a lot (`underdog=1`) | 86 to 90 | 94 to 97 | 3.0 to 3.1 | 8 to 10 |
| That, and 2 more (`underdog=2`) | 80 | 93 to 94 | 3.7 | 2 |
| That, and a paid rally (`rally=2`) | 75 to 79 | 88 to 92 | 3.9 to 4.2 | 20 to 27 |
| That, and newcomers (`newcomers=1`) | 82 to 87 | 98 | 8.7 to 9.1 | 0 |
| Rally and underdog 2 | 81 | 94 to 98 | 3.1 | 2 to 8 |
| **Rally and newcomers: the rules as they stand** | **52 to 75** | **72 to 91** | **7.4 to 12.7** | **2 to 9** |
| Rally, newcomers and underdog 2 | 52 to 62 | 63 to 64 | 16.5 to 17.5 | 2 to 4 |

Rally and newcomers was bred three times from different crowds. The early leader won 66 to 68 games in 100 in the first, 75 in the second, and 52 to 65 in the third. An earlier, smaller run of the simpler rules, before the players could look ahead, gave 75 to 78 where this table has 84 to 92; the larger run is the one to trust.

1. **Without a rule for the town behind, the game runs away.** Between good players the town ahead a third of the way through wins more than four games in five. Michael suspected this before it was measured. The lively late game the first tournaments showed was partly weak play.
2. **Stirring the border does not help.** Ties that fall and a shorter safe time make more lots change hands and leave the leader where it was. The lead is in land, people and money together, so the town behind has nothing the leader lacks.
3. **Rally and newcomers together do what neither does alone.** The early leader wins about two games in three, the lead changes seven to thirteen times, and a hall falls in fewer than one game in ten. A lead at two thirds still holds in about four games in five, so a game is open for most of its length and then settles.
4. **All three together go too far.** The town ahead at two thirds wins only 64 in 100. Being ahead then means little, and the game would feel like chance. So there is a dial, and where to set it is for a person playing to say.
5. **One hall makes it worse.** Under the simpler rules with no second hall the early leader won 94 or 95 in 100. The second hall is a comeback rule.
6. **Keeping a rebuilt lot's size at double the price did not help** (`convert_keep=1`). It makes changing course cheap for the richer town as well.
7. **Looking one step ahead is worth a little.** A bred player beat a copy of itself with no foresight in 46 to 61 games in 100, mostly 51 to 57.

What this cannot say. Bred players are a small search: sixteen players, 25 rounds. They beat the hand-written players in 69 to 88 games in 100 under the standing rules, so they are better, and they are still one kind of player with one step of foresight. A person will find things they do not. And no number here says whether the game is fun.

## The land 10 lots wide

On 2026-12-15 the land went from 12 lots wide to 10, to fit the screen. The numbers above were all measured at 12. Bred again at 10, between equals:

| Rules | Ahead at 1/3 wins | Ahead at 2/3 wins | Hall taken, in 100 |
| --- | --- | --- | --- |
| Unchanged, two runs | 76, 76, 79, 69 | 90, 91, 90, 83 | 20 to 22, then 5 to 8 |
| Halls at least 11 apart | 74, 67 | 94, 80 | 0 to 2 |
| `hall_guard=3`, three runs | 64, 58, 75, 66, 73, 77 | 77, 74, 93, 86, 87, 91 | 2 to 7 |
| Both | 69, 81 | 90, 95 | 2 to 4 |

A narrower land leaves less room to come back, and the early leader wins more often: about 75 in 100, against 62 to 66 at 12 wide. The first run with a stronger hall looked like a cure (58 to 64). Two more runs did not agree (66 to 77). Its average is about 69, a small gain, and it is now the rule. Runs of the same rules differ by about 10 in 100, so smaller differences than that cannot be seen this way.

## Trying many rules quickly

`python3 sweep.py` plays a few hundred games under each of about 40 single changes to the rules and ranks them by how close the game comes to what is wanted: the town ahead a third of the way in wins about 60 games in 100, the one ahead at two thirds about 80, and no plan beats another by much. `--pairs 5` then tries the best five two at a time.

It uses the same six players every time: the three hand-written plans and three bred on the land 10 lots wide (`bred.json`). They are not bred again for each change, so it is a rough guide. A change that looks good here is then bred for with `evolve.py`, more than once.

The first sweep, 600 games a change, with the rules as they are at 74 (ahead at 1/3 wins) and 84 (at 2/3):

| Change | 1/3 | 2/3 | Then bred for |
| --- | --- | --- | --- |
| No upkeep (`town_upkeep=0`) | 62 | 80 | Two runs: 75, 73, 68, 68. The gain went when the players adapted |
| 4 minutes (`months=120`) | 65 | 85 | Not yet |
| Upkeep from 16 lots (`town_free=16`) | 71 | 85 | One run: 65, 62, with a hall taken in 17 to 25 games in 100 |
| 3 shops pay (`shop_most=3`) | 72 | 92 | No better than 4 |
| No ring (`ring=0`) | 82 | 94 | |
| No newcomers (`newcomers=0`) | 87 | 95 | |

Upkeep from 16 lots, bred three times in all: 65, 62, 65, 64, 72, 76 at a third (67 on average, against about 69 as the rules are), 78 on average at two thirds (against 85), and a hall taken in 8 to 25 games in 100 (against about 4). A little less decided, and far more games ended by a hall falling.

`--league` gave, for the same changes: as it is 74, no upkeep 70, upkeep from 16 lots 71, upkeep doubled 79. That is close to what breeding said, where the six fixed players had no upkeep at 62.

**Is a late comeback play or chance?** (`python3 late_swings.py`)

| | Rules as they are | Upkeep from 16 lots |
| --- | --- | --- |
| Positions at two thirds where 8 endings with other dice all had the same winner | 71 in 100 | 69 |
| Endings that went against the position's usual one | 6 in 100 | 7 |
| A bred player behind at two thirds came back, against spread, hold, bank | 32, 10, 28 in 100 | 29, 24, 35 |
| The plan behind against the bred player came back | 8, 5, 10 in 100 | 10, 7, 8 |

About seven positions in ten are settled whatever the dice do, and the dice turn about one ending in fifteen. The better player comes back from behind about three times as often as the weaker one. So a late comeback is mostly play. The two sets of rules do not differ in this.

Michael's decision, 2026-12-15: both are kept, as game variations. The standard game is the rules as they are. The second, `boom` here (the name is a working one), has upkeep from 16 lots. `VARIATIONS` in `game.py` holds them, and the cartridge will offer the choice on its options menu.

**The rival the cartridge will have** (`python3 cart_rival.py`)

The three plans choose with Python's random numbers, which a 2600 cannot copy. `cart_rival.py` is the same good sense in whole numbers, with chance from a shift register, written so the cartridge's rival can make exactly its choices and be checked against it. Games won in 100 against the three plans at their hardest, 50 lands, a side each:

| The cartridge's rival | v spread | v hold | v bank |
| --- | --- | --- | --- |
| Hard, playing spread | 59 | 49 | 38 |
| Hard, playing hold | 42 | 43 | 40 |
| Hard, playing bank | 47 | 54 | 48 |
| Normal, the three plans | 22 to 26 | 20 to 41 | 16 to 31 |
| Easy, the three plans | 2 to 17 | 20 to 29 | 6 to 22 |

So the hard one is about level with the Python plans, and the two lower levels are clearly easier.

**Players that choose by chance** (`python3 random_play.py`, 200 games a pairing). One mashes the stick. One makes any move the rules allow, on any lot. Against the three plans and a bred player, the first won at most 1 game in 100 and the second at most 2. So a plan matters, which is the least a strategy game must show.

A figure here is good to about 5 either way. The sweep is right about what is plainly bad, and it was wrong about its best find: players that are not bred for a rule do not show what the rule does once someone plays to it.

## What the tournament says

`python3 tourney.py --plans --games 100`, on 2026-12-14, under the rules as they stand. The three hand-written players, every pair on 100 lands, each side once. Games won, as a percentage; the row beat the column.

| | spread | hold | bank |
| --- | --- | --- | --- |
| spread | | 48 | 47 |
| hold | 50 | | 50 |
| bank | 52 | 48 | |

| Measure | Between the three plans |
| --- | --- |
| Times the lead changes | 10 to 11 |
| Games ended by a last hall taken | 4 to 6 in 100 |
| Months a town sits on $99 | 0 to 4 in 100 |

The three plans are level. It is not a ring: no plan is the answer to another. They are three ways to play that are worth about the same.

### Shops, and what brought them back

Before the shop rules, bank beat spread in 64 games in 100 and hold in 60, sat on the $99 limit for half the game, and bred players built a shop for every two or three lots.

| Rule | Bank beats spread, hold | Spread beats hold | Months bank sits on $99, in 100 | Lands |
| --- | --- | --- | --- | --- |
| None | 64, 60 | 63 | 45 to 54 | 100 |
| A shop pays only with a house beside it (`shop_customers=1`) | 73, 66 | 57 | 38 to 52 | 60 |
| A rally at double the price (`rally_price=2`) | 74, 62 | 62 | 36 to 38 | 60 |
| Six shops pay at most (`shop_most=6`) | 59, 55 | 52 | 16 | 60 |
| Four shops pay at most | 52, 52 | 50 | 3 to 4 | 100 |
| Four at most, two houses each (`shop_houses=2`) | 57, 54 | 42 | 3 to 4 | 100 |
| **Four at most, three houses each: the rules as they stand** | **52, 48** | **48** | **2 to 4** | **100** |

Between bred equals, 120 games a figure:

| Rule | Ahead at 1/3 wins | Ahead at 2/3 wins | Times the lead changes | Hall taken, in 100 |
| --- | --- | --- | --- | --- |
| None (three breedings) | 52 to 75 | 72 to 91 | 7.4 to 12.7 | 2 to 9 |
| Six shops pay at most | 49 to 58 | 66 to 70 | 11.2 to 13.1 | 5 to 7 |
| Four shops pay at most | 61 to 64 | 69 to 82 | 12.8 to 14.6 | 2 to 5 |
| Four at most, two houses each | 65 to 68 | 73 to 83 | 8.7 to 9.3 | 11 to 12 |
| **Four at most, three houses each** | **62 to 66** | **77 to 85** | **7.7 to 8.1** | **5 to 6** |

The cap alone levels the plans. Michael asked whether a shop should also need houses, so that the opening is not "four shops as fast as you can". With three houses a shop the plans stay level, the lead changes eight times and not fourteen, and the town ahead at two thirds wins about four games in five. He had said he did not want a game that flips all the time; this is the calmer of the two. The house rule has been bred once.

### What is still wrong

1. **Nobody has played it.** Every number here is from the computer's players.
2. **There is no ring of plans.** The three are level, which may be enough.
3. **The levels rank on the spread plan and less well on the hold plan.** Measured before the shop rules: on 60 lands normal beat easy in 81 games in 100, hard beat normal in 70 and hard beat easy in 92 on spread; on hold, hard beat easy in 26 games of 40. Not run again since.
4. **About one lot changes hands every two seconds.** Whether a person can follow that, nobody yet knows.
5. **The land is fair.** A tournament seemed to show the western town winning 40 to 48 games in 100. Each plan against itself on 600 lands gave 890 wins to the west and 871 to the east, with 39 drawn. The table had counted a drawn game as a western loss; it now counts half to each.

## What the second rules found

Kept as a record. All of it was measured before the rules were made simpler, and most of it before a wrong sum was put right in the computer's players: they counted a shop's income by its size after shops went to a flat $1, and so built more works than they could pay for.

### Town charters, tried and dropped

Each town chose a charter before the game: farm (cheap houses that hold more people), mill (cheaper, stronger works with no upkeep) or market (cheaper, stronger shops). On 150 lands they seemed to make a ring: mill beat farm in 70 games in 100, farm beat market in 62, market beat mill in 56. With the sum put right, on 80 lands, farm beat market in 59, mill beat farm in 54 and mill beat market in 52. There was no ring. Michael's worry had been that a choice made before the game locks a town into one way of playing, and a second opinion said the same, so charters were taken out.

A lesson from the search: a set of numbers that looked like a ring on 20 lands was not one on 100. Nothing here is trusted under 100 lands.

### Why money piled up, and what fixed it

A town earned about four times what a hand on the stick could spend: a full-size shop paid $3 a month, eight shops paid $24, and one cursor marks about one lot a month, at $3 to $8. A town spent about $1,000 in a game and lost the rest at the $99 limit. A shop now pays $1 a month whatever its size. The second fix, money buying a lot a size, was dropped later: bred players showed it fed the town already ahead. The rally took its place as the thing to spend on.

### Game lengths

30 lands each, under the second rules before the money rules, so these are rough.

| Game | Months | What the trials showed |
| --- | --- | --- |
| Quick | 90, three minutes | A last hall is taken in 2 to 8 games in 100. It ends soon after the land fills, so it is mostly a race |
| Standard | 150, five minutes | As above |
| Long | 300, ten minutes | A last hall is taken in 7 to 20 games in 100. The border keeps moving to the end: 74 to 91 lot changes in the second half. The lead still changes about three times, so the extra five minutes add fighting and not more turns of fortune |

### Playing a game again

A game follows wholly from its number and the list of lots marked, so it can be played again exactly. `replay()` in `game.py` does it and a check holds it to the first playing. `turning_point()` picks the month the lead last changed hands. After a game, R in `play.py` shows eight months either side of it at half speed.

The computer's players mark about 380 lots a game between them, and at most 520 in the trials. At three bytes a mark that is about 1.5K: it fits the RAM of a 3E cartridge and not a Superchip's.

### Each new rule, switched off

40 lands each, so these are rougher. They were run before the second hall and the money rules were added. Each line is those rules with one thing taken away.

| Without | Spread beats hold, bank | Hold beats bank | What it shows |
| --- | --- | --- | --- |
| Nothing | 54, 60 | 60 | |
| The ring (`ring=0`) | 57, 72 | 79 | Bank falls to about one game in four |
| Supply (`supply=0`) | 66, 64 | 66 | Spread gains: a long thin town is no longer a risk |
| Crossroads (`prizes=0`) | 62, 69 | 68 | Spread gains: there is nothing to go out of your way for |
| Chance starts (`starts=0`) | 50, 69 | 75 | Bank falls. Halls in the corners are the farthest apart they can be, and fewer halls are taken |

All four pull the plans closer together.

## Things to try

`--set` changes a rule for one run, in `play.py` and `tourney.py` alike. The rules and their names are at the top of `game.py`.

| Try | What it does |
| --- | --- |
| `--set ring=0` `supply=0` `prizes=0` `starts=0` | Each new rule off, as above |
| `--set rally=0` `newcomers=0` | Each rule for the town behind, off |
| `--set shop_most=0 shop_houses=0` | Every shop pays. Shops win |
| `--set shop_customers=1` | A shop pays only with a house beside it |
| `--set underdog=2` | The smaller town has 2 more defence a lot. With the other two it is too much |
| `--set improve=1 works_upkeep=1 town_upkeep=0 rally=0 newcomers=0` | The second rules |
| `--set convert_keep=1` | A rebuilt lot keeps its size, at double the price |
| `--set halls=1` | No second hall |
| `--set shop_flat=0` | A shop pays its size, as before. Money piles up again |
| `--set grow_chance=0` | Nothing grows unless it is paid for. A harsh game where the richer town wins |
| `--set hall_guard=3` | Halls harder to take |
| `--set ring_way=1` | The ring of kinds the other way: houses beat works beat shops beat houses |
| `--set price.hall=50` | A dearer second hall |
| `--set ring=2` | A kind counts three times against the kind it beats. A wilder border |
| `--set works_bonus=1` | Weaker works. In an early trial spread then beat hold in 75 games in 100 |
| `--set cool=5` | A taken lot is safe for ten seconds. A calmer border |
| `--set margin=-1` | A lot falls when attack equals defence |
| `--set town_shift=1` | Upkeep twice as steep |
| `--set months=90` | A three-minute game |
| `--set min_walk=5` | Halls may start closer together |
| `--set flat=0 works_defend=1 ring=0 supply=0 prizes=0 starts=0` | The first rules |

## The first rules, and what was wrong with them

The first model had halls in opposite corners, land the same for both, and strength by kind alone: a house or shop 1, a full house 2, works 2 to 4, in attack and defence alike. Hold beat spread in 68 games in 100 and bank in 96. A line of houses could be broken only by works, so the border stopped moving once the land was full, after about 100 seconds of 300. Michael watched it on 2026-12-14 and saw the same: a dull late game, and money that did not matter.

Two things from the first trials are still here. The winner is the town with more people, not more lots: with lots, every plan grew the same town and houses were worth nothing once the land was full. And under those rules works needed upkeep: without it, works won every game. Now that works attack and do not defend, and a town pays for its size, they have none of their own.

## For the cartridge

- Upkeep is a count of lots, a subtraction and two shifts.
- A rally needs two more bits a lot, for the months it has left.
- The shop rules are a count of houses, a division by three (or a short table) and a comparison with four.
- Newcomers needs each town's people counted once a month, which the end of the game needs anyway.
- A lot is one byte: two bits each for the owner, the kind, the size and the months it is safe. A hall is a kind, so a second hall needs no more room.
- Two more bits a lot are kept apart, 24 bytes in all: "cut off", and "to be taken" for the border step, which judges every lot before changing any.
- Supply is a flood from each hall through its town's lots. On 96 lots it can be spread over a few frames, as Lot & Block spreads its sums.
- Chance comes from a 16-bit shift register (`Dice` in `game.py`), which a 6507 does in a few instructions, so a cartridge can be held to this model month by month.
- Drawing a fair land may take many tries. The cartridge can try one a frame behind the title screen, or keep a list of numbers known to give fair lands.
- The computer's players draw their own chance from Python's `random`. That must move to the shift register before a cartridge rival can be held to them.
