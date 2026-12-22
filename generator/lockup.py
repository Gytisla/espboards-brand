"""The lockup: the logo with the name. The name starts one word gap after the right leg tips; its caps run across the leg row."""
from system import MARK_VB, OUT, WG, span, f
import wordmark

WM = wordmark.outlines()
sc = wordmark.FS / 1000
X = 500 + OUT / 2 + WG - WM['lsb'] * sc
BASE = 500 + span / 2
LOCK_VB = (MARK_VB[0], MARK_VB[1], X + WM['ink_right'] * sc - MARK_VB[0], OUT)


def name(ink):
    p = ''.join(f'<path transform="translate({x} 0)" d="{d}"/>' for x, d in WM['parts'])
    return f'<g fill="{ink}" transform="translate({f(X)} {f(BASE)}) scale({sc:.6f} {-sc:.6f})">{p}</g>'


