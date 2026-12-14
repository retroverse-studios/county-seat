# Art: County Seat

The painting at the top of the web page. Made with a generative image model:
limn, through SwarmUI, with the SDXL model `juggernautXL_v9`. The model cannot
spell, so the prompt asks for no lettering and all type is set afterwards. The
method is Wake Diver's.

    STYLE="1981 vintage video game box art, epic airbrushed painting, rich saturated gouache and airbrush, 1980s illustration, no text"
    NEG="text, letters, numbers, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime, cartoon, blurry, people faces close up"
    limn -m juggernautXL_v9 -s 1344x768 --seed SEED --negative "$NEG" -o hero-SEED.png "$STYLE, two rival frontier prairie towns of the 1880s American West facing each other across a slow river seen from a hill above, the near town of wooden houses and shops with red roofs and a white courthouse with a clock tower, the far town with blue roofs and its own courthouse, a brick mill with a smokestack, a wooden bridge and a crossroads between them, surveyed square lots and fences, wheat fields, wide Kansas sky with towering clouds, golden evening light, long shadows"

| File | Size | Seed | Notes |
| --- | --- | --- | --- |
| `hero.png` | 1344x716 | 42 | Prairie buildings with red roofs and blue roofs either side of a river, two brick smokestacks, a dirt road through wheat. The towns are mixed together more than facing each other. There is no courthouse, bridge or crossroads. The bottom 52 lines were cut off to remove a scribble like a signature in one corner |

Seeds 11 and 23 were also tried and not kept. Seed 11 is one farm town with a
tall white tower and no river or second town. Seed 23 has a mill and a house
with a blue roof, and telegraph poles with wires that look too modern.

`site/assets/hero.jpg` is the same picture saved as a JPEG.

Michael has not yet said whether he likes this picture. It is a first try for the web page.

## The colours

The web page's colours are a prairie at dusk: dark earth, cream, gold, and a
red and a blue for the two towns. They are set in the style sheet in
`site/index.html` and are not yet agreed. The look of the game itself is not
chosen.

Under CC BY-NC-SA 4.0 with the docs: `LICENSE-DOCS`.
