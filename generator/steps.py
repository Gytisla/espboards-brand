"""Construction drawings: how the logo is built, one rule per step. Each drawing shows the logo so far,
with the new part's measurements in pink. Written to docs/construction/ by build.py."""
import math, os
from system import (PHI, SMALL, B, b0, span, s0, w, gap_l, reach, OUT, L, lrx, rx, CS, ND, WG, IV,
                    geometry, route, f)
from render import mark, legs as leg_shapes
import lockup, wordmark

K = '#E0457B'                 # measurements
GUIDE = '#94A3B8'             # guide lines
INK = '#0B1220'
FLAT_BODY, FLAT_LEG, FLAT_PAD = '#1F66DD', '#3D8BF0', '#1747C2'
FONT = "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
G = geometry(1.0)
c0, c1, c2, c3 = G['grid']
s, R = G['s'], G['R']
m = (B - span) / 2
ANT = [(c0, c3), (c0, c0), (c1, c0), (c1, c1), (c2, c1), (c2, c0), (c3, c0), (c3, c1)]


# ---------------------------------------------------------------- drawing helpers
def text(x, y, t, anchor='start', size=30, weight=600, colour=K):
    return (f'<text x="{f(x)}" y="{f(y)}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{colour}" text-anchor="{anchor}">{t}</text>')


def line(x1, y1, x2, y2, colour=K, width=4, dash=''):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="M{f(x1)} {f(y1)} L{f(x2)} {f(y2)}" stroke="{colour}" stroke-width="{width}" fill="none"{d}/>'


def hdim(x1, x2, y, label, ty=None, anchor='middle'):
    t = 5
    return (line(x1, y, x2, y) + line(x1, y - 14, x1, y + 14) + line(x2, y - 14, x2, y + 14)
            + text((x1 + x2) / 2 if anchor == 'middle' else x1, ty if ty is not None else y - 16, label, anchor))


def vdim(y1, y2, x, label, tx=None, anchor='start', ty=None):
    return (line(x, y1, x, y2) + line(x - 14, y1, x + 14, y1) + line(x - 14, y2, x + 14, y2)
            + text(tx if tx is not None else x + 22, ty if ty is not None else (y1 + y2) / 2 + 10, label, anchor))


def lead(x1, y1, x2, y2):
    return line(x1, y1, x2, y2, K, 3)


def ring(x, y, r, colour=K):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="none" stroke="{colour}" stroke-width="4"/>'


def note(x, y, lines, size=28, colour=INK, weight=500, gap=40):
    return ''.join(text(x, y + i * gap, t, 'start', size, weight, colour) for i, t in enumerate(lines))


def page(vb, body, title):
    x, y, wd, ht = vb
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f(x)} {f(y)} {f(wd)} {f(ht)}" role="img" aria-label="{title}">'
            f'<title>{title}</title><rect x="{f(x)}" y="{f(y)}" width="{f(wd)}" height="{f(ht)}" fill="#FFFFFF" rx="24"/>{body}</svg>\n')


def chip(body_r=0.0, with_legs=False, leg_r=0.0, traces=(), nodes=(), tip=False, bends=0.0):
    """the logo so far, in flat colours: a body, optional legs, and circuit cut-outs"""
    cut = ''
    for pts in traces:
        cut += f'<path d="{route(pts, bends)}" fill="none" stroke="#000" stroke-width="{f(s)}"/>'
    for x, y in nodes:
        cut += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(R)}" fill="#000"/>'
    if tip:
        cut += f'<circle cx="{f(G["tip"][0])}" cy="{f(G["tip"][1])}" r="{f(s / 2)}" fill="#000"/>'
    out = (f'<defs><mask id="cut" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000">'
           f'<rect width="1000" height="1000" fill="#fff"/>{cut}</mask></defs>'
           f'<rect x="{f(b0)}" y="{f(b0)}" width="{f(B)}" height="{f(B)}" rx="{f(body_r)}" fill="{FLAT_BODY}" mask="url(#cut)"/>')
    out += ''.join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(s)}" fill="{FLAT_PAD}"/>' for x, y in nodes)
    if with_legs:
        row = 4 * w + 3 * gap_l
        xs = [500 - row / 2 + i * (w + gap_l) for i in range(4)]
        y = b0 - s0 - L
        r = ''.join(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(L)}" rx="{f(leg_r)}"/>' for x in xs)
        out += f'<g fill="{FLAT_LEG}"><g id="lg">{r}</g>' + ''.join(f'<use href="#lg" transform="rotate({a} 500 500)"/>' for a in (90, 180, 270)) + '</g>'
    return out


