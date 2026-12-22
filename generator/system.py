"""The espboards logo system: every size comes from the chip body (540 on a 1000 canvas).

geometry(K) returns every number and path of the drawing.
K = 1 is the big drawing; K = SMALL (17/19) is the small-size version used at 64 px and below,
where only the circuit shrinks so its rings keep one more trace width of air from the chip edge.
The chip, its corners, the legs, the nudge and the box are the same in both.
"""
PHI = (1 + 5 ** 0.5) / 2
SMALL = 17 / 19
f = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')

B = 540.0                     # chip body
b0 = 230.0                    # body top-left (centred on 1000)
span = B / PHI                # 333.7: the leg row AND the circuit span
s0 = span / 15                # 22.25: the big drawing's trace width (pitch / 5)
w = span / (4 + 3 / PHI)      # 57.0: leg width (4 legs + 3 spaces fill the leg row, space = leg / phi)
gap_l = w / PHI               # 35.2: space between legs
reach = B / PHI ** 3          # 127.5: leg tip to body
OUT = B + 2 * reach           # 795: leg tip to leg tip
L = reach - s0                # 105.2: leg length (leg gap to the body = s)
lrx = s0 / 2                  # 11.1: leg corner radius
rx = (B - span) / 2 / PHI     # 63.7: chip corner radius, margin / phi
CS = reach                    # 127.5: clear space, one leg reach of air around the ink, for every use
ND = s0                       # 22.25: optical nudge, the logo sits one trace width below the box centre
WG = B / PHI ** 2             # 206.3: gap from the leg tips to the name
IV = OUT + 2 * CS             # 1050: logo box (icon files carry the clear space; avatars and favicons crop to squares)
ICON_VB = (500 - IV / 2, 500 - IV / 2 - ND, IV, IV)
MARK_VB = (500 - OUT / 2, 500 - OUT / 2, OUT, OUT)   # mark and lockup files: cropped tight to the ink


def route(pts, r):
    """orthogonal polyline with every bend filleted at centreline radius r"""
    d = f'M{f(pts[0][0])} {f(pts[0][1])}'
    for k in range(1, len(pts) - 1):
        (ax, ay), (bx, by), (cx, cy) = pts[k - 1], pts[k], pts[k + 1]
        u = ((bx - ax) / (abs(bx - ax) + abs(by - ay)), (by - ay) / (abs(bx - ax) + abs(by - ay)))
        v = ((cx - bx) / (abs(cx - bx) + abs(cy - by)), (cy - by) / (abs(cx - bx) + abs(cy - by)))
        sweep = 1 if (u[0] * v[1] - u[1] * v[0]) > 0 else 0
        d += f' L{f(bx - u[0] * r)} {f(by - u[1] * r)} A{f(r)} {f(r)} 0 0 {sweep} {f(bx + v[0] * r)} {f(by + v[1] * r)}'
    return d + f' L{f(pts[-1][0])} {f(pts[-1][1])}'


def geometry(K=1.0):
    p = span * K / 3              # grid pitch (4 columns)
    s = p / 5                     # trace width: via centres one pitch apart leave exactly s between the rings
    m = (B - span * K) / 2        # margin around the circuit
    c0, c1, c2, c3 = [b0 + m + i * p for i in range(4)]
    R = 2 * s                     # via ring radius (pad radius s, air band s)
    ext = R - s / 2               # loose end: its round tip stops flush with the via rings
    antenna = [(c0, c3), (c0, c0), (c1, c0), (c1, c1), (c2, c1), (c2, c0), (c3, c0), (c3, c1)]   # the ESP meander antenna
    return dict(
        K=K, s=s, R=R, pad=s, grid=(c0, c1, c2, c3),
        traces=[route(antenna, s), f'M{f(c1)} {f(c2)} H{f(c3)}', f'M{f(c2)} {f(c3)} H{f(c3 + ext)}'],
        tip=(c3 + ext, c3),
        nodes=[(c0, c3), (c3, c1), (c1, c2), (c3, c2), (c2, c3)],
        wedge=f'{f(b0)},{f(b0 + B)} {f(c1)},{f(c2)} {f(b0 + B)},{f(c2)} {f(b0 + B)},{f(b0 + B)}',
    )
