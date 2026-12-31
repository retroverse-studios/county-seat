# How AI was used to make County Seat

Some people in the Atari 2600 scene would rather not play or support games made with AI. This page is here so they can decide with the facts in front of them. It will be updated as the game is built.

## Where the project is

*County Seat* is a brief, the rules written in Python with computer players that test them, two look tests (ROMs that only draw the board), a build of the cartridge with a title, options, a computer rival and a two-player game, a manual, a web page where the build plays in the browser, a box and labels to print, a tabletop version, a comic and other things to print, and paintings by an image model.

## What generative AI models did

- **Design.** Drafted the brief ([`BRIEF.md`](BRIEF.md)), the prior-art list, the README and the making-of page. Suggested the name in a list of six. Proposed that the game has no soldiers, the size of the land, every price, and most of the rules, among them the ones kept for the town that is behind.
- **The rules in Python.** Wrote the model in [`model/`](model/): the rules, a way to play at the keyboard, three computer players with plans and two for testing, a tournament, and a program that breeds stronger players by having them play each other.
- **Trials.** Ran the tournaments and the breeding runs, read the results, and proposed what to change. Found and put right a mistake in the computer players that had made one result look real when it was not.
- **Reading.** Searched for and read what designers have written about balance and comebacks in strategy games, and searched for earlier games of this kind. [`PRIOR-ART.md`](PRIOR-ART.md) says which facts were checked on the web and which are from a model's memory.
- **A second opinion.** A summary of the game and its problems was given to a second AI model, whose advice changed the rules.
- **Tests.** Wrote the 33 checks of the model.
- **Pictures.** The painting at the top of the web page was made by a generative image model. [`art/README.md`](art/README.md) has the prompt. The board on the web page is drawn from a game in the Python model by [`tools/make_site_board.py`](tools/make_site_board.py).
- **Site.** Built the web page in [`site/`](site/), and the template in [`pages/`](pages/) that gives this repo's documents the page's look. Its browser player is the studio's wrapper round 6502.ts, an emulator by Christian Speckner (MIT), which AI did not make.
- **Code.** Wrote the 6507 assembly of the look tests in [`look-test/`](look-test/) and [`colour-test/`](colour-test/), the second with a display routine of its own, and the Python tool that turns a game from the model into the tables it shows.
- **The cartridge.** Wrote the 6507 assembly of the game in [`game/`](game/), the tool that makes its tables from the Python model, and the test that plays the cartridge and the model side by side.
- **The report's QR code.** Wrote the assembly that packs a finished game into a report and draws it as a QR code, the same in Python, and the test that compares the two. The page that opens is in the [reports](https://github.com/retroverse-studios/reports) repo. The "Open my report" button in the browser player, which takes the same letters from the cartridge's memory, was written with generative AI models too. Its code is in the [reports](https://github.com/retroverse-studios/reports/tree/main/button) repo.
- **Conceding, and the menu after a game.** Wrote the assembly for both and the tests that follow four conceded games to the end.
- **Pictures in the look tests.** The colour test's letters and shapes were drawn as text by a model too. The pictures of a house, a shop, works and a hall at each size, and of wood, water and a crossroads, were drawn as text by a model.
- **Sound.** Wrote the title's tune, the game's eight sounds and the clock's tick, as numbers for the 2600's sound chip. The pitches come from a table of notes that are in tune on the console.
- **The manual.** Wrote [`MANUAL.md`](MANUAL.md). The site's manual page and its PDF are made from it, with the other documents here, by the studio's [landing kit](https://github.com/retroverse-studios/landing-kit).
- **The study book.** Wrote [*Eight Counties*](https://county-seat.retroverse.studio/eight-counties.html) and the programs that measure what it says, in the [reports](https://github.com/retroverse-studios/reports) repo. Michael asked for it, and looked at it before it was published.
- **The box and labels.** A generative image model painted the box picture, and `tools/compose_print.py` sets the type. See [`art/README.md`](art/README.md).
- **The extras.** A quick-reference card, a poster of the ten named lands, two wallpapers and an eight-page comic, *The Count*. The models wrote the comic's words in [`COMIC.md`](COMIC.md), as a draft for Michael to change, and an image model painted its twelve pictures. `tools/make_extras.py` puts them together.
- **The tabletop set.** Wrote the turn-based rules, the tool that draws the PDFs and the 3D pieces, and a trial of 200 games by computer players. See [`tabletop/README.md`](tabletop/README.md).

More than one model was used, and more may be as the work goes on.

## What I did

I asked whether my city builder could become a game of rivals, quick to play, against the computer first and then for two players. I chose the name. I watched the first rules play and said the late game was dull and money did not matter. I asked for kinds of lot that beat each other, for supply lines, for things on the land to hold, for towns that start in places drawn by chance, for a second town hall that starts weak, for a long game beside the standard one, and for a replay of a game's turning point. I asked for town charters to be tried, worried that they lock a player in, and agreed to drop them. I took the summary to a second model. I said the rules should be tuned by simulation, asked how close the computer players are to a person, and asked whether money could buy strength on the border. I said a lead late in a game should usually hold and that the game should not flip all the time. I asked whether shops should need houses. I asked for a way to give up a lost game and still get its report, with a second question so that it is never by accident. I asked for a menu after the game, and for the winner's words in white. I asked for a report of each game to analyse afterwards.

I am a long-time watcher of the 2600 scene who makes things with AI. I am not an expert on this machine or on game design. The people credited in [`PRIOR-ART.md`](PRIOR-ART.md) are.

## The song

*Count Them Up*, the song on the game's page, is not in the cartridge. Generative AI models wrote its words, from the comic in the box, and made its music and singing. Michael Borck picked it by ear from three takes. [How the song was made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## The trailer

The trailer at the top of the game's page was made with [Trailerwright](https://github.com/retroverse-studios/trailerwright). The gameplay in it is recorded from the cartridge, played by a program. Generative AI models wrote the narration and made the paintings, the music and the voice. Michael Borck chose the style, watched the first versions of the studio's trailers and asked for changes. [How the trailers are made](https://trailerwright.retroverse.studio/making-trailers.html).

## What AI did not make

The Python language the model is written in, the [dasm](https://dasm-assembler.github.io/) assembler and the [Stella](https://stella-emu.github.io/) emulator, [pandoc](https://pandoc.org/), which reads the documents for the site, and the image model and the programs that run it, which other people made. The games this one learns from, and the writing on balance that was read, credited with their makers in [`PRIOR-ART.md`](PRIOR-ART.md). No code, text, names, maps or artwork is taken from any of them. *Lot & Block*, whose lots this game borrows, and the lab kit under the look test are this studio's own, made the same way as this game; the kit's fine picture comes from B3/S23, and both stand on methods the 2600 scene's programmers worked out.

## How the work is checked

- I play every game here: in the Stella emulator, in the browser, and from a Harmony cartridge on a real Atari 2600, early in the build and again when it is finished. I also have an UnoCart and a Wi-Fi cartridge and plan to test on those. For County Seat so far: I watched the computer players play the first rules, on 2026-12-14, and what I saw led to the second rules. I played the first two-player build of the cartridge on 2026-12-15 and asked for changes to it. I tried the build with the report's code on 2026-12-29, and the code opened the report on my phone.
- I check the work by playing it. I do not review the code line by line; the automated checks below do that job.
- The Python model has 33 checks: each rule on its own, that a game plays again exactly from its number and the lots marked, that the computer players beat a careless one, and that the harder rival beats the easier.
- Tournaments play every pair of the three computer plans on 100 lands, each side once. Nothing is trusted on fewer, after a result seen on 20 lands turned out not to hold on 100.
- 23 breeding runs, about 5,000 games each, bred stronger players under each set of rules tried and measured how often the town ahead a third of the way through went on to win.

- The look test is run in a cycle-exact model of the 6507 with a script at the joystick, beside the same pictures in Python. Its 33 checks compare the whole board with the model dot for dot, show each of the 65 pictures a lot can have, and require every frame to be 262 TV lines. The colour test has 29 checks of the same kind, and one frame from a second emulator is compared with the model block for block. I have not yet looked at either in Stella or on a console.
- The cartridge in [`game/`](game/) is driven by scripts at both joysticks in the same model of the 6507, and the Python model is given the same moves. Over three whole games for two players, every lot and both towns' money, halls and people were the same after each month, and the same town won: two games to the clock and one by a hall falling. The cartridge's computer rival is checked against its own Python version: given 36 positions it chose the same lot and kind, and three whole games against it agreed month by month. The title and options are checked by what the cartridge holds, not by their picture. After each whole game the report card, the turn and the boards shown again are compared with Python versions of the same sums, and the sounds are checked by what is sent to the sound chip. A pretend cartridge with less RAM checks that the game goes on without its kept boards.
- The report and its QR code are compared with the ones the Python version makes, square for square, for five whole games and 60 more endings. Four conceded games are followed to the end, and each player asks to concede at nine moments of a month.
- The numbers in *Eight Counties* come from more than 30,000 simulated games. The program that makes the book checks what each chapter says against the games, and stops if something is not so.
- The web page was opened in Chrome with no window by a script ([`tools/check_page.py`](tools/check_page.py)), which saved pictures of the top of the page and of two sections. A model looked at the pictures. I have not yet said whether I like the painting.

What these cannot say is whether the game is fun, or what a person will find that the computer players do not. Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/county-seat/issues) or send a pull request.

## The project history

The first commit holds all the work up to 14 December 2026, because the folder was not put under git until then. [`MAKING-OF.md`](MAKING-OF.md) tells what happened before it, and says what that account was written from. The commits carry a co-author line that names the model which helped. Treat the whole of *County Seat* as made with AI help.

More of this kind of work is at [2600.retroverse.studio](https://2600.retroverse.studio/) and [worlds.retroverse.studio](https://worlds.retroverse.studio/), and the way of working is the subject of the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).