STRAIGHT = [[(c1, c2), (c3, c2)], [(c2, c3), (G['tip'][0], c3)]]
NODES = G['nodes']
VB = (-60, -40, 1640, 1100)     # the frame for steps 1 to 8: logo on the left, notes on the right
NX = 1080                      # where the notes start


# ---------------------------------------------------------------- the steps
def step1():
    b = chip()
    b += hdim(b0, b0 + B, 830, '540')
    b += note(NX, 300, ['The chip body: 540 on a', '1000 grid.', '', 'The one size everything', 'else comes from.'])
    return b


def step2():
    lo, hi = 500 - span / 2, 500 + span / 2
    b = chip()
    b += f'<rect x="{f(lo)}" y="{f(lo)}" width="{f(span)}" height="{f(span)}" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-dasharray="18 12"/>'
    b += hdim(lo, hi, 830, '333.7 = body / phi')
    b += line(lo, 770, lo, 812, K, 3, '8 8') + line(hi, 770, hi, 812, K, 3, '8 8')
    b += note(NX, 300, ['One span, body / phi:', '', 'the circuit fills it,', 'and the legs on every', 'side will fill it too.'])
    return b


def step3():
    b = chip(traces=[STRAIGHT[0]])
    for x in (c0, c1, c2, c3):
        b += line(x, b0 + 30, x, b0 + B - 30, '#FFFFFF', 3, '10 10') + line(b0 + 30, x, b0 + B - 30, x, '#FFFFFF', 3, '10 10')
    b += ''.join(f'<circle cx="{f(x)}" cy="{f(y)}" r="9" fill="#FFFFFF"/>' for x in (c0, c1, c2, c3) for y in (c0, c1, c2, c3))
    b += line(c0, b0 + B, c0, 870, K, 3, '8 8') + line(c1, b0 + B, c1, 870, K, 3, '8 8') + hdim(c0, c1, 850, 'pitch 111.2', ty=905)
    b += line(c0, b0, c0, 150, K, 3, '8 8') + hdim(b0, c0, 170, 'margin 103.1', ty=150)
    b += line(c3, c2 - s / 2, 840, c2 - s / 2, K, 3, '8 8') + line(c3, c2 + s / 2, 840, c2 + s / 2, K, 3, '8 8')
    b += vdim(c2 - s / 2, c2 + s / 2, 830, 's 22.25', tx=860, ty=c2 + 10)
    b += note(NX, 300, ['A 4 x 4 grid:', 'pitch = span / 3.', '', 'Trace width s = pitch / 5.'])
    return b

def step4():
    b = chip(traces=STRAIGHT, nodes=NODES, tip=True)
    b += line(c3, c1 + R, 840, c1 + R, K, 3, '8 8') + line(c3, c2 - R, 840, c2 - R, K, 3, '8 8')
    b += vdim(c1 + R, c2 - R, 830, 'air s', tx=860, ty=(c1 + c2) / 2 + 10)
    b += lead(c3 + R * 0.72, c1 - R * 0.72, 830, c1 - R - 40) + text(840, c1 - R - 34, 'pad s, air s, ring 2s', 'start', 30)
    b += line(c3 + R, c1, c3 + R, 870, K, 3, '8 8') + line(b0 + B, b0 + B, b0 + B, 870, K, 3, '8 8')
    b += hdim(c3 + R, b0 + B, 850, '58.6', ty=905)
    b += note(NX, 280, ['Vias: centres one pitch apart', 'leave exactly s between.', '',
                        'The loose end stops flush', 'with the rings (dashed line):', 'one clearance to the', 'chip edge, 58.6.'])
    return b

