"""
scene_set.py - the winter set (elements taken from the reference photo), all as cut paper.
"""
import math
import numpy as np
import paper as P
from paper import build, circle_poly, rect_poly, rrect_poly, spline_closed, stroke_polys, star_poly
from render import Node, Group, T, R, S

# ---------------------------------------------------------------- palette
NAVY = (30, 58, 112)
COBALT = (62, 112, 185)
ICE = (120, 172, 225)
ICEPALE = (190, 224, 246)
SNOW = (246, 249, 252)
SNOWSH = (222, 232, 248)
PINE = (30, 86, 96)
PINE2 = (40, 104, 100)
RED = (196, 46, 44)
LIME = (146, 196, 58)
GREEN = (52, 124, 66)
GOLD = (222, 172, 64)
KRAFT = (178, 134, 90)
CREAM = (246, 238, 220)
TAN = (200, 168, 118)
PINK = (232, 104, 146)
TEAL = (70, 190, 214)

NODES = []


def add(name, spr, layer, z, pos=(0, 0), rot=0.0, lift=1.5, parent=None, scl=(1, 1), alpha=1.0, jitter=.6,
        group=None, shadow=True):
    n = Node(name, spr, layer, z, parent, pos, rot, scl, lift, alpha, jitter, group, shadow)
    NODES.append(n)
    return n


_BRAD = {}


def brad_sprite():
    if 'b' not in _BRAD:
        def dec(p):
            p.circle(0, 0, 5.2, fill=(150, 110, 40))
            p.circle(-.3, -.3, 4.4, fill=(226, 184, 82))
            p.circle(-1.2, -1.4, 1.7, fill=(255, 240, 190))
            p.line([(-3.4, .8), (3.4, 1.2)], (150, 110, 44), .6)
            p.line([(.2, -3.6), (.5, 3.8)], (170, 128, 54), .5)
        _BRAD['b'] = build([circle_poly(0, 0, 5.2, 16)], ('sugar', dict(color=(220, 180, 80))), decor=dec, edge=.4, pad=3, ss=3)
    return _BRAD['b']


def brad(parent, pos=(0, 0), z=None, lift=1.2):
    z = (parent.z + .5) if z is None else z
    return add('brad', brad_sprite(), parent.layer, z, pos, parent=parent, lift=lift, jitter=.25)


_PIN = {}


def pin_sprite(color=(200, 50, 60)):
    if color not in _PIN:
        def dec(p):
            p.circle(0, 0, 6.4, fill=tuple(int(c * .65) for c in color))
            p.circle(-.4, -.4, 5.5, fill=color)
            p.circle(-1.8, -2.0, 2.0, fill=(255, 235, 235))
        _PIN[color] = build([circle_poly(0, 0, 6.4, 16)], ('sugar', dict(color=color)), decor=dec, edge=.3, pad=3, ss=3)
    return _PIN[color]


def pin(layer, z, pos, color=(200, 50, 60), parent=None):
    return add('pin', pin_sprite(color), layer, z, pos, parent=parent, lift=3.2, jitter=.2)


def tape_sprite(w=62, h=24, seed=0, alpha=.86):
    r = np.random.default_rng(seed)
    pts = []
    n = 5
    for i in range(n + 1):  # left zig-zag end
        pts.append((-w / 2 + (3 if i % 2 else 0), -h / 2 + h * i / n))
    for i in range(n + 1):
        pts.append((w / 2 - (3 if i % 2 else 0), h / 2 - h * i / n))

    def dec(p):
        for k in range(10):
            y = -h / 2 + (k + .5) * h / 10
            p.line([(-w / 2, y), (w / 2, y + r.normal(0, .4))], (206, 188, 140), .5)
    return build([pts], ('sugar', dict(color=(232, 218, 172), fiber=1.6)), decor=dec, seed=seed, alpha=alpha, step=40, jit=.2, edge=.6, pad=3)


def sheet_poly(x0, y0, x1, y1, j=3, seed=1):
    r = np.random.default_rng(seed)
    pts = []
    for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        pts.append((x + r.normal(0, j), y + r.normal(0, j)))
    return pts


