"""
scene_main.py - dove, feather->plate->tree, gears/racks/heaters/linkages/bells, letters, tape; timeline + sound events.
"""
import math
import numpy as np
import paper as P
from paper import build, circle_poly, rect_poly, rrect_poly, spline_closed, stroke_polys, star_poly
import scene_set as SC
from scene_set import add, brad, pin, tape_sprite, NODES, RED, LIME, GREEN, GOLD, KRAFT, CREAM, TAN, PINK, TEAL, SNOW
from render import Node, Group, ease, ease_out, ease_in, lerp, seg, Camera, T, R, S

DUR = 10.0
import scene_runway as SR
OFF = SR.OFF
TOTAL = DUR + OFF
CX = 640.0
ROW_Y = [214.0, 288.0, 362.0, 436.0]
RP = 24.5            # gear pitch radius
PITCH = 2 * math.pi * RP / 14
TEETH_N = [9, 19, 29, 39, 47]
RACK_HALF = TEETH_N[-1] * PITCH / 2
HEAT_W, HEAT_H = 74.0, 50.0
HW = HEAT_W / 2
HEAT_X = RACK_HALF + HW - 4
LB, RL, HL = 48.0, 30.0, 26.0
AMP = 22.0
PERIOD = 0.84
T0 = 6.45
CREAM2 = (232, 220, 192)
BLUEACC = (52, 118, 190)
EV = []   # sound events (t, kind, a, b)

# ---------------------------------------------------------------- timeline helpers
CAM = Camera([(0.0, 540, 420, 1.30), (0.9, 585, 408, 1.27), (2.0, 640, 342, 1.5), (2.9, 640, 336, 1.85),
              (3.6, 640, 332, 1.55), (4.6, 640, 346, 1.18), (6.0, 640, 362, 1.10), (7.8, 640, 360, 1.06),
              (8.6, 640, 360, 1.0), (9.5, 640, 360, 0.86), (10.0, 640, 360, 0.86)])


def flat_amt(t):
    return ease(seg(t, 8.35, 9.5))


def rec_env(t):
    return ease(seg(t, T0, T0 + .55))


def xoff(t):
    if t < T0:
        return 0.0
    return AMP * rec_env(t) * math.sin(2 * math.pi * (t - T0) / PERIOD)


def strike_times():
    """(left_side_times, right_side_times): hammer meets bell when the rack moves toward the centre on that side"""
    L, Rr = [], []
    k = 0
    while True:
        tl = T0 + PERIOD * (k + .25)       # xoff max  -> left side rack pulls inwards (+x)
        tr = T0 + PERIOD * (k + .75)       # xoff min  -> right side
        if tl > DUR + .5:
            break
        if rec_env(tl) > .9:
            L.append(tl)
        if rec_env(tr) > .9:
            Rr.append(tr)
        k += 1
    return L, Rr


STRIKES = {-1: None, 1: None}
STRIKES[-1], STRIKES[1] = strike_times()


def wrap(a):
    return (a + 180) % 360 - 180


# ---------------------------------------------------------------- dove
def feather_sprite(Lf, Wd, seed, col, acc=True):
    poly = spline_closed([(0, -4), (Lf * .25, -Wd * .5), (Lf * .7, -Wd * .52), (Lf, 0), (Lf * .7, Wd * .52), (Lf * .25, Wd * .5), (0, 4)], 5)

    def dec(p):
        p.line([(2, 0), (Lf * .94, 0)], (190, 150, 100), 1.5)
        for k in range(1, 10):
            x = Lf * k / 11
            e = Wd * .44 * (1 - abs(k - 5) / 10)
            p.line([(x, 0), (x + Lf * .07, -e)], (222, 196, 150), .8)
            p.line([(x, 0), (x + Lf * .07, e)], (222, 196, 150), .8)
        if acc:
            p.poly([(Lf * .16, 0), (Lf * .32, -Wd * .27), (Lf * .50, 0), (Lf * .32, Wd * .27)], BLUEACC)
            p.circle(Lf * .32, 0, 1.7, fill=(240, 248, 255))
    return build([poly], ('sugar', dict(color=col, fiber=.5)), seed=seed, decor=dec, step=12, jit=.45, curl=.55, curl_ang=seed * 37 % 360)


