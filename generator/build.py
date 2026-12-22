"""Builds every file in dist/ from the logo system. Run from the repo root:  python3 generator/build.py
Needs: fonttools and uharfbuzz (pip install -r generator/requirements.txt), and rsvg-convert (librsvg) for PNGs."""
import os, shutil, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from system import geometry, SMALL, ICON_VB, MARK_VB, OUT, WG, span, f
from render import mark, svg
import wordmark

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, 'dist')
BIG, SM = geometry(1.0), geometry(SMALL)
INK_LIGHT, INK_DARK = '#0B1220', '#FFFFFF'    # the name on light grounds, on dark grounds
PRINT = '#1F66DD'                            # one flat blue for print (the body's main colour)
BLACK, WHITE = '#000000', '#FFFFFF'

# lockup: the name starts one word gap after the right leg tips; caps sit on the leg row
WM = wordmark.outlines()
sc = wordmark.FS / 1000
X = 500 + OUT / 2 + WG - WM['lsb'] * sc
BASE = 500 + span / 2
LOCK_VB = (MARK_VB[0], MARK_VB[1], X + WM['ink_right'] * sc - MARK_VB[0], OUT)


def name(ink):
    p = ''.join(f'<path transform="translate({x} 0)" d="{d}"/>' for x, d in WM['parts'])
    return f'<g fill="{ink}" transform="translate({f(X)} {f(BASE)}) scale({sc:.6f} {-sc:.6f})">{p}</g>'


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
# lockups as PNG for email and places that take no SVG (height in px)
for ground in ('light', 'dark'):
    png(os.path.join(C, f'lockup-{ground}-small.svg'), f'png/lockup-{ground}-35.png', 35, height=True)
    for h in (70, 140):
        png(os.path.join(C, f'lockup-{ground}.svg'), f'png/lockup-{ground}-{h}.png', h, height=True)
print('dist built:', sum(len(fs) for _, _, fs in os.walk(DIST)), 'files')