# ---------------------------------------------------------------- backdrop (layer 1)
def build_backdrop(ev=None):
    out = {}
    # backing board (layer 0)
    bsp = build([rect_poly(-640, -400, 1920, 1120)], ('kraft', dict(color=(150, 126, 100))), ss=.9, seed=11, edge=0, step=400, jit=0)
    add('board', bsp, 0, 0, jitter=0, shadow=False)
    # the collage sheet: marbled blue
    ssp = build([sheet_poly(0, 0, 1280, 720, 1.6)], ('marbled', dict(scale=2.6, pal=((30,58,118),(48,92,160),(70,120,190),(52,98,168)))), ss=1.25, seed=12, step=90, jit=1.3, edge=1.0)
    out['sheet'] = add('sheet', ssp, 1, 0, lift=2.2, jitter=.5)
    # icy cave panel
    cave = [(150, 610), (140, 430), (170, 330), (240, 250), (350, 200), (500, 170), (640, 158), (780, 170), (930, 200), (1050, 250), (1120, 330), (1140, 430), (1130, 610)]
    add('cave', build([cave], ('marbled', dict(pal=((96, 150, 210), (112, 168, 226), (140, 190, 238), (118, 172, 230)), scale=1.8)),
                      style='torn', seed=13, tear_amp=3.0, ss=1.4), 1, 1, lift=1.6)
    # dark cave mouth behind the fall
    mouth = P.spline_closed([(520, 560), (500, 400), (550, 300), (640, 262), (730, 300), (780, 400), (760, 560)], 6)
    add('mouth', build([mouth], ('sugar', dict(color=(30, 62, 120))), style='torn', seed=14, tear_amp=2.6), 1, 2, lift=1.0)
    # cliffs
    L = [(-10, 100), (120, 128), (215, 215), (252, 330), (218, 450), (160, 575), (-10, 600)]
    Rr = [(1290, 90), (1170, 122), (1078, 200), (1036, 320), (1076, 462), (1132, 575), (1290, 610)]
    add('cliffL', build([L], ('marbled', dict(pal=((22, 44, 92), (30, 58, 112), (40, 74, 134)), scale=1.6)), style='torn', seed=15, tear_amp=3.2, ss=1.2), 1, 3, lift=2.4)
    add('cliffR', build([Rr], ('marbled', dict(pal=((22, 44, 92), (30, 58, 112), (40, 74, 134)), scale=1.6)), style='torn', seed=16, tear_amp=3.2, ss=1.2), 1, 3, lift=2.4)
    # waterfall strips
    rr0 = np.random.default_rng(77)
    x = 492
    i = 0
    cols = [(212, 233, 248), (172, 210, 242), (236, 246, 252), (146, 194, 236)]
    while x < 776:
        w = float(rr0.uniform(17, 27))
        top = float(rr0.uniform(262, 300))
        poly = [(x, top), (x + w, top + float(rr0.uniform(0, 10))), (x + w - 1, 582), (x + 1, 582)]
        add('fall%d' % i, build([poly], ('sugar', dict(color=cols[i % 4])), style='torn', seed=20 + i, tear_amp=1.4), 1, 4 + i * .01, lift=1.2 + (i % 3) * .5)
        x += w + float(rr0.uniform(-.5, 2))
        i += 1
    # icicle fringe
    pts = [(430, 196)]
    xx = 430
    k = 0
    while xx < 850:
        wv = 22 + (k * 7) % 11
        ln = 28 + (k * 13) % 36
        pts += [(xx + wv / 2, 196 + ln), (xx + wv, 196)]
        xx += wv
        k += 1
    pts += [(xx, 186), (430, 186)]
    add('icicles', build([pts], ('sugar', dict(color=(226, 240, 250))), seed=30, step=30, jit=.8), 1, 5, lift=2.0)
    # snow banks
    b1 = [(-30, 740), (-30, 588), (120, 560), (260, 574), (420, 548), (600, 562), (760, 546), (940, 568), (1100, 552), (1310, 578), (1310, 740)]
    add('bank1', build([b1], ('sugar', dict(color=SNOWSH)), style='torn', seed=31, tear_amp=3.0, ss=1.3), 1, 8, lift=2.6)
    # pines
    pines = [(330, 560, .9), (962, 566, .95), (72, 540, 1.25), (1208, 545, 1.2), (236, 580, .7), (1052, 582, .72)]
    for i, (px, pyb, s) in enumerate(pines):
        c = PINE if i % 2 == 0 else PINE2
        t1 = [(px - 52 * s, pyb), (px + 52 * s, pyb), (px, pyb - 118 * s)]
        t2 = [(px - 38 * s, pyb - 74 * s), (px + 38 * s, pyb - 74 * s), (px, pyb - 170 * s)]
        cap = [(px - 22 * s, pyb - 120 * s), (px + 22 * s, pyb - 120 * s), (px, pyb - 172 * s)]
        add('pine%da' % i, build([t1], ('sugar', dict(color=c)), seed=40 + i, step=16), 1, 6 + i * .01, lift=1.6)
        add('pine%db' % i, build([t2], ('sugar', dict(color=tuple(int(v * 1.1) for v in c))), seed=50 + i, step=14), 1, 6.1 + i * .01, lift=1.8)
        add('pine%dc' % i, build([cap], ('sugar', dict(color=SNOW)), style='torn', seed=60 + i, tear_amp=1.2), 1, 6.2 + i * .01, lift=2.0)
    # snowflake cut-outs
    for i, (fx, fy, fr, rot) in enumerate([(122, 78, 38, 10), (1180, 104, 34, -14), (58, 328, 26, 5), (1228, 318, 30, 22), (330, 150, 24, 0), (952, 158, 24, 14)]):
        polys = []
        for k in range(6):
            a = math.radians(60 * k - 90)
            ca, sa = math.cos(a), math.sin(a)
            polys += stroke_polys([(0, 0), (fr * ca, fr * sa)], fr * .13)
            for (u, sg) in ((.55, 1), (.55, -1)):
                bx, by = fr * u * ca, fr * u * sa
                a2 = a + sg * math.radians(48)
                polys += stroke_polys([(bx, by), (bx + fr * .30 * math.cos(a2), by + fr * .30 * math.sin(a2))], fr * .10)
        add('flake%d' % i, build(polys, ('sugar', dict(color=(248, 250, 253))), seed=70 + i, step=30, jit=.4), 1, 9 + i * .01,
            pos=(fx, fy), rot=rot, lift=3.0)
    # hanging baubles (string + ball)
    hung = [(112, 214, 21, ICEPALE, 'a'), (196, 150, 17, (236, 242, 250), 'b'), (330, 118, 16, ICE, 'a'),
            (952, 126, 16, (236, 242, 250), 'b'), (1092, 188, 20, ICEPALE, 'a'), (1172, 140, 17, ICE, 'b')]
    for i, (bx, by, br, col, kind) in enumerate(hung):
        add('str%d' % i, build([rect_poly(-.8, 0, .8, by - br)], ('sugar', dict(color=(236, 240, 246))), step=60, jit=.1, pad=3), 1, 10, pos=(bx, 0), lift=1.2)

        def dec(p, br=br, kind=kind, col=col):
            if kind == 'a':
                for k in range(3):
                    p.arc(0, 0, br * (.9 - .25 * k), br * (.9 - .25 * k), 200, 340, (255, 255, 255), 1.1)
                p.circle(-br * .35, -br * .4, br * .18, fill=(255, 255, 255))
            else:
                for k in range(-2, 3):
                    p.line([(k * br * .4, -br), (k * br * .4 + br * .3, br)], (110, 150, 210), 1.0)
        add('bauble%d' % i, build([circle_poly(0, 0, br, 26)], ('sugar', dict(color=col)), decor=dec, seed=80 + i, step=9), 1, 10.1, pos=(bx, by), lift=2.2, jitter=.5)
        add('cap%d' % i, build([rrect_poly(0, 0, br * .7, br * .35, 2, 2)], ('foil', dict(color=(214, 184, 100))), seed=90 + i), 1, 10.2, pos=(bx, by - br - 1), lift=2.0, jitter=.3)
    # pearl garland (a single paper strip of pearls) pinned at both ends
    pts = []
    N = 22
    for i in range(N + 1):
        t = i / N
        pts.append((86 + (1194 - 86) * t, 96 + 78 * math.sin(math.pi * t)))

    def dec(p):
        for (x, y) in pts:
            p.circle(x, y, 7.2, fill=(206, 200, 188))
            p.circle(x - .4, y - .4, 6.4, fill=(244, 240, 230))
            p.circle(x - 2, y - 2, 2.2, fill=(255, 255, 255))
        p.line(pts, (190, 184, 170), .8)
    # one flat sprite: use thin polygon covering the pearls (pearls drawn as decor), then hole-free mask via circles
    polys = [circle_poly(x, y, 7.2, 14) for (x, y) in pts] + stroke_polys(pts, 1.6)
    add('garland', build(polys, ('sugar', dict(color=(244, 240, 230))), decor=dec, seed=95, step=30, jit=.2), 1, 10.3, lift=2.4, jitter=.5)
    pin(1, 11, (86, 96))
    pin(1, 11, (1194, 96), color=(60, 120, 200))
    # tape on a couple of things
    add('tape1', tape_sprite(seed=1), 1, 12, pos=(168, 258), rot=-38, lift=1.0, jitter=.3)
    add('tape2', tape_sprite(seed=2), 1, 12, pos=(1112, 268), rot=34, lift=1.0, jitter=.3)
    return out


