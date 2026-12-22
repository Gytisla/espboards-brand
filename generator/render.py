"""Draws the logo as SVG. The traces and via rings are see-through cut-outs (a mask), never painted."""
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


def cuts(g):
    p = ''.join(f'<path d="{d}"/>' for d in g['traces'])
    return (f'<g fill="none" stroke="#000" stroke-width="{f(g["s"])}" stroke-linecap="butt" stroke-linejoin="miter">{p}</g>'
            + ''.join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(g["R"])}" fill="#000"/>' for x, y in g['nodes'])
            + f'<circle cx="{f(g["tip"][0])}" cy="{f(g["tip"][1])}" r="{f(g["s"] / 2)}" fill="#000"/>')


def mark(g, colour=None, ids=''):
    """The logo's drawing (defs + shapes) in 1000-unit space. colour=None: the full-colour logo;
    a colour: one flat fill (print and mono), no wedge. ids: suffix that keeps ids unique when nested."""
    m = f'<mask id="m{ids}" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000"><rect width="1000" height="1000" fill="#fff"/>{cuts(g)}</mask>'
    clip = f'<clipPath id="clip{ids}">{body_rect()}</clipPath>'
    dots = ''.join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(g["pad"])}"/>' for x, y in g['nodes'])
    if colour is None:
        grad = GRADIENTS.replace('id="body"', f'id="body{ids}"').replace('id="hl"', f'id="hl{ids}"').replace('id="pin"', f'id="pin{ids}"').replace('id="dot"', f'id="dot{ids}"')
        fill = f' fill="url(#body{ids})"'
        shapes = (f'<g mask="url(#m{ids})"><g clip-path="url(#clip{ids})">{body_rect(fill)}'
                  f'<polygon points="{g["wedge"]}" fill="url(#hl{ids})"/></g></g>'
                  f'<g fill="url(#dot{ids})">{dots}</g><g fill="url(#pin{ids})">{legs("lp" + ids)}</g>')
        return f'<defs>{grad}{clip}{m}</defs>{shapes}'
    shapes = f'<g fill="{colour}"><g mask="url(#m{ids})">{body_rect()}</g>{dots}{legs("lp" + ids)}</g>'
    return f'<defs>{m}</defs>{shapes}'


def svg(vb, body, title='espboards'):
    x, y, wd, ht = vb
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f(x)} {f(y)} {f(wd)} {f(ht)}" role="img" aria-label="{title}">'
            f'<title>{title}</title>{body}</svg>\n')
