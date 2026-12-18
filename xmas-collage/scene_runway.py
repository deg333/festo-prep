"""
scene_runway.py - the opening: Winpak pouch machines (WD-18, W-25, "25H", Phoenix) strut down a paper runway
while a row of paper paparazzi shoot them one by one.  Machine photos come from winpak.com product pages
(cut out as photo prints with scissors, walking on paper legs and heels).
"""
import os, math
import numpy as np
from PIL import Image
import paper as P
from paper import build, circle_poly, rect_poly, rrect_poly, spline_closed, stroke_polys, star_poly
import scene_set as SC
import scene_snoop as SN
from scene_set import add, brad, pin
from render import Group, ease, ease_out, lerp, seg, ease_in

HERE = os.path.dirname(os.path.abspath(__file__))
OFF = 10.56
DELAY = 1.26      # runway is revealed (camera pulls back) before the first walker enters
EV = []                       # prologue sound events (absolute film time)

GROUND = 586.0                # runway walking line
POSE_X = 640.0
# (name, file, height, flip, badge, start)
MACHINES = [('WD-18', 'wd18.jpg', 196, False, False, .10),
            ('W-25', 'w25.jpg', 214, False, False, 1.15),
            ('W-25H', 'w25.jpg', 236, True, True, 2.20),
            ('Phoenix', 'phoenix.png', 226, False, False, 3.25)]
WALK, PAUSE = .95, .50
STAGGER = .85
ORDER = [('m', 0), ('s', 0), ('m', 1), ('s', 1), ('m', 2), ('s', 2), ('m', 3), ('s', 3), ('s', 4)]
T0 = [.10 + DELAY + STAGGER * i for i in range(len(ORDER))]
FLASH_OFFS = (.06, .21, .36)


def load_cutout(fname, height):
    im = Image.open(fname if os.path.isabs(fname) else os.path.join(HERE, 'assets', 'winpak', fname)).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    rgb = bg.convert('RGB')
    a = np.asarray(rgb).astype(int)
    nonwhite = a.min(2) < 226
    ys, xs = np.where(nonwhite)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    rgb = rgb.crop((x0 - 3, y0 - 3, x1 + 4, y1 + 4))
    nonwhite = nonwhite[y0 - 3:y1 + 4, x0 - 3:x1 + 4] if y0 >= 3 and x0 >= 3 else np.pad(nonwhite, 3)[y0:y1 + 7, x0:x1 + 7]
    H_, W_ = nonwhite.shape
    rows = list(range(0, H_, 4)) + [H_ - 1]
    L, R_ = [], []
    for y in rows:
        xx = np.where(nonwhite[max(0, y - 2):y + 3].any(0))[0]
        if len(xx) == 0:
            L.append(L[-1] if L else W_ / 2)
            R_.append(R_[-1] if R_ else W_ / 2)
        else:
            L.append(xx.min())
            R_.append(xx.max())
    L, R_ = np.array(L, float), np.array(R_, float)
    k = np.ones(3) / 3
    L = np.convolve(np.pad(L, 1, mode='edge'), k, 'valid')
    R_ = np.convolve(np.pad(R_, 1, mode='edge'), k, 'valid')
    m = 5.0
    s = height / H_
    cx = W_ / 2
    pts = [((L[i] - m - cx) * s, (rows[i] - H_) * s) for i in range(len(rows))]
    pts = [(pts[0][0], pts[0][1] - m * s)] + pts + [(pts[-1][0], pts[-1][1] + m * s)]
    pts2 = [((R_[i] + m - cx) * s, (rows[i] - H_) * s) for i in range(len(rows))][::-1]
    pts2 = [(pts2[0][0], pts2[0][1] + m * s)] + pts2 + [(pts2[-1][0], pts2[-1][1] - m * s)]
    poly = pts + pts2
    return poly, dict(img=rgb, tlx=-cx * s, tly=-H_ * s, s=s)