# ---------------------------------------------------------------- flocked tree + gifts (layer 2)
def build_flock_tree():
    cx, base = 1192, 654
    tiers = [(250, 140, base - 14), (200, 130, base - 124), (150, 120, base - 224)]
    for i, (w, h, yb) in enumerate(tiers):
        poly = [(cx - w / 2, yb), (cx + w / 2, yb), (cx, yb - h)]
        add('ftier%d' % i, build([poly], ('flock', dict(color=(46, 112, 68), snow=.09)), style='torn', seed=100 + i, tear_amp=2.2), 2, 1 + i * .1, lift=2.4)
    add('ftrunk', build([rect_poly(cx - 14, base - 22, cx + 14, base + 4)], ('kraft', {}), seed=104), 2, .5, lift=1.6)
    r = np.random.default_rng(9)
    cols = [(200, 44, 44), (150, 204, 56), (244, 244, 246), (200, 44, 44), (150, 204, 56)]
    spots = [(cx - 22, base - 220), (cx + 30, base - 176), (cx - 50, base - 130), (cx + 6, base - 118), (cx + 62, base - 78),
             (cx - 74, base - 66), (cx - 20, base - 62), (cx + 28, base - 34), (cx - 88, base - 28), (cx + 94, base - 30)]
    for i, (bx, by) in enumerate(spots):
        c = cols[i % len(cols)]
        rr = 11 if i % 3 else 13

        def dec(p, c=c, rr=rr, i=i):
            if c == (244, 244, 246):
                for k in range(4):
                    p.circle(math.cos(k * 1.6) * rr * .45, math.sin(k * 1.6) * rr * .45, 1.6, fill=(200, 60, 60))
            else:
                p.line([(-rr, -rr * .2), (rr, -rr * .2)], (255, 255, 255), 1.4)
                p.circle(-rr * .35, -rr * .4, rr * .2, fill=(255, 255, 255))
        add('fb%d' % i, build([circle_poly(0, 0, rr, 20)], ('sugar', dict(color=c)), decor=dec, seed=110 + i, step=8), 2, 3, pos=(bx, by), lift=2.0, jitter=.4)
    # silver gift boxes
    for i, (gx, gy, gw, gh, rot) in enumerate([(cx - 112, base - 8, 66, 58, -4), (cx - 58, base + 4, 58, 46, 6)]):
        b = add('gift%d' % i, build([rect_poly(-gw / 2, -gh / 2, gw / 2, gh / 2)], ('foil', {}), seed=120 + i, step=30), 2, 4 + i * .2, pos=(gx, gy), rot=rot, lift=2.4)
        add('rib%da' % i, build([rect_poly(-4, -gh / 2, 4, gh / 2)], ('sugar', dict(color=RED)), seed=125 + i, step=30, jit=.2), 2, 4.1 + i * .2, parent=b, lift=.8, jitter=.2)
        add('rib%db' % i, build([rect_poly(-gw / 2, -4, gw / 2, 4)], ('sugar', dict(color=RED)), seed=130 + i, step=30, jit=.2), 2, 4.15 + i * .2, parent=b, lift=.8, jitter=.2)
        add('bow%d' % i, build([[(0, 0), (-16, -12), (-16, 6)], [(0, 0), (16, -12), (16, 6)]], ('sugar', dict(color=RED)), seed=135 + i, step=20), 2, 4.2 + i * .2, parent=b, pos=(0, -gh / 2), lift=1.4)