def build_dove():
    g = Group(0.0)
    d = {}
    body_poly = spline_closed([(-96, 26), (-62, 0), (-14, -26), (46, -38), (92, -34), (120, -18), (126, 4), (108, 26), (62, 42), (4, 48), (-50, 44)], 8)

    def bdec(p):
        for i in range(6):
            p.arc(52 + i * 12, 30, 7, 7, 0, 180, TAN, 1.2)
        for i in range(5):
            p.arc(40 + i * 12, 22, 7, 7, 0, 180, TAN, 1.0)
        p.line([(30, 6), (42, 14), (54, 6), (66, 14), (78, 6), (90, 14)], BLUEACC, 2.2)
        p.arc(-10, 24, 16, 14, 100, 330, TAN, 1.3)
        p.arc(-10, 24, 9, 8, 90, 300, TAN, 1.2)
        for (x, y) in ((8, 8), (-30, 14), (20, 36)):
            p.circle(x, y, 1.8, fill=(90, 190, 215))
    root = add('dove', build([body_poly], ('sugar', dict(color=CREAM, fiber=.5)), seed=201, decor=bdec, step=13, jit=.5, curl=.35, curl_ang=200),
               3, 51, pos=(-300, 400), lift=3, group=g, jitter=.7)
    d['root'] = root
    # head / beak / eye
    head = add('d_head', build([spline_closed([(-20, -14), (0, -26), (24, -24), (38, -10), (36, 10), (16, 22), (-10, 18), (-22, 4)], 6)],
                               ('sugar', dict(color=CREAM, fiber=.5)), seed=202, step=11, jit=.4, curl=.3),
               3, 52, parent=root, pos=(110, -36), lift=1.5, jitter=.5)
    d['head'] = head
    add('d_beak', build([[(0, -6), (30, 3), (0, 9)]], ('sugar', dict(color=(214, 168, 100))), seed=203, step=20), 3, 52.1, parent=head, pos=(35, -3), lift=1.0, jitter=.3)
    add('d_eye', build([circle_poly(0, 0, 3.4, 10)], ('sugar', dict(color=(26, 28, 40))), seed=204, step=5), 3, 52.2, parent=head, pos=(15, -5), lift=.8, jitter=.15)
    # far wing (behind), 4 feathers -> racks later
    wspr = build([spline_closed([(-15, 0), (-5, -26), (40, -38), (95, -34), (130, -16), (138, 6), (120, 24), (80, 32), (30, 30), (-8, 20)], 6)],
                 ('sugar', dict(color=CREAM2, fiber=.5)), seed=205, step=12, jit=.5,
                 decor=lambda p: [p.arc(40 + i * 18, 8 + (i % 2) * 6, 9, 9, 180, 360, (190, 160, 110), 1.1) for i in range(5)], curl=.4, curl_ang=30)
    wingF = add('wingF', wspr, 3, 50.0, parent=root, pos=(34, -28), rot=-80, lift=1.5, jitter=.5)
    d['wingF'] = wingF
    d['featF'] = []
    attach = [(60, -36), (88, -34), (112, -26), (134, -10)]
    for k, (ax, ay) in enumerate(attach):
        f = add('featF%d' % k, feather_sprite((96, 108, 116, 120)[k], 24, 210 + k, CREAM2, acc=False), 3, 49.9, parent=wingF, pos=(ax, ay), rot=-80 + 25 * k, lift=1.4, jitter=.5)
        d['featF'].append(f)
    # tail feathers
    d['tail'] = []
    for k in range(5):
        f = add('tail%d' % k, feather_sprite((112, 124, 130, 124, 112)[k], 27, 220 + k, CREAM), 3, 50.2 + k * .01, parent=root, pos=(-84, 22), rot=156 + 14 * k, lift=1.6, jitter=.5)
        d['tail'].append(f)
    # near wing
    wingN = add('wingN', build([spline_closed([(-15, 0), (-5, -26), (40, -38), (95, -34), (130, -16), (138, 6), (120, 24), (80, 32), (30, 30), (-8, 20)], 6)],
                              ('sugar', dict(color=CREAM, fiber=.5)), seed=206, step=12, jit=.5, curl=.5, curl_ang=60,
                              decor=lambda p: [p.arc(36 + i * 17, 6 + (i % 2) * 7, 9, 9, 180, 360, TAN, 1.2) for i in range(5)] +
                              [p.poly([(70 + i * 12, 20), (76 + i * 12, 12), (82 + i * 12, 20)], BLUEACC) for i in range(4)] +
                              [p.circle(30 + i * 20, -16, 2, fill=(90, 190, 215)) for i in range(4)]),
                3, 54, parent=root, pos=(14, -26), rot=-90, lift=1.8, jitter=.5)
    d['wingN'] = wingN
    d['featN'] = []
    attach = [(136, -8), (124, -19), (110, -27), (95, -33), (80, -36), (65, -36), (50, -34)]
    lens = [132, 130, 124, 118, 110, 100, 88]
    for k, (ax, ay) in enumerate(attach):
        f = add('featN%d' % k, feather_sprite(lens[k], 27, 230 + k, CREAM), 3, 53.9 - k * .01, parent=wingN, pos=(ax, ay), rot=2 - 17 * k, lift=1.6, jitter=.5)
        d['featN'].append(f)
    brad(wingN, (0, 0), 55)
    brad(head, (-2, 8), 52.4)
    d['fast'] = NODES[-2:]
    return d


# ---------------------------------------------------------------- tree plates
def plate_sprites():
    stocks = [('sugar', dict(color=GREEN)), ('origami', dict(c1=(40, 104, 74), c2=(236, 226, 190), motif='dot')),
              ('sugar', dict(color=LIME)), ('graph', dict(color=(222, 240, 222), line=(60, 150, 100))),
              ('sugar', dict(color=(30, 120, 120))), ('newsprint', dict(tint=(206, 226, 204))),
              ('origami', dict(c1=(190, 52, 52), c2=(244, 214, 130), motif='star')), ('marbled', dict(pal=((20, 80, 50), (44, 130, 80), (110, 180, 100)), scale=1.2)),
              ('sugar', dict(color=(30, 96, 62))), ('origami', dict(c1=(46, 110, 70), c2=(236, 214, 120), motif='diamond')),
              ('kraft', {}), ('sugar', dict(color=RED))]
    spr = []
    for i, st in enumerate(stocks):
        if i == 10:
            poly, holes, nm = rect_poly(-20, -30, 20, 30), [], 'trunk'
        elif i == 11:
            poly, holes, nm = rrect_poly(0, 0, 150, 30, 8, 3), [rrect_poly(0, 0, 40, 8, 3, 2)], 'base'
        else:
            poly = rrect_poly(0, 0, 108, 60, 14, 4)
            holes = [rrect_poly(0, 0, 54, 9, 4, 2)]
        style = 'torn' if i in (5, 9) else 'scissor'
        spr.append(build([poly], st, style=style, holes=holes, seed=300 + i, step=16, jit=.5, curl=.45, curl_ang=i * 53 % 360, tear_amp=1.6))
    return spr


