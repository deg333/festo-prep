"""
paper.py - a tiny "paper piece" system.

Every visible thing in the film is a Sprite made here:
  * procedurally generated paper STOCKS (sugar, kraft, newsprint w/ abstract type, graph, marbled,
    tissue, torn-magazine halftone, patterned origami, foil, flocked)
  * a CUT style: scissor (faceted edges) or torn (white fibrous deckle)
  * slight curl (shading ramp) and a paper-thickness edge highlight
Sprites are straight-alpha RGBA, `ss` sprite pixels per world pixel.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SS = 2.0


# ------------------------------------------------------------------ noise
def _noise(h, w, cx, cy, r):
    gh = max(2, int(math.ceil(h / cy)) + 2)
    gw = max(2, int(math.ceil(w / cx)) + 2)
    g = (r.random((gh, gw)) * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(g, 'L').resize((w, h), Image.BICUBIC), np.float32) / 255.0


def fbm(h, w, r, cells=(48, 16, 6, 2.5), amps=(1, .6, .4, .3)):
    out = 0
    tot = 0
    for c, a in zip(cells, amps):
        out = out + a * _noise(h, w, c, c, r)
        tot += a
    return out / tot


def streaks(h, w, r, cx=14, cy=1.6):
    return _noise(h, w, cx, cy, r)


def _col(c):
    return np.asarray(c, np.float32)[None, None, :] / 255.0


# ------------------------------------------------------------------ stocks
def st_sugar(w, h, r, ss, color=(200, 60, 50), fiber=1.0, **_):
    n = fbm(h, w, r, (60 * ss, 18 * ss, 6 * ss, 2.2 * ss))
    f = streaks(h, w, r, 12 * ss, 1.4 * ss)
    g = streaks(h, w, r, 1.4 * ss, 10 * ss)
    lum = 1 + .16 * (n - .5) + .10 * fiber * (f - .5) + .06 * fiber * (g - .5)
    img = _col(color) * lum[..., None]
    fl = r.random((h, w))
    img[fl < 0.0009] *= 0.85
    m = fl > 0.9993
    img[m] = img[m] * 0.35 + 0.65
    return img


def st_kraft(w, h, r, ss, color=(178, 134, 90), **_):
    n = fbm(h, w, r, (50 * ss, 14 * ss, 5 * ss, 2 * ss))
    f = streaks(h, w, r, 18 * ss, 1.2 * ss)
    g = streaks(h, w, r, 6 * ss, 3 * ss)
    lum = 1 + .26 * (f - .5) + .16 * (n - .5) + .10 * (g - .5)
    img = _col(color) * lum[..., None]
    fk = fbm(h, w, r, (3 * ss, 1.6 * ss), (1, .6))
    img[fk > .80] *= 0.72
    return img


def st_newsprint(w, h, r, ss, tint=(228, 224, 210), ink=(55, 55, 60), **_):
    base = st_sugar(w, h, r, ss, color=tint, fiber=.6)
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    col_w = int(70 * ss)
    x = int(r.integers(2, 10) * ss)
    while x < w:
        y = int(r.integers(2, 18) * ss)
        # headline block
        if r.random() < .6:
            hh = int(r.integers(9, 20) * ss)
            d.rectangle([x, y, x + col_w * int(r.integers(1, 3)) - 6 * ss, y + hh], fill=235)
            y += hh + 8 * ss
        # picture block
        if r.random() < .35:
            ph = int(r.integers(36, 70) * ss)
            d.rectangle([x, y, x + col_w - 8 * ss, y + ph], fill=120)
            y += ph + 6 * ss
        lh = 5.2 * ss
        while y < h:
            xx = x
            while xx < x + col_w - 8 * ss:
                wl = float(r.integers(5, 26)) * ss
                d.rectangle([xx, y, min(xx + wl, x + col_w - 8 * ss), y + 2.6 * ss], fill=int(r.integers(150, 215)))
                xx += wl + 3 * ss
            y += lh
            if r.random() < .04:
                y += 9 * ss
        x += col_w
    ink_a = np.asarray(im.filter(ImageFilter.GaussianBlur(.5 * ss)), np.float32)[..., None] / 255.0
    return base * (1 - ink_a * .78) + _col(ink) * ink_a * .78 * .35 + base * 0


def st_graph(w, h, r, ss, color=(236, 244, 238), line=(110, 185, 150), cell=7, **_):
    base = st_sugar(w, h, r, ss, color=color, fiber=.4)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c = cell * ss
    gx = np.abs(((xx % c) - c / 2)) > c / 2 - max(.7, .5 * ss)
    gy = np.abs(((yy % c) - c / 2)) > c / 2 - max(.7, .5 * ss)
    c5 = c * 5
    bx = np.abs(((xx % c5) - c5 / 2)) > c5 / 2 - max(1.2, .9 * ss)
    by = np.abs(((yy % c5) - c5 / 2)) > c5 / 2 - max(1.2, .9 * ss)
    a = (gx | gy) * .45 + (bx | by) * .5
    return base * (1 - a[..., None]) + _col(line) * a[..., None]


def st_marbled(w, h, r, ss, pal=((34, 66, 128), (62, 112, 185), (120, 172, 225), (210, 232, 246)), scale=1.0, **_):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / ss
    n1 = fbm(h, w, r, (160 * ss, 60 * ss, 24 * ss), (1, .6, .3)) * 2 - 1
    n2 = fbm(h, w, r, (90 * ss, 35 * ss, 12 * ss), (1, .6, .3)) * 2 - 1
    k = 0.0030 / scale
    t = np.sin((xx * k + yy * k * .5 + 2.6 * n1) * 2 * math.pi) * .5 + .5
    t2 = np.sin((yy * k * 1.7 - xx * k * .6 + 3.4 * n2) * 2 * math.pi) * .5 + .5
    t = np.clip(t * .62 + t2 * .38, 0, 1)
    t = t * t * (3 - 2 * t)
    stops = np.linspace(0, 1, len(pal))
    out = np.stack([np.interp(t, stops, [p[i] for p in pal]) for i in range(3)], -1).astype(np.float32) / 255
    fine = fbm(h, w, r, (3 * ss, 1.5 * ss), (1, .6))
    return out * (0.96 + .08 * fine[..., None])


def st_tissue(w, h, r, ss, color=(255, 140, 60), **_):
    img = st_sugar(w, h, r, ss, color=color, fiber=2.2)
    n = fbm(h, w, r, (14 * ss, 5 * ss), (1, .6))
    return np.clip(img * (0.9 + .28 * n[..., None]), 0, 1)


def st_halftone(w, h, r, ss, c1=(40, 120, 220), c2=(235, 60, 130), period=3.6, **_):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # smooth "photo": two colour fields + soft blobs
    n = fbm(h, w, r, (120 * ss, 50 * ss, 20 * ss), (1, .7, .4))
    ramp = np.clip((xx / max(w, 1) * .5 + yy / max(h, 1) * .5) + (n - .5) * 1.1, 0, 1)[..., None]
    art = _col(c1) * (1 - ramp) + _col(c2) * ramp
    paper = np.array([0.95, 0.93, 0.88], np.float32)
    p = period * ss
    out = np.ones((h, w, 3), np.float32) * paper
    for ch, ang in enumerate((15, 75, 0)):   # cyan(R) magenta(G) yellow(B) screens
        a = math.radians(ang)
        u = xx * math.cos(a) + yy * math.sin(a)
        v = -xx * math.sin(a) + yy * math.cos(a)
        s = (np.cos(2 * math.pi * u / p) + np.cos(2 * math.pi * v / p)) * .25 + .5
        cov = 1 - art[..., ch]
        ink = np.clip((cov - s) * 4 + .5, 0, 1)
        out[..., ch] *= (1 - ink * .88)
    out = np.asarray(Image.fromarray((out * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.45 * ss)), np.float32) / 255
    return out * (0.96 + .06 * fbm(h, w, r, (4 * ss, 1.5 * ss), (1, .6))[..., None])


def st_origami(w, h, r, ss, c1=(40, 90, 160), c2=(240, 236, 220), motif='diamond', cell=22, **_):
    cs = int(cell * ss)
    tile = Image.new('RGB', (cs * 2, cs * 2), tuple(c1))
    d = ImageDraw.Draw(tile)
    c2 = tuple(c2)
    for ox, oy in ((0, 0), (cs, cs)):
        cx, cy = ox + cs / 2, oy + cs / 2
        if motif == 'diamond':
            q = cs * .3
            d.polygon([(cx, cy - q), (cx + q, cy), (cx, cy + q), (cx - q, cy)], fill=c2)
        elif motif == 'dot':
            q = cs * .2
            d.ellipse([cx - q, cy - q, cx + q, cy + q], fill=c2)
        elif motif == 'star':
            q = cs * .34
            pts = []
            for i in range(8):
                a = i * math.pi / 4
                rr = q if i % 2 == 0 else q * .38
                pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
            d.polygon(pts, fill=c2)
        elif motif == 'wave':
            for k in range(3):
                yk = oy + cs * (.25 + .25 * k)
                d.arc([ox + 2, yk - cs * .12, ox + cs - 2, yk + cs * .12], 0, 180, fill=c2, width=max(1, int(ss)))
        elif motif == 'stripe':
            d.rectangle([ox, oy + cs * .4, ox + cs, oy + cs * .6], fill=c2)
    arr = np.asarray(tile, np.float32) / 255
    reps = (h // (cs * 2) + 2, w // (cs * 2) + 2, 1)
    img = np.tile(arr, reps)[:h, :w]
    sug = st_sugar(w, h, r, ss, color=(255, 255, 255), fiber=.7)
    return np.clip(img * sug * 1.03, 0, 1)


def st_foil(w, h, r, ss, color=(188, 196, 206), **_):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / ss
    n = fbm(h, w, r, (30 * ss, 8 * ss, 2.5 * ss), (1, .6, .5))
    bands = np.sin(xx * .08 + yy * .03 + n * 6) * .5 + .5
    lum = .78 + .30 * bands + .16 * (n - .5)
    img = _col(color) * lum[..., None]
    sp = r.random((h, w)) > .9985
    img[sp] = 1.0
    return np.clip(img, 0, 1)


def st_flock(w, h, r, ss, color=(60, 130, 80), snow=.07, **_):
    img = st_sugar(w, h, r, ss, color=color, fiber=.5)
    n = fbm(h, w, r, (3.2 * ss, 1.4 * ss), (1, .8))
    m = np.clip((n - (1 - snow * 3.2)) * 9, 0, 1)[..., None]
    return img * (1 - m * .85) + np.array([.96, .97, .98], np.float32) * m * .85


def st_image(w, h, r, ss, img=None, tlx=0.0, tly=0.0, s=1.0, _min=(0, 0), **_):
    """a photo print: image placed with top-left at local (tlx, tly), s world px per image px"""
    a = 1.0 / (ss * s)
    coeffs = (a, 0, (_min[0] - tlx) / s, 0, a, (_min[1] - tly) / s)
    out = img.transform((w, h), Image.AFFINE, coeffs, Image.BICUBIC, fillcolor=(250, 250, 248))
    return np.asarray(out, np.float32) / 255.0


def st_sequin(w, h, r, ss, color=(40, 160, 80), disc=2.4, **_):
    """overlapping paillette discs, each catching the light differently"""
    base = np.array(color, np.float32)
    img = Image.new('RGB', (w, h), tuple(int(c * .22) for c in color))
    d = ImageDraw.Draw(img)
    sp = disc * 1.5 * ss
    rad = disc * ss
    ny, nx = int(h / (sp * .78)) + 3, int(w / (sp * 1.05)) + 3
    for j in range(-1, ny):
        for i in range(-1, nx):
            cx = i * sp * 1.05 + (sp * .52 if j % 2 else 0) + r.random() * .5 * ss
            cy = j * sp * .78 + r.random() * .5 * ss
            b = .45 + .95 * r.random() ** 1.6
            c = np.clip(base * b + (b > 1.05) * 70 * (b - 1.05) * 3, 0, 255)
            d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=tuple(int(v) for v in c),
                      outline=tuple(int(v * .45) for v in c), width=max(1, int(ss * .5)))
            if r.random() < .55:
                hx, hy, hr = cx - rad * .32, cy - rad * .36, rad * (.22 + .22 * r.random())
                hc = np.clip(c * .5 + 140 + 60 * r.random(), 0, 255)
                d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=tuple(int(v) for v in hc))
    return np.asarray(img, np.float32) / 255.0


def st_velvet(w, h, r, ss, color=(150, 18, 34), **_):
    """crushed velvet: soft vertical folds, deep valleys, pinkish sheen on the crests, fine pile"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / ss
    ph = r.random(3) * 6.28
    warp = 5.0 * np.sin(yy * .045 + ph[0])
    f = .5 + .5 * np.sin((xx + warp) * .21 + ph[1])
    f = .65 * f + .35 * (.5 + .5 * np.sin((xx - warp * .7) * .53 + ph[2]))
    n = fbm(h, w, r, (14 * ss, 4 * ss, 1.4 * ss), (1, .7, .9))
    f = np.clip(f + .22 * (n - .5), 0, 1)
    lum = .34 + .80 * f
    img = _col(color) * lum[..., None]
    sheen = (f ** 4.5)[..., None] * np.array([.36, .12, .15], np.float32)
    pile = (.93 + .14 * r.random((h, w)))[..., None]
    return np.clip((img + sheen) * pile, 0, 1)