def build_runway():
    out = {}
    SC.NODES  # noqa
    top = [(-60, 566), (1340, 566), (1366, 598), (-86, 598)]
    carpet = [(-56, 573), (1336, 573), (1354, 592), (-74, 592)]
    front = [(-86, 598), (1366, 598), (1366, 630), (-86, 630)]

    def bulbs(p):
        for i in range(-2, 33):
            x = i * 44 + 6
            p.circle(x, 614, 6.0, fill=(150, 110, 40))
            p.circle(x, 614, 5.0, fill=(255, 226, 130))
            p.circle(x - 1.5, 612.5, 1.6, fill=(255, 255, 240))

    def edge(p):
        p.line([(-56, 573), (1336, 573)], (232, 190, 90), 1.6)
        p.line([(-74, 592), (1354, 592)], (232, 190, 90), 1.6)
    rwn = []
    rwn.append(add('rw_front', build([front], ('marbled', dict(pal=((46, 50, 70), (70, 76, 100), (96, 102, 126)), scale=1.4)), decor=bulbs, seed=700, step=120, jit=1, ss=1.1), 3, 5.0, lift=3.0, jitter=.5))
    rwn.append(add('rw_top', build([top], ('sugar', dict(color=(238, 232, 220))), seed=701, step=120, jit=1, ss=1.1), 3, 5.1, lift=2.0, jitter=.5))
    rwn.append(add('rw_carpet', build([carpet], ('sugar', dict(color=(188, 40, 52))), decor=edge, seed=702, step=120, jit=.8, ss=1.1), 3, 5.2, lift=1.2, jitter=.5))
    out['rw'] = rwn
    # spotlight beams (tissue)
    out['beams'] = []
    for i, (ax, bx0, bx1) in enumerate(((330, 500, 740), (950, 540, 780))):
        b = add('beam%d' % i, build([[(ax - 14, -20), (ax + 14, -20), (bx1, 590), (bx0, 590)]], ('tissue', dict(color=(255, 246, 200))), seed=710 + i, alpha=.30,
                                    step=80, jit=.5, ss=1.0, edge=0), 3, 22 + i, lift=0, jitter=.3, shadow=False)
        out['beams'].append(b)
    return out


def leg_sprites():
    leg = build([[(-6, 0), (6, 0), (5, 42), (-5, 42)]], ('sugar', dict(color=(246, 240, 226))), seed=720, step=20, jit=.2)
    shoe = build([[(-5, -2), (6, -2), (7, 5), (16, 8), (17, 13), (-9, 13), (-9, 7), (-9, 18), (-5, 18)]], ('sugar', dict(color=(200, 40, 52))), seed=721, step=12, jit=.2)
    return leg, shoe


def build_machines():
    leg, shoe = leg_sprites()
    ms = []
    for (name, fname, hgt, flip, badge, t0) in MACHINES:
        n_before = len(SC.NODES)
        poly, kw = load_cutout(fname, hgt)
        spr = build([poly], ('image', kw), seed=730 + len(ms), step=7, jit=.5, edge=1.2, pad=4)
        g = Group(0.0)
        root = add('mach_' + name, build([[(0, 0), (1, 0), (0, 1)]], ('sugar', {})), 3, 8, pos=(-300, GROUND), lift=0, shadow=False, jitter=0, group=g)
        root.vis = False
        body = add('mbody', spr, 3, 8.5, parent=root, pos=(0, -57), lift=2.4, jitter=.5, group=g)
        legs = []
        for j, hx in enumerate((-16, 16)):
            lg = add('mleg', leg, 3, 8.2, parent=root, pos=(hx, -58), lift=1.4, jitter=.4, group=g)
            sh = add('mshoe', shoe, 3, 8.25, parent=lg, pos=(0, 42), lift=1.2, jitter=.3, group=g)
            legs.append(lg)
        if badge:
            def dec(p):
                p.line([(-6, -7), (-6, 7)], (60, 30, 20), 3.2)
                p.line([(6, -7), (6, 7)], (60, 30, 20), 3.2)
                p.line([(-6, 0), (6, 0)], (60, 30, 20), 3.2)
            tag = add('badge', build([rrect_poly(0, 0, 30, 26, 5, 2)], ('sugar', dict(color=(236, 190, 70))), decor=dec, seed=740, step=14), 3, 8.8, parent=body,
                      pos=(0, -hgt * .52), rot=-8, lift=1.6, jitter=.3, group=g)
            pin(3, 8.9, (0, -9), parent=tag)
        for r_ in root.__dict__.get('x', []):
            pass
        ms.append(dict(name=name, root=root, body=body, legs=legs, flip=flip, t0=t0, hgt=hgt, g=g, parts=SC.NODES[n_before:]))
    return ms