def tree_targets():
    """12 plates: (x, y, rot). order of index = build order (bottom first)"""
    rng = np.random.default_rng(3)
    out = []
    out.append((CX, 536, 0.0))          # base (index 11 sprite)
    out.append((CX, 494, 0.0))          # trunk (index 10 sprite)
    for r in (3, 2, 1, 0):
        for i in range(r + 1):
            x = CX + (i - r / 2) * 98
            out.append((x, ROW_Y[r], (i - r / 2) * 3.6 + float(rng.normal(0, 1.2))))
    return out


SPR_INDEX_FOR_TARGET = [11, 10, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9]   # which sprite each build-order slot uses


# ---------------------------------------------------------------- mechanism
def gear_sprites(r):
    cols = [('kraft', {}), ('sugar', dict(color=(224, 176, 70))), ('kraft', {}), ('sugar', dict(color=(224, 176, 70)))]
    holes = [circle_poly(0, 0, 4.2, 10)] + [circle_poly(11 * math.cos(a), 11 * math.sin(a), 3.6, 8) for a in [k * math.pi / 2 + .6 for k in range(4)]]
    gear = build([P.gear_poly(14, 28, 21)], cols[r], holes=holes, seed=400 + r, step=40, jit=.15, curl=.3, curl_ang=r * 70)
    disc = build([circle_poly(0, 0, 24.5, 22)], cols[r], holes=holes[:1], seed=410 + r, step=14, jit=.3)
    return [disc, gear]


def heater_sprites(seed):
    def hd(p):
        for k in range(-6, 7):
            p.line([(k * 5.6, -24), (k * 5.6, -17)], (70, 76, 92), 1.2)
            p.line([(k * 5.6, 17), (k * 5.6, 24)], (70, 76, 92), 1.2)
    body = build([rrect_poly(0, 0, HEAT_W, HEAT_H, 7, 3)], ('foil', dict(color=(142, 150, 164))), seed=seed, decor=hd, step=16, jit=.4, curl=.3, curl_ang=seed * 40)

    def gd(p):
        pts = [(-24 + k * 6, -6 if k % 2 == 0 else 6) for k in range(9)]
        p.line(pts, (150, 30, 20), 1.6)
    glows = [build([rrect_poly(0, 0, 54, 22, 3, 2)], ('tissue', dict(color=c)), seed=seed + 1 + i, decor=gd, style='scissor', step=12, jit=.3, alpha=.88)
             for i, c in enumerate([(255, 128, 40), (255, 176, 70)])]
    return body, glows


def link_sprite():
    return build([rrect_poly(LB / 2, 0, LB + 10, 9, 4, 3)], ('kraft', dict(color=(196, 150, 100))), seed=500, step=14, jit=.3, holes=[circle_poly(0, 0, 2.2, 8), circle_poly(LB, 0, 2.2, 8)])


def lever_sprite(seed):
    polys = stroke_polys([(0, -RL), (0, HL - 6)], 9) + [circle_poly(0, -RL, 6.5, 10), circle_poly(0, HL, 7.0, 12)]
    return build(polys, ('sugar', dict(color=(205, 60, 52))), seed=seed, step=16, jit=.3, holes=[circle_poly(0, -RL, 2.2, 8)])


def bell_sprite(seed):
    outline = spline_closed([(-3, -4), (3, -4), (6, 2), (10, 12), (13, 22), (16, 28), (-16, 28), (-13, 22), (-10, 12), (-6, 2)], 5)

    def dec(p):
        p.line([(-14, 23), (14, 23)], (160, 112, 36), 1.4)
        p.line([(-5, 4), (-8, 20)], (255, 236, 160), 1.8)
    return build([outline, circle_poly(0, 31, 3.6, 10)], ('foil', dict(color=(222, 180, 80))), seed=seed, decor=dec, step=9, jit=.3)


def solve_phi(s, P_, F_):
    """lever angle phi so that |P - Q(phi)| = LB.  Q = F + (s*RL*sin, -RL*cos)"""
    lo, hi = -1.3, 1.3

    def g(phi):
        q = (F_[0] + s * RL * math.sin(phi), F_[1] - RL * math.cos(phi))
        return math.hypot(q[0] - P_[0], q[1] - P_[1]) - LB
    # g is monotonic: increasing with phi for s=+1 (Q moves away), decreasing for s=-1 (mirrored)
    glo, ghi = g(lo), g(hi)
    if glo * ghi > 0:
        return lo if abs(glo) < abs(ghi) else hi
    for _ in range(40):
        mid = (lo + hi) / 2
        gm = g(mid)
        if (gm > 0) == (ghi > 0):
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


