"""
scene_snoop.py - four "Snoop on the Stoop" elf-doll strutters for the runway.
The head is a cut-out photo print (face + braids, cropped below the hat band); everything else is original
cut-paper costume on a jointed puppet:  green sequin suit / red sequin suit / red VELVET royal robe / Grinch-style
fuzzy jumpsuit.  No printed text anywhere.
"""
import os, math
import numpy as np
import paper as P
from paper import build, circle_poly, ellipse_poly, rect_poly, rrect_poly, spline_closed, star_poly
import scene_set as SC
from scene_set import add, brad
from render import Group

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = (112, 68, 48)
HEAD_H = 64.0
HIP_Y, SH_Y, LEG_L, ARM_L = -66.0, -132.0, 54.0, 50.0

OUTFITS = [
    dict(key='green', name='Snoop green sequins', cloth=('sequin', dict(color=(24, 178, 84))), hat='top', glasses=False, sparkle=True,
         glove=(246, 246, 240), shoe=(24, 24, 30), shirt=(246, 244, 236), accent=(230, 190, 70)),
    dict(key='red', name='Snoop red sequins', cloth=('sequin', dict(color=(214, 22, 44))), hat='santa_seq', glasses=True, sparkle=True,
         glove=(246, 246, 240), shoe=(24, 24, 30), shirt=(30, 28, 34), accent=(230, 190, 70)),
    dict(key='velvet', name='Snoop red velvet robe', cloth=('velvet', dict(color=(168, 16, 36))), hat='crown', glasses=True, sparkle=False,
         glove=SKIN, shoe=(60, 36, 22), shirt=(246, 244, 236), accent=(230, 190, 70)),
    dict(key='grinch', name='Snoop grinch jumpsuit', cloth=('fuzz', dict(color=(88, 168, 58))), hat='santa', glasses=False, sparkle=False,
         glove=None, shoe=None, shirt=None, accent=(30, 26, 26)),
    dict(key='gold', name='Snoop gold sequins', cloth=('sequin', dict(color=(236, 178, 38))), hat='fedora', glasses=True, sparkle=True,
         glove=(246, 246, 240), shoe=(24, 24, 30), shirt=(30, 28, 34), accent=(255, 240, 170)),
]


def _poly_ellipse(cx, cy, rx, ry, n=24):
    return ellipse_poly(cx, cy, rx, ry, n)


def build_head():
    import scene_runway as SR
    poly, kw = SR.load_cutout(os.path.join(HERE, 'assets', 'snoop', 'head.jpg'), HEAD_H)
    return build([poly], ('image', kw), seed=900, step=7, jit=.5, edge=1.2, pad=4), kw


def hat_sprite(kind, cloth, seed):
    """returns [(sprite, pos, z_off)] relative to the head top-centre"""
    out = []
    if kind == 'top':
        crown = [(-30, -56), (30, -56), (31, -6), (52, -4), (52, 6), (-52, 6), (-52, -4), (-31, -6)]

        def dec(p):
            p.poly([(-31, -22), (31, -22), (31, -11), (-31, -11)], (30, 28, 30))
            p.poly([(-31, -19), (31, -19), (31, -14), (-31, -14)], (232, 192, 72))
            p.circle(0, -16.5, 3.6, fill=(255, 240, 160))
        out.append((build([crown], cloth, decor=dec, seed=seed, step=10, jit=.4), (0, 4), 0))
    elif kind in ('santa', 'santa_seq'):
        body = [(-46, 6), (46, 6), (36, -22), (16, -48), (-8, -60), (-32, -42)]
        stock = cloth if kind == 'santa_seq' else ('sugar', dict(color=(204, 34, 40)))
        out.append((build([body], stock, seed=seed, step=10, jit=.4), (0, 4), 0))
        trim = rrect_poly(0, 0, 100, 18, 9, 5)
        out.append((build([trim], ('flock', dict(color=(248, 248, 250), snow=.0)), seed=seed + 1, step=9, jit=.5), (0, 2), .02))
        pom = circle_poly(0, 0, 10.5, 16)
        out.append((build([pom], ('flock', dict(color=(250, 250, 252), snow=.0)), seed=seed + 2, step=8, jit=.5), (-10, -61), .03))
    elif kind == 'fedora':
        pts = [(-28, -44), (-10, -50), (10, -50), (28, -44), (30, -6), (54, -2), (52, 6), (-52, 6), (-54, -2), (-30, -6)]

        def dec(p):
            p.poly([(-30, -20), (30, -20), (30, -9), (-30, -9)], (26, 24, 28))
            p.poly([(-30, -16), (30, -16), (30, -13), (-30, -13)], (255, 240, 170))
            p.line([(-8, -48), (0, -40), (8, -48)], (140, 96, 20), 2)
        out.append((build([pts], cloth, decor=dec, seed=seed, step=10, jit=.4), (0, 4), 0))
    elif kind == 'crown':
        pts = [(-34, 6), (34, 6), (37, -22), (22, -8), (12, -32), (0, -10), (-12, -32), (-22, -8), (-37, -22)]

        def dec(p):
            p.poly([(-34, -4), (34, -4), (34, 6), (-34, 6)], (178, 130, 38))
            for (x, c) in ((-18, (200, 30, 50)), (0, (40, 90, 190)), (18, (200, 30, 50))):
                p.circle(x, 1, 3.2, fill=c)
            for (x, y) in ((-37, -22), (37, -22), (-12, -32), (12, -32)):
                p.circle(x * .98, y + 2, 2.6, fill=(255, 245, 200))
        out.append((build([pts], ('foil', dict(color=(224, 178, 62))), decor=dec, seed=seed, step=9, jit=.3), (0, 4), 0))
    return out


