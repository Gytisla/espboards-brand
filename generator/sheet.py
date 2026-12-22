"""Brand sheet: the logo as it is used, one tile per use (on white, on dark, with the name, one colour,
small sizes, icons, colours, the name, clear space, don'ts), and all tiles on one page.
Written to docs/brand/ by build.py, after dist/ (the small-size tile embeds dist's favicon PNGs)."""
import base64, os
from system import geometry, SMALL, ICON_VB, MARK_VB, CS, f
from render import mark
from lockup import name, LOCK_VB

BIG, SM = geometry(1.0), geometry(SMALL)
INK, PAPER, NIGHT = '#0B1220', '#FFFFFF', '#0B1220'
MUTE, LINE, PANEL, NO = '#64748B', '#E2E8F0', '#F1F5F9', '#E0457B'
FONT = "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
TW, TH = 1200, 720                       # one tile
_n = [0]


def uid():
    _n[0] += 1
    return f'k{_n[0]}'


def text(x, y, t, size=30, colour=INK, weight=600, anchor='start', mono=False):
    fam = "ui-monospace, 'SF Mono', Menlo, monospace" if mono else FONT
    return (f'<text x="{f(x)}" y="{f(y)}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
            f'fill="{colour}" text-anchor="{anchor}">{t}</text>')


def place(vb, inner, x, y, w=None, h=None):
    """nest a drawing in viewBox vb at x, y, sized by width or height"""
    vx, vy, vw, vh = vb
    if w is None:
        w = h * vw / vh
    if h is None:
        h = w * vh / vw
    return (f'<svg x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" viewBox="{f(vx)} {f(vy)} {f(vw)} {f(vh)}" overflow="visible">{inner}</svg>', w, h)


def logo(x, y, h, colour=None, g=BIG):
    return place(MARK_VB, mark(g, colour, uid()), x, y, h=h)[0]


def lock(x, y, w, ink, colour=None, g=BIG):
    return place(LOCK_VB, mark(g, colour, uid()) + name(ink), x, y, w=w)[0]


def ground(x, y, w, h, fill, r=0, stroke=''):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ''
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(r)}" fill="{fill}"{s}/>'


def label(t, dark=False):
    return text(48, 72, t, 30, '#94A3B8' if dark else MUTE, 600)


# ---------------------------------------------------------------- tiles: each returns (title, body, ground)
def t_white():
    h = 420
    return 'Logo on white', logo(TW / 2 - h / 2, TH / 2 - h / 2 + 20, h) + label('Logo on white'), PAPER


def t_dark():
    h = 420
    return 'Logo on dark', logo(TW / 2 - h / 2, TH / 2 - h / 2 + 20, h) + label('Logo on dark', True), NIGHT


def t_lock_white():
    w = 940
    h = w * LOCK_VB[3] / LOCK_VB[2]
    return 'Logo and name on white', lock(TW / 2 - w / 2, TH / 2 - h / 2 + 20, w, INK) + label('Logo and name on white'), PAPER


def t_lock_dark():
    w = 940
    h = w * LOCK_VB[3] / LOCK_VB[2]
    return 'Logo and name on dark', lock(TW / 2 - w / 2, TH / 2 - h / 2 + 20, w, PAPER) + label('Logo and name on dark', True), NIGHT


def t_mono():
    cw, gap = 340, 30
    x0 = (TW - 3 * cw - 2 * gap) / 2
    out = ''
    for i, (fill, colour, ink, cap, file) in enumerate((
            (PAPER, '#1F66DD', MUTE, 'Print: one blue #1F66DD', 'svg/print/'),
            (PAPER, '#000000', MUTE, 'Black', 'svg/black/'),
            (NIGHT, '#FFFFFF', '#94A3B8', 'White', 'svg/white/'))):
        x = x0 + i * (cw + gap)
        out += ground(x, 130, cw, 470, fill, 24, LINE if fill == PAPER else '')
        out += logo(x + cw / 2 - 120, 190, 240, colour)
        out += text(x + cw / 2, 500, cap, 26, INK if fill == PAPER else PAPER, 700, 'middle')
        out += text(x + cw / 2, 545, file, 22, ink, 500, 'middle', mono=True)
    return 'One colour', out + label('One colour, for print and stamps'), PANEL