# ---------------------------------------------------------------- letters
def glyph_polys(ch):
    h, t = 70.0, 15.0
    def seg_(*pts, th=t):
        return stroke_polys(list(pts), th)
    if ch == 'M':
        w = 60
        polys = [rect_poly(0, 0, t, h), rect_poly(w - t, 0, w, h)] + seg_((t / 2 + 2, 4), (w / 2, 44), (w - t / 2 - 2, 4), th=14)
    elif ch == 'E':
        w = 44
        polys = [rect_poly(0, 0, t, h), rect_poly(0, 0, w, t), rect_poly(0, h / 2 - t / 2, w - 6, h / 2 + t / 2), rect_poly(0, h - t, w, h)]
    elif ch == 'R':
        w = 48
        polys = [rect_poly(0, 0, t, h)] + seg_((t - 2, t / 2), (28, t / 2), (39, 12), (40, 24), (30, 35), (t - 2, 36), th=t - 1) + seg_((24, 38), (w - 6, h - 4), th=t)
    elif ch == 'Y':
        w = 52
        polys = seg_((7, 3), (26, 34), th=14) + seg_((w - 7, 3), (26, 34), th=14) + [rect_poly(26 - 7.5, 34, 26 + 7.5, h)]
    elif ch == 'C':
        w = 48
        pts = [(24 + 18 * math.cos(math.radians(a)), 35 + 26 * math.sin(math.radians(a))) for a in range(-45, -316, -30)]
        polys = seg_(*pts, th=t - 1)
    elif ch == 'H':
        w = 52
        polys = [rect_poly(0, 0, t, h), rect_poly(w - t, 0, w, h), rect_poly(0, h / 2 - t / 2, w, h / 2 + t / 2)]
    elif ch == 'I':
        w = 16
        polys = [rect_poly(0, 0, 16, h)]
    elif ch == 'S':
        w = 44
        pts = [(38, 13), (30, 5), (15, 4), (6, 12), (8, 25), (22, 34), (36, 44), (38, 57), (29, 66), (14, 66), (5, 58)]
        polys = seg_(*pts, th=t - 2)
    elif ch == 'T':
        w = 48
        polys = [rect_poly(0, 0, w, t), rect_poly(w / 2 - t / 2, 0, w / 2 + t / 2, h)]
    elif ch == 'A':
        w = 54
        polys = seg_((6, h - 2), (27, 6), th=14) + seg_((w - 6, h - 2), (27, 6), th=14) + [rect_poly(14, 44, w - 14, 44 + 11)]
    return [[(x - w / 2, y - h / 2) for (x, y) in p] for p in polys], w


LETTER_STOCKS = [
    (('halftone', dict(c1=(255, 190, 60), c2=(235, 60, 110))), 'torn'),                  # M
    (('sugar', dict(color=RED)), 'scissor'),                                              # E
    (('sugar', dict(color=LIME)), 'scissor'),                                             # R
    (('origami', dict(c1=(214, 60, 60), c2=(250, 230, 160), motif='dot')), 'scissor'),   # R
    (('sugar', dict(color=GOLD)), 'scissor'),                                             # Y
    (('sugar', dict(color=(70, 196, 208))), 'scissor'),                                   # C
    (('newsprint', dict(tint=(246, 242, 228))), 'torn'),                                  # H
    (('sugar', dict(color=(240, 120, 44))), 'scissor'),                                   # R
    (('graph', dict(color=(244, 250, 242), line=(90, 170, 130))), 'scissor'),             # I
    (('sugar', dict(color=(240, 100, 150))), 'scissor'),                                  # S
    (('halftone', dict(c1=(60, 210, 130), c2=(40, 120, 220))), 'torn'),                  # T
    (('origami', dict(c1=(30, 130, 130), c2=(250, 240, 200), motif='star')), 'scissor'), # M
    (('sugar', dict(color=RED)), 'scissor'),                                              # A
    (('foil', dict(color=(236, 196, 90))), 'scissor')]                                    # S


# ---------------------------------------------------------------- build everything
class World:
    pass


