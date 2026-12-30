# espboards-brand

The espboards logo: the generator that draws it, and the finished files every project uses.
Projects only copy files from `dist/`; nothing else needs to run Python.

## Which file to use

| Need | File |
| --- | --- |
| Logo next to the name, light background | `dist/svg/colour/lockup-light.svg` |
| Logo next to the name, dark background | `dist/svg/colour/lockup-dark.svg` |
| Site header (drawing 35 px tall) | `dist/svg/colour/lockup-light-small.svg` / `lockup-dark-small.svg` |
| Logo alone, with its clear space built in (avatars, app icons) | `dist/svg/colour/icon.svg` |
| Logo alone, cropped tight to the leg tips | `dist/svg/colour/mark.svg` |
| Favicon | `dist/favicon.svg`, `dist/favicon.ico` (16, 32, 48), `dist/png/favicon-*.png`: the small mark cropped tight, no clear space |
| iOS home screen | `dist/png/apple-touch-icon.png` (180, white ground) |
| Web app manifest | `dist/site.webmanifest`, beside `dist/png/` (its icon paths are relative: keep the two together or edit the paths). Icons 192 and 512, plus the Android icon below as `maskable`; white top bar, dark ground |
| Android home screen ("maskable" icon) | `dist/png/icon-maskable-192.png`, `-512.png` (`dist/svg/colour/icon-maskable.svg`): the colour logo on the dark ink #0B1220, its ink inside a circle of 0.34 x the size, so any shape a phone cuts it to keeps the whole logo |
| Social media | `dist/social/`: profile picture (1080 and 500, the logo on dark), YouTube banner 2560 x 1440, X header 1500 x 500, Facebook cover 1640 x 924, GitHub repo preview 1280 x 640, a 16:9 cover 1920 x 1080 (Pinterest, Discord), LinkedIn page cover 4200 x 700, Etsy shop banner 3360 x 840, and see-through logo PNGs in `dist/social/logo/` (chip in colour and white, logo with name for dark and light) |
| Share picture (og:image, 1200 x 630) | `dist/png/share.png`: the site default. `dist/png/share-light.png`: a light spare (GitHub repo preview, email header) |
| Email and places that take no SVG | `dist/png/lockup-light-70.png` and friends (height in the name) |
| One flat colour (print, embroidery, 3D print) | `dist/svg/print/` (flat #1F66DD, dark name) |
| Mono | `dist/svg/black/`, `dist/svg/white/` |

Every `-small` file is the small-size version: use it whenever the drawing is shown 64 px tall or smaller.

## Rules

- **Small sizes.** At 64 px and below, use the `-small` files. Only the circuit inside the chip is smaller (x 17/19), so its rings keep one more trace width of air from the chip edge; the chip, corners, legs and box are identical.
- **Clear space.** One leg reach of air (127.5 on the 1000 grid, about 16% of the drawing's height) around the ink, for every use. `icon` files include it; `mark` and `lockup` files are cropped tight to the ink, so leave it around them. The favicon is the one exception: a browser tab frames it, so it is the tight small mark and the chip gets every pixel.
- **Minimum size.** 16 px (the favicon).
- **Do not** recolour the full-colour logo, stretch it, add shadows, or paint the traces: they are see-through cut-outs and must show the background.
- **The name** is "ESPboards" (ESP in capitals), set in Barlow and drawn as outlines: ESP at weight 152, boards at 120. Never retype it in another font.

## The system

Everything comes from the chip body, 540 on a 1000 canvas, through the golden ratio (phi) for the big proportions and small whole numbers for the small parts. `generator/system.py` holds every number with its rule:

| Part | Rule | Value |
| --- | --- | --- |
| Leg row and circuit span | body / phi | 333.7 |
| Grid pitch | span / 3 (4 columns) | 111.2 |
| Trace width s | pitch / 5 | 22.25 |
| Via pad / ring | s / 2s | 22.25 / 44.5 |
| Loose trace end | round tip flush with the via rings (1.5s) | 33.4 |
| Leg width | 4 legs + 3 spaces fill the row, space = leg / phi | 57.0 |
| Leg reach (tip to body) | body / phi^3 | 127.5 |
| Leg gap to body / leg corners | s / s/2 | 22.25 / 11.1 |
| Chip corner | margin / phi (= leg reach / 2) | 63.7 |
| Trace bends | centre-line radius s | 22.25 |
| Clear space | leg reach | 127.5 |
| Optical nudge (icon files) | logo one trace width below the box centre | 22.25 |
| Name: caps | across the leg row (= body / phi) | 333.7 |
| Name: gap from leg tips | body / phi^2 (= 2 x margin) | 206.3 |
| Name: weights | Barlow wght = stem width: boards = leg, ESP = leg x sqrt(phi) | 120 / 152 |
| Small version | circuit x 17/19: rings keep one more s of air | 0.895 |

Colours: body #1F66DD (flat for the first 1/phi^2) to #1747C2, wedge #0A9FE6 to #1C6FDF, legs #1F66DD to #3D8BF0, pads #1038B0 to #0A9FE6. Name #0B1220 on light grounds, white on dark.

## How it is built

`docs/construction/` holds ten drawings, one rule per step: the body, one span, the grid, vias, the antenna, the legs, the corners, the colours, the name, and clear space with small sizes. `build.py` draws them from the same `system.py` as the logo, so they never go out of date.

`docs/brand/` is the brand sheet: the logo as it is used, one tile per use (on white, on dark, with the name, one colour, small sizes in real pixels, icons and avatars, colours, the name, clear space and minimum size, don'ts), and `brand-sheet.svg` with every tile on one page. `sheet.py` draws them after `dist/`, from the same files.

## Rebuild

```sh
pip install -r generator/requirements.txt    # fonttools, uharfbuzz
brew install librsvg                         # rsvg-convert, for the PNGs
python3 generator/build.py                   # rewrites dist/ from scratch
```

`build.py` deletes and rewrites `dist/` and rewrites `docs/construction/` and `docs/brand/` every run: never edit those files by hand.

## Files

- `generator/system.py`: every number and path.
- `generator/render.py`: draws the SVG (traces and rings are mask cut-outs).
- `generator/wordmark.py`: outlines the name from Barlow.
- `generator/lockup.py`: places the name next to the logo.
- `generator/steps.py`: the construction drawings.
- `generator/sheet.py`: the brand sheet.
- `generator/share.py`: the share pictures; every word is Barlow drawn as outlines.
- `generator/social.py`: the social media pictures. The banners (picked 2026-12-30) put the name, the headline and the address on the left and the DevKitC pinout on the right, fading out, centred as one group inside the area each network always shows.
- `generator/assets/devkitc-pinout.svg`: a copy of espboards `content/boards/esp32/pinouts/esp32-devkitc-pinout-high-resolution.svg`, used by the banners. When that sheet changes, copy it again and rebuild.
- `generator/assets/share-board.png`: the board drawing on the dark share picture, cropped (x 560 to 1200) from espboards `content/img/hero.png`, the share picture before 2026-12-30.
- `generator/build.py`: writes `dist/`, `docs/construction/` and `docs/brand/`.
- `generator/fonts/BarlowGX.ttf`: Barlow variable font, SIL Open Font License (`OFL.txt` beside it).