def glasses_sprite(seed):
    lens = [_poly_ellipse(-15.5, 0, 13.5, 8.8, 18), _poly_ellipse(15.5, 0, 13.5, 8.8, 18), [(-4, -3), (4, -3), (4, 0.5), (-4, 0.5)]]

    def dec(p):
        for sx in (-15.5, 15.5):
            p.ellipse(sx, 0, 12.6, 8.0, outline=(232, 190, 76), w=2.4)
            p.line([(sx - 7, -3.5), (sx - 3, -5.5)], (230, 226, 214), 1.4)
        p.line([(-4, -2.2), (4, -2.2)], (232, 190, 76), 2.2)
    return build(lens, ('sugar', dict(color=(26, 24, 30))), decor=dec, seed=seed, step=9, jit=.25)


def torso_poly(kind):
    if kind == 'robe':
        return [(-31, -4), (-12, -9), (12, -9), (31, -4), (36, 14), (46, 80), (51, 122), (-51, 122), (-46, 80), (-36, 14)]
    return [(-30, -4), (-12, -9), (12, -9), (30, -4), (33, 12), (29, 68), (-29, 68), (-33, 12)]


def build_snoops():
    import scene_runway as SR
    head_spr, _ = build_head()
    star_a = build([star_poly(0, 0, 11, 2.3, 4)], ('foil', dict(color=(255, 252, 226))), seed=950, step=8, jit=.2, edge=0)
    star_b = build([star_poly(0, 0, 7, 1.6, 4)], ('foil', dict(color=(255, 246, 200))), seed=951, step=8, jit=.2, edge=0)
    people = []
    for k, o in enumerate(OUTFITS):
        n_before = len(SC.NODES)
        cloth = o['cloth']
        g = Group(0.0)
        s0 = 100 + k * 10
        root = add('snoop_' + o['key'], build([[(0, 0), (1, 0), (0, 1)]], ('sugar', {})), 3, 8, pos=(-300, SR.GROUND), lift=0, shadow=False, jitter=0, group=g)
        root.vis = False
        kind = 'robe' if o['key'] == 'velvet' else ('grinch' if o['key'] == 'grinch' else 'suit')
        # ---- legs (+shoes)
        legs = []
        if kind == 'robe':
            lp, ll = [(-6, 0), (6, 0), (6, 24), (-6, 24)], 24.0
            hip = -34.0
        else:
            lw = 9.0 if kind == 'grinch' else 7.4
            lp, ll = [(-lw, 0), (lw, 0), (lw - 1, LEG_L), (-lw + 1, LEG_L)], LEG_L
            hip = HIP_Y
        leg_stock = ('sugar', dict(color=(30, 26, 34))) if kind == 'robe' else cloth
        leg_spr = build([lp], leg_stock, seed=s0 + 1, step=14, jit=.3)
        if kind == 'grinch':
            shoe_poly = [(-9, -2), (9, -2), (10, 6), (22, 10), (23, 16), (-11, 16), (-11, 8)]
            shoe_spr = build([shoe_poly], cloth, seed=s0 + 2, step=10, jit=.4)
        else:
            shoe_poly = [(-6, -2), (7, -2), (8, 5), (18, 8), (19, 14), (-9, 14), (-9, 6)]
            shoe_spr = build([shoe_poly], ('sugar', dict(color=o['shoe'])), seed=s0 + 2, step=10, jit=.3)
        for sx in (-12, 12):
            lg = add('sleg', leg_spr, 3, 8.2, parent=root, pos=(sx * (.6 if kind == 'robe' else 1), hip), lift=1.4, jitter=.4, group=g)
            add('sshoe', shoe_spr, 3, 8.25, parent=lg, pos=(0, ll), lift=1.2, jitter=.3, group=g)
            legs.append(lg)
        # ---- torso / robe
        tp = torso_poly(kind)

        def tdec(p, key=o['key']):
            if key in ('green', 'red'):
                p.poly([(-11, -9), (11, -9), (0, 30)], o['shirt'])
                p.line([(-11, -9), (-2, 36), (-8, 66)], (20, 20, 24), 1.2)
                p.line([(11, -9), (2, 36), (8, 66)], (20, 20, 24), 1.2)
                for yy in (40, 54):
                    p.circle(0, yy, 2.6, fill=o['accent'])
                if key == 'green':
                    p.poly([(-5, -4), (0, -1), (5, -4), (5, 4), (0, 1), (-5, 4)], (22, 20, 24))
                    p.circle(0, -1.5, 1.6, fill=(22, 20, 24))
            elif key == 'velvet':
                p.line([(0, 4), (0, 122)], (96, 8, 22), 1.4)
            elif key == 'grinch':
                p.ellipse(0, 40, 17, 25, fill=(176, 214, 112))
                p.line([(-28, 63), (28, 63)], (30, 26, 26), 7)
                p.poly([(-6, 58), (6, 58), (6, 68), (-6, 68)], (232, 190, 70))
                p.poly([(-3.4, 60.6), (3.4, 60.6), (3.4, 65.4), (-3.4, 65.4)], (30, 26, 26))
        torso = add('storso', build([tp], cloth, decor=tdec, seed=s0 + 3, step=14, jit=.4), 3, 8.5, parent=root, pos=(0, SH_Y), lift=2.4, jitter=.5, group=g)
        extras = {}
        if kind == 'robe':
            # white ermine shawl collar + gold cord belt
            col = [(-34, -6), (-14, -12), (14, -12), (34, -6), (30, 16), (14, 40), (0, 22), (-14, 40), (-30, 16)]

            def cdec(p):
                for (x, y) in ((-24, 6), (-14, 20), (10, 14), (22, 4), (-4, 30), (6, 26), (0, 6)):
                    p.poly([(x, y), (x + 1.6, y + 6), (x - 1.6, y + 6)], (36, 34, 40))
            add('scollar', build([col], ('flock', dict(color=(250, 250, 252), snow=.0)), decor=cdec, seed=s0 + 4, step=10, jit=.6), 3, 8.62, parent=torso, lift=2.8, jitter=.5, group=g)
            belt = build([rrect_poly(0, 0, 80, 7, 3, 4)], ('foil', dict(color=(224, 178, 62))), seed=s0 + 5, step=10, jit=.3)
            add('sbelt', belt, 3, 8.63, parent=torso, pos=(0, 58), lift=2.8, jitter=.3, group=g)
            extras['robe'] = torso
        elif kind in ('suit',):
            pass
        # ---- head (photo print)
        head = add('shead', head_spr, 3, 8.7, parent=root, pos=(0, SH_Y + 6), lift=3.0, jitter=.6, group=g)
        if kind != 'robe':   # fluffy white neck ruff hides the crop line
            ruff = build([_poly_ellipse(0, 0, 25, 8, 18)], ('flock', dict(color=(250, 250, 252), snow=.0)), seed=s0 + 11, step=8, jit=.5)
            add('sruff', ruff, 3, 8.72, parent=head, pos=(0, -2), lift=3.2, jitter=.4, group=g)
        for (spr, pos, zo) in hat_sprite(o['hat'], cloth, s0 + 20):
            add('shat', spr, 3, 8.75 + zo, parent=head, pos=(pos[0], -HEAD_H + pos[1]), lift=3.4, jitter=.5, group=g)
        if o['glasses']:
            add('sglass', glasses_sprite(s0 + 30), 3, 8.74, parent=head, pos=(0, -HEAD_H + 10.2), lift=3.4, jitter=.3, group=g)
        if o['key'] == 'green':   # black bow tie over the collar
            bow = [(-13, -7), (0, -2), (13, -7), (13, 7), (0, 2), (-13, 7)]
            add('sbow', build([bow], ('sugar', dict(color=(22, 20, 24))), seed=s0 + 6, step=8, jit=.3), 3, 8.65, parent=torso, pos=(0, -1), lift=3.0, jitter=.3, group=g)
            brad(torso, (0, -1), z=8.66)
        # ---- arms (+hands)
        if kind == 'robe':
            ap = [(-8, 0), (8, 0), (12, ARM_L - 4), (13, ARM_L + 2), (-13, ARM_L + 2), (-12, ARM_L - 4)]
        else:
            aw = 8.5 if kind == 'grinch' else 6.6
            ap = [(-aw, 0), (aw, 0), (aw - 1, ARM_L), (-aw + 1, ARM_L)]
        arm_spr = build([ap], cloth, seed=s0 + 7, step=12, jit=.3)
        glove = o['glove'] or (88, 168, 58)
        hstock = ('fuzz', dict(color=(88, 168, 58))) if o['glove'] is None else ('sugar', dict(color=glove))
        hand_spr = build([circle_poly(0, 0, 7.4 if kind == 'grinch' else 6.4, 14)], hstock, seed=s0 + 8, step=8, jit=.3)
        cuff_spr = build([rrect_poly(0, 0, 22, 8, 3, 4)], ('flock', dict(color=(250, 250, 252), snow=.0)), seed=s0 + 9, step=8, jit=.4)
        arms = []
        for sx in (-1, 1):
            arm = add('sarm', arm_spr, 3, 8.8, parent=root, pos=(sx * 31, SH_Y + 4), lift=2.6, jitter=.5, group=g)
            if kind == 'robe':
                add('scuff', cuff_spr, 3, 8.83, parent=arm, pos=(0, ARM_L - 1), lift=2.8, jitter=.3, group=g)
            add('shand', hand_spr, 3, 8.85, parent=arm, pos=(0, ARM_L + 4), lift=2.8, jitter=.3, group=g)
            arms.append(arm)
        # ---- sparkles
        sparks = []
        if o['sparkle']:
            spots = [(-18, -100), (14, -80), (-8, -52), (22, -122), (-24, -30), (10, -22)]
            for j, (px, py) in enumerate(spots):
                sp = add('spark', star_a if j % 2 == 0 else star_b, 3, 8.95, parent=root, pos=(px, py), lift=0, jitter=.0, shadow=False, group=g)
                sp.vis = False
                sparks.append(sp)
        people.append(dict(name=o['name'], kind='snoop', key=o['key'], root=root, body=torso, legs=legs, arms=arms, head=head, robe=extras.get('robe'),
                           sparks=sparks, flip=False, hgt=250, g=g, parts=SC.NODES[n_before:], outfit=kind))
    return people


