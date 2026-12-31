"""Draws the logo as SVG. The traces and via rings are see-through cut-outs, never painted.

The cut-outs are real holes in the body's path (computed with skia-pathops), not an SVG <mask>:
Safari on iPhone draws masked content as a low-resolution bitmap and scales it up, so a mask
left the traces blurry on phones and when zoomed (2026-12-31)."""
import pathops
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.svgLib.path import parse_path

from system import PHI, B, b0, w, gap_l, L, lrx, rx, s0, f

GRADIENTS = (
    f'<linearGradient id="body" gradientUnits="userSpaceOnUse" x1="{f(b0 + B)}" y1="{f(b0)}" x2="{f(b0)}" y2="{f(b0 + B)}">'
    f'<stop offset="0" stop-color="#1F66DD"/><stop offset="{1 / PHI ** 2:.3f}" stop-color="#1F66DD"/><stop offset="1" stop-color="#1747C2"/></linearGradient>'
    f'<linearGradient id="hl" gradientUnits="userSpaceOnUse" x1="{f(b0)}" y1="{f(b0 + B)}" x2="500" y2="500">'
    '<stop offset="0" stop-color="#0A9FE6"/><stop offset="0.5" stop-color="#1285E2"/><stop offset="1" stop-color="#1C6FDF"/></linearGradient>'
    '<linearGradient id="pin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3D8BF0"/><stop offset="1" stop-color="#1F66DD"/></linearGradient>'
    '<linearGradient id="dot" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#1038B0"/><stop offset="1" stop-color="#0A9FE6"/></linearGradient>'
)


def body_rect(attrs=''):
    return f'<rect x="{f(b0)}" y="{f(b0)}" width="{f(B)}" height="{f(B)}" rx="{f(rx)}"{attrs}/>'


def legs(pid):
    row = 4 * w + 3 * gap_l
    xs = [500 - row / 2 + i * (w + gap_l) for i in range(4)]
    y = b0 - s0 - L
    r = ''.join(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(L)}" rx="{f(lrx)}"/>' for x in xs)
    return f'<g id="{pid}">{r}</g>' + ''.join(f'<use href="#{pid}" transform="rotate({a} 500 500)"/>' for a in (90, 180, 270))


def _path(d):
    p = pathops.Path()
    parse_path(d, p.getPen())
    return p


def _circle(x, y, r):
    return _path(f'M{x - r} {y} A{r} {r} 0 1 0 {x + r} {y} A{r} {r} 0 1 0 {x - r} {y} Z')


def _body():
    x0, x1, r = b0, b0 + B, rx
    return _path(f'M{x0 + r} {x0} H{x1 - r} A{r} {r} 0 0 1 {x1} {x0 + r} V{x1 - r} A{r} {r} 0 0 1 {x1 - r} {x1} '
                 f'H{x0 + r} A{r} {r} 0 0 1 {x0} {x1 - r} V{x0 + r} A{r} {r} 0 0 1 {x0 + r} {x0} Z')


def _cuts(g):
    """the traces (stroked to outlines, butt caps, mitre joins), the via holes and the trace tip, as one shape"""
    b = pathops.OpBuilder()
    for d in g['traces']:
        t = _path(d)
        t.stroke(g['s'], pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 4)
        b.add(t, pathops.PathOp.UNION)
    for x, y in g['nodes']:
        b.add(_circle(x, y, g['R']), pathops.PathOp.UNION)
    b.add(_circle(g['tip'][0], g['tip'][1], g['s'] / 2), pathops.PathOp.UNION)
    return b.resolve()


def _d(p):
    pen = SVGPathPen(None, ntos=f)
    p.draw(pen)
    return pen.getCommands()


def cut_body(g):
    """path data of the chip body with the circuit cut out"""
    return _d(pathops.op(_body(), _cuts(g), pathops.PathOp.DIFFERENCE))


def cut_wedge(g):
    """path data of the cyan wedge, trimmed to the body, with the circuit cut out"""
    pts = [v.split(',') for v in g['wedge'].split()]
    poly = _path('M' + ' L'.join(f'{x} {y}' for x, y in pts) + ' Z')
    inside = pathops.op(poly, _body(), pathops.PathOp.INTERSECTION)
    return _d(pathops.op(inside, _cuts(g), pathops.PathOp.DIFFERENCE))


def mark(g, colour=None, ids=''):
    """The logo's drawing (defs + shapes) in 1000-unit space. colour=None: the full-colour logo;
    a colour: one flat fill (print and mono), no wedge. ids: suffix that keeps ids unique when nested."""
    dots = ''.join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(g["pad"])}"/>' for x, y in g['nodes'])
    body = cut_body(g)
    if colour is None:
        grad = GRADIENTS.replace('id="body"', f'id="body{ids}"').replace('id="hl"', f'id="hl{ids}"').replace('id="pin"', f'id="pin{ids}"').replace('id="dot"', f'id="dot{ids}"')
        shapes = (f'<path d="{body}" fill="url(#body{ids})"/><path d="{cut_wedge(g)}" fill="url(#hl{ids})"/>'
                  f'<g fill="url(#dot{ids})">{dots}</g><g fill="url(#pin{ids})">{legs("lp" + ids)}</g>')
        return f'<defs>{grad}</defs>{shapes}'
    return f'<g fill="{colour}"><path d="{body}"/>{dots}{legs("lp" + ids)}</g>'


def svg(vb, body, title='espboards'):
    x, y, wd, ht = vb
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f(x)} {f(y)} {f(wd)} {f(ht)}" role="img" aria-label="{title}">'
            f'<title>{title}</title>{body}</svg>\n')