def build_world():
    W_ = World()
    SC.build_backdrop()
    SC.build_flock_tree()
    W_.rd = [SC.build_reindeer(108, 582, 300, flip=-1), SC.build_reindeer(236, 584, 400, flip=-1)]
    W_.fg = SC.build_foreground()
    W_.runway = SR.build_runway()
    W_.machines = SR.build_walkers()
    W_.people, W_.wash = SR.build_paparazzi()
    W_.dove = build_dove()
    # ---- plates
    W_.plate_spr = plate_sprites()
    W_.targets = tree_targets()
    W_.plates = []
    pg = Group(0.0)
    for k, (tx, ty, tr) in enumerate(W_.targets):
        spr = W_.plate_spr[SPR_INDEX_FOR_TARGET[k]]
        n = add('plate%d' % k, spr, 3, 30 + k * .01, pos=(tx, ty), lift=1.6, group=pg, jitter=.55)
        n.vis = False
        bl = []
        if SPR_INDEX_FOR_TARGET[k] < 10:
            for sx in (-40, 40):
                bl.append(brad(n, (sx, 0), 30.6 + k * .01))
                bl[-1].vis = False
        W_.plates.append((n, bl))
    # ---- star on top
    star = add('star', build([star_poly(0, 0, 44, 19)], ('foil', dict(color=(238, 196, 84))), seed=450, step=30, jit=.4), 3, 29,
               pos=(CX, 124), lift=2.2)
    star.vis = False
    W_.star = star
    # ---- rows
    W_.rows = []
    for r in range(4):
        row = {}
        gy = ROW_Y[r] - 4
        yp = ROW_Y[r] + 20.5
        gs = gear_sprites(r)
        g = add('gear%d' % r, gs, 3, 36, pos=(CX, gy), lift=2.0, jitter=.5)
        g.vis = False
        gb = brad(g, (0, 0), 36.5)
        gb.vis = False
        racks = [P.build([P.rack_poly(n * PITCH, PITCH)], ('foil', dict(color=(188, 196, 208))), seed=420 + r * 10 + i, step=60, jit=.1, curl=.2)
                 for i, n in enumerate(TEETH_N)]
        rk = add('rack%d' % r, racks, 3, 33, pos=(CX + .44, yp), lift=1.8, jitter=.45)
        rk.vis = False
        row.update(gear=g, gbrad=gb, rack=rk, yp=yp)
        # heaters (children of rack)
        row['heat'] = []
        body, glows = heater_sprites(430 + r * 5)
        for s in (-1, 1):
            h = add('heater', body, 3, 38, parent=rk, pos=(s * HEAT_X, 8), lift=1.6, jitter=.45)
            h.vis = False
            gl = add('glow', glows, 3, 38.2, parent=h, pos=(0, 0), lift=.5, jitter=.3, shadow=False)
            gl.vis = False
            b1 = brad(h, (-30, -18), 38.5)
            b2 = brad(h, (30, -18), 38.5)
            b1.vis = b2.vis = False
            row['heat'].append((s, h, gl, [b1, b2]))
        # linkages
        row['link'] = []
        lsp = link_sprite()
        lev_sp = lever_sprite(470 + r)
        bsp = bell_sprite(480 + r)
        for s in (-1, 1):
            P0 = (CX + s * (HEAT_X + HW - 2), yp + 8)
            Q0 = (P0[0] + s * LB, P0[1])
            F = (Q0[0], Q0[1] + RL)
            # bell position from the hit angle
            phi_hit = solve_phi(s, P0, F)
            # when ringing the rack is displaced by -s*AMP (towards the centre)
            Pq = (P0[0] - s * AMP, P0[1])
            phi_hit = solve_phi(s, Pq, F)
            tip = (F[0] - s * HL * math.sin(phi_hit), F[1] + HL * math.cos(phi_hit))
            piv = (tip[0] + s * 13.0, tip[1] - 17.0)
            link = add('link', lsp, 3, 39.2, pos=P0, lift=1.6, jitter=.3)
            link.vis = False
            post = add('post', build([rect_poly(-4.5, -RL - 14, 4.5, HL + 20)], ('kraft', dict(color=(170, 128, 86))), seed=490 + r + s, step=40, jit=.2), 3, 37, pos=F, lift=1.2, jitter=.3)
            post.vis = False
            brk = add('bracket', build([rect_poly(0, -3, abs(piv[0] - F[0]) + 4, 3)], ('kraft', dict(color=(170, 128, 86))), seed=495 + r, step=40, jit=.1),
                      3, 37.2, pos=(min(F[0], piv[0]) - (2 if s > 0 else -2) if False else (F[0] if s > 0 else piv[0] - 4), piv[1]), lift=1.2, jitter=.3)
            brk.vis = False
            lever = add('lever', lev_sp, 3, 39.5, pos=F, lift=2.0, jitter=.35)
            lever.vis = False
            bell = add('bell', bsp, 3, 40, pos=piv, lift=2.0, jitter=.35, scl=(1.2, 1.2))
            bell.vis = False
            bb = [brad(link, (0, 0), 39.8), brad(lever, (0, 0), 40.2), brad(lever, (0, -RL), 40.2)]
            bb[0].vis = bb[1].vis = bb[2].vis = False
            bb.append(brad(brk, (0, 0), 37.6))
            bb[3].vis = False
            row['link'].append(dict(s=s, P0=P0, F=F, link=link, lever=lever, bell=bell, post=post, brk=brk, brads=bb, piv=piv, hit=phi_hit))
        W_.rows.append(row)
    # ---- letters
    W_.letters = []
    word = 'MERRY CHRISTMAS'
    gaps = 12.0
    widths = []
    for ch in word:
        widths.append(52.0 if ch == ' ' else glyph_polys(ch)[1])
    total = sum(widths) + gaps * (len(word) - 1) - gaps * 2 * 0  # space char already carries its width
    x = (1280 - total) / 2
    li = 0
    for ch, wd in zip(word, widths):
        if ch != ' ':
            polys, w = glyph_polys(ch)
            stock, style = LETTER_STOCKS[li]
            spr = build(polys, stock, style=style, seed=600 + li, step=20, jit=.5, curl=.4, curl_ang=li * 41 % 360, tear_amp=1.3)
            n = add('L' + ch, spr, 3, 80 + li * .01, pos=(x + w / 2, 57), lift=2.0, jitter=.6)
            n.vis = False
            extra = []
            if li in (0, 13):
                tp = add('ltape', tape_sprite(46, 20, seed=li + 3), 3, 90, parent=n, pos=(-w / 2 + 6, -26), rot=-35, lift=.8, jitter=.25)
                tp.vis = False
                extra.append(tp)
            if li in (4, 9):
                pn = pin(3, 91, (0, 0), parent=n)
                pn.pos = (0, -4)
                pn.vis = False
                extra.append(pn)
            W_.letters.append((n, li, x + w / 2, extra))
            li += 1
        x += wd + gaps
    # ---- corner tapes
    W_.corner = []
    for i, ((cx_, cy_), rot) in enumerate((((12, 12), 45), ((1268, 12), -45), ((1268, 708), 45), ((12, 708), -45))):
        tp = add('ctape', tape_sprite(96, 34, seed=20 + i, alpha=.9), 5, 100, pos=(cx_, cy_), rot=rot, lift=1.0, jitter=.35)
        tp.vis = False
        W_.corner.append((tp, cx_, cy_, rot, 9.05 + i * .13))
    W_.feather_pose_cache = {}
    build_events(W_)
    return W_


