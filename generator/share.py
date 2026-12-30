"""The share pictures (og:image, 1200 x 630): what shows when someone posts an espboards.dev link.

share.png is the site's default: today's share picture (espboards content/img/hero.png) redrawn with the
2026-12-22 logo, its board drawing kept (assets/share-board.png, cropped from that file).
share-light.png is a light spare for places that want one (a GitHub repo preview, an email header).
Every word is Barlow drawn as outlines, like the name, so no file depends on an installed font.
"""
import base64, os
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from render import mark
from lockup import name, LOCK_VB
from system import ICON_VB, f

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, 'fonts', 'BarlowGX.ttf')
BOARD = os.path.join(HERE, 'assets', 'share-board.png')
W, H = 1200, 630
TINT = '#5B9BF5'      # brand blue lightened for dark grounds
_cache = {}


def _font(weight):
    if weight not in _cache:
        face = hb.Face(hb.Blob.from_file_path(FONT))
        hf = hb.Font(face)
        hf.set_variations({'wght': weight, 'wdth': 500})
        tt = instancer.instantiateVariableFont(TTFont(FONT), {'wght': weight, 'wdth': 500})
        _cache[weight] = (hf, tt.getGlyphOrder(), tt.getGlyphSet(), face.upem)
    return _cache[weight]


def words(text, size, weight):
    """text as one SVG path in px, baseline at y=0, and its advance width"""
    hf, order, gs, upem = _font(weight)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hf, buf, {'kern': True})
    sc, x, d = size / upem, 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = SVGPathPen(gs)
        gs[order[info.codepoint]].draw(pen)
        if pen.getCommands():
            d.append(f'<path transform="translate({f(x + pos.x_offset)} 0)" d="{pen.getCommands()}"/>')
        x += pos.x_advance
    return f'<g transform="scale({sc:.6f} {-sc:.6f})">{"".join(d)}</g>', x * sc


def text(t, x, y, size, weight, fill):
    g, _ = words(t, size, weight)
    return f'<g fill="{fill}" transform="translate({f(x)} {f(y)})">{g}</g>'


def pill(t, x, y, size, weight, ink, ground, edge, px, h, r):
    """a rounded box with words in it; x, y = its top-left. Returns svg and width."""
    g, wd = words(t, size, weight)
    bw = wd + 2 * px
    base = y + h / 2 + size * 0.35
    return (f'<rect x="{f(x)}" y="{f(y)}" width="{f(bw)}" height="{f(h)}" rx="{f(r)}" fill="{ground}" stroke="{edge}"/>'
            f'<g fill="{ink}" transform="translate({f(x + px)} {f(base)})">{g}</g>'), bw


def lockup(ink, x, y, height, ids):
    vx, vy, vw, vh = LOCK_VB
    wd = height * vw / vh
    return f'<svg x="{f(x)}" y="{f(y)}" width="{f(wd)}" height="{f(height)}" viewBox="{f(vx)} {f(vy)} {f(vw)} {f(vh)}">{mark_ids(ids)}{name(ink)}</svg>', wd


def mark_ids(ids):
    from system import geometry
    return mark(geometry(1.0), None, ids)


def dark():
    board = base64.b64encode(open(BOARD, 'rb').read()).decode()
    out = [f'<rect width="{W}" height="{H}" fill="#0E162B"/>',
           f'<rect x="560" width="640" height="{H}" fill="#06163F"/>',
           f'<image x="560" y="0" width="640" height="630" href="data:image/png;base64,{board}"/>',
           '<defs><linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#0E162B"/><stop offset="1" stop-color="#0E162B" stop-opacity="0"/></linearGradient></defs>',
           f'<rect x="560" width="80" height="{H}" fill="url(#fade)"/>']
    lk, lw = lockup('#FFFFFF', 68, 64, 46, '-s1')
    out.append(lk)
    out.append(pill('Free', 68 + lw + 14, 74, 15, 600, '#9CC3FA', '#13264A', '#2B4A7E', 11, 26, 13)[0])
    out.append(text('Everything you need to', 68, 194, 50, 800, '#FFFFFF'))
    out.append(text('build with ESP32', 68, 248, 50, 800, TINT))
    out.append(text('Pinouts, tutorials, tools and deep dives,', 68, 310, 21, 500, '#A3AEC2'))
    out.append(text('for makers, hobbyists and engineers.', 68, 339, 21, 500, '#A3AEC2'))
    rows = [('Board specs and pinouts', 'Step-by-step tutorials'), ('Sensor wiring and datasheets', 'Interactive online tools')]
    y = 376
    for row in rows:
        x = 68
        for t in row:
            g, wd = words(t, 16, 600)
            bw = wd + 13 * 2 + 16
            out.append(f'<rect x="{f(x)}" y="{y}" width="{f(bw)}" height="38" rx="9" fill="#162238" stroke="#26344D"/>'
                       f'<rect x="{f(x + 13)}" y="{y + 15}" width="8" height="8" rx="2" fill="{TINT}"/>'
                       f'<g fill="#DCE3EE" transform="translate({f(x + 29)} {y + 24.6})">{g}</g>')
            x += bw + 10
        y += 48
    out.append(pill('espboards.dev', 68, 532, 18, 700, '#9CC3FA', '#13264A', '#2B4A7E', 16, 42, 10)[0])
    return svg(''.join(out))


def light():
    vx, vy, vw, vh = ICON_VB
    from system import geometry
    out = [f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>',
           f'<svg x="{1200 + 170 - 760}" y="-60" width="760" height="760" viewBox="{f(vx)} {f(vy)} {f(vw)} {f(vh)}" opacity="0.07">{mark(geometry(1.0), "#1F66DD", "-bg")}</svg>']
    h = 640 * LOCK_VB[3] / LOCK_VB[2]
    top = (H - (h + 36 + 30 * 1.35 * 2 + 18 + 22)) / 2
    lk, _ = lockup('#0B1220', 90, top, h, '-s3')
    out.append(lk)
    y = top + h + 36 + 30
    out.append(text('ESP32 boards, pinouts,', 90, y, 30, 500, '#475569'))
    out.append(text('sensors and guides', 90, y + 40.5, 30, 500, '#475569'))
    out.append(text('espboards.dev', 90, y + 40.5 + 18 + 22 + 6, 22, 700, '#1F66DD'))
    out.append(f'<rect y="{H - 14}" width="{W}" height="14" fill="#1F66DD"/>')
    return svg(''.join(out))


def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'{body}</svg>\n')
