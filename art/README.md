# Art: County Seat

The painting at the top of the web page, and the one on the box. Made with a generative image model:
limn, through SwarmUI, with the SDXL model `juggernautXL_v9`. The model cannot
spell, so the prompt asks for no lettering and all type is set afterwards. The
method is Wake Diver's.

    STYLE="1981 vintage video game box art, epic airbrushed painting, rich saturated gouache and airbrush, 1980s illustration, no text"
    NEG="text, letters, numbers, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime, cartoon, blurry, people faces close up"
    limn -m juggernautXL_v9 -s 1344x768 --seed SEED --negative "$NEG" -o hero-SEED.png "$STYLE, two rival frontier prairie towns of the 1880s American West facing each other across a slow river seen from a hill above, the near town of wooden houses and shops with red roofs and a white courthouse with a clock tower, the far town with blue roofs and its own courthouse, a brick mill with a smokestack, a wooden bridge and a crossroads between them, surveyed square lots and fences, wheat fields, wide Kansas sky with towering clouds, golden evening light, long shadows"

| File | Size | Seed | Notes |
| --- | --- | --- | --- |
| `hero.png` | 1344x716 | 42 | Prairie buildings with red roofs and blue roofs either side of a river, two brick smokestacks, a dirt road through wheat. The towns are mixed together more than facing each other. There is no courthouse, bridge or crossroads. The bottom 52 lines were cut off to remove a scribble like a signature in one corner |

| `box.png` | 896x1152 | 64 | The box and the cartridge's label. Same style line and negative; the prompt is below. A river valley with wooden buildings on both banks, blue roofs near and red roofs across, a dirt crossroads and a big sky. No courthouse, bridge or mill. `tools/compose_print.py` cuts 70 lines off the bottom to lose a scribble like a signature |

    two rival frontier prairie towns of the 1880s American West seen from a hill above, a near town of wooden houses with warm yellow roofs around a white courthouse with a clock tower in the lower left, a far town with blue roofs and its own courthouse in the upper right, a slow river and a wooden bridge between them, a dirt crossroads, a brick mill with a tall smokestack, surveyed square lots with fences, wheat fields, the towns in the lower half and a huge golden evening sky with towering clouds above, long shadows

Seeds 7 and 19 were tried for the box and not kept: 7 has a motor car in it, and 19 is one town. `tools/compose_print.py` sets the type and makes the box, the labels and their PDFs in `site/print/`.

Seeds 11 and 23 were also tried and not kept. Seed 11 is one farm town with a
tall white tower and no river or second town. Seed 23 has a mill and a house
with a blue roof, and telegraph poles with wires that look too modern.

`site/assets/hero.jpg` is the same picture saved as a JPEG.

`wallpaper.png` (1344x768, seed 64) is the wallpaper: wheat fields, farmhouses and a rider under a big sky. It is enlarged to 2560x1440, so it is soft.

`comic/01.png` to `12.png` (1344x768, seeds 101 to 112, with 01, 02, 04 and 10 painted again at seeds 201, 202, 204 and 210) are the comic's pictures, with the same style line; `COMIC.md` has the words and says what each picture shows. The second tries added `signs, signboards, canyon, cliffs, musical instrument` to the negative.

Michael has not yet said whether he likes this picture. It is a first try for the web page.

## The colours

The web page's colours are a prairie at dusk: dark earth, cream, gold, and a
red and a blue for the two towns. They are set in the style sheet in
`site/index.html` and are not yet agreed. The look of the game itself is not
chosen.

Under CC BY-NC-SA 4.0 with the docs: `LICENSE-DOCS`.