# ---------------------------------------------------------------- reindeer puppet (layer 3)
def build_reindeer(x, y, seed, flip=1):
    """returns dict of animatable joints. y = body centre."""
    fur = ('sugar', dict(color=(248, 248, 251), fiber=.35))
    fur2 = ('sugar', dict(color=(226, 230, 240), fiber=.35))
    sx = flip
    g = Group()
    root = add('rd_root', build([[(0, 0), (1, 0), (0, 1)]], fur, seed=seed), 3, 10, pos=(x, y), scl=(sx, 1), lift=0, shadow=False, jitter=0)
    root.vis = False
    body_poly = spline_closed([(-64, -16), (-42, -32), (6, -34), (46, -30), (68, -14), (66, 12), (44, 28), (-40, 28), (-66, 12)], 6)
    z0 = 10 + seed * .001

    def leg(px, py, near, lseed):
        def dec(p):
            p.poly([(-8.5, 48), (8.5, 48), (9, 60), (-9, 60)], (126, 130, 146))
        poly = [(-8, -5), (8, -5), (7, 44), (9, 60), (-9, 60), (-7, 44)]
        return add('leg', build([poly], fur if near else fur2, style='torn', seed=lseed, tear_amp=1.2, decor=dec),
                   3, z0 + (1.6 if near else .1), parent=root, pos=(px, py), lift=1.2)
    leg(-38, 18, False, seed + 1)
    leg(44, 18, False, seed + 2)
    body = add('rd_body', build([body_poly], fur, style='torn', seed=seed + 3, tear_amp=2.2), 3, z0 + 1, parent=root, lift=1.8)
    leg(-46, 18, True, seed + 4)
    leg(36, 18, True, seed + 5)
    # neck + head
    neck = add('rd_neck', build([[(-12, 8), (12, 8), (10, -52), (-10, -52)]], fur, style='torn', seed=seed + 6, tear_amp=1.2), 3, z0 + .6,
               parent=root, pos=(44, -18), rot=18, lift=1.4)
    gar = add('rd_garland', build([[(-17, -3), (17, -9), (19, 8), (-15, 14)]], ('flock', dict(color=(44, 112, 62))), style='torn', seed=seed + 7, tear_amp=1.2,
                                  decor=lambda p: [p.circle(-9 + 9 * k, 3 + (k % 2) * -3, 2.4, fill=RED) for k in range(3)]), 3, z0 + 2.4, parent=neck, pos=(0, -8), lift=1.6)
    head_poly = spline_closed([(-14, -12), (8, -17), (30, -8), (40, 2), (34, 11), (10, 14), (-12, 8)], 5)
    head = add('rd_head', build([head_poly], fur, style='torn', seed=seed + 8, tear_amp=1.4), 3, z0 + 2, parent=neck, pos=(0, -50), rot=-14, lift=1.5)
    # antlers (foil)
    def antler(sc):
        beams = [[(0, 0), (-2, -22), (4, -44), (2, -62)], [(-2, -22), (-16, -34), (-20, -48)], [(3, -42), (18, -52), (22, -64)], [(-4, -22), (10, -30)]]
        polys = []
        for b in beams:
            polys += stroke_polys([(p[0] * sc, p[1] * sc) for p in b], 5.0 * sc)
        return polys
    add('rd_antler_far', build(antler(.9), ('foil', dict(color=(150, 158, 172))), seed=seed + 9, step=30, jit=.3), 3, z0 + 1.7, parent=head, pos=(-5, -12), rot=-18, lift=1.4)
    add('rd_antler', build(antler(1.0), ('foil', {}), seed=seed + 10, step=30, jit=.3), 3, z0 + 2.2, parent=head, pos=(3, -14), rot=8, lift=1.6)
    ear = add('rd_ear', build([[(-5, 0), (5, 0), (9, -20), (0, -24), (-9, -14)]], fur2, style='torn', seed=seed + 11, tear_amp=1), 3, z0 + 2.5, parent=head, pos=(-6, -10), rot=-52, lift=1.6)
    add('rd_nose', build([circle_poly(0, 0, 4.2, 12)], ('sugar', dict(color=(34, 32, 40))), seed=seed + 12, step=5), 3, z0 + 2.6, parent=head, pos=(37, 3), lift=1.0, jitter=.2)
    add('rd_eye', build([circle_poly(0, 0, 3, 10)], ('sugar', dict(color=(30, 30, 40))), seed=seed + 13, step=4), 3, z0 + 2.6, parent=head, pos=(20, -4), lift=.8, jitter=.15)
    brad(neck, (0, 4), z0 + 3.0)
    brad(head, (0, 0), z0 + 3.0)
    return dict(root=root, neck=neck, head=head, ear=ear, group=g)