def step5():
    b = chip(traces=[ANT] + STRAIGHT, nodes=NODES, tip=True)
    b += f'<path d="{route(ANT, 0)}" fill="none" stroke="{K}" stroke-width="4" stroke-dasharray="12 8"/>'
    b += line(c0, b0, c0, 150, K, 3, '8 8') + line(c1, b0, c1, 150, K, 3, '8 8') + hdim(c0, c1, 170, 'one pitch', ty=150)
    b += lead(c0 - R * 0.72, c3 + R * 0.72, 180, 860) + text(170, 895, 'feed', 'middle', 30)
    b += note(NX, 300, ["The ESP module's meander", 'antenna, fed from the', 'bottom-left via: loops one', 'pitch wide and tall.'])
    return b

def step6():
    b = chip(traces=[ANT] + STRAIGHT, nodes=NODES, tip=True, with_legs=True)
    row = 4 * w + 3 * gap_l
    x0 = 500 - row / 2
    top = b0 - s0 - L
    b += hdim(x0, x0 + w, 70, '', ty=0) + text(x0 - 18, 80, 'leg 57.0', 'end', 30)
    b += hdim(x0 + w, x0 + w + gap_l, 70, '', ty=0) + text(x0 + w + gap_l + 18, 50, 'space 35.2 = leg / phi', 'start', 30)
    b += line(x0, top, x0, 56, K, 3, '8 8')
    b += vdim(b0 - s0, b0, x0 - 30, '', ty=0) + text(x0 - 50, b0 - 2, 'gap s', 'end', 30)
    b += line(x0 + row, top, 960, top, K, 3, '8 8') + line(b0 + B, b0, 960, b0, K, 3, '8 8')
    b += vdim(top, b0, 940, 'reach 127.5', tx=962, ty=(top + b0) / 2 + 10)
    lo, hi = 500 - OUT / 2, 500 + OUT / 2
    b += line(lo, 500 + span / 2, lo, 1000, K, 3, '8 8') + line(hi, 500 + span / 2, hi, 1000, K, 3, '8 8')
    b += hdim(lo, hi, 980, 'overall 795', ty=1040)
    b += note(NX, 360, ['Four legs a side fill the', 'span; space = leg / phi.', '', 'Reach = body / phi^3:', 'as short as real leads.'])
    return b

def step7():
    b = chip(body_r=rx, with_legs=True, leg_r=lrx, traces=[ANT] + STRAIGHT, nodes=NODES, tip=True, bends=s)
    row = 4 * w + 3 * gap_l
    top = b0 - s0 - L
    q = rx * (1 - 2 ** -0.5)
    b += ring(b0 + q, b0 + q, 42) + lead(b0 + q - 30, b0 + q - 30, 60, 80) + text(-40, 66, 'chip r 63.7 = margin / phi', 'start', 30)
    b += ring(500 + row / 2 - 3, top + 3, 24) + lead(500 + row / 2 + 16, top - 14, 700, 40) + text(708, 46, 'leg corners r 11.1 = s / 2', 'start', 30)
    b += ring(c0, c0, 34) + lead(c0 - 30, c0 - 16, 60, 290) + text(-40, 284, 'bends r s', 'start', 30)
    b += ring(G['tip'][0], c3, 26) + lead(G['tip'][0] + 18, c3 + 18, 800, 760) + text(806, 790, 'tip r s / 2', 'start', 30)
    b += note(NX, 360, ['One big radius from phi', 'for the outline;', 'every small radius', 'from the trace width s.'])
    return b

def step8():
    b = mark(G)
    d = c3 - b0 + 30
    b += line(b0 - 25, b0 + B + 25, c1 + 70, c2 - 70, '#FFFFFF', 4, '12 8')
    b += note(NX, 220, ['Wedge: 45 deg from the', 'corner through two vias.', '',
                        'Body #1F66DD, flat for', 'the first 1/phi^2, to #1747C2.', 'Wedge #0A9FE6 to #1C6FDF.',
                        'Legs #1F66DD to #3D8BF0.', 'Pads #1038B0 to #0A9FE6.'])
    return b