# ---------------------------------------------------------------- animation
def dove_state(W_, t):
    d = W_.dove
    root = d['root']
    g = root.group
    # flight path
    u = ease_out(seg(t, .35, 2.1))
    x = lerp(-300, CX, u)
    y = lerp(410, 334, u) + (5 * math.sin(t * 9) if t < 3.2 else 3 * math.sin(t * 6))
    scl = 1.0
    tilt = lerp(7, -3, u)
    show = seg(t, 2.35, 3.0)                       # wings spread & feathers fanned
    flap_hz = lerp(3.1, 1.6, seg(t, 1.6, 2.3))
    ph = math.sin(2 * math.pi * flap_hz * t)
    thN = lerp(-76 + 40 * ph, -104, ease(show))
    thF = lerp(-60 + 38 * math.sin(2 * math.pi * flap_hz * t - .6), -84, ease(show))
    spread = lerp(.92 + .12 * ph, 1.42, ease(show))
    g.lift = lerp(3.0, 11.0, ease(seg(t, 1.8, 3.0))) + (0 if t < 3.0 else 0)
    # hop to the tree top
    hop = seg(t, 4.35, 5.1)
    if hop > 0:
        e = ease(hop)
        x = lerp(CX, CX, e)
        y = lerp(334, 142, e) - 70 * math.sin(math.pi * hop)
        scl = lerp(1.0, .62, e)
        tilt = lerp(-3, 0, e) + 14 * math.sin(math.pi * hop)
        g.lift = lerp(11.0, 1.4, e)
        fold = e
        thN = lerp(-104, -163, fold)
        thF = lerp(-84, -172, fold)
        spread = lerp(1.42, .62, fold)
    elif t > 3.1:
        # after the feathers are gone the dove hovers, wings gently beating
        thN = -104 + 6 * math.sin(t * 8)
        thF = -84 + 6 * math.sin(t * 8 + 1)
        spread = 1.42
    if t > 5.1:
        y = 142 + 1.2 * math.sin(2 * math.pi * (t - T0) / PERIOD * 1.0) * (1 if t > T0 else 0)
        g.lift = 1.4
    root.pos = (x, y)
    root.rot = tilt
    root.scl = (scl, scl)
    # head bob
    d['head'].rot = 4 * math.sin(t * 7) + (8 if hop > 0 else 0) * math.sin(math.pi * hop)
    # wings
    d['wingN'].rot = thN
    d['wingF'].rot = thF
    base_n = [2 - 17 * k for k in range(7)]
    for k, f in enumerate(d['featN']):
        f.rot = base_n[k] * spread + (0 if show < .05 else 3 * math.sin(t * 15 + k))
    base_f = [-80 + 25 * k - (-80) for k in range(4)]   # 0,25,50,75
    for k, f in enumerate(d['featF']):
        f.rot = (-80 + 25 * k) * (spread * .75 + .25) + (0 if show < .05 else 3 * math.sin(t * 14 + k))
    for k, f in enumerate(d['tail']):
        f.rot = 156 + 14 * k * (1.0 + .25 * ease(show)) + 3 * math.sin(t * 6 + k) - (14 * 2 * .25 * ease(show))
    d['featN'][0].lift = 1.6


FEATHER_SWAP = {}   # feather node -> swap time


def feather_list(W_):
    d = W_.dove
    # (node, build-order slot)  tail -> base, trunk, row3[0..2] ; wing tip feathers -> rest
    order = d['tail'] + [d['featN'][6], d['featN'][5], d['featN'][4], d['featN'][3], d['featN'][2], d['featN'][1], d['featN'][0]]
    return order


def feather_pose(W_, t_sw, node):
    key = node.id
    if key in W_.feather_pose_cache:
        return W_.feather_pose_cache[key]
    dove_state(W_, t_sw)
    memo = {}
    M = node.world(memo)
    Lf = 100.0
    p0 = M @ np.array([Lf * .5, 0, 1.0])
    ang = math.degrees(math.atan2(M[1, 0], M[0, 0]))
    sc = math.hypot(M[0, 0], M[1, 0])
    W_.feather_pose_cache[key] = (float(p0[0]), float(p0[1]), ang, sc)
    return W_.feather_pose_cache[key]


