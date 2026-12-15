# How AI was used to make County Seat

Some people in the Atari 2600 scene would rather not play or support games made with AI. This page is here so they can decide with the facts in front of them. It will be updated as the game is built.

## Where the project is

*County Seat* is a brief, the rules written in Python with computer players that test them, two look tests (ROMs that only draw the board), a first build of the cartridge for two players, a web page and one painting. There is no computer rival in the cartridge, no sound and no manual yet.

## What generative AI models did

- **Design.** Drafted the brief ([`BRIEF.md`](BRIEF.md)), the prior-art list, the README and the making-of page. Suggested the name in a list of six. Proposed that the game has no soldiers, the size of the land, every price, and most of the rules, among them the ones kept for the town that is behind.
- **The rules in Python.** Wrote the model in [`model/`](model/): the rules, a way to play at the keyboard, three computer players with plans and two for testing, a tournament, and a program that breeds stronger players by having them play each other.
- **Trials.** Ran the tournaments and the breeding runs, read the results, and proposed what to change. Found and put right a mistake in the computer players that had made one result look real when it was not.
- **Reading.** Searched for and read what designers have written about balance and comebacks in strategy games, and searched for earlier games of this kind. [`PRIOR-ART.md`](PRIOR-ART.md) says which facts were checked on the web and which are from a model's memory.
- **A second opinion.** A summary of the game and its problems was given to a second AI model, whose advice changed the rules.
- **Tests.** Wrote the 33 checks of the model.
- **Pictures.** The painting at the top of the web page was made by a generative image model. [`art/README.md`](art/README.md) has the prompt. The board on the web page is drawn from a game in the Python model by [`tools/make_site_board.py`](tools/make_site_board.py).
- **Site.** Built the web page in [`site/`](site/).
- **Code.** Wrote the 6507 assembly of the look tests in [`look-test/`](look-test/) and [`colour-test/`](colour-test/), the second with a display routine of its own, and the Python tool that turns a game from the model into the tables it shows.
- **The cartridge.** Wrote the 6507 assembly of the game in [`game/`](game/), the tool that makes its tables from the Python model, and the test that plays the cartridge and the model side by side.
- **Pictures in the look tests.** The colour test's letters and shapes were drawn as text by a model too. The pictures of a house, a shop, works and a hall at each size, and of wood, water and a crossroads, were drawn as text by a model.
- **The game cartridge, sound, manual.** None yet.

More than one model was used, and more may be as the work goes on.

## What I did

I asked whether my city builder could become a game of rivals, quick to play, against the computer first and then for two players. I chose the name. I watched the first rules play and said the late game was dull and money did not matter. I asked for kinds of lot that beat each other, for supply lines, for things on the land to hold, for towns that start in places drawn by chance, for a second town hall that starts weak, for a long game beside the standard one, and for a replay of a game's turning point. I asked for town charters to be tried, worried that they lock a player in, and agreed to drop them. I took the summary to a second model. I said the rules should be tuned by simulation, asked how close the computer players are to a person, and asked whether money could buy strength on the border. I said a lead late in a game should usually hold and that the game should not flip all the time. I asked whether shops should need houses.

I am a long-time watcher of the 2600 scene who makes things with AI. I am not an expert on this machine or on game design. The people credited in [`PRIOR-ART.md`](PRIOR-ART.md) are.

## What AI did not make

The Python language the model is written in, the [dasm](https://dasm-assembler.github.io/) assembler and the [Stella](https://stella-emu.github.io/) emulator, and the image model and the programs that run it, which other people made. The games this one learns from, and the writing on balance that was read, credited with their makers in [`PRIOR-ART.md`](PRIOR-ART.md). No code, text, names, maps or artwork is taken from any of them. *Lot & Block*, whose lots this game borrows, and the lab kit under the look test are this studio's own, made the same way as this game; the kit's fine picture comes from B3/S23, and both stand on methods the 2600 scene's programmers worked out.

## How the work is checked

- I play every game here: in the Stella emulator, in the browser, and from a Harmony cartridge on a real Atari 2600, early in the build and again when it is finished. I also have an UnoCart and a Wi-Fi cartridge and plan to test on those. County Seat's cartridge is a first build for two players, made on 2026-12-15. So far I have watched the computer players play the first rules, on 2026-12-14, and what I saw led to the second rules. I have not yet played the rules as they now stand.
- I check the work by playing it. I do not review the code line by line; the automated checks below do that job.
- The Python model has 33 checks: each rule on its own, that a game plays again exactly from its number and the lots marked, that the computer players beat a careless one, and that the harder rival beats the easier.
- Tournaments play every pair of the three computer plans on 100 lands, each side once. Nothing is trusted on fewer, after a result seen on 20 lands turned out not to hold on 100.
- 23 breeding runs, about 5,000 games each, bred stronger players under each set of rules tried and measured how often the town ahead a third of the way through went on to win.

- The look test is run in a cycle-exact model of the 6507 with a script at the joystick, beside the same pictures in Python. Its 33 checks compare the whole board with the model dot for dot, show each of the 65 pictures a lot can have, and require every frame to be 262 TV lines. The colour test has 29 checks of the same kind, and one frame from a second emulator is compared with the model block for block. I have not yet looked at either in Stella or on a console.
- The cartridge in [`game/`](game/) is driven by scripts at both joysticks in the same model of the 6507, and the Python model is given the same moves. Over three whole games, 404 months, every lot and both towns' money, halls and people were the same after each month, and the same town won: two games to the clock and one by a hall falling.
- The web page was opened in Chrome with no window by a script ([`tools/check_page.py`](tools/check_page.py)), which saved pictures of the top of the page and of two sections. A model looked at the pictures. I have not yet said whether I like the painting.

What these cannot say is whether the game is fun, or what a person will find that the computer players do not. Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/county-seat/issues) or send a pull request.

## The project history

The first commit holds all the work up to 14 December 2026, because the folder was not put under git until then. [`MAKING-OF.md`](MAKING-OF.md) tells what happened before it, and says what that account was written from. The commits carry a co-author line that names the model which helped. Treat the whole of *County Seat* as made with AI help.

More of this kind of work is at [2600.retroverse.studio](https://2600.retroverse.studio/) and [worlds.retroverse.studio](https://worlds.retroverse.studio/), and the way of working is the subject of the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).