def _png(rel):
    p = os.path.join(_DIST, rel)
    return base64.b64encode(open(p, 'rb').read()).decode()


def t_small():
    out = label('Small sizes: real pixels')
    x = 60
    for n, z in ((16, 8), (32, 4), (48, 3)):
        d = _png(f'png/favicon-{n}.png')
        top = 120 + 144 - n * z           # zooms sit on one line
        out += (f'<image x="{x}" y="{top}" width="{n * z}" height="{n * z}" href="data:image/png;base64,{d}" style="image-rendering:pixelated" image-rendering="optimizeSpeed" preserveAspectRatio="none"/>'
                + text(x, 310, f'{n} px', 26, INK, 700) + text(x, 340, f'shown x{z}', 20, MUTE, 500)
                + f'<image x="{x}" y="370" width="{n}" height="{n}" href="data:image/png;base64,{d}"/>'
                + text(x, 370 + n + 30, 'real size', 20, MUTE, 500))
        x += max(n * z, 120) + 50
    # browser tabs, light and dark
    fav = _png('png/favicon-32.png')
    for i, (bg, tab, ink) in enumerate((('#DEE1E6', '#FFFFFF', '#202124'), ('#202124', '#35363A', '#E8EAED'))):
        y = 120 + i * 120
        out += ground(700, y, 440, 84, bg, 14) + ground(716, y + 16, 300, 68, tab, 12)
        out += f'<image x="736" y="{y + 38}" width="22" height="22" href="data:image/png;base64,{fav}"/>'
        out += text(772, y + 57, 'ESPboards', 22, ink, 500)
    # site header, 35 px drawing
    out += ground(700, 380, 440, 90, PAPER, 14, LINE)
    out += place(LOCK_VB, mark(SM, None, uid()) + name(INK), 728, 407, h=35)[0]
    out += text(700, 510, 'Tabs: favicon.svg / .ico', 22, MUTE, 500)
    out += text(700, 542, 'Header: lockup-light-small.svg, 35 px', 22, MUTE, 500)
    out += text(700, 574, 'Under 64 px every file is a -small file', 22, MUTE, 500)
    return 'Small sizes', out, PAPER


def t_icons():
    out = label('Icons and avatars')
    s = 250
    y = 170
    specs = (('round', PAPER, 'Avatar (round crop)'), ('sq', PAPER, 'App icon'), ('sq', NIGHT, 'App icon, dark'), ('sq', '#F8FAFC', 'apple-touch-icon'))
    x0 = (TW - 4 * s - 3 * 40) / 2
    for i, (shape, fill, cap) in enumerate(specs):
        x = x0 + i * (s + 40)
        cid = uid()
        r = s / 2 if shape == 'round' else s * 0.22
        out += f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{r}"/></clipPath>'
        out += f'<g clip-path="url(#{cid})">{ground(x, y, s, s, fill)}{place(ICON_VB, mark(BIG, None, uid()), x, y, w=s)[0]}</g>'
        out += f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{r}" fill="none" stroke="{LINE}" stroke-width="2"/>'
        out += text(x + s / 2, y + s + 50, cap, 24, INK, 600, 'middle')
    out += text(TW / 2, 600, 'icon.svg and icon-*.png carry the clear space, so any crop keeps the logo whole', 22, MUTE, 500, 'middle')
    return 'Icons and avatars', out, PANEL


COLOURS = (('#1F66DD', 'Body', 'main blue, print blue'), ('#1747C2', 'Body shade', 'gradient end'),
           ('#0A9FE6', 'Wedge', 'cyan highlight'), ('#3D8BF0', 'Leg tip', 'legs, root to tip'),
           ('#1038B0', 'Pad', 'via pads, dark end'), ('#0B1220', 'Ink', 'the name on light'))