def animate_core(W_, t):
    t = float(t)
    dove_state(W_, t)
    d = W_.dove
    fl = feather_list(W_)
    # --- feather -> plate swap, fan, tree
    hub = (CX, 336.0)
    for k, (node, (pn, bl)) in enumerate(zip(fl, W_.plates)):
        t_sw = 3.05 + .045 * k
        tx, ty, tr = W_.targets[k]
        if t < t_sw:
            node.vis = True
            pn.vis = False
            for b in bl:
                b.vis = False
            continue
        node.vis = False
        sx, sy, sa, ss_ = feather_pose(W_, t_sw, node)
        dove_state(W_, t)    # restore (feather_pose may have evaluated another time)
        pn.vis = True
        # radial fan slot
        a_final = -180 + 180 * (k + .5) / 12
        sp_ = ease(seg(t, 3.5, 4.15))
        a_now = -90 + (a_final + 90) * sp_
        fx, fy = hub[0] + 205 * math.cos(math.radians(a_now)), hub[1] + 205 * math.sin(math.radians(a_now))
        frot = a_now
        u0 = ease(seg(t, t_sw, t_sw + .42))
        px, py, pr = lerp(sx, fx, u0), lerp(sy, fy, u0), sa + wrap(frot - sa) * u0
        go = 4.12 + .052 * k
        u1 = ease(seg(t, go, go + .5))
        lift = lerp(8.0, 12.0, u0) * (1 - ease(seg(t, go + .25, go + .5))) + 1.6
        if u1 > 0:
            # curved flight: bulge sideways
            bx = fx + 0
            nx, ny = (ty - fy), -(tx - fx)
            nl = math.hypot(nx, ny) or 1
            bul = 46 * math.sin(math.pi * u1)
            px = lerp(fx, tx, u1) + nx / nl * bul
            py = lerp(fy, ty, u1) + ny / nl * bul
            pr = frot + wrap(tr - frot) * u1
            sc = 1.0
        pn.pos = (px, py)
        pn.rot = pr
        pn.scl = (1, 1) if u1 == 0 else (1, 1)
        pn.lift = lift
        landed = t >= go + .5
        for b in bl:
            b.vis = landed
    # far-wing feathers become the racks: they vanish as each rack appears
    for k, f in enumerate(d['featF']):
        f.vis = t < 5.25 + .07 * k
    # --- star
    su = seg(t, 5.05, 5.35)
    W_.star.vis = su > 0
    W_.star.scl = (lerp(.2, 1, ease_out(su)) * (1 + .22 * math.sin(math.pi * su)),) * 2
    W_.star.rot = lerp(-50, 0, ease_out(su))
    W_.star.lift = lerp(7, 2.2, su)
    # --- rows
    xo = xoff(t)
    for r, row in enumerate(W_.rows):
        t_g = 4.95 + .09 * (3 - r)
        g, gb, rk = row['gear'], row['gbrad'], row['rack']
        g.vis = t >= t_g
        gb.vis = t >= t_g + .12
        pu = seg(t, t_g, t_g + .2)
        g.vi = 0 if t < t_g + .16 else 1
        pop = 1 + .22 * math.sin(math.pi * pu) if pu < 1 else 1
        g.scl = (lerp(.3, 1, ease_out(pu)) * pop,) * 2
        g.lift = lerp(7, 2.0, pu)
        spin_in = -30 * (1 - ease_out(pu))
        g.rot = 65.3 + spin_in - xo / RP * 57.2958
        # rack growth with replacement shapes
        t_r = 5.25 + .07 * r
        rk.vis = t >= t_r
        rk.vi = min(4, int((t - t_r) / .085)) if t >= t_r else 0
        rk.pos = (CX + .44 + xo, row['yp'])
        rk.lift = 1.8 + .6 * (1 - seg(t, t_r, t_r + .5))
        # heaters
        for j, (s, h, gl, bl) in enumerate(row['heat']):
            k8 = r * 2 + j
            t_h = 5.62 + .055 * k8
            hu = seg(t, t_h, t_h + .42)
            vis = t >= t_h
            h.vis = vis
            gl.vis = vis and hu > .5
            for b in bl:
                b.vis = vis and hu >= 1
            drop = (1 - ease_out(hu))
            h.pos = (s * HEAT_X, 8 - 360 * drop)
            h.rot = (14 * s) * drop * math.cos(hu * 6)
            h.lift = 1.6 + 12 * drop
            gl.vi = (int(t * 12) + k8 * 3 + (1 if (k8 % 3 == 0) else 0)) % 2
            gl.alpha = 1.0 if t > t_h + .4 else .8
        # linkages
        for L_ in row['link']:
            s = L_['s']
            t_l = 6.10 + .02 * (r * 2 + (s > 0))
            lu = seg(t, t_l, t_l + .32)
            link, lever, bell, post, brk, bb = L_['link'], L_['lever'], L_['bell'], L_['post'], L_['brk'], L_['brads']
            link.vis = t >= t_l
            P_ = (L_['P0'][0] + xo, L_['P0'][1])
            F = L_['F']
            phi = solve_phi(s, P_, F)
            ready = t >= t_l + .32
            Q = (F[0] + s * RL * math.sin(phi), F[1] - RL * math.cos(phi))
            ext = math.degrees(math.atan2(Q[1] - P_[1], Q[0] - P_[0]))
            fold = (0.0 if s < 0 else -180.0)
            if s < 0:
                ang = lerp(-1e-9, -180.0, ease(lu)) if lu < 1 else ext
                if lu < 1:
                    ang = lerp(0.0, wrap(ext) if abs(wrap(ext)) > 90 else -180.0, ease(lu)) * 1.0
                    ang = lerp(0.0, -180.0, ease(lu))
            else:
                ang = lerp(-180.0, 0.0, ease(lu)) if lu < 1 else ext
            link.pos = P_
            link.rot = ang
            # lever / bell / post drop in
            t_b = 6.28 + .02 * (r * 2 + (s > 0))
            bu = seg(t, t_b, t_b + .3)
            drop = 1 - ease_out(bu)
            lever.vis = post.vis = brk.vis = bell.vis = t >= t_b
            for b in bb:
                b.vis = bu >= 1
            for n in (lever, post):
                n.pos = (F[0], F[1] - 300 * drop)
            brk.pos = (brk.pos[0], L_['piv'][1] - 300 * drop)
            lever.rot = s * math.degrees(phi) if ready else 0
            if not ready:
                # linkage not yet connected: lever hangs plumb
                pass
            # bell: pendulum kicked by the hammer
            ts_ = STRIKES[s]
            ang_b = 0.0
            hit_t = None
            for tt in ts_:
                if tt <= t:
                    hit_t = tt
            if hit_t is not None:
                dtau = t - hit_t
                ang_b = -s * 24 * math.exp(-dtau / .38) * math.sin(2 * math.pi * 2.7 * dtau)
            bell.pos = (L_['piv'][0], L_['piv'][1] - 300 * drop)
            bell.rot = ang_b
            bell.lift = 2.0 + 10 * drop
            lever.lift = 2.0 + 10 * drop
    # --- reindeer idle / nodding in time with the machine
    for k, rd in enumerate(W_.rd):
        beat = 2 * math.pi * (t * 1.2 + k * .37)
        rd['neck'].rot = 18 + 3.5 * math.sin(beat)
        rd['head'].rot = -14 + 6 * math.sin(beat + .8)
        rd['ear'].rot = -52 + (10 * math.sin(beat * 2.2) if (int(t * 12) % 5 == 0) else 0)
    # --- snow
    for (n, x0, y0, v, amp, ph) in W_.fg['dots'] + W_.fg['far_dots']:
        yy = (y0 + v * t) % 780 - 30
        n.pos = (x0 + amp * math.sin(2 * math.pi * (t * .32) + ph), yy)
    # --- letters
    for (n, li, lx, extra) in W_.letters:
        t_d = 7.82 + .056 * li
        u = (t - t_d)
        n.vis = u >= 0
        for e in extra:
            e.vis = u >= .28
        if u < 0:
            continue
        rr = np.random.default_rng(900 + li)
        r0 = float(rr.uniform(-24, 24))
        rf = float(rr.normal(0, 2.2))
        fall = ease_in(seg(u, 0, .3))
        bounce = 0.0
        if u > .3:
            b = seg(u, .3, .55)
            bounce = -9 * math.sin(math.pi * b) * (1 - b)
        n.pos = (lx, 57 - 230 * (1 - fall) + bounce)
        n.rot = rf + r0 * (1 - fall) * (1 - fall)
        n.lift = 2.0 + 13 * (1 - fall) + (3 if u > .3 and u < .55 else 0)
    # --- corner tapes
    for (tp, cx_, cy_, rot, tt) in W_.corner:
        u = seg(t, tt, tt + .22)
        tp.vis = t >= tt
        tp.scl = (lerp(1.35, 1, ease_in(u)),) * 2
        tp.lift = lerp(14, 1.0, ease_in(u))
        tp.rot = rot + 6 * (1 - u)
    # --- lamp flicker on shadows is handled by the renderer; camera
    return CAM.at(t), flat_amt(t)