def build_walkers():
    ms = build_machines()
    sn = SN.build_snoops()
    ws = []
    for i, (kind, idx) in enumerate(ORDER):
        w = (ms if kind == 'm' else sn)[idx]
        w['t0'] = T0[i]
        w['kind'] = 'snoop' if kind == 's' else 'machine'
        ws.append(w)
    return ws


def build_paparazzi():
    people = []
    coats = [(44, 46, 62), (112, 40, 54), (32, 56, 96), (84, 92, 56), (196, 142, 52)]
    hairs = [(30, 24, 22), (120, 70, 30), (210, 180, 90), (20, 20, 26), (150, 60, 40)]
    xs = [236, 430, 618, 820, 1016]
    sizes = [1.05, .92, 1.12, .96, 1.02]
    for i in range(5):
        coat, hair = coats[i], hairs[i]
        sc = sizes[i]
        g = Group(4.0)
        root = add('pp_root', build([[(0, 0), (1, 0), (0, 1)]], ('sugar', {})), 4, 30 + i, pos=(xs[i], 658), scl=(sc, sc), lift=0, shadow=False, jitter=0, group=g)
        root.vis = False
        bodyp = spline_closed([(-38, 80), (-40, 22), (-28, -2), (0, -9), (28, -2), (40, 22), (38, 80)], 5)
        body = add('pp_body', build([bodyp], ('sugar', dict(color=coat)), seed=760 + i, step=12, jit=.5,
                                    decor=lambda p: p.line([(-8, -8), (0, 14), (8, -8)], (230, 226, 214), 2.2)), 4, 30 + i + .01, parent=root, lift=3, jitter=.8, group=g)
        head = add('pp_head', build([circle_poly(0, 0, 17, 18)], ('sugar', dict(color=hair)), seed=770 + i, step=9, jit=.4,
                                    decor=(lambda p: p.circle(-16, 2, 4.2, fill=(226, 176, 140))) if True else None), 4, 30 + i + .02, parent=root, pos=(0, -26), lift=3, jitter=.8, group=g)
        if i in (1, 3):   # baseball cap brim
            add('pp_cap', build([[(-18, 0), (18, 0), (24, 7), (-24, 7)]], ('sugar', dict(color=(210, 60, 50))), seed=780 + i, step=10), 4, 30 + i + .03, parent=head, pos=(0, -6),
                lift=3, jitter=.6, group=g)
        arms = []
        for sx in (-1, 1):
            ap = stroke_polys([(0, 0), (sx * 14, -30)], 13)
            arm = add('pp_arm', build(ap, ('sugar', dict(color=coat)), seed=790 + i, step=12, jit=.3), 4, 30 + i + .04, parent=root, pos=(sx * 30, 10), rot=0, lift=3, jitter=.6, group=g)
            arms.append(arm)

        def camdec(p):
            p.poly([(-8, -15), (8, -15), (11, -10), (-11, -10)], (170, 174, 184))
            p.poly([(-17, -3), (-5, -3), (-5, 7), (-17, 7)], (130, 190, 220))
            for k in range(3):
                p.circle(8 + k * 4, 2, 1.4, fill=(200, 60, 50) if k == 0 else (110, 110, 120))
        cam = add('pp_cam', build([rrect_poly(0, 0, 46, 28, 5, 3)], ('sugar', dict(color=(26, 26, 32))), seed=800 + i, decor=camdec, step=14, jit=.3), 4, 30 + i + .05, parent=root,
                  pos=(0, -34), lift=4, jitter=.6, group=g)
        fl = add('pp_flash', build([star_poly(0, 0, 44, 15, 8)], ('tissue', dict(color=(255, 252, 214))), seed=810 + i, alpha=.95, step=20, jit=.6, edge=0), 4, 30 + i + .06, parent=cam,
                 pos=(0, -34), lift=6, jitter=.8, shadow=False, group=g)
        fl.vis = False
        people.append(dict(root=root, x=xs[i], sc=sc, arms=arms, cam=cam, flash=fl, head=head, i=i))
    # full-frame flash wash (layer 5)
    wash = add('flash_wash', build([rect_poly(-900, -600, 2200, 1400)], ('sugar', dict(color=(255, 252, 236))), seed=820, step=4000, jit=0, ss=.15, edge=0), 5, 300, lift=0, jitter=0, shadow=False)
    wash.vis = False
    return people, wash