def t_colours():
    out = label('Colours')
    sw, gap = 170, 22
    x0 = (TW - 6 * sw - 5 * gap) / 2
    for i, (hexv, nm, use) in enumerate(COLOURS):
        x = x0 + i * (sw + gap)
        out += ground(x, 140, sw, 250, hexv, 20)
        out += text(x, 440, nm, 26, INK, 700)
        out += text(x, 476, hexv, 24, INK, 500, mono=True)
        out += text(x, 510, use, 19, MUTE, 500)
    gid = uid()
    out += (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1F66DD"/>'
            f'<stop offset=".382" stop-color="#1F66DD"/><stop offset="1" stop-color="#1747C2"/></linearGradient></defs>'
            + ground(x0, 570, 6 * sw + 5 * gap, 46, f'url(#{gid})', 23)
            + text(x0, 660, 'Body gradient: flat #1F66DD for the first 0.382 (1/phi^2), then to #1747C2', 21, MUTE, 500))
    return 'Colours', out, PAPER


def t_name():
    out = label('The name')
    w = 1000
    h = w * LOCK_VB[3] / LOCK_VB[2]
    y = 200
    out += lock((TW - w) / 2, y, w, INK)
    sc = w / LOCK_VB[2]
    # ESP and boards spans along the baseline (lockup units -> tile)
    from lockup import X, sc as fsc, WM
    xs = lambda v: (TW - w) / 2 + (v - LOCK_VB[0]) * sc
    b_left = X + WM['b_left'] * fsc
    yb = y + h + 46
    out += f'<path d="M{f(xs(X))} {f(yb)} H{f(xs(b_left) - 12)} M{f(xs(b_left) + 12)} {f(yb)} H{f(xs(LOCK_VB[0] + LOCK_VB[2]))}" stroke="{MUTE}" stroke-width="3"/>'
    out += text((xs(X) + xs(b_left)) / 2, yb + 44, 'ESP: weight 152', 24, INK, 700, 'middle')
    out += text((xs(b_left) + xs(LOCK_VB[0] + LOCK_VB[2])) / 2, yb + 44, 'boards: weight 120', 24, INK, 700, 'middle')
    out += text(TW / 2, 620, 'Barlow (SIL Open Font License), width 500, drawn as outlines: no font needed', 22, MUTE, 500, 'middle')
    out += text(TW / 2, 656, 'The caps run across the leg row; the name starts one word gap after the legs', 22, MUTE, 500, 'middle')
    return 'The name', out, PAPER


def t_space():
    out = label('Clear space and minimum size')
    w = 700
    h = w * LOCK_VB[3] / LOCK_VB[2]
    sc = w / LOCK_VB[2]
    x, y = 120, 250
    pad = CS * sc
    out += f'<rect x="{f(x - pad)}" y="{f(y - pad)}" width="{f(w + 2 * pad)}" height="{f(h + 2 * pad)}" fill="#FDF2F8" stroke="{NO}" stroke-width="3" stroke-dasharray="12 8"/>'
    out += lock(x, y, w, INK)
    out += text(x - pad, y - pad - 18, f'clear space = one leg reach ({CS:.1f} of 1000) on every side', 22, NO, 600)
    hh = 150
    mx = 930
    out += f'<rect x="{f(mx - hh * CS / 795)}" y="{f(y - 30 - hh * CS / 795)}" width="{f(hh + 2 * hh * CS / 795)}" height="{f(hh + 2 * hh * CS / 795)}" fill="#FDF2F8" stroke="{NO}" stroke-width="3" stroke-dasharray="12 8"/>'
    out += logo(mx, y - 30, hh)
    fav = _png('png/favicon-16.png')
    out += f'<image x="{mx + hh / 2 - 8}" y="{y + 200}" width="16" height="16" href="data:image/png;base64,{fav}"/>'
    out += text(mx + hh / 2, y + 260, 'smallest: 16 px', 22, INK, 600, 'middle')
    return 'Clear space and minimum size', out, PAPER