def animate_snoop(m, t, ph, u, phi, x, show, PAUSE):
    """extra per-frame motion for a snoop puppet (root pose is set by the caller)"""
    walking = ph in ('in', 'out')
    swing = 28 * math.sin(phi) if walking else (6 * math.sin(u * 10) if ph == 'pose' else 0)
    robe = m['outfit'] == 'robe'
    m['legs'][0].rot = swing * (.5 if robe else 1)
    m['legs'][1].rot = -swing * (.5 if robe else 1)
    if ph == 'pose':
        flare = math.sin(math.pi * min(1, u / PAUSE))
        a = 62 * flare + 8
        m['arms'][0].rot = a + 4 * math.sin(u * 16)
        m['arms'][1].rot = -a - 4 * math.sin(u * 16 + 1)
    else:
        m['arms'][0].rot = (-24 * math.sin(phi) if walking else 0) + 5
        m['arms'][1].rot = (24 * math.sin(phi) if walking else 0) - 5
    m['head'].rot = (5 * math.sin(phi + .6)) if walking else 4 * math.sin(u * 9)
    if m['robe'] is not None:
        m['robe'].rot = (3.5 * math.sin(phi + 1.0)) if walking else 5 * math.sin(u * 9)
    m['body'].lift = 2.4 + (3 if ph == 'pose' else 0)
    return None


def animate_sparks(m, t, show, burst):
    k12 = int(t * 12)
    for j, sp in enumerate(m['sparks']):
        on = show and (((k12 + j * 5) % 7) < 2 or burst)
        sp.vis = on
        if on:
            s = .75 + .35 * ((k12 + j) % 3) / 2.0 + (.35 if burst else 0)
            sp.scl = (s, s)
            sp.rot = 15 * ((k12 + 3 * j) % 6)