PRO_CAM = Camera([(0.0, 540, 420, 1.30), (.35, 540, 420, 1.30), (2.3, 640, 402, 1.10), (5.3, 640, 394, 1.16), (8.0, 640, 390, 1.2), (OFF, 640, 390, 1.2)])


def animate(W_, t):
    """absolute film time: opening runway show (0..OFF) then the original 10 s film"""
    t = float(t)
    te = t - OFF
    cam, flat = animate_core(W_, te)
    SR.animate_prologue(W_, t)
    if t < OFF:
        u = ease(seg(t, OFF - 1.3, OFF))
        pc = PRO_CAM.at(t)
        cam = tuple(lerp(a, b, u) for a, b in zip(pc, CAM.at(0.0)))
    return cam, flat


# ---------------------------------------------------------------- sound events
def build_events(W_):
    # dove flaps (paper flutter), feather swaps (pops), plate landings (tick), gears (ticks), racks (slides),
    # heaters (clacks), links (hinge), letters (pats), tapes (rip + press), bells (jingles)
    for k in range(5):
        EV.append((.55 + k * .3, 'flap', .5 + .05 * k, 0))
    for k in range(4):
        EV.append((1.95 + k * .38, 'flap', .55, 0))
    EV.append((2.4, 'slide', .5, 0))
    for k in range(12):
        EV.append((3.05 + .045 * k, 'pip', .55, k))
    EV.append((3.55, 'slide', .7, 0))
    for k in range(12):
        EV.append((4.12 + .052 * k + .5, 'tick', .6, k))
        EV.append((4.12 + .052 * k + .02, 'whoosh', .22, k))
    EV.append((4.7, 'flap', .7, 0))
    EV.append((5.12, 'pip', .8, 20))
    for r in range(4):
        EV.append((4.95 + .09 * (3 - r) + .16, 'tick', .7, r))
        EV.append((5.25 + .07 * r, 'slide', .45, r))
    for k8 in range(8):
        EV.append((5.62 + .055 * k8 + .38, 'clack', .6, k8))
    for k in range(8):
        EV.append((6.10 + .02 * k + .3, 'click', .5, k))
        EV.append((6.28 + .02 * k + .28, 'click', .4, k + 8))
    for k in range(14):
        EV.append((7.82 + .056 * k + .3, 'pat', .55, k))
    for i in range(4):
        EV.append((9.05 + i * .13 - .12, 'rip', .5, i))
        EV.append((9.05 + i * .13 + .20, 'press', .6, i))
    # gear ticking while the mechanism runs: one tick whenever the rack passes a tooth (every 2nd tooth)
    dt = 1 / 240.0
    last = int(xoff(T0) / (PITCH * 2))
    tt = T0
    while tt < DUR:
        v = int(math.floor(xoff(tt) / (PITCH * 2)))
        if v != last:
            EV.append((tt, 'gtick', .16 * rec_env(tt), 0))
            last = v
        tt += dt
    # bells: left chord (C major) when the left racks pull in, right chord (A minor) alternately
    left = [2093.0, 1567.98, 1318.51, 1046.5]      # rows 0..3 : high -> low
    right = [1760.0, 1318.51, 1046.5, 880.0]
    for tt in STRIKES[-1]:
        for r in range(4):
            EV.append((tt + (3 - r) * .035, 'bell', left[r], -.55))
    for tt in STRIKES[1]:
        for r in range(4):
            EV.append((tt + (3 - r) * .035, 'bell', right[r], .55))
    EV.sort(key=lambda e: e[0])


def build_all_events():
    EV.clear()
    build_events(None)
    old = [(t + OFF, k, a, b) for (t, k, a, b) in EV]
    EV[:] = old + SR.prologue_events()
    EV.sort(key=lambda e: e[0])
    return EV