def step9():
    sc = lockup.sc
    ex = lockup.X + lockup.WM['lsb'] * sc
    bx = lockup.X + lockup.WM['b_left'] * sc
    W = lockup.LOCK_VB[0] + lockup.LOCK_VB[2]
    T = 56
    b = mark(G) + lockup.name(INK)
    b += f'<rect x="{f(ex)}" y="{f(c0)}" width="{f(w * PHI ** 0.5)}" height="{f(span)}" fill="{K}" fill-opacity=".35"/>'
    b += f'<rect x="{f(bx)}" y="{f(c0)}" width="{f(w)}" height="{f(span)}" fill="{K}" fill-opacity=".35"/>'
    b += line(60, c0, W + 20, c0, K, 5, '20 14') + line(60, c3, W + 20, c3, K, 5, '20 14')
    b += text(W + 20, c0 - 24, 'caps = the leg row, 333.7', 'end', T)
    tip = 500 + OUT / 2
    b += line(tip, 500 - span / 2 + 60, tip, 230, K, 4, '10 8') + line(ex, c0, ex, 230, K, 4, '10 8')
    b += line(tip, 250, ex, 250, K, 5) + text(tip, 210, 'gap 206.3 = body / phi^2', 'start', T)
    b += text(ex, c3 + 90, 'E stem 72.5 = leg x sqrt(phi): Barlow 152', 'start', T)
    b += text(ex, c3 + 165, 'b stem 57 = leg: Barlow 120', 'start', T)
    return page((40, 60, W + 100 - 40, 960), b, 'Step 9: the name')

def step10():
    vb_x, vb_y = 500 - IV / 2, 500 - IV / 2 - ND
    sc = 0.6
    left = (f'<g transform="translate(40 60) scale({sc})"><rect x="{f(vb_x)}" y="{f(vb_y)}" width="{f(IV)}" height="{f(IV)}" '
            f'fill="none" stroke="{K}" stroke-width="6" stroke-dasharray="18 12"/>'
            f'<g transform="translate({f(-vb_x)} {f(-vb_y)})">{mark(G, ids="a")}</g></g>')
    T = lambda v: 60 + sc * (v - vb_y)
    Lx = lambda v: 40 + sc * (v - vb_x)
    left += line(Lx(500 - OUT / 2), T(500 + span / 2), Lx(500 - OUT / 2), T(vb_y + IV) + 34, K, 3, '8 8')
    left += hdim(Lx(vb_x), Lx(500 - OUT / 2), T(vb_y + IV) + 24, '', ty=0) + text(Lx(500 - OUT / 2) + 14, T(vb_y + IV) + 34, f'clear space {CS:.1f} = leg reach', 'start', 28)
    left += text(40, 60 + sc * IV + 90, 'Icon files carry it; the logo sits one s low.', 'start', 28, 600, INK)
    gx = 760
    small = (f'<g transform="translate({gx} 140) scale(0.42)"><g transform="translate({f(-(500 - OUT / 2))} {f(-(500 - OUT / 2))})">'
             f'{mark(geometry(SMALL), ids="b")}</g></g>')
    small += text(gx, 140 + 0.42 * OUT + 50, '64 px and below: circuit x 17/19,', 'start', 28, 600)
    small += text(gx, 140 + 0.42 * OUT + 90, 'rings keep one more s of air', 'start', 28, 600)
    small += text(gx, 140 + 0.42 * OUT + 160, 'Favicon: this mark cropped tight.', 'start', 28, 600, INK)
    small += text(gx, 140 + 0.42 * OUT + 200, 'Smallest use: 16 px.', 'start', 28, 600, INK)
    return page((0, 0, 1260, 820), left + small, 'Step 10: clear space and small sizes')


STEPS = [('01-body', 'Step 1: the chip body', step1), ('02-span', 'Step 2: one span', step2),
         ('03-grid', 'Step 3: the grid and the trace width', step3), ('04-vias', 'Step 4: vias and one clearance', step4),
         ('05-antenna', 'Step 5: the antenna', step5), ('06-legs', 'Step 6: the legs', step6),
         ('07-corners', 'Step 7: every corner', step7), ('08-colour', 'Step 8: wedge and colours', step8),
         ('09-name', 'Step 9: the name', step9), ('10-sizes', 'Step 10: clear space and small sizes', step10)]


def write_all(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for key, title, fn in STEPS:
        body = fn()
        doc = body if body.startswith('<svg') else page(VB, body, title)
        open(os.path.join(out_dir, f'{key}.svg'), 'w').write(doc)
    return [k for k, _, _ in STEPS]