# ---------------------------------------------------------------- schedule
def machine_x(m, t):
    u = t - m['t0']
    if u < 0:
        return -300.0, 'wait', 0
    if u < WALK:
        return lerp(-150, POSE_X, ease(u / WALK) * .35 + (u / WALK) * .65), 'in', u
    if u < WALK + PAUSE:
        return POSE_X, 'pose', u - WALK
    v = u - WALK - PAUSE
    if v < WALK:
        return lerp(POSE_X, 1430, ease(v / WALK) * .35 + (v / WALK) * .65), 'out', v
    return 2000.0, 'gone', v


def flash_schedule():
    """list of (time, photographer idx, walker idx)"""
    out = []
    for wi in range(len(ORDER)):
        tp = T0[wi] + WALK
        for j, o in enumerate(FLASH_OFFS):
            out.append((tp + o, (wi * 2 + j * 3) % 5, wi))
    return out


FLASHES = flash_schedule()
FINAL_FLASHES = [(OFF + 9.55, 1), (OFF + 9.72, 3), (OFF + 9.88, 0)]


def flash_amt(t):
    """(photographer index -> 0..1 flash intensity)"""
    res = {}
    for (tf, pi, mi) in FLASHES:
        if 0 <= t - tf < .13:
            res[pi] = max(res.get(pi, 0), 1.0 - (t - tf) / .13)
    for (tf, pi) in FINAL_FLASHES:
        if 0 <= t - tf < .13:
            res[pi] = max(res.get(pi, 0), 1.0 - (t - tf) / .13)
    return res