def st_fuzz(w, h, r, ss, color=(92, 170, 60), **_):
    """long-pile fun fur: tousled streaks with pale tips"""
    n = _noise(h, w, 1.1 * ss, 1.3 * ss, r)
    s1 = _noise(h, w, 2.2 * ss, 6.0 * ss, r)
    lum = .52 + .62 * n + .40 * (s1 - .5)
    img = _col(color) * lum[..., None]
    tip = np.clip((n - .70) * 5, 0, 1)[..., None]
    img = img * (1 - tip * .6) + np.array([.80, .93, .58], np.float32) * tip * .6
    dark = np.clip((.24 - n) * 5, 0, 1)[..., None]
    return np.clip(img * (1 - dark * .45), 0, 1)



def st_bauble(w, h, r, ss, color=(60, 110, 200), rad=30.0, band=0, _min=(0, 0), **_):
    """mirror-ball glass bauble: sphere normals, sky/horizon environment reflection, fresnel rim, soft window light"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    x = (xx / ss + _min[0]) / rad
    y = (yy / ss + _min[1]) / rad
    rr2 = x * x + y * y
    nz = np.sqrt(np.clip(1 - rr2, 0, 1))
    ry = 2 * nz * y                                  # reflected ray, +y is down
    rx = 2 * nz * x
    rz = 2 * nz * nz - 1
    col = _col(color)
    up = np.clip(-ry * .5 + .5, 0, 1)                # 1 = sky, 0 = ground
    sky = np.array([.93, .97, 1.0], np.float32)
    hor = np.array([.10, .20, .42], np.float32)
    grd = np.array([.62, .78, .96], np.float32)
    env = np.where((ry < 0)[..., None], hor + (sky - hor) * (np.clip(-ry * 1.6, 0, 1) ** .8)[..., None],
                   hor + (grd - hor) * (np.clip(ry * 1.4, 0, 1) ** .9)[..., None])
    base = env * (.35 + .75 * col)
    if band:
        stripe = (np.sin(y * 6.2 * band) > .25)[..., None]
        base = np.where(stripe, base * .55 + _col((255, 255, 255)) * .45, base)
    lamb = np.clip(-.45 * x - .55 * y + .70 * nz, 0, 1)[..., None]
    base = base * (.62 + .55 * lamb)
    win = np.exp(-(((rx + .48) / .20) ** 2 + ((ry + .52) / .13) ** 2))[..., None]
    base = base + win * .9
    spec = np.exp(-(((x + .36) / .055) ** 2 + ((y + .40) / .055) ** 2))[..., None]
    base = base + spec * 1.2
    rim = (np.clip(1 - nz, 0, 1) ** 2.4)[..., None]
    base = base * (1 - rim * .55) + rim * .28 * np.array([.7, .85, 1.0], np.float32)
    bounce = np.exp(-(((x - .30) / .42) ** 2 + ((y - .70) / .16) ** 2))[..., None]
    base = base + bounce * .22 * np.array([.5, .75, 1.0], np.float32)
    out = np.where((rr2 < 1.15)[..., None], base, col)
    return np.clip(out, 0, 1)


STOCKS = dict(bauble=st_bauble, sequin=st_sequin, velvet=st_velvet, fuzz=st_fuzz, image=st_image, sugar=st_sugar, kraft=st_kraft, newsprint=st_newsprint, graph=st_graph, marbled=st_marbled,
              tissue=st_tissue, halftone=st_halftone, origami=st_origami, foil=st_foil, flock=st_flock)


# ------------------------------------------------------------------ geometry helpers
def circle_poly(cx, cy, r, n=28, rot=0):
    return [(cx + r * math.cos(rot + 2 * math.pi * i / n), cy + r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]


def ellipse_poly(cx, cy, rx, ry, n=28):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def rect_poly(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rrect_poly(cx, cy, w, h, rad=8, seg=4):
    pts = []
    for (ccx, ccy, a0) in ((cx + w / 2 - rad, cy - h / 2 + rad, -90), (cx + w / 2 - rad, cy + h / 2 - rad, 0),
                           (cx - w / 2 + rad, cy + h / 2 - rad, 90), (cx - w / 2 + rad, cy - h / 2 + rad, 180)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((ccx + rad * math.cos(a), ccy + rad * math.sin(a)))
    return pts


def spline_closed(ctrl, n=10):
    P = np.asarray(ctrl, float)
    m = len(P)
    out = []
    for i in range(m):
        p0, p1, p2, p3 = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for k in range(n):
            t = k / n
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return [tuple(p) for p in out]


def stroke_polys(pts, th, closed=False):
    """polyline -> list of quads + joint hexagons (faceted, scissor friendly)"""
    polys = []
    P = [np.asarray(p, float) for p in pts]
    for a, b in zip(P[:-1], P[1:]):
        d = b - a
        L = np.hypot(*d)
        if L < 1e-6:
            continue
        nrm = np.array([-d[1], d[0]]) / L * th / 2
        polys.append([tuple(a + nrm), tuple(b + nrm), tuple(b - nrm), tuple(a - nrm)])
    for p in P[1:-1]:
        polys.append(circle_poly(p[0], p[1], th / 2, 8, math.pi / 8))
    return polys


def star_poly(cx, cy, ro, ri, n=5, rot=-math.pi / 2):
    pts = []
    for i in range(2 * n):
        a = rot + i * math.pi / n
        rr = ro if i % 2 == 0 else ri
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def gear_poly(n, ro, rr, cx=0, cy=0, rot=0):
    pts = []
    for i in range(n):
        a0 = rot + 2 * math.pi * i / n
        da = 2 * math.pi / n
        for (f, rad) in ((0.0, rr), (0.18, rr), (0.30, ro), (0.62, ro), (0.74, rr)):
            a = a0 + da * f
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return pts


def rack_poly(length, pitch, tip=-3.5, root=3.5, body=16):
    x0 = -length / 2
    n = int(length // pitch)
    pts = [(x0, root + body), (x0, root)]
    for i in range(n):
        xa = x0 + i * pitch
        pts += [(xa + pitch * .18, root), (xa + pitch * .30, tip), (xa + pitch * .62, tip), (xa + pitch * .74, root)]
    xe = x0 + n * pitch
    pts += [(xe, root), (xe, root + body)]
    return pts


def snowflake_poly(r, arms=6):
    pts = []
    for i in range(arms):
        a = 2 * math.pi * i / arms - math.pi / 2
        for (dr, da) in ((.10, -.30), (.55, -.07), (.40, -.55), (.68, -.20), (1.0, -.07), (1.0, .07), (.68, .20), (.40, .55), (.55, .07), (.10, .30)):
            pass
    # simpler, robust: star with notches
    for i in range(arms):
        a = 2 * math.pi * i / arms - math.pi / 2
        sp = [(.12, -.20), (.62, -.045), (.50, -.34), (.80, -.11), (1.0, -.04), (1.0, .04), (.80, .11), (.50, .34), (.62, .045), (.12, .20)]
        for (dr, da) in sp:
            rad = r * dr
            aa = a + da * (1.0 if dr < .6 and abs(da) > .15 else 1.0) * (1.0)
            if abs(da) > .15:
                aa = a + da * 1.0
            pts.append((rad * math.cos(a) - (rad * da * .55) * -math.sin(a) * 0, rad * math.sin(a)))
        pts.pop()  # placeholder (replaced below)
    out = []
    for i in range(arms):
        a = 2 * math.pi * i / arms - math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        for (u, v) in ((.18, -.10), (.60, -.045), (.50, -.20), (.78, -.10), (1.0, -.035), (1.0, .035), (.78, .10), (.50, .20), (.60, .045), (.18, .10)):
            out.append((r * (u * ca - v * sa), r * (u * sa + v * ca)))
    return out


# ------------------------------------------------------------------ cut styles
def _turn(P):
    a = np.roll(P, -1, 0) - P
    b = P - np.roll(P, 1, 0)
    cr = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    dt = (a * b).sum(1)
    return np.abs(np.arctan2(cr, dt))


def cut(poly, step=14, jit=.6, r=None):
    """scissor cut: corners kept, long runs resampled into straight facets with a little wobble"""
    r = r or np.random.default_rng(0)
    P = np.asarray(poly, float)
    n = len(P)
    if n < 3:
        return P
    turn = _turn(P)
    corners = [i for i in range(n) if turn[i] > math.radians(38)]
    if len(corners) == 0:
        corners = [0]
    s = corners[0]
    P = np.roll(P, -s, 0)
    corners = [(c - s) % n for c in corners]
    corners = sorted(set(corners))
    out = []
    for ci in range(len(corners)):
        a = corners[ci]
        b = corners[(ci + 1) % len(corners)]
        run = P[a:b + 1] if b > a else np.vstack([P[a:], P[:1]])
        seg = np.hypot(*np.diff(run, axis=0).T)
        L = seg.sum()
        if L < 1e-6:
            continue
        m = max(1, int(round(L / step)))
        if len(corners) == 1:
            m = max(m, 8)
        cum = np.concatenate([[0], np.cumsum(seg)])
        for k in range(m):
            t = L * k / m
            x = np.interp(t, cum, run[:, 0])
            y = np.interp(t, cum, run[:, 1])
            p = np.array([x, y])
            if k == 0:
                p = p + r.normal(0, jit * .35, 2)
            else:
                ti = min(np.searchsorted(cum, t), len(run) - 1)
                d = run[ti] - run[max(ti - 1, 0)]
                nd = np.hypot(*d) or 1
                p = p + np.array([-d[1], d[0]]) / nd * r.normal(0, jit)
            out.append(p)
    return np.asarray(out)


def _smooth1d(n, sigma, r):
    x = r.normal(0, 1, n + 8 * int(sigma + 1))
    k = np.exp(-0.5 * (np.arange(-3 * int(sigma + 1), 3 * int(sigma + 1) + 1) / max(sigma, .5)) ** 2)
    k /= k.sum()
    y = np.convolve(x, k, 'same')[4 * int(sigma + 1):4 * int(sigma + 1) + n]
    return y / (y.std() + 1e-6)


def tear(poly, amp=1.8, off=0.0, step=2.2, r=None):
    """hand-torn edge: densely resampled, displaced along the normal by multi-scale noise"""
    r = r or np.random.default_rng(0)
    P = np.asarray(poly, float)
    P2 = np.vstack([P, P[:1]])
    seg = np.hypot(*np.diff(P2, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    L = cum[-1]
    n = max(12, int(L / step))
    t = np.linspace(0, L, n, endpoint=False)
    Q = np.stack([np.interp(t, cum, P2[:, 0]), np.interp(t, cum, P2[:, 1])], 1)
    tang = np.roll(Q, -1, 0) - np.roll(Q, 1, 0)
    nrm = np.stack([tang[:, 1], -tang[:, 0]], 1)
    nrm /= (np.hypot(nrm[:, 0], nrm[:, 1])[:, None] + 1e-9)
    # polygon orientation: make normals point outward
    area = .5 * np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1])
    if area < 0:
        nrm = -nrm
    d = off + amp * (.55 * _smooth1d(n, 22 / step * 2.2, r) + .35 * _smooth1d(n, 6 / step * 2.2, r) + .22 * _smooth1d(n, 1.4, r))
    return Q + nrm * d[:, None]


# ------------------------------------------------------------------ sprite
class Sprite:
    def __init__(self, img, ox, oy, ss, alpha=1.0):
        self.img = img          # PIL RGBA, straight alpha, colour valid everywhere
        self.ox, self.oy = ox, oy   # local origin in sprite px
        self.ss = ss
        self.alpha = alpha
        self.w, self.h = img.size


class Painter:
    def __init__(self, img, minx, miny, ss):
        self.d = ImageDraw.Draw(img)
        self.minx, self.miny, self.ss = minx, miny, ss
        self.ops = []

    def p(self, x, y):
        return ((x - self.minx) * self.ss, (y - self.miny) * self.ss)

    def line(self, pts, fill, w=1.0):
        self.ops.append(('line', [tuple(map(float, q)) for q in pts], tuple(fill), w))
        self.d.line([self.p(*q) for q in pts], fill=tuple(fill), width=max(1, round(w * self.ss)), joint='curve')

    def poly(self, pts, fill):
        self.ops.append(('poly', [tuple(map(float, q)) for q in pts], tuple(fill)))
        self.d.polygon([self.p(*q) for q in pts], fill=tuple(fill))

    def circle(self, cx, cy, rr, fill=None, outline=None, w=1.0):
        self.ops.append(('ellipse', cx, cy, rr, rr, fill, outline, w))
        x0, y0 = self.p(cx - rr, cy - rr)
        x1, y1 = self.p(cx + rr, cy + rr)
        self.d.ellipse([x0, y0, x1, y1], fill=tuple(fill) if fill else None,
                       outline=tuple(outline) if outline else None, width=max(1, round(w * self.ss)))

    def ellipse(self, cx, cy, rx, ry, fill=None, outline=None, w=1.0):
        self.ops.append(('ellipse', cx, cy, rx, ry, fill, outline, w))
        x0, y0 = self.p(cx - rx, cy - ry)
        x1, y1 = self.p(cx + rx, cy + ry)
        self.d.ellipse([x0, y0, x1, y1], fill=tuple(fill) if fill else None,
                       outline=tuple(outline) if outline else None, width=max(1, round(w * self.ss)))

    def arc(self, cx, cy, rx, ry, a0, a1, fill, w=1.0):
        self.ops.append(('arc', cx, cy, rx, ry, a0, a1, tuple(fill), w))
        x0, y0 = self.p(cx - rx, cy - ry)
        x1, y1 = self.p(cx + rx, cy + ry)
        self.d.arc([x0, y0, x1, y1], a0, a1, fill=tuple(fill), width=max(1, round(w * self.ss)))


def _poly_mask(polys, holes, W, H, minx, miny, ss, aa):
    im = Image.new('L', (W * aa, H * aa), 0)
    d = ImageDraw.Draw(im)
    for p in polys:
        d.polygon([((x - minx) * ss * aa, (y - miny) * ss * aa) for x, y in p], fill=255)
    for p in holes:
        d.polygon([((x - minx) * ss * aa, (y - miny) * ss * aa) for x, y in p], fill=0)
    if aa > 1:
        im = im.reduce(aa)
    return np.asarray(im, np.float32) / 255.0


def build(polys, stock=('sugar', {}), style='scissor', holes=(), seed=0, ss=SS, curl=0.0, curl_ang=0.0,
          decor=None, step=14, jit=.6, tear_amp=1.8, edge=1.0, alpha=1.0, pad=5):
    r = np.random.default_rng(seed)
    if polys and not isinstance(polys[0][0], (tuple, list, np.ndarray)):
        polys = [polys]
    if style == 'scissor':
        outer = [cut(p, step, jit, r) for p in polys]
        inner = None
        hl = [cut(p, step * .8, jit * .6, r) for p in holes]
    else:
        outer = [tear(p, tear_amp, off=+.9, r=r) for p in polys]
        inner = [tear(p, tear_amp * .8, off=-2.4, r=r) for p in polys]
        hl = [cut(p, step * .8, jit * .6, r) for p in holes]
    allp = np.concatenate(outer)
    mn = allp.min(0) - pad
    mx = allp.max(0) + pad
    minx, miny = float(mn[0]), float(mn[1])
    W = int(math.ceil((mx[0] - minx) * ss))
    H = int(math.ceil((mx[1] - miny) * ss))
    area = W * H
    aa = 3 if area < 500_000 else (2 if area < 2_500_000 else 1)
    m_out = _poly_mask(outer, hl, W, H, minx, miny, ss, aa)
    kind, kw = stock
    tex = STOCKS[kind](W, H, r, ss, _min=(minx, miny), **kw)
    ops = []
    if decor is not None:
        timg = Image.fromarray((np.clip(tex, 0, 1) * 255).astype(np.uint8), 'RGB')
        _pt = Painter(timg, minx, miny, ss)
        decor(_pt)
        ops = _pt.ops
        tex = np.asarray(timg, np.float32) / 255.0
    # curl: gentle light ramp + a soft highlight band, like a sheet that is lifting
    if curl:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a = math.radians(curl_ang)
        u = ((xx - W / 2) * math.cos(a) + (yy - H / 2) * math.sin(a)) / max(W, H, 1)
        sh = 1 + curl * (.30 * u + .10 * np.exp(-((u - .28) / .09) ** 2))
        tex = tex * sh[..., None]
    if style == 'torn':
        m_in = _poly_mask(inner, hl, W, H, minx, miny, ss, aa)
        fib = fbm(H, W, r, (2.4 * ss, 1.0 * ss), (1, .8))
        white = (np.array([.955, .95, .93], np.float32) * (.93 + .11 * fib[..., None]))
        tex = tex * m_in[..., None] + white * (1 - m_in[..., None])
        edgeband = np.clip(1 - np.asarray(Image.fromarray((m_out * 255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(1.6 * ss)), np.float32) / 255 * 1.1, 0, 1)
        m = np.clip(m_out * (1 - .65 * edgeband * (fib > .52)), 0, 1)
    else:
        m = m_out
    if edge:
        sh = max(1, int(round(ss)))
        lit = np.clip(m - np.roll(np.roll(m, sh, 0), sh, 1), 0, 1)
        drk = np.clip(m - np.roll(np.roll(m, -sh, 0), -sh, 1), 0, 1)
        tex = tex * (1 + .20 * edge * lit[..., None] - .16 * edge * drk[..., None])
    rgb = (np.clip(tex, 0, 1) * 255).astype(np.uint8)
    a8 = (np.clip(m * alpha, 0, 1) * 255).astype(np.uint8)
    img = Image.fromarray(np.dstack([rgb, a8]), 'RGBA')
    sp = Sprite(img, -minx * ss, -miny * ss, ss)
    wgt = m[..., None] + 1e-6
    mean = (tex * wgt).sum((0, 1)) / wgt.sum()
    sp.vec = dict(outer=outer, holes=hl, inner=inner, style=style, stock=stock, rgb=tuple(int(c * 255) for c in np.clip(mean, 0, 1)),
                  alpha=alpha, ops=ops)
    return sp


def snowflake_poly(r, arms=6):   # (overrides the earlier draft)
    out = []
    for i in range(arms):
        a = 2 * math.pi * i / arms - math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        for (u, v) in ((.18, -.10), (.60, -.045), (.50, -.20), (.78, -.10), (1.0, -.035), (1.0, .035),
                       (.78, .10), (.50, .20), (.60, .045), (.18, .10)):
            out.append((r * (u * ca - v * sa), r * (u * sa + v * ca)))
    return out
