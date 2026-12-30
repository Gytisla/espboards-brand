"""Social media pictures: the profile picture (every network) and the banners (YouTube, X, Facebook, GitHub).

The profile picture is the colour logo on the dark ground, like the Android icon: the look the owner already
uses on the profiles (told by the owner, 2026-12-30). Networks cut it to a circle, so the logo's outer corners
sit on a circle of 0.42 x the size, well inside the crop.
Banners (picked 2026-12-30, option A6): the name, the share picture's headline and the address on the left, the
espboards DevKitC pinout on the right, fading out, centred as one group inside the area each network always shows.
"""
import os, re
from render import mark
from system import geometry, OUT, span, f
from share import words, lockup, text, pill

GROUND = '#0B1220'
INK_R = ((span / 2) ** 2 + (OUT / 2) ** 2) ** 0.5   # the logo's outer circle (leg row corners), in logo units


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="{GROUND}"/>{body}</svg>\n')


def profile(r=0.42):
    k = r * 1000 / INK_R
    return svg(1000, 1000, f'<g transform="translate(500 500) scale({k:.6f}) translate(-500 -500)">{mark(geometry(1.0), None, "-p")}</g>')


PINOUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'devkitc-pinout.svg')
CROP = (788, 171, 760, 652)   # the board and its first right-hand label columns, in the sheet's units
SEEN = 0.78                   # share of the crop that reads; the rest fades into the ground
BLUE, TINT = '#1F66DD', '#5B9BF5'


def _pinout():
    """the espboards DevKitC pinout sheet (espboards content/boards/esp32/pinouts/esp32-devkitc-pinout-high-resolution.svg)
    without its white ground, title, legend and footer"""
    s = open(PINOUT).read()
    s = re.sub(r'<rect width="[\d.]+" height="[\d.]+" fill="#fff(fff)?"/>', '', s)
    s = re.sub(r'^.*?<svg[^>]*>', '', s, count=1, flags=re.S)
    s = re.sub(r'</svg>\s*$', '', s)
    return re.sub(r'<title>.*?</title>|<desc>.*?</desc>|<metadata>.*?</metadata>', '', s, flags=re.S)


def banner(W, H, safe, ph, uid):
    """words on the left, the pinout on the right, centred as one group in the safe box (x, y, w, h);
    ph = the pinout's height, which sizes everything else"""
    sx, sy, sw, sh = safe
    cy = sy + sh / 2
    lh, hs, gap = ph * 0.29, ph * 0.155, ph * 0.32
    us = hs * 0.42
    pp, g1, g2 = us * 2.2, lh * 0.42, hs * 0.55
    _, lw = lockup('#FFFFFF', 0, 0, lh, uid)
    tw = max(lw, words('Everything you need to', hs, 800)[1], words('build with ESP32', hs, 800)[1])
    pw = ph * CROP[2] / CROP[3]
    tx = sx + (sw - (tw + gap + pw * SEEN)) / 2
    px, py = tx + tw + gap, cy - ph / 2
    top = cy - (lh + g1 + hs * 2.2 + g2 + pp) / 2
    lk, _ = lockup('#FFFFFF', tx, top, lh, uid)
    y = top + lh + g1 + hs * 0.8
    out = [f'<defs><radialGradient id="glow{uid}"><stop offset="0" stop-color="{BLUE}" stop-opacity="0.32"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>'
           f'<linearGradient id="fade{uid}" x1="0" x2="1"><stop offset="0" stop-color="{GROUND}" stop-opacity="0"/><stop offset="1" stop-color="{GROUND}"/></linearGradient></defs>',
           f'<ellipse cx="{f(px + pw * 0.3)}" cy="{f(cy)}" rx="{f(ph * 0.8)}" ry="{f(ph * 0.8)}" fill="url(#glow{uid})"/>',
           f'<svg x="{f(px)}" y="{f(py)}" width="{f(pw)}" height="{f(ph)}" viewBox="{" ".join(map(str, CROP))}">{_pinout()}</svg>',
           f'<rect x="{f(px + pw * 0.55)}" y="0" width="{f(pw * 0.45 + 2)}" height="{H}" fill="url(#fade{uid})"/>',
           f'<rect x="{f(px + pw)}" y="0" width="{f(W)}" height="{H}" fill="{GROUND}"/>',
           lk,
           text('Everything you need to', tx, y, hs, 800, '#FFFFFF'),
           text('build with ESP32', tx, y + hs * 1.15, hs, 800, TINT),
           pill('espboards.dev', tx, y + hs * 1.15 + g2 + hs * 0.25, us, 700, '#9CC3FA', '#13264A', '#2B4A7E', us * 0.85, pp, pp * 0.24)[0]]
    return svg(W, H, ''.join(out))


def youtube():
    # 2560 x 1440. SAFE: the centre 1546 x 423 shows on every device (phones show only that band).
    return banner(2560, 1440, (507, 508, 1546, 423), 364, '-y')


def x_header():
    # 1500 x 500. The round profile picture hangs over the lower left (about x 40-375, from y 333 down);
    # the centred group stays clear of it. Some screens crop the top and bottom ~60 px.
    return banner(1500, 500, (0, 60, 1500, 380), 300, '-x')


def facebook():
    # 1640 x 924. Phones show all of it; computers show the middle 1640 x 624 band.
    return banner(1640, 924, (0, 150, 1640, 624), 460, '-f')


def github_preview():
    # 1280 x 640, GitHub's size for a repository's social preview (under 1 MB).
    return banner(1280, 640, (0, 0, 1280, 640), 380, '-g')


def cover_16x9():
    # 1920 x 1080 (16:9): Pinterest profile cover, Discord server banner (shown 960 x 540) and invite splash.
    return banner(1920, 1080, (0, 0, 1920, 1080), 500, '-c')


def linkedin():
    # 4200 x 700, LinkedIn's page cover size (LinkedIn Help, "Image specifications for your LinkedIn Pages").
    # The page logo sits over the lower left; the centred group stays clear of it.
    return banner(4200, 700, (0, 0, 4200, 700), 480, '-l')


def etsy():
    # 3360 x 840, Etsy's big shop banner (4:1); phones show the middle.
    return banner(3360, 840, (0, 0, 3360, 840), 560, '-e')


BANNERS = {
    'youtube-banner-2560x1440': (youtube, 2560),
    'x-header-1500x500': (x_header, 1500),
    'facebook-cover-1640x924': (facebook, 1640),
    'github-social-preview-1280x640': (github_preview, 1280),
    'cover-16x9-1920x1080': (cover_16x9, 1920),
    'linkedin-cover-4200x700': (linkedin, 4200),
    'etsy-banner-3360x840': (etsy, 3360),
}
