"""The name "ESPboards" as outlines from Barlow (variable font, OFL), so no file depends on an installed font.

In Barlow the wght value equals the vertical stem width in font units, so the weights come from the legs:
boards stem = one leg, ESP stem = leg x sqrt(phi). Caps (0.700 em) run exactly across the leg row.
"""
import os
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from system import PHI, span, w

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'BarlowGX.ttf')
TEXT, SPLIT = 'ESPboards', 3              # ESP | boards
CAP = span                                # 333.7: caps across the leg row
FS = CAP / 0.700                          # font size in logo units (Barlow caps are 700 of 1000)
WB = round(w / (FS / 1000), 1)            # boards weight: stem = leg (119.6)
WE = round(w * PHI ** 0.5 / (FS / 1000), 1)   # ESP weight: stem = leg x sqrt(phi) (152.1)


def _run(weight):
    face = hb.Face(hb.Blob.from_file_path(FONT))
    font = hb.Font(face)
    font.set_variations({'wght': weight, 'wdth': 500})
    buf = hb.Buffer()
    buf.add_str(TEXT)
    buf.guess_segment_properties()
    hb.shape(font, buf, {'kern': True, 'liga': False})
    tt = instancer.instantiateVariableFont(TTFont(FONT), {'wght': weight, 'wdth': 500})
    order, gs = tt.getGlyphOrder(), tt.getGlyphSet()
    out = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        pen, bp = SVGPathPen(gs), BoundsPen(gs)
        gs[name].draw(pen)
        gs[name].draw(bp)
        out.append(dict(d=pen.getCommands(), adv=pos.x_advance, dx=pos.x_offset, bounds=bp.bounds))
    return out


def outlines():
    """glyph paths in font units, the E's left side bearing, the b's left ink edge and the last letter's right ink edge"""
    E, b = _run(WE), _run(WB)
    glyphs = E[:SPLIT] + b[SPLIT:]
    x, parts = 0, []
    for i, g in enumerate(glyphs):
        parts.append((x + g['dx'], g['d']))
        if i == 0:
            lsb = g['bounds'][0]
        if i == SPLIT:
            b_left = x + g['dx'] + g['bounds'][0]
        if i == len(glyphs) - 1:
            ink_right = x + g['dx'] + g['bounds'][2]
        x += g['adv']
    return dict(parts=parts, lsb=lsb, ink_right=ink_right, b_left=b_left)
