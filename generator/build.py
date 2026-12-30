"""Builds every file in dist/, the construction drawings in docs/construction/ and the brand sheet in docs/brand/ from the logo system. Run from the repo root:  python3 generator/build.py
Needs: fonttools and uharfbuzz (pip install -r generator/requirements.txt), and rsvg-convert (librsvg) for PNGs."""
import os, shutil, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from system import geometry, SMALL, ICON_VB, MARK_VB, OUT, span, f
from render import mark, svg
from lockup import name, LOCK_VB
import json
import steps, sheet, share

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, 'dist')
BIG, SM = geometry(1.0), geometry(SMALL)
INK_LIGHT, INK_DARK = '#0B1220', '#FFFFFF'    # the name on light grounds, on dark grounds
PRINT = '#1F66DD'                            # one flat blue for print (the body's main colour)
BLACK, WHITE = '#000000', '#FFFFFF'
GROUND = '#0B1220'                           # the Android icon's ground (the dark ink)
SAFE = 0.34                                  # Android icon: the ink's outer circle, as a share of the icon size

def write(rel, text):
    path = os.path.join(DIST, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write(text)
    return path


def png(src, rel, size, height=False, background=None):
    out = os.path.join(DIST, rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cmd = ['rsvg-convert', '-h' if height else '-w', str(size)]
    if not height:
        cmd += ['-h', str(size)]
    if background:
        cmd += ['-b', background]
    subprocess.check_call(cmd + [src, '-o', out])
    return out


def ico(pngs, rel):
    """a .ico holding PNG images (supported by every current browser)"""
    data = [open(p, 'rb').read() for p in pngs]
    sizes = [int(os.path.basename(p).split('-')[-1].split('.')[0]) for p in pngs]
    head = struct.pack('<HHH', 0, 1, len(data))
    offset = 6 + 16 * len(data)
    entries = b''
    for n, d in zip(sizes, data):
        entries += struct.pack('<BBBBHHII', n % 256, n % 256, 0, 0, 1, 32, len(d), offset)
        offset += len(d)
    open(os.path.join(DIST, rel), 'wb').write(head + entries + b''.join(data))


if os.path.isdir(DIST):
    shutil.rmtree(DIST)
schemes = {'colour': None, 'print': PRINT, 'black': BLACK, 'white': WHITE}
lockup_inks = {'colour': {'light': INK_LIGHT, 'dark': INK_DARK}, 'print': {'': INK_LIGHT}, 'black': {'': BLACK}, 'white': {'': WHITE}}
for scheme, colour in schemes.items():
    for size, g in (('', BIG), ('-small', SM)):
        write(f'svg/{scheme}/icon{size}.svg', svg(ICON_VB, mark(g, colour)))
        write(f'svg/{scheme}/mark{size}.svg', svg(MARK_VB, mark(g, colour)))
        for ground, ink in lockup_inks[scheme].items():
            tag = f'-{ground}' if ground else ''
            write(f'svg/{scheme}/lockup{tag}{size}.svg', svg(LOCK_VB, mark(g, colour) + name(ink), 'ESPboards'))

# favicons: the small mark cropped tight to the leg tips (browser tabs frame it themselves, so the chip gets every pixel)
C = os.path.join(DIST, 'svg', 'colour')
shutil.copy(os.path.join(C, 'mark-small.svg'), os.path.join(DIST, 'favicon.svg'))
fav_pngs = [png(os.path.join(C, 'mark-small.svg'), f'png/favicon-{n}.png', n) for n in (16, 32, 48)]
# icons keep the clear space (avatars, app icons); 64 px and below use the small version
for n in (16, 32, 48, 64):
    png(os.path.join(C, 'icon-small.svg'), f'png/icon-{n}.png', n)
for n in (128, 192, 256, 512, 1024):
    png(os.path.join(C, 'icon.svg'), f'png/icon-{n}.png', n)
png(os.path.join(C, 'icon.svg'), 'png/apple-touch-icon.png', 180, background='#FFFFFF')
ico(fav_pngs, 'favicon.ico')
# Android icon ("maskable"): the logo on a solid ground. Phones cut it to a circle, squircle or rounded square
# and always keep a circle of 0.4 x the size; the ink's outer circle (the leg row's corners) sits on 0.34.
ink_r = ((span / 2) ** 2 + (OUT / 2) ** 2) ** 0.5
k = SAFE * 1000 / ink_r
write('svg/colour/icon-maskable.svg', svg((0, 0, 1000, 1000),
      f'<rect width="1000" height="1000" fill="{GROUND}"/><g transform="translate(500 500) scale({k:.6f}) translate(-500 -500)">{mark(BIG)}</g>'))
for n in (192, 512):
    png(os.path.join(C, 'icon-maskable.svg'), f'png/icon-maskable-{n}.png', n)
# web app manifest: icon paths are relative to the manifest, so it sits beside png/
write('site.webmanifest', json.dumps({
    'name': 'ESPboards', 'short_name': 'ESPboards', 'start_url': '/', 'display': 'minimal-ui',
    'theme_color': '#FFFFFF', 'background_color': GROUND,
    'icons': [{'src': f'png/icon-{n}.png', 'sizes': f'{n}x{n}', 'type': 'image/png', 'purpose': 'any'} for n in (192, 512)]
           + [{'src': f'png/icon-maskable-{n}.png', 'sizes': f'{n}x{n}', 'type': 'image/png', 'purpose': 'maskable'} for n in (192, 512)],
}, indent=2) + '\n')
# share pictures (og:image, 1200 x 630): drawn as SVG, shipped as PNG since link previews take no SVG
for nm, draw in (('share', share.dark), ('share-light', share.light)):
    tmp = os.path.join(DIST, f'{nm}.tmp.svg')
    open(tmp, 'w').write(draw())
    png(tmp, f'png/{nm}.png', share.H, height=True)
    os.remove(tmp)
# lockups as PNG for email and places that take no SVG (height in px)
for ground in ('light', 'dark'):
    png(os.path.join(C, f'lockup-{ground}-small.svg'), f'png/lockup-{ground}-35.png', 35, height=True)
    for h in (70, 140):
        png(os.path.join(C, f'lockup-{ground}.svg'), f'png/lockup-{ground}-{h}.png', h, height=True)
print('dist built:', sum(len(fs) for _, _, fs in os.walk(DIST)), 'files')
# construction drawings: how the logo is built, one rule per step
print('construction drawings:', len(steps.write_all(os.path.join(ROOT, 'docs', 'construction'))))
# brand sheet: the logo as it is used, one tile per use and all tiles on one page
print('brand sheet:', len(sheet.write_all(os.path.join(ROOT, 'docs', 'brand'), DIST)))
# social media: profile picture, banners, and logo files ready to save (dist/social/, see social.py)
import social
S = os.path.join(DIST, 'social')
def _svgpng(text, rel, width):
    tmp = os.path.join(DIST, 'social.tmp.svg')
    open(tmp, 'w').write(text)
    out = os.path.join(S, rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.check_call(['rsvg-convert', '-w', str(width), tmp, '-o', out])
    os.remove(tmp)
_svgpng(social.profile(), 'profile-picture-1080.png', 1080)
_svgpng(social.profile(), 'profile-picture-500.png', 500)
for nm, (draw, w) in social.BANNERS.items():
    _svgpng(draw(), f'{nm}.png', w)
for ground in ('light', 'dark'):
    png(os.path.join(C, f'lockup-{ground}.svg'), f'social/logo/espboards-logo-text-{ground}-bg.png', 400, height=True)
    shutil.copy(os.path.join(C, f'lockup-{ground}.svg'), os.path.join(S, 'logo', f'espboards-logo-text-{ground}-bg.svg'))
png(os.path.join(C, 'mark.svg'), 'social/logo/espboards-mark-1024.png', 1024)
png(os.path.join(DIST, 'svg', 'white', 'mark.svg'), 'social/logo/espboards-mark-white-1024.png', 1024)
shutil.copy(os.path.join(C, 'mark.svg'), os.path.join(S, 'logo', 'espboards-mark.svg'))