def animate_prologue(W, t):
    ms, people, wash, rw = W.machines, W.people, W.wash, W.runway
    # beams fade
    for b in rw['beams']:
        b.alpha = (1.0 + .12 * math.sin(t * 13)) * ease(seg(t, 1.2, 2.4)) * (1 - ease(seg(t, OFF - 1.0, OFF - .2)))
        b.vis = b.alpha > .02
    rise = 1 - ease(seg(t, .35, 1.55))
    for n in rw['rw']:
        n.pos = (0, 170 * rise)
    for m in ms:
        x, ph, u = machine_x(m, t)
        root = m['root']
        show = ph not in ('wait', 'gone')
        for n in m['parts']:
            n.vis = show
        root.vis = False
        if not show:
            continue
        walking = ph in ('in', 'out')
        phi = 2 * math.pi * 3.0 * t + m['t0']
        bob = (3.2 * abs(math.sin(phi)) if walking else 0)
        sway = 3.0 * math.sin(phi) if walking else 0
        sc_x = 1.0
        if ph == 'pose':
            th = ease(u / PAUSE) * 2 * math.pi
            sc_x = math.cos(th)
            if abs(sc_x) < .08:
                sc_x = .08 * (1 if sc_x >= 0 else -1)
            bob = 4 * abs(math.sin(u * 14))
            sway = 2 * math.sin(u * 9)
        root.pos = (x, GROUND - bob)
        root.rot = sway
        root.scl = (sc_x * (-1 if m['flip'] else 1) * 1.0, 1)
        if m['kind'] == 'snoop':
            root.rot = sway * 1.4
            root.scl = (sc_x * .92, .92)
            SN.animate_snoop(m, t, ph, u, phi, x, show, PAUSE)
            SN.animate_sparks(m, t, show, bool(flash_amt(t)) and ph == 'pose')
            m['g'].lift = 0.0
            continue
        swing = 30 * math.sin(phi) if walking else (6 * math.sin(u * 10) if ph == 'pose' else 0)
        m['legs'][0].rot = swing
        m['legs'][1].rot = -swing
        m['g'].lift = 0.0
        m['body'].lift = 2.4 + (3 if ph == 'pose' else 0)
    fa = flash_amt(t)
    for p in people:
        i = p['i']
        f = fa.get(i, 0.0)
        lookup = 3.0 * math.sin(t * 5 + i * 1.7)
        p['root'].pos = (p['x'], 658 + 3 * math.sin(t * 4 + i) + 150 * (1 - ease(seg(t, .55 + .1 * i, 1.75 + .1 * i))))
        p['root'].vis = False
        p['cam'].pos = (0, -34 - (6 if f > 0 else 0) + (1.5 * math.sin(t * 7 + i)))
        p['arms'][0].rot = 6 + lookup + (8 if f > 0 else 0)
        p['arms'][1].rot = -6 - lookup - (8 if f > 0 else 0)
        p['head'].rot = 3 * math.sin(t * 3 + i)
        fl = p['flash']
        fl.vis = f > 0
        if f > 0:
            fl.scl = (.7 + .9 * f, .7 + .9 * f)
            fl.rot = 20 * f + i * 13
    total = sum(fa.values())
    wash.vis = total > 0
    wash.alpha = min(.42, .18 + .12 * total) if total > 0 else 0


def prologue_events():
    EV.clear()
    # heel clicks while walking
    for wi, (kind, idx) in enumerate(ORDER):
        t0 = T0[wi]
        for seg_ in ((t0, t0 + WALK), (t0 + WALK + PAUSE, t0 + 2 * WALK + PAUSE)):
            t = seg_[0] + .08
            while t < seg_[1] - .05:
                x = (machine_x(dict(t0=t0), t)[0] - 640) / 640
                EV.append((t, 'heel', .55, max(-1, min(1, x))))
                t += 1 / 6.0
        EV.append((t0 + WALK + .05, 'whoosh', .5, 0))
        if kind == 's' and idx in (0, 1, 4):     # glitter pips when a sequin suit catches the flashes
            for j in range(6):
                EV.append((t0 + WALK + .04 + .075 * j, 'pip', .32, 3 + 2 * j + idx))
    for (tf, pi, mi) in FLASHES:
        EV.append((tf, 'shutter', .8, (pi - 2) * .3))
    for (tf, pi) in FINAL_FLASHES:
        EV.append((tf, 'shutter', .7, (pi - 2) * .3))
    EV.append((.40, 'slide', .5, 0))
    EV.append((.62, 'slide', .4, 1))
    EV.append((.95, 'whoosh', .35, 0))
    # strut groove: soft thump on the beat, paper tick on the off-beat
    t = 1.26
    while t < OFF + .3:
        EV.append((t, 'thump', .5, 0))
        EV.append((t + .42, 'gtick', .12, 0))
        t += .84
    return list(EV)