# ---------------------------------------------------------------- foreground (layer 4)
def build_foreground():
    out = {}
    needle = ('sugar', dict(color=(16, 44, 86)))

    def branch(L, seed, flipx=1):
        r = np.random.default_rng(seed)
        sp = [(0, 0), (L * .25, -8), (L * .5, -11), (L * .75, -7), (L, 3)]
        polys = stroke_polys(sp, 5)
        for k in range(22):
            t = (k + .5) / 22
            bx = L * t
            by = float(np.interp(bx, [p[0] for p in sp], [p[1] for p in sp]))
            for sg in (1, -1):
                ln = 50 * (1 - .55 * t) * (.8 + .4 * r.random())
                a = math.radians(sg * (50 + r.normal(0, 7)))
                tip = (bx + ln * math.cos(a), by + ln * math.sin(a))
                nx, ny = -math.sin(a) * 4.4, math.cos(a) * 4.4
                polys.append([(bx + nx, by + ny), (bx - nx, by - ny), tip])
        return polys, sp
    polys, pts = branch(300, 3)
    berries = [(60, -12), (125, -10), (190, -9), (240, -8), (276, -3)]

    def dec(p):
        for (bx, by) in berries:
            p.circle(bx, by, 8, fill=(232, 100, 142))
            p.circle(bx - 2, by - 2.5, 2.6, fill=(255, 190, 210))
    out['brL'] = add('brL', build(polys, needle, decor=dec, seed=140, step=12, jit=.4), 4, 1, pos=(-24, 738), rot=-9, lift=11, jitter=.8)
    polys2, _ = branch(260, 4)
    out['brR'] = add('brR', build(polys2, needle, decor=dec, seed=141, step=12, jit=.4), 4, 1, pos=(1296, -8), rot=146, lift=11, jitter=.8)
    out['dots'] = []
    r = np.random.default_rng(5)
    for i in range(9):
        rr = float(r.uniform(3.5, 8))
        d = add('snow%d' % i, build([circle_poly(0, 0, rr, 12)], ('sugar', dict(color=(250, 252, 255))), seed=150 + i, step=6), 4, 2 + i * .01, lift=9, jitter=.6)
        out['dots'].append((d, float(r.uniform(60, 1220)), float(r.uniform(0, 720)), float(r.uniform(38, 70)), float(r.uniform(8, 26)), float(r.uniform(0, 6))))
    out['far_dots'] = []
    for i in range(10):
        rr = float(r.uniform(2, 3.6))
        d = add('fsnow%d' % i, build([circle_poly(0, 0, rr, 10)], ('sugar', dict(color=(224, 238, 250))), seed=170 + i, step=5), 1, 14 + i * .01, lift=1.2, jitter=.4)
        out['far_dots'].append((d, float(r.uniform(60, 1220)), float(r.uniform(0, 720)), float(r.uniform(16, 30)), float(r.uniform(5, 14)), float(r.uniform(0, 6))))
    return out