def t_donts():
    out = label("Don't")
    s = 210
    x0 = (TW - 4 * s - 3 * 60) / 2
    y = 170
    sh = uid()
    for i, cap in enumerate(('Stretch', 'Recolour', 'Add shadows', 'Go below 16 px')):
        x = x0 + i * (s + 60)
        out += ground(x - 10, y - 10, s + 20, s + 20, PAPER, 20, LINE)
        if cap == 'Stretch':
            out += place(MARK_VB, mark(BIG, None, uid()), x - 30, y + 40, w=s + 60, h=s - 80)[0].replace('<svg ', '<svg preserveAspectRatio="none" ')
        elif cap == 'Recolour':
            out += logo(x + 15, y + 15, s - 30, '#E0457B')
        elif cap == 'Add shadows':
            out += (f'<defs><filter id="{sh}" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="10" dy="14" stdDeviation="8" flood-color="#000" flood-opacity=".45"/></filter></defs>'
                    f'<g filter="url(#{sh})">{logo(x + 15, y + 15, s - 30)}</g>')
        else:
            fav = _png('png/favicon-16.png')
            out += f'<image x="{x + s / 2 - 5}" y="{y + s / 2 - 5}" width="10" height="10" href="data:image/png;base64,{fav}"/>'
        out += f'<path d="M{x - 10} {y - 10} L{x + s + 10} {y + s + 10}" stroke="{NO}" stroke-width="6" stroke-linecap="round"/>'
        out += text(x + s / 2, y + s + 64, cap, 26, INK, 700, 'middle')
    out += text(TW / 2, 620, 'Also: never paint the traces; they are see-through cut-outs', 22, MUTE, 500, 'middle')
    return "Don't", out, PANEL


def t_cover():
    w = 800
    h = w * LOCK_VB[3] / LOCK_VB[2]
    gid = uid()
    bg = (f'<defs><radialGradient id="{gid}" cx="0.25" cy="0.2" r="1"><stop offset="0" stop-color="#16244A"/>'
          f'<stop offset="1" stop-color="#0B1220"/></radialGradient></defs>' + ground(0, 0, TW, TH, f'url(#{gid})'))
    out = bg + lock((TW - w) / 2, 250, w, PAPER)
    out += text(TW / 2, 520, 'Brand sheet  ·  2026-12-22 logo', 28, '#94A3B8', 600, 'middle')
    return 'ESPboards brand sheet', out, NIGHT


TILES = [('00-cover', t_cover), ('01-on-white', t_white), ('02-on-dark', t_dark), ('03-name-on-white', t_lock_white),
         ('04-name-on-dark', t_lock_dark), ('05-one-colour', t_mono), ('06-small-sizes', t_small), ('07-icons', t_icons),
         ('08-colours', t_colours), ('09-name', t_name), ('10-clear-space', t_space), ('11-donts', t_donts)]


def tile_svg(title, body, bg):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {TW} {TH}" role="img" aria-label="{title}"><title>{title}</title>'
            f'<clipPath id="tile"><rect width="{TW}" height="{TH}" rx="28"/></clipPath><g clip-path="url(#tile)">'
            f'{ground(0, 0, TW, TH, bg)}{body}</g><rect x="1" y="1" width="{TW - 2}" height="{TH - 2}" rx="27" fill="none" stroke="{LINE}" stroke-width="2"/></svg>\n')


def write_all(out_dir, dist):
    global _DIST
    _DIST = dist
    os.makedirs(out_dir, exist_ok=True)
    tiles = []
    for key, fn in TILES:
        title, body, bg = fn()
        tiles.append((title, body, bg))
        open(os.path.join(out_dir, f'{key}.svg'), 'w').write(tile_svg(title, body, bg))
    # everything on one page: 3 columns
    cols, gap = 3, 48
    rows = -(-len(tiles) // cols)
    W = cols * TW + (cols + 1) * gap
    H = rows * TH + (rows + 1) * gap
    page = ''
    for i, (title, body, bg) in enumerate(tiles):
        x = gap + (i % cols) * (TW + gap)
        y = gap + (i // cols) * (TH + gap)
        cid = f'c{i}'
        page += (f'<svg x="{x}" y="{y}" width="{TW}" height="{TH}" viewBox="0 0 {TW} {TH}"><clipPath id="{cid}"><rect width="{TW}" height="{TH}" rx="28"/></clipPath>'
                 f'<g clip-path="url(#{cid})">{ground(0, 0, TW, TH, bg)}{body}</g></svg>')
    open(os.path.join(out_dir, 'brand-sheet.svg'), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="ESPboards brand sheet">'
        f'<title>ESPboards brand sheet</title>{ground(0, 0, W, H, "#E9EDF3", 36)}{page}</svg>\n')
    return [k for k, _ in TILES] + ['brand-sheet']
